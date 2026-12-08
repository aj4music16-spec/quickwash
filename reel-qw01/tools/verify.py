"""Check the two renders: A/B identity after the hook, cue offsets against Scribe on the render's own audio, hard cuts and
near-black frames.   Usage: python3 -I tools/verify.py <hookA.mp4> <hookB.mp4> <render-audio.words.json>
diff = picture/caption event frame - spoken onset frame (negative: picture leads)."""
import hashlib, json, os, re, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
A, B, WJ = sys.argv[1:4]; C = json.load(open("tools/cues.json")); G = json.load(open("tools/captions.json"))
def gray(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(np.float32)
a, b = gray(A), gray(B)
mse = ((a - b) ** 2).mean(axis=(1, 2)); psnr = 10 * np.log10(255 ** 2 / np.maximum(mse, 1e-9))
print(f"frames {len(a)}/{len(b)} | PSNR A vs B: 0-59 mean {psnr[:60].mean():.1f} dB, 60-end min {psnr[60:].min():.1f} mean {psnr[60:].mean():.1f} dB")
aud = [subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-f", "s16le", "-"], capture_output=True).stdout for f in (A, B)]
print("decoded audio identical:", aud[0] == aud[1], hashlib.md5(aud[0]).hexdigest())
d = np.r_[0, np.abs(np.diff(a[:, ::4, ::4], axis=0)).mean(axis=(1, 2))]
print("hard cuts (A):", [i for i in range(1, len(d)) if d[i] > 12 and d[i] > 3 * np.median(d[max(0, i - 6):i + 6])])
said = [(re.sub(r"[^a-z']", "", w["text"].lower()), w["start"]) for w in json.load(open(WJ))["words"] if w.get("type") == "word"]
def onset(word, after):
    k = re.sub(r"[^a-z']", "", word.lower()).replace("'", "")
    return next(s for t, s in said if s >= after - 0.4 and t.replace("'", "").startswith(k[:5]))
print("\nevent                         frame  spoken  diff(f)")
for g in G:
    w = g["text"].split()[0]; sp = onset(w, g["start"]); print(f"caption {g['text'][:22]:22s} f{round(g['on'] * 30):4d}  f{sp * 30:6.1f}  {round(g['on'] * 30) - sp * 30:+5.1f}")
for name, t, w in [("screen wakes", C["cue"]["open"], "Open"), ("tap press", C["cue"]["tap"], "pick"), ("cut p1", C["cuts"]["p1"], "and")]:
    f = round(t * 30); sp = onset(w, t); print(f"{name:30s} f{f:4d}  f{sp * 30:6.1f}  {f - sp * 30:+5.1f}")
print("\nscribe:", " ".join(t for t, _ in said))
