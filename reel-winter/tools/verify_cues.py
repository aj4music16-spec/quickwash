"""Check a render against tools/cues.json + tools/captions.json: hard cuts found in the MP4 (frame-difference spikes), and the
Scribe transcript of the render's own audio against (a) the cue word of every cut and (b) the first word of every caption group.
Usage: python3 -I tools/verify_cues.py <render.mp4> <render.words.json>
diff = picture event frame - spoken onset frame (negative: picture leads the word)."""
import json, os, re, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); G = json.load(open("tools/captions.json")); mp4, wj = os.path.abspath(sys.argv[1]), sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32); diff = np.r_[0, np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))]
cuts = [i for i in range(1, len(diff)) if diff[i] > 12 and diff[i] > 3 * np.median(diff[max(0, i - 6):i + 6])]
print("frames:", len(fr), "| hard cuts found in the render:", cuts)
black = [i for i in range(len(fr)) if fr[i].mean() < 12]
print("near-black frames:", black or "none")
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
# the script's words in order, mapped onto Scribe's words of the render (Scribe splits QuickWash / hyphenated words differently)
said = [(w["text"], w["start"]) for w in json.load(open(wj))["words"] if w.get("type") == "word"]
flat = []
for w in said:
    for part in re.split(r"[-\s]", w[0]):
        if norm(part): flat.append((norm(part), w[1]))
def onset(word, after):
    k = norm(word.split("-")[0])
    for i, (t, s) in enumerate(flat):
        if s >= after - 0.3 and (t == k or (k == "quickwash" and t == "quick")): return s
    return None
print("\ncut  planned  found  | cue word    spoken  diff(f)")
CUEW = {"h2": "grit", "d1": "Before", "d2": "we", "d3": "scrub", "d4": "and", "p1": "Then", "p2": "spray", "w1": "Once",
        "w2": "monthly", "w3": "and", "y1": "Book", "y2": "We'll"}
for k, t in C["cuts"].items():
    if k in ("h1", "end"): continue
    f = round(t * 30); near = min(cuts, key=lambda c: abs(c - f)) if cuts else None
    sp = onset(CUEW[k], t - 0.5)
    print(f"{k:4s} f{f:4d}  f{near if near is not None and abs(near - f) < 6 else '--':>4}  | {CUEW[k]:10s} f{sp * 30:6.1f}  {f - sp * 30:+5.1f}")
print("\ncaption group                          on     spoken  diff(f)")
worst = 0
for g in G:
    sp = onset(g["text"].split()[0], g["start"] - 0.4)
    dd = round(g["on"] * 30) - sp * 30; worst = max(worst, abs(dd))
    print(f"{g['text'][:36]:36s}  f{round(g['on'] * 30):4d}  f{sp * 30:6.1f}  {dd:+5.1f}")
print(f"worst caption onset offset {worst:.1f} frames")
script = " ".join(g["text"] for g in G)
print("\nscript :", script); print("scribe :", " ".join(w["text"] for w in json.load(open(wj))["words"] if w.get("type") == "word"))
