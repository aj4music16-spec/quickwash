"""Check a render against tools/cues.json: hard cuts found in the MP4 (frame-difference spikes), the frame each graphic appears
(the largest change inside its screen box within +-4 frames of its cue), and the Scribe transcript of the render's own audio
against each cue word.   Usage: python3 -I tools/verify_cues.py <render.mp4> <render.words.json>
diff = picture event frame - spoken onset frame (negative: picture leads the word). Adapted from reel-winter."""
import json, os, re, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); mp4, wj = os.path.abspath(sys.argv[1]), sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32); diff = np.r_[0, np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))]
cuts = [i for i in range(1, len(diff)) if diff[i] > 12 and diff[i] > 3 * np.median(diff[max(0, i - 6):i + 6])]
print("frames:", len(fr), "| hard cuts found in the render:", cuts)
print("near-black frames:", [i for i in range(len(fr)) if fr[i].mean() < 12] or "none")
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
said = [(norm(w["text"]), w["start"]) for w in json.load(open(wj))["words"] if w.get("type") == "word"]
def onset(keys, after):
    for t, s in said:
        if s >= after - 0.4 and any(t.startswith(k) for k in keys): return s
    return None
# event: (label, planned film time, spoken keys, screen box in 108x192 units (x0, y0, x1, y1) or None for a cut)
EV = [("cut v1 (van) on 'We're'", C["cues"]["We"], ["were", "we"], None),
      ("'We come to you.' headline", C["cues"]["comes"], ["comes"], (6, 58, 93, 69)),
      ("'50% OFF' punch", C["cues"]["half"], ["half"], (6, 26, 80, 46)),
      ("cut c1 (on/just before 'You')", C["cuts"]["c1"], ["you"], None),
      ("'Choose your package' header", C["cues"]["You"], ["you"], (7, 86, 70, 93)),
      ("cut p1 + row QuickWash", C["cues"]["Quick"], ["quick", "kwik"], (7, 97, 93, 108)),
      ("cut p2 + row Detail", C["cues"]["Detail"], ["detail"], (7, 109, 93, 120)),
      ("cut p3 + row Full Detail", C["cues"]["Full"], ["full"], (7, 121, 93, 132)),
      ("cut c2 + 'Every package'", C["cues"]["Every"], ["every"], None),
      ("'50% OFF'", C["cues"]["fifty"], ["50", "fifty"], (6, 29, 80, 47)),
      ("cut a1 + 'Sign up.' + list", C["cues"]["Just"], ["just"], None),
      ("'Pick your package.'", C["cues"]["pick"], ["pick"], (7, 16, 95, 26)),
      ("tap QuickWash row", C["cues"]["package"], ["package"], (10, 30, 90, 50)),
      ("chip ring + 'Use code'", C["cues"]["code"], ["code"], (7, 16, 95, 26)),
      ("'$49.50' callout", C["cues"]["New"], ["new", "newuser"], (53, 48, 75, 62)),
      ("magnified discount card", C["cues"]["at"], ["at"], (6, 119, 93, 133)),
      ("cut e1 + end card", C["cues"]["Download"], ["download"], None)]
worst = 0.0
print("\nevent                        planned  found  | spoken   diff(f)")
for lab, t, keys, box in EV:
    f = round(t * 30)
    if box is None or lab.startswith("cut"):
        near = min(cuts, key=lambda c: abs(c - f)); found = near if abs(near - f) < 6 else None
    else:
        x0, y0, x1, y1 = box; rd = [np.abs(fr[i, y0:y1, x0:x1] - fr[i - 1, y0:y1, x0:x1]).mean() for i in range(f - 4, f + 5)]
        found = f - 4 + int(np.argmax(rd))
    sp = onset(keys, t)
    if not lab.startswith("cut c1"): worst = max(worst, abs((found if found is not None else f) - sp * 30))
    print(f"{lab:28s} f{f:4d}  f{found if found is not None else '--':>4} | f{sp * 30:6.1f}  {(found if found is not None else f) - sp * 30:+5.1f}")
print(f"worst |diff| {worst:.1f} f")
print("\nscribe :", " ".join(w["text"] for w in json.load(open(wj))["words"] if w.get("type") == "word"))
