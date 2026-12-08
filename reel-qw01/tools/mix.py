"""Premix for QW01 "Keep your Sunday": nat sound from the shots + Liam's VO (placed from tools/cues.json) + reel-winter's bed.
Usage: python3 -I tools/mix.py <scratchpad dir> [out.m4a]
The mix is shared by both hook variants (A and B differ only in the on-screen hook text of the first 2 s).

- VO: one eleven_v3 take in three phrases at their cues; 15 ms / 30 ms edge fades, high-pass 80 Hz, gentle compressor.
- Nat sound: each shot's own clip audio on its cut, 40 ms crossfades, every piece levelled to the same loudness (gain capped
  at +14 dB), then shaped: NAT_OPEN before the first word (the pressure-washer blast on the foamed wheel opens the reel),
  NAT_UNDER under the voice, NAT_GAP in pauses. The app beat (no footage) carries the foam shot's own lot ambience
  continuing (IMG_6395 from 2.40 s, an L-cut) plus one UI tap (reel-apptech's tap.mp3) on the press frame ("pick").
  c2 (IMG_6432) has a bystander saying "uh, okay" (found by Scribe on the first render), so its own sound fades out within
  0.3 s of the cut at 15.4 s and the end card rides on the music alone.
- Music: reel-winter/reel-orlando bed1 (ElevenLabs instrumental, 110 BPM, reused, nothing generated), started MUSIC_OFFSET s
  into the file so its downbeat at 17.64 s lands at film 16.84 s; that bar rings down to silence at exactly 18.000 s.
- Master: integrated loudness to -14 LUFS, 4x-oversampled limiter at -2.2 dB (true peak <= -1 dBTP), trimmed to 18.000 s."""
import json, os, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "assets/audio/mix.m4a"
SR = 48000
C = json.load(open("tools/cues.json")); FILM = C["film_end"]; N = int(round(FILM * SR)); CUT = C["cuts"]; ORDER = list(CUT)
NAT_UNDER, NAT_GAP, NAT_OPEN = -27.0, -20.5, -17.0
MUSIC_UNDER, MUSIC_GAP = -31.0, -26.0
MUSIC_OFFSET, MUSIC_END_BEAT = 0.80, 16.84

def load(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t is not None else []) + \
          ["-i", path, "-vn"] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    v = [l for l in p.splitlines() if l.strip().startswith("I:")]
    return float(v[-1].split()[1]) if v else -70.0
def db(g): return 10 ** (g / 20)
def ramp(mask_db, ms=120):
    k = int(ms / 1000 * SR); return np.convolve(mask_db, np.ones(k) / k, "same")

# ---- VO
vo = np.zeros((N, 2), np.float32)
for sg in C["segments"]:
    x = load(f"assets/audio/vo/{sg['file']}.mp3", sg["src_from"], round(sg["src_to"] - sg["src_from"], 3))
    n = len(x); fi, fo = int(0.015 * SR), int(0.03 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    a = int(round(sg["at"] * SR)); vo[a:a + n] += x[:max(0, min(n, N - a))]
p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "highpass=f=80,acompressor=threshold=0.12:ratio=3:attack=5:release=120:makeup=1.5", "-f", "f32le", "-"],
                   input=vo.tobytes(), capture_output=True, check=True).stdout
vo = np.frombuffer(p, np.float32).reshape(-1, 2)[:N].copy()
act = np.zeros(N, bool); spans = []
for a, b in sorted((w["start"], w["end"]) for w in C["words"]):
    a, b = a - 0.05, b + 0.08
    if spans and a - spans[-1][1] < 0.25: spans[-1][1] = max(spans[-1][1], b)
    else: spans.append([a, b])
for a, b in spans: act[int(a * SR):int(b * SR)] = True

# ---- nat sound
FOOT = {"h1": "h1-wheel-foam", "v1": "v1-van-onsite", "v2": "v2-foam-van", "p1": "p1-mitt-grille", "p2": "p2-rinse-gloss",
        "c1": "c1-clean-side", "c2": "c2-clean-front"}
XF = 0.04; nat = np.zeros((N, 2), np.float32)
for i, k in enumerate(ORDER[:-1]):
    t0, t1 = CUT[k], CUT[ORDER[i + 1]]; L = t1 - t0 + XF
    if k == "app":
        x = load(os.path.join(S, "hp/proxy/IMG_6395.mp4"), 2.40, L, af=f"apad=whole_dur={L:.3f}")
    else:
        x = load(f"assets/footage/{FOOT[k]}.mp4", 0, L)
    lv = lufs(x); gain = min(14.0, -23.0 - lv); x *= db(gain)
    if k == "app": x *= db(-4.0)                                # the lot ambience sits lower under the phone
    if k == "c2":                                               # IMG_6432 carries a bystander's "uh, okay" (src ~3.5-4.6 s):
        x *= np.clip(np.linspace(1, -9, len(x)), 0, 1)[:, None]   # its sound fades out in ~0.3 s; music alone carries the end
    f = int(XF * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    a = max(0, int(round(t0 * SR)) - (f // 2 if i else 0)); n = min(len(x), N - a); nat[a:a + n] += x[:n]
    print(f"nat {k:4s} {t0:6.3f}-{t1:6.3f}  piece {lv:6.1f} LUFS  gain {gain:+5.1f} dB")
first = min(w["start"] for w in C["words"])
nat_db = np.where(act, NAT_UNDER, NAT_GAP).astype(np.float64); nat_db[:int((first - 0.03) * SR)] = NAT_OPEN
nat *= db(ramp(nat_db) - (-23.0))[:, None]
fo = int(0.4 * SR); nat[-fo:] *= np.linspace(1, 0, fo)[:, None]
# UI tap on the press frame (the word "pick")
tap = load("assets/audio/sfx/tap.mp3"); tap *= db(-24.0 - lufs(tap))
a = int(round((C["cue"]["tap"] - 0.02) * SR)); nat[a:a + len(tap)] += tap[:N - a]

# ---- music
mus = load("../reel-winter/assets/audio/music/bed1.mp3" if not os.path.exists("assets/audio/music/bed1.mp3") else "assets/audio/music/bed1.mp3", MUSIC_OFFSET, FILM)[:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
mus *= db(-23.0 - lufs(mus))
mus *= db(ramp(np.where(act, MUSIC_UNDER, MUSIC_GAP).astype(np.float64), 200) - (-23.0))[:, None]
fi = int(0.25 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
e0 = int(MUSIC_END_BEAT * SR); mus[e0:] *= (np.linspace(1, 0, N - e0) ** 2)[:, None]

mix = vo + nat + mus
print(f"stems: vo {lufs(vo):.1f}  nat {lufs(nat):.1f}  music {lufs(mus):.1f}  sum {lufs(mix):.1f} LUFS")
mix *= db(-14.0 - lufs(mix))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-af", f"aresample=192000,alimiter=limit={db(-2.2):.4f}:attack=1:release=60:level=false,aresample={SR},atrim=0:{FILM}",
                "-c:a", "aac", "-b:a", "192k", out], input=mix.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"wrote {out}", " | ".join(l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:"))))
