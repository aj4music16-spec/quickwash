"""Cue sheet for "New users: 50% off every package" (reel-la-newuser50; city variant of reel-nj-newuser50), revision 3 (the
client's new opening: "<City>! New to QuickWash? We're the car wash that comes to you! And guess what, the first one is half off!"):
place Liam's four lines, derive every picture cut and graphic cue from a spoken word, write tools/cues.json.
Usage: python3 -I tools/vo_plan.py

Each section's line is one ElevenLabs take. A line is split into phrases at its natural pauses; a phrase is either anchored (its
first word's onset lands at a film time), placed a fixed pause ("pause", s) after the previous phrase's last word, or follows the
previous phrase with its natural pause plus `add` seconds ("gap", add; negative = a pause shortened inside its silence; nothing is
ever time-stretched). Word onsets come from Scribe (<take>.words.json); a phrase's first word is refined to the acoustic onset (10 ms
envelope crossing -40 dB), never earlier than 1 frame before Scribe's start, unless ONSET pins it (Scribe late on a soft consonant).
A cue tied to a word lands on the frame that contains that word's onset (or the nearest frame where noted).

The hook phrases are found by word (the city is everything before "new to"), so the same file serves one- and two-word cities.
Pause lengths are then solved so every shot fits its trimmed clip: v1 (the van dolly, 4.70 s) must hold from "We're" to "You";
p1/p2/p3 hold ~1.85 s from package name to package name (their clips are 2.13-2.17 s)."""
import json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "assets", "audio", "vo")
FPS = 30
fl = lambda t: int(t * FPS + 1e-6) / FPS              # frame that contains t
nf = lambda t: round(t * FPS) / FPS                    # nearest frame
END_HOLD = 3.6                                         # film end = "Download" onset + this (end card fully up >= 2.5 s)
HOOK, PK, APP, CTA = "hook_t2", "packages_t2", "app_t1", "cta_t1"
# Phrase onsets set by ear/envelope where Scribe's word start is late (see the LA variant); (take, first word idx) -> source s
# LA: hook_t2 "L.A." is voiced from 0.13 s (the "el"; envelope -42 dB at 0.13, -26 at 0.14), Scribe starts it at 0.44 s and the
# 1-frame floor would cut at 0.41 s, leaving "...-ay" (Scribe heard "Play" on the first render of the previous take).
ONSET = {(HOOK, 0): 0.13}
# clip lengths (assets/footage) the cuts must fit, minus a 2-frame margin
CLIP = {"h1": 4.067, "v1": 4.700, "c1": 3.600, "p1": 2.133, "p2": 2.167, "p3": 2.133, "c2": 2.900, "a1": 7.300, "e1": 3.600}
PKG_HOLD = 1.85                                        # target hold of each package shot (>= 1.8 s)

def envelope(take):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(D, f"{take}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); h = 160
    return np.array([20 * np.log10(np.sqrt((x[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(x) - h, h)])

WS = {}
def words(take):
    if take not in WS:
        d = json.load(open(os.path.join(D, f"{take}.words.json")))
        WS[take] = [[re.sub(r"[^\w'-]", "", w["text"]), w["start"], w["end"]] for w in d["words"] if w.get("type") == "word"]
    return WS[take]

ENV = {}
def acoustic_onset(take, t):
    if take not in ENV: ENV[take] = envelope(take)
    e = ENV[take]; k = int(t * 100); j = k
    while j > 0 and e[j - 1] > -40 and k - j < 30: j -= 1
    while e[j] <= -40 and j - k < 20: j += 1
    return max(j / 100, t - 1 / FPS)

hw = [w[0].lower() for w in words(HOOK)]
iNew = next(i for i in range(1, len(hw) - 1) if hw[i] == "new" and hw[i + 1] == "to")
iWe = next(i for i in range(iNew, len(hw)) if hw[i].startswith("we"))
iAnd = next(i for i in range(iWe, len(hw)) if hw[i] == "and")
iThe = next(i for i in range(iAnd, len(hw)) if hw[i] == "the")
pw = [w[0].lower() for w in words(PK)]
jBelow = next(i for i, w in enumerate(pw) if w.startswith("below")); jEvery = pw.index("every")
jQ = jBelow + 1; jD = pw.index("detail") - 1; jF = pw.index("full") - 1   # "the QuickWash" / "the Detail" / "the Full Detail"

def phrases(P):
    return [
        (HOOK, 0, iNew - 1, 0.13),                      # <City>!
        (HOOK, iNew, iWe - 1, ("pause", P["city"])),    # New to QuickWash?
        (HOOK, iWe, iAnd - 1, ("gap", P["we"])),        # We're the car wash that comes to you!   (cut to the van on "We're")
        (HOOK, iAnd, iThe - 1, ("gap", P["and"])),      # And guess what?
        (HOOK, iThe, len(hw) - 1, ("gap", P["the"])),   # The first one is half off!              ("50% OFF" punch on "half")
        (PK, 0, jBelow, ("pause", P["you"])),           # You can choose any of these packages below!   (c1 + "Pick your package" on "You")
        (PK, jQ, jD - 1, ("gap", P["quick"])),          # The QuickWash.      (p1 + row 1 on "Quick")
        (PK, jD, jF - 1, ("gap", P["detail"])),         # The Detail.         (p2 + row 2 on "Detail")
        (PK, jF, jEvery - 1, ("gap", P["full"])),           # The Full Detail.    (p3 + row 3 on "Full")
        (PK, jEvery, len(pw) - 1, ("gap", P["every"])), # Every package, fifty percent off.   (c2 + "Every package" on "Every", "50% OFF" on "fifty")
        (APP, 0, 2, ("gap", 0.45)),                     # Just sign up,              (the app section: service list)
        (APP, 3, 5, ("gap", 0.30)),                     # pick your package,         (tap QuickWash $99)
        (APP, 6, 8, ("gap", 0.50)),                     # and use code               (time slot, then checkout; the NEWUSER50 checkout on "code")
        (APP, 9, 11, ("gap", 0.0)),                     # New User Fifty at checkout.   ("$99 -> $49.50" on "New")
        (CTA, 0, 5, ("gap", 0.55)),                     # Download the QuickWash app today.           (end card on "Download")
    ]

def place(P):
    segs, wordt, prev = [], [], None
    for n, (take, a, z, anchor) in enumerate(phrases(P)):
        ws = words(take); on = ONSET.get((take, a)) or acoustic_onset(take, ws[a][1])
        if isinstance(anchor, tuple) and anchor[0] == "pause":
            t = prev[2] + anchor[1]                           # onset = previous phrase's last word end (film) + this pause
        elif isinstance(anchor, tuple):
            gap = on - prev[1][prev[3]][2] if prev[0] == take else on   # a new take: its own lead-in counts as the gap
            t = prev[2] + gap + anchor[1]
        else:
            t = anchor
        off = t - on                                          # film time = source time + off
        before = ws[a - 1][2] if a > 0 else 0.0
        after = ws[z + 1][1] if z + 1 < len(ws) else ws[z][2] + 0.45
        sf = max(before + 0.5 * (on - before), on - 0.06) if a > 0 else max(0.0, on - 0.06)
        st = min(ws[z][2] + 0.15, ws[z][2] + 0.5 * (after - ws[z][2]))
        if z + 1 >= len(ws): st = ws[z][2] + 0.35             # keep the line's own release
        segs.append({"phrase": n, "file": take, "src_from": round(sf, 3), "src_to": round(st, 3), "at": round(sf + off, 3)})
        for i in range(a, z + 1):
            wordt.append({"phrase": n, "take": take, "w": ws[i][0], "start": round((on if i == a else ws[i][1]) + off, 3), "end": round(ws[i][2] + off, 3)})
        lastend = prev[2] if prev else 0.0
        prev = (take, ws, ws[z][2] + off, z)
        if n and segs[-2]["at"] + segs[-2]["src_to"] - segs[-2]["src_from"] > segs[-1]["at"] and lastend < segs[-1]["at"] - 0.03:
            segs[-2]["src_to"] = round(segs[-2]["src_from"] + segs[-1]["at"] - segs[-2]["at"], 3)   # butt-join inside the pause
        if n and segs[-2]["at"] + segs[-2]["src_to"] - segs[-2]["src_from"] > segs[-1]["at"] + 0.02:
            raise SystemExit(f"phrase {n} overlaps the previous one: {segs[-2]} {segs[-1]}")
    return segs, wordt

def W(wordt, word, phrase):
    return next(w["start"] for w in wordt if w["phrase"] == phrase and w["w"].lower().startswith(word.lower()))

def timeline(wordt):
    FILM = round(fl(W(wordt, "Download", 14)) + END_HOLD, 4)
    cue = {   # graphic cues (film time, frame-snapped)
        "We":       nf(W(wordt, "we", 2)),        # cut to the van dolly (nearest frame)
        "comes":    fl(W(wordt, "comes", 2)),     # "We come to you." headline lands
        "half":     fl(W(wordt, "half", 4)),      # "50% OFF" punches on "half off"
        "You":      nf(W(wordt, "You", 5)),       # package section: c1 + "Pick your package"
        "Quick":    fl(W(wordt, "quick", 6)),     # row 1 "QuickWash $99 -> $49.50"
        "Detail":   fl(W(wordt, "detail", 7)),    # row 2 "Detail $249 -> $124.50"
        "Full":     fl(W(wordt, "full", 8)),      # row 3 "Full Detail $399 -> $199.50"
        "Every":    nf(W(wordt, "Every", 9)),     # cut to c2 + "Every package" (nearest frame)
        "fifty":    fl(W(wordt, "50", 9)),        # "50% OFF" lands (Scribe writes "fifty percent" as "50%")
        "Just":     fl(W(wordt, "Just", 10)),     # app section: service list card
        "pick":     fl(W(wordt, "pick", 11)),     # headline "Pick your package."
        "package":  fl(W(wordt, "package", 11)),  # tap on QuickWash $99
        "slot":     fl(W(wordt, "package", 11) + 0.55),   # the phone with the time-slot sheet
        "tapslot":  fl(W(wordt, "and", 12) - 0.30),       # tap on Book This Slot
        "and":      fl(W(wordt, "and", 12)),      # checkout before the promo code
        "tappromo": fl(W(wordt, "use", 12)),      # tap on "Have a Promo Code?"
        "code":     fl(W(wordt, "code", 12)),     # checkout with the NEWUSER50 chip applied
        "New":      fl(W(wordt, "NEWUSER50", 13)),  # "$99 -> $49.50" + code ticket
        "at":       fl(W(wordt, "at", 13)),       # magnified Discount / Subtotal lines
        "Download": fl(W(wordt, "Download", 14)), # end card CTA
    }
    v1max = int((cue["We"] + CLIP["v1"] - 2 / FPS) * FPS + 1e-6) / FPS   # last frame the van dolly can reach
    offend = max(w["end"] for w in wordt if w["phrase"] == 4)
    c1 = cue["You"] if cue["You"] <= v1max else max(v1max, fl(offend))  # cut on "You", or in the pause after "off!" when the dolly runs out
    cuts = {"h1": 0.0, "v1": cue["We"], "c1": c1, "p1": cue["Quick"], "p2": cue["Detail"], "p3": cue["Full"],
            "c2": cue["Every"], "a1": cue["Just"], "e1": cue["Download"], "end": FILM}
    return FILM, cue, cuts

# ---- solve the pauses: start from natural-ish pauses, then fit the shots
P = {"city": 0.30, "we": 0.0, "and": -0.12, "the": 0.0, "you": 0.28, "quick": -0.12, "detail": 0.0, "full": 0.0, "every": 0.0}
for it in range(4):
    segs, wordt = place(P); FILM, cue, cuts = timeline(wordt)
    L = lambda a, b: cuts[b] - cuts[a]
    ws_h = words(HOOK)
    nat_and = acoustic_onset(HOOK, ws_h[iAnd][1]) - ws_h[iAnd - 1][2]; nat_the = acoustic_onset(HOOK, ws_h[iThe][1]) - ws_h[iThe - 1][2]
    over = (cue["You"] - cue["We"]) - (CLIP["v1"] - 2 / FPS)
    if over > 0:   # the van dolly runs out: shorten "you. / And" (to >= 0.18 s), "off! / You" (>= 0.20 s), "what? / The" (>= 0.20 s);
                   # if that is not enough, the c1 cut moves into the pause after "off!" (timeline()), the header stays on "You"
        for k, floor in (("and", 0.18 - nat_and), ("you", 0.20), ("the", 0.20 - nat_the)):
            take = max(0.0, min(over + 0.01, P[k] - floor)); P[k] -= take; over -= take
            if over <= 0: break
    P["detail"] += PKG_HOLD - L("p1", "p2"); P["full"] += PKG_HOLD - L("p2", "p3"); P["every"] += PKG_HOLD - L("p3", "c2")
segs, wordt = place(P); FILM, cue, cuts = timeline(wordt)
print("pauses", {k: round(v, 3) for k, v in P.items()})
order = list(cuts); bad = []
for a, b in zip(order, order[1:]):
    Ln = cuts[b] - cuts[a]; lim = CLIP[a]
    flag = "  <-- under 1.8 s" if Ln < 1.8 - 1e-6 else ("  <-- longer than its clip" if Ln > lim + 1e-3 else "")
    if flag: bad.append(a)
    print(f"shot {a:4s} {cuts[a]:6.3f} f{round(cuts[a] * FPS):3d}  len {Ln:5.3f} (clip {lim:.3f}){flag}")
print("cues", {k: (round(v, 3), round(v * FPS)) for k, v in cue.items()})
if cuts["c1"] < cue["You"]: print(f"c1 cut leads 'You' by {round((cue['You'] - cuts['c1']) * FPS)} f (in the pause after 'off!'; the dolly is used to its end)")
if cuts["c1"] < max(w["end"] for w in wordt if w["phrase"] == 4) - 0.05: bad.append("c1 cut inside 'off'")
if bad: raise SystemExit(f"shots do not fit: {bad}")
out = {"fps": FPS, "film_end": FILM, "cuts": cuts, "cues": cue, "segments": segs, "words": wordt, "pauses": P}
json.dump(out, open(os.path.join(HERE, "cues.json"), "w"), indent=1)
print("speech ends", max(w["end"] for w in wordt), "film", FILM, round(FILM * FPS), "frames")
