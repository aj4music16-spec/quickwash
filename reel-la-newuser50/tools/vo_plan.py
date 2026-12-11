"""Cue sheet for "New users: 50% off every package" (reel-la-newuser50; city variant of reel-nj-newuser50): place Liam's four lines, derive every picture cut and
graphic cue from a spoken word, write tools/cues.json.   Usage: python3 -I tools/vo_plan.py

(Adapted from reel-winter/tools/vo_plan.py.) Each section's line is one ElevenLabs take. A line can be split into phrases at
its natural pauses; a phrase is either anchored (film time), placed a fixed pause ("pause", s) after the previous phrase,
or (its first word's onset lands at a film time) or follows the previous phrase
with its natural pause plus `add` seconds (negative = a pause shortened inside its silence; never time-stretched). Word onsets
come from Scribe (<take>.words.json); a phrase's first word is refined to the acoustic onset (10 ms envelope crossing -40 dB),
never earlier than 1 frame before Scribe's start. A cue tied to a word lands on the frame that contains that word's onset."""
import json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "assets", "audio", "vo")
FPS = 30
fl = lambda t: int(t * FPS + 1e-6) / FPS              # frame that contains t
END_HOLD = 3.6                                        # film end = "Download" onset + this (end card fully up >= 2.5 s)
TAKES = {"hook": "hook_t1", "pk": "packages_t1", "app": "app_t1", "cta": "cta_t1"}
# phrases: (take, first word idx, last word idx, anchor); anchor = film time of the first word's onset, or ("gap", add)
PHRASES = [
    ("hook_t1",     0, 0, 0.13),            # L.A.! (Scribe: "LA.", spoken el-ay)
    ("hook_t1",     1, 9, ("pause", 0.337)),# New to QuickWash? Your first one's half off.   (pause after the city held at the NJ cut's 0.337 s)
    ("packages_t1", 0, 2, ("pause", 0.25)), # The QuickWash.            (shot 2 + row 1 on "Quick"; 0.25 s after "off", as in the NJ cut)
    ("packages_t1", 3, 4, ("gap", 0.52)),   # The Detail.               (shot 3 + row 2 on "Detail")
    ("packages_t1", 5, 7, ("gap", 0.52)),   # The Full Detail.          (shot 4 + row 3 on "Full")
    ("packages_t1", 8, 11, ("gap", 0.22)),  # Every package, fifty percent off.   (shot 5, van, on "Every")
    ("packages_t1", 12, 13, ("gap", -0.12)),# And we
    ("packages_t1", 14, 16, ("gap", -0.12)),# come to you.
    ("app_t1",      0, 2, ("gap", 0.45)),   # Just sign up,              (the app section: service list)
    ("app_t1",      3, 5, ("gap", 0.30)),   # pick your package,         (tap QuickWash $99)
    ("app_t1",      6, 8, ("gap", 0.50)),   # and use code               (time slot, then checkout; the NEWUSER50 checkout on "code")
    ("app_t1",      9, 11, ("gap", 0.0)),   # New User Fifty at checkout.   ("$99 -> $49.50" on "New")
    ("cta_t1",      0, 5, ("gap", 0.55)),   # Download the QuickWash app today.           (end card on "Download")
]

def envelope(take):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(D, f"{take}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); h = 160
    return np.array([20 * np.log10(np.sqrt((x[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(x) - h, h)])

def words(take):
    d = json.load(open(os.path.join(D, f"{take}.words.json")))
    return [[re.sub(r"[^\w'-]", "", w["text"]), w["start"], w["end"]] for w in d["words"] if w.get("type") == "word"]

# Phrase onsets set by ear/envelope where Scribe's word start is late: hook_t1 "L.A." is voiced from 0.02 s (the "el"), Scribe
# starts it at 0.22 s; cutting there leaves "...-ay" (Scribe heard "Play" on the first render).
ONSET = {("hook_t1", 0): 0.02}

def acoustic_onset(take, t):
    e = envelope(take); k = int(t * 100); j = k
    while j > 0 and e[j - 1] > -40 and k - j < 30: j -= 1
    while e[j] <= -40 and j - k < 20: j += 1
    return max(j / 100, t - 1 / FPS)

segs, wordt, prev = [], [], None
for n, (take, a, z, anchor) in enumerate(PHRASES):
    ws = words(take); on = ONSET.get((take, a)) or acoustic_onset(take, ws[a][1])
    if isinstance(anchor, tuple) and anchor[0] == "pause":
        t = prev[2] + anchor[1]                               # onset = previous phrase's last word end (film) + this pause
    elif isinstance(anchor, tuple):
        if prev[0] == take:
            gap = on - prev[1][prev[3]][2]
        else:
            gap = on                                          # a new take: its own lead-in counts as the gap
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
    return next(w["start"] for w in wordt if w["phrase"] == phrase and w["w"].lower().startswith(word.lower()))

FILM = round(fl(W("Download", 12)) + END_HOLD, 4)
cue = {   # graphic cues (film time, frame-snapped)
    "half":     fl(W("half", 1)),       # hook: "50% OFF" punches on "half off"
    "Quick":    fl(W("quick", 2)),      # row 1 "QuickWash $99 -> $49.50"
    "Detail":   fl(W("detail", 3)),     # row 2 "Detail $249 -> $124.50"
    "Full":     fl(W("full", 4)),       # row 3 "Full Detail $399 -> $199.50"
    "Every":    fl(W("Every", 5)),      # cut to the van + "Every package"
    "fifty":    fl(W("50", 5)),         # "50% OFF" lands (Scribe writes "fifty percent" as "50%")
    "come":     fl(W("we", 6)),         # "We come to you." (on "we")
    "Just":     fl(W("Just", 8)),       # app section: service list card
    "pick":     fl(W("pick", 9)),       # headline "Pick your package."
    "package":  fl(W("package", 9)),    # tap on QuickWash $99
    "slot":     fl(W("package", 9) + 0.55),   # the phone with the time-slot sheet
    "tapslot":  fl(W("and", 10) - 0.30),  # tap on Book This Slot
    "and":      fl(W("and", 10)),       # checkout before the promo code
    "tappromo": fl(W("use", 10)),       # tap on "Have a Promo Code?"
    "code":     fl(W("code", 10)),      # checkout with the NEWUSER50 chip applied
    "New":      fl(W("NEWUSER50", 11)), # "$99 -> $49.50" + code ticket
    "at":       fl(W("at", 11)),        # magnified Discount / Subtotal lines
    "Download": fl(W("Download", 12)),   # end card CTA
}
cuts = {   # film time of each shot's first frame
    "h1": 0.0,
    "p1": cue["Quick"], "p2": cue["Detail"], "p3": cue["Full"], "v1": cue["Every"],
    "a1": fl(W("Just", 8)),             # the app section on "Just sign up"
    "e1": cue["Download"],
    "end": FILM,
}
order = list(cuts)
for a, b in zip(order, order[1:]):
    L = cuts[b] - cuts[a]
    print(f"shot {a:4s} {cuts[a]:6.3f} f{round(cuts[a] * FPS):3d}  len {L:5.3f}{'  <-- under 1.8 s' if L < 1.8 - 1e-6 else ''}")
print("cues", {k: (round(v, 3), round(v * FPS)) for k, v in cue.items()})
out = {"fps": FPS, "film_end": FILM, "cuts": cuts, "cues": cue, "segments": segs, "words": wordt}
json.dump(out, open(os.path.join(HERE, "cues.json"), "w"), indent=1)
print("speech ends", max(w["end"] for w in wordt), "film", FILM, round(FILM * FPS), "frames")
