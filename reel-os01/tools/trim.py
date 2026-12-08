#!/usr/bin/env python3
"""Footage + screen clips for OS01. Usage: python3 -I tools/trim.py <scratchpad dir>
Work footage (QuickWash's own archive, Jersey City rooftop Durango; proxies already HLG->BT.709 tone-mapped as in reel-winter):
cut at the shot's in point with a 0.3 s tail, grade eq contrast 1.05 / saturation 1.08, 1080x1920 30 fps, never scaled or
moved. None of the chosen windows shows a plate, a face, the van or a QuickWash hoodie logo (checked frame by frame).
Screen clips (DetailerOS recordings from Drive "DetailerOS Ads", 1206x2622 60 fps): a 1166x1166 window (x 20-1186) is cut
from the recording, scaled to 850x850 (lanczos), 30 fps, NO audio (the recordings' own sound is dropped)."""
import json, os, subprocess, sys
S = sys.argv[1]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); cut = C["cuts"]; order = list(cut) + ["_end"]; cut["_end"] = C["film_end"]
dur = {k: round(cut[order[i + 1]] - cut[k], 4) for i, k in enumerate(order[:-1])}
G = "eq=contrast=1.05:saturation=1.08"
# id, out name, source (relative to scratchpad), in (s), length (s), note
FOOT = [
    ("hookA", "hA-rim-brush",   "winter/src/IMG_2040_60.mp4",  3.50, dur["hook"], "IMG_2040 63.50 s: gloved hand + detail brush inside the wheel"),
    ("hookB", "hB-blast-door",  "winter/src/IMG_2040_286.mp4", 5.80, dur["hook"], "IMG_2040 291.80 s: pressure-wand blast across the dusty doors"),
    ("t1",    "t1-carpet-scrub","dirty/proxy/IMG_2035_c.mp4",  2.50, dur["t1"],   "IMG_2035 45.50 s: drill brush on the rear-floor carpet"),
    ("t2",    "t2-foam-cannon", "dirty/proxy/IMG_2041.mp4",    4.00, dur["t2"],   "IMG_2041 4.00 s: foam cannon over the side of the Durango"),
]
SCR = [  # id, out name, recording, in (s), window top y (source px)
    ("u1", "u1-storefront-package", "storefront.mp4",       11.30,  950),
    ("u2", "u2-booking-package",    "schedule_invoice.mp4",  4.85, 1250),
    ("u3", "u3-booking-scroll",     "schedule_invoice.mp4", 11.70,  330),
    ("u4", "u4-booking-total-sms",  "schedule_invoice.mp4", 23.40, 1100),
]
os.makedirs("assets/footage", exist_ok=True); os.makedirs("assets/screens", exist_ok=True)
for sid, name, rel, a, d, note in FOOT:
    out = f"assets/footage/{name}.mp4"; t = d + 0.3
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", f"{t:.3f}", "-i", os.path.join(S, rel), "-vf", f"{G},fps=30",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    print(f"{sid:6s} {name:20s} {rel} in {a} len {d}  ({note})")
for sid, name, rec, a, y in SCR:
    d = dur[sid] + 0.3; out = f"assets/screens/{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", f"{d:.3f}", "-i", os.path.join(S, "detaileros/raw", rec), "-an",
                    "-vf", f"crop=1166:1166:20:{y},scale=850:850:flags=lanczos,fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(f"{sid:6s} {name:24s} {rec} in {a} len {dur[sid]} window y {y}-{y+1166}")
