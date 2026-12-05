"""Cue sheet for "Winter prep" (reel-winter): place Liam's five lines, derive every picture cut from a spoken word, write
tools/cues.json.   Usage: python3 -I tools/vo_plan.py

Each section's line is one ElevenLabs take. A line can be split into phrases at its natural pauses; a phrase is either
anchored (its first word's onset lands at a film time) or follows the previous phrase with its natural pause plus `add`
seconds of extra silence (never time-stretched). Word onsets come from Scribe (<take>.words.json); a phrase's first word is
refined to the acoustic onset (10 ms envelope crossing -40 dB), never earlier than 1 frame before Scribe's start.
Cuts are snapped to the 30 fps grid; a cut tied to a word lands on the frame that contains that word's onset."""
import json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "assets", "audio", "vo")
FPS = 30
snap = lambda t: round(t * FPS) / FPS
fl = lambda t: int(t * FPS + 1e-6) / FPS              # frame that contains t
FILM = 25.0
# phrases: (take, first word idx, last word idx, anchor) ; anchor = film time of the first word's onset, or ("gap", add)
PHRASES = [
    ("hook_t2",   0, 9, 0.27),          # Winter roads leave salt and grit all over your car.   (the blast is heard alone first)
    ("detail_t1", 0, 3, 3.42),          # Before the first storm,                                (foam)
    ("detail_t1", 4, 8, ("gap", 0.0)),  # we deep-clean the rims,                                (rim brush)
    ("detail_t1", 9, 11, ("gap", 0.0)), # scrub the mats,                                        (carpet scrub)
    ("detail_t1", 12, 16, ("gap", 0.30)),  # and hand-wash the paint.                            (hand wash)
    ("wax_t1",    0, 11, 9.36),         # Then we finish with ceramic-infused spray wax to help protect the paint.
    ("winter_t1", 0, 4, 13.70),         # Once the roads get salty,                              (lower-door rinse)
    ("winter_t1", 5, 12, ("gap", 0.45)),   # a monthly QuickWash clears away the buildup           (hand wash)
    ("winter_t1", 13, 16, ("gap", 0.40)),  # and refreshes that wax.                              (door jamb)
    ("cta_t1",    0, 8, 20.12),         # Book your winter Detail in the QuickWash app.
    ("cta_t1",    9, 14, ("gap", 0.15)),   # We'll meet you in your driveway.
]

def envelope(take):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(D, f"{take}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); h = 160
    return np.array([20 * np.log10(np.sqrt((x[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(x) - h, h)])

def words(take):
    d = json.load(open(os.path.join(D, f"{take}.words.json")))
    return [[re.sub(r"[^\w'-]", "", w["text"]), w["start"], w["end"]] for w in d["words"] if w.get("type") == "word"]

def acoustic_onset(take, t):
    e = envelope(take); k = int(t * 100); j = k
    while j > 0 and e[j - 1] > -40 and k - j < 30: j -= 1
    while e[j] <= -40 and j - k < 20: j += 1
    return max(j / 100, t - 1 / FPS)

segs, wordt, prev = [], [], None
for n, (take, a, z, anchor) in enumerate(PHRASES):
    ws = words(take); on = acoustic_onset(take, ws[a][1])
    if isinstance(anchor, tuple):
        gap = on - prev[1][prev[3]][2]
        t = prev[2] + gap + anchor[1]
    else:
        t = anchor
    off = t - on                                              # film time = source time + off
    before = ws[a - 1][2] if a > 0 else 0.0
    after = ws[z + 1][1] if z + 1 < len(ws) else ws[z][2] + 0.45
    sf = max(before + 0.5 * (on - before), on - 0.06) if a > 0 else max(0.0, on - 0.06)
    st = min(ws[z][2] + 0.15, ws[z][2] + 0.5 * (after - ws[z][2]))
    if z + 1 >= len(ws): st = ws[z][2] + 0.35                 # keep the line's own release
    segs.append({"phrase": n, "file": take, "src_from": round(sf, 3), "src_to": round(st, 3), "at": round(sf + off, 3)})
    for i in range(a, z + 1):
        wordt.append({"phrase": n, "take": take, "w": ws[i][0], "start": round((on if i == a else ws[i][1]) + off, 3), "end": round(ws[i][2] + off, 3)})
    lastend = prev[2] if prev else 0.0
    prev = (take, ws, ws[z][2] + off, z)
    if n and segs[-2]["at"] + segs[-2]["src_to"] - segs[-2]["src_from"] > segs[-1]["at"] and lastend < segs[-1]["at"] - 0.03:
        segs[-2]["src_to"] = round(segs[-2]["src_from"] + segs[-1]["at"] - segs[-2]["at"], 3)   # butt-join inside the pause
    if n and segs[-2]["at"] + segs[-2]["src_to"] - segs[-2]["src_from"] > segs[-1]["at"] + 0.02:
        raise SystemExit(f"phrase {n} overlaps the previous one: {segs[-2]} {segs[-1]}")

def W(word, phrase):
    return next(w["start"] for w in wordt if w["phrase"] == phrase and w["w"].lower() == word.lower())

# picture cuts (film time of each shot's first frame)
cuts = {
    "h1": 0.0,
    "h2": fl(W("grit", 0)),                 # water blast hits the dirty lower door on "grit"
    "d1": fl(W("Before", 1)) - 1 / FPS,     # foam on "Before the first storm"
    "d2": fl(W("we", 2)),                   # rim brush on "we deep-clean the rims"
    "d3": fl(W("scrubbed", 3)),             # carpet scrub on "scrub the mats" (Scribe hears "scrubbed")
    "d4": fl(W("and", 4)),                  # hand wash on "and hand-wash the paint"
    "p1": fl(W("Then", 5)) - 1 / FPS,       # finishing wipe on "Then we finish ..."
    "p2": fl(W("spray", 5)),                # glossy clean panel on "spray wax to help protect the paint"
    "w1": fl(W("Once", 6)),                 # winter visit: lower-door rinse on "Once the roads get salty"
    "w2": fl(W("monthly", 7)),              # hand wash on "monthly QuickWash clears away the buildup"
    "w3": fl(W("and", 8)),                  # door jamb on "and refreshes that wax"
    "y1": fl(W("Book", 9)),                 # payoff: the clean Durango on "Book your winter Detail"
    "y2": fl(W("We'll", 10)),               # house / driveway on "We'll meet you in your driveway"
    "end": FILM,
}
sections = {"hook": (0.0, cuts["d1"]), "detail": (cuts["d1"], cuts["p1"]), "protect": (cuts["p1"], cuts["w1"]),
            "winter": (cuts["w1"], cuts["y1"]), "payoff": (cuts["y1"], FILM)}
order = list(cuts)
for a, b in zip(order, order[1:]):
    L = cuts[b] - cuts[a]
    print(f"shot {a:4s} {cuts[a]:6.3f} f{round(cuts[a] * FPS):3d}  len {L:5.3f}{'  <-- under 1.3 s' if L < 1.3 - 1e-6 else ''}")
for w in wordt: pass
out = {"fps": FPS, "film_end": FILM, "cuts": cuts, "sections": sections, "segments": segs, "words": wordt}
json.dump(out, open(os.path.join(HERE, "cues.json"), "w"), indent=1)
print("speech ends", max(w["end"] for w in wordt), "| sections", {k: (round(a, 3), round(b, 3)) for k, (a, b) in sections.items()})
