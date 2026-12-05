#!/usr/bin/env python3
"""Footage for "Winter prep" (reel-winter): cut each shot's window into assets/footage/, starting at the shot's in point
(media-start 0) with a 0.3 s tail handle (none on the last shot, whose source ends there).

Sources (scratchpad, client footage): hp/proxy (May driveway Nissan + July lot Volvo), dirty/proxy (Jersey City rooftop
Durango) - 1080x1920 portrait 30 fps, HLG HDR already tone-mapped to SDR (zscale linear -> hable -> bt709). Two IMG_2040
windows not in any proxy were cut from the HLG original with the same tone-map (scratchpad winter/src/IMG_2040_<t0>.mp4,
see SPEC.md). One light grade for every shoot: eq contrast 1.05, saturation 1.08. Nothing is scaled, cropped or moved.
The clip's own sound is kept (AAC) for the nat-sound mix (tools/mix.py); the <video> elements are muted.

Plates: a readable plate is covered by a box blur that follows it (as reel-orlando: SSD template tracker on half-size grey
frames from an anchor box read off one frame by eye, forwards and backwards).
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
LEN = {k: CUT[ORDER[i + 1]] - CUT[k] for i, k in enumerate(ORDER[:-1])}
# id, file name, source (relative to the scratchpad), in (s), tracked plates [(anchor_t, cx, cy, w, h)]
SHOTS = [
    ("h1", "h1-dirty-door",      "dirty/proxy/IMG_2013.mp4",      0.20, []),
    ("h2", "h2-blast-door",      "winter/src/IMG_2040_286.mp4",   6.12, []),     # = IMG_2040 292.12 s
    ("d1", "d1-foam-door",       "dirty/proxy/IMG_2041.mp4",      6.12, []),
    ("d2", "d2-rim-brush",       "winter/src/IMG_2040_60.mp4",    3.00, []),     # = IMG_2040 63.00 s
    ("d3", "d3-carpet-scrub",    "dirty/proxy/IMG_2035_c.mp4",    2.90, []),     # = IMG_2035 45.90 s
    ("d4", "d4-hand-wash",       "dirty/proxy/IMG_3725.mp4",      5.00, []),
    ("p1", "p1-roof-wipe",       "dirty/proxy/IMG_3734.mp4",      1.20, [(2.3, 70, 1695, 180, 170)]),
    ("p2", "p2-gloss-quarter",   "dirty/proxy/IMG_2057.mp4",      0.30, []),
    ("w1", "w1-door-rinse",      "hp/proxy/IMG_6381.mp4",         2.40, []),
    ("w2", "w2-hand-wash",       "hp/proxy/IMG_6405.mp4",         3.00, []),
    ("w3", "w3-door-jamb",       "hp/proxy/IMG_6402.mp4",        11.60, []),
    ("y1", "y1-clean-reveal",    "dirty/proxy/IMG_2063.mp4",      3.00, [(4.2, 108, 1166, 150, 136)]),
    ("y2", "y2-house",           "hp/proxy/IMG_0012_1_12.mp4",    1.60, [(2.9, 476, 1123, 150, 116)]),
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
                            "-ss", str(a), "-t", f"{d:.3f}", "-i", src, "-map", "0:v", "-map", "1:a?", "-shortest",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                            "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in frames: enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"{sid} {name:18s} {rel:30s} {a:6.2f}+{dur:.3f} (file {d:.3f})  frames {len(frames)}  blur boxes {sum(len(b) for b in boxes)}")
