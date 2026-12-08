"""Cue sheet for QW01 "Keep your Sunday" (reel-qw01): place Liam's one take in three phrases, fix the picture cuts, write
tools/cues.json.   Usage: python3 -I tools/vo_plan.py

One ElevenLabs take (vo_t1) split at its two natural pauses; nothing is time-stretched. Each phrase's first-word onset is
anchored to a film time (Scribe word start, refined to the acoustic onset: 10 ms envelope crossing -40 dB, never more than
1 frame before Scribe). Cuts are on the 30 fps grid; the hook ends at exactly 2.000 s in both variants (A/B), so everything
from frame 60 on is shared."""
import json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "assets", "audio", "vo")
FPS = 30; FILM = 18.0; TAKE = "vo_t1"
fl = lambda t: int(t * FPS + 1e-6) / FPS
# (first word idx, last word idx, film onset of the first word)
PHRASES = [(0, 5, 2.133),    # Sunday's for whatever you had planned.        (van on site, from frame 64)
           (6, 11, 6.467),   # Open QuickWash, pick your service,            (app beat starts 6.2; "Open" wakes the screen)
           (12, 18, 9.033)]  # and we'll come to you where available.      (mitt wash, cut at 9.0 just before "and")

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(D, f"{TAKE}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32); h = 160
env = np.array([20 * np.log10(np.sqrt((x[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(x) - h, h)])
def acoustic_onset(t):
    k = int(t * 100); j = k
    while j > 0 and env[j - 1] > -40 and k - j < 30: j -= 1
    while env[j] <= -40 and j - k < 20: j += 1
    return max(j / 100, t - 1 / FPS)
ws = [[re.sub(r"[^\w'-]", "", w["text"]), w["start"], w["end"]] for w in json.load(open(os.path.join(D, f"{TAKE}.words.json")))["words"] if w.get("type") == "word"]
segs, words = [], []
for n, (a, z, at) in enumerate(PHRASES):
    on = acoustic_onset(ws[a][1]); off = at - on
    before = ws[a - 1][2] if a else 0.0
    sf = max(before + 0.5 * (on - before), on - 0.06) if a else max(0.0, on - 0.06)
    st = ws[z][2] + (0.35 if z == len(ws) - 1 else min(0.15, 0.5 * (ws[z + 1][1] - ws[z][2])))
    segs.append({"phrase": n, "file": TAKE, "src_from": round(sf, 3), "src_to": round(st, 3), "at": round(sf + off, 3)})
    for i in range(a, z + 1):
        words.append({"phrase": n, "w": ws[i][0], "start": round((on if i == a else ws[i][1]) + off, 3), "end": round(ws[i][2] + off, 3)})
W = lambda word, p: next(w["start"] for w in words if w["phrase"] == p and w["w"].lower().startswith(word.lower()))
cuts = {"h1": 0.0,          # foamed front wheel blasted clean (hook text A or B)
        "v1": 2.0,          # van parked on site, pan from the Volvo
        "v2": fl(4.1),      # foamed Volvo, QuickWash van behind
        "app": fl(6.2),     # QuickWash app (real home screen) - "Open QuickWash, pick your service"
        "p1": 9.0,          # mitt wash on the grille, van behind - "and we'll come to you"
        "p2": fl(11.1),     # rinse strips the foam off the hood (gloss), van behind
        "c1": fl(13.2),     # clean dry side, van at the edge  + logo / CTA
        "c2": fl(15.4),     # clean front, slow arc            + CTA holds to the end
        "end": FILM}
sections = {"hook": (0.0, 2.0), "van": (2.0, cuts["app"]), "app": (cuts["app"], cuts["p1"]), "process": (cuts["p1"], cuts["c1"]), "cta": (cuts["c1"], FILM)}
order = list(cuts)
for a, b in zip(order, order[1:]): print(f"shot {a:4s} {cuts[a]:6.3f} f{round(cuts[a] * FPS):3d}  len {cuts[b] - cuts[a]:5.3f}")
for w in words: print(f"  {w['w']:10s} {w['start']:6.3f} (f{w['start'] * FPS:6.2f}) - {w['end']:6.3f}")
cue = {"tap": W("pick", 1), "open": W("Open", 1), "and": W("and", 2)}
json.dump({"fps": FPS, "film_end": FILM, "cuts": cuts, "sections": sections, "segments": segs, "words": words, "cue": cue},
          open(os.path.join(HERE, "cues.json"), "w"), indent=1)
print("segments", segs, "| speech ends", max(w["end"] for w in words))
