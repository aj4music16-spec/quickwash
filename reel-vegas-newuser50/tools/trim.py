#!/usr/bin/env python3
"""Footage for "New users: 50% off every package" (reel-nj-newuser50): cut each shot's window into assets/footage/, starting at
the shot's in point (media-start 0) with a 0.3 s tail handle (none past the film's end). Adapted from reel-winter/tools/trim.py.

Sources (scratchpad, client footage shot in New Jersey): hp/proxy (July Jersey City lot, black Volvo + QuickWash van) and
dirty/proxy (Jersey City rooftop, grey Durango, purple QuickWash hoodie) - 1080x1920 portrait 30 fps; the HLG HDR originals are
already tone-mapped to SDR in the proxies (zscale linear -> hable -> bt709; IMG_37xx are SDR). One light grade for every shot:
eq contrast 1.05, saturation 1.08. Nothing is scaled, cropped or moved. The clip's own sound is kept (AAC) for the nat-sound
mix (tools/mix.py); the <video> elements are muted.

Plates: a readable plate is covered by a box blur that follows it (SSD template tracker on half-size grey frames from an anchor
box read off one frame by eye, forwards and backwards; as reel-orlando / reel-winter).
Usage: python3 -I tools/trim.py <scratchpad dir> [shot ...]
Revision 3: the proxies are no longer in the scratchpad, so trim.py was not re-run; the committed clips are used as trimmed
(h1 4.07, v1 4.70, c1 3.60, p1 2.13, p2 2.17, p3 2.13, c2 2.90, a1 7.30, e1 3.60 s) and tools/vo_plan.py fits the cuts to them.
c1's row is the NJ cut's (git e816d08)."""

import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
S = sys.argv[1]; ONLY = set(sys.argv[2:])
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "footage"); os.makedirs(OUT, exist_ok=True)
W, H, FPS, TAIL = 1080, 1920, 30, 0.3
G = "eq=contrast=1.05:saturation=1.08"
BLUR = {"a1": ",gblur=sigma=42:steps=3"}     # soft background behind the phone: no plate or detail survives at this blur
C = json.load(open(os.path.join(HERE, "cues.json"))); CUT = C["cuts"]; ORDER = list(CUT)
LEN = {k: CUT[ORDER[i + 1]] - CUT[k] for i, k in enumerate(ORDER[:-1])}
LAST = ORDER[-2]
# id, file name, source (relative to the scratchpad), in (s), tracked plates [(anchor_t, cx, cy, w, h)]
SHOTS = [
    ("h1", "h1-grille-van",      "hp/proxy/IMG_6406.mp4",     7.60, [(8.5, 315, 1240, 230, 160)]),   # 485 7752
    ("p1", "p1-foam-handwash",   "hp/proxy/IMG_6405.mp4",     1.00, []),
    ("p2", "p2-interior-door",   "dirty/proxy/IMG_2032.mp4",  0.00, []),
    ("p3", "p3-roof-finish",     "dirty/proxy/IMG_3734.mp4",  1.20, [(2.3, 70, 1695, 180, 170)]),    # H45-VLA
    ("v1", "v1-van-reveal",      "dirty/proxy/IMG_3730.mp4",  0.40, [(3.8, 560, 1156, 150, 112)]),   # H45-VLA (dolly)
    ("c1", "c1-rinse-gloss",     "hp/proxy/IMG_6398.mp4",    16.20, [(17.0, 425, 1225, 210, 140)]),  # 485 7752 (the NJ cut's c1, restored from e816d08)
    ("c2", "c2-clean-front",     "hp/proxy/IMG_6432.mp4",     2.40, []),   # clean Volvo front, no plate in frame (reel-qw01's trim, copied)
    ("a1", "a1-rinse-blur",      "hp/proxy/IMG_6398.mp4",    14.00, []),   # app-section background, blurred in ffmpeg (BLUR)
    ("e1", "e1-hero-van",        "hp/proxy/IMG_6399.mp4",    15.30, [(16.5, 500, 1230, 230, 150)]),  # 485 7752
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
    d = min(dur + (0 if sid == LAST else TAIL), srclen - a); out = os.path.join(OUT, name + ".mp4")
    if d < dur - 1e-3: raise SystemExit(f"{sid}: source too short ({srclen} s) for {a}+{dur}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", f"{d:.3f}", "-i", src, "-vf", f"{G}{BLUR.get(sid, '')},fps={FPS}",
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
