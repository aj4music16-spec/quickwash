#!/usr/bin/env python3
"""Footage for QW01 "Keep your Sunday" (reel-qw01): cut each shot's window into assets/footage/, starting at the shot's in
point (media-start 0) with a 0.3 s tail handle where the source allows.

Source: scratchpad hp/proxy (July city-lot shoot: black Volvo S60 + parked QuickWash van; client footage, Drive b-roll folder),
1080x1920 portrait 30 fps, HLG HDR already tone-mapped to SDR (zscale linear -> hable -> bt709). One light grade:
eq contrast 1.05, saturation 1.08. Nothing is scaled, cropped or moved. The clip's own sound is kept (AAC) for the nat-sound
mix (tools/mix.py); the <video> elements are muted.

Plates: every readable plate is covered by a box blur that follows it (reel-winter's SSD template tracker on half-size grey
frames from an anchor box read off one frame by eye, forwards and backwards). Volvo plate 485 7752 (NH), van plate P81-RZT.
Usage: python3 -I tools/trim.py <scratchpad dir> [shot ...]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
S = sys.argv[1]; ONLY = set(sys.argv[2:])
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "footage"); os.makedirs(OUT, exist_ok=True)
W, H, FPS, TAIL = 1080, 1920, 30, 0.3
G = "eq=contrast=1.05:saturation=1.08"
C = json.load(open(os.path.join(HERE, "cues.json"))); CUT = C["cuts"]; ORDER = list(CUT)
LEN = {k: CUT[ORDER[i + 1]] - CUT[k] for i, k in enumerate(ORDER[:-1])}  # "app" has no footage
# id, file name, source (relative to the scratchpad), in (s), tracked plates [(anchor_t, cx, cy, w, h)] (source time, proxy px)
SHOTS = [
    ("h1", "h1-wheel-foam",     "hp/proxy/IMG_6386.mp4",  4.60, []),
    ("v1", "v1-van-onsite",     "hp/proxy/IMG_6379.mp4",  2.40, [(3.8, 440, 1132, 130, 100), (3.8, 848, 1006, 90, 64)]),
    ("v2", "v2-foam-van",       "hp/proxy/IMG_6395.mp4",  0.30, [(1.2, 92, 1150, 210, 130)]),
    ("p1", "p1-mitt-grille",    "hp/proxy/IMG_6406.mp4",  7.60, [(8.5, 310, 1250, 220, 150)]),
    ("p2", "p2-rinse-gloss",    "hp/proxy/IMG_6398.mp4", 15.20, [(16.0, 430, 1225, 200, 130)]),
    ("c1", "c1-clean-side",     "hp/proxy/IMG_6438.mp4",  1.50, []),
    ("c2", "c2-clean-front",    "hp/proxy/IMG_6432.mp4",  2.40, []),
]

def track(frames, i0, cx, cy, w, h):
    """Centre of the box in every frame, matched from frame i0 outwards."""
    g = [np.asarray(Image.fromarray(f).convert("L").resize((W // 2, H // 2)), np.float32) for f in frames]
    pos = {i0: (cx, cy)}; R = 14; tw, th = w // 4, h // 4      # half-size frame, half-size template radius
    for step in (1, -1):
        x, y = cx // 2, cy // 2; i = i0
        while 0 <= i + step < len(frames):
            a, b = g[i], g[i + step]
            x0, y0 = max(tw, min(W // 2 - tw, x)), max(th, min(H // 2 - th, y))
            tpl = a[y0 - th:y0 + th, x0 - tw:x0 + tw]
            best = None
            for dy in range(-R, R + 1):
                for dx in range(-R, R + 1):
                    xx, yy = x0 + dx, y0 + dy
                    if xx - tw < 0 or yy - th < 0 or xx + tw > W // 2 or yy + th > H // 2: continue
                    s = float(((b[yy - th:yy + th, xx - tw:xx + tw] - tpl) ** 2).mean())
                    if best is None or s < best[0]: best = (s, xx, yy)
            x, y = x + best[1] - x0, y + best[2] - y0; i += step; pos[i] = (x * 2, y * 2)
    return [pos[i] for i in range(len(frames))]

def blur_box(img, x, y, w, h):
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(W, int(x + w)), min(H, int(y + h))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    img.paste(img.crop((x0, y0, x1, y1)).filter(ImageFilter.BoxBlur(16)).filter(ImageFilter.BoxBlur(10)), (x0, y0))

for sid, name, rel, a, tracks in SHOTS:
    if ONLY and sid not in ONLY: continue
    src = os.path.join(S, rel); dur = LEN[sid]
    srclen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    d = min(dur + TAIL, srclen - a); out = os.path.join(OUT, name + ".mp4")
    if d < dur - 1e-3: raise SystemExit(f"{sid}: source too short ({srclen} s) for {a}+{dur}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", f"{d:.3f}", "-i", src, "-vf", f"{G},fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = [f.copy() for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]
    boxes = [[] for _ in frames]
    for (t0, cx, cy, w, h) in tracks:
        cs = track(frames, min(len(frames) - 1, round((t0 - a) * FPS)), cx, cy, w, h)
        for i, (x, y) in enumerate(cs): boxes[i].append((x - w / 2, y - h / 2, w, h))
    if any(boxes):
        imgs = []
        for f, bs in zip(frames, boxes):
            im = Image.fromarray(f)
            for bx in bs: blur_box(im, *bx)
            imgs.append(np.asarray(im))
        frames = imgs
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", str(a), "-t", f"{d:.3f}", "-i", src, "-map", "0:v", "-map", "1:a?", "-af", "apad", "-t", f"{len(frames) / FPS:.3f}",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                            "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in frames: enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"{sid} {name:18s} {rel:30s} {a:6.2f}+{dur:.3f} (file {d:.3f})  frames {len(frames)}  blur boxes {sum(len(b) for b in boxes)}")
