"""Premix for "Winter prep": nat sound from the shots + Liam's VO (placed from tools/cues.json) + the ElevenLabs bed.
Usage: python3 -I tools/mix.py <scratchpad dir> [out.m4a]

- VO: the phrases of each take placed at their cue (tools/vo_plan.py), 15 ms / 30 ms edge fades, high-pass 80 Hz, gentle
  compressor (as reel-orlando).
- Nat sound: each shot's own clip audio (the trimmed footage keeps it) laid on the picture cuts with 40 ms crossfades.
  Exceptions (see SPEC.md): h1 (the dirty door, near-silent) carries the pressure washer from h2's own source, IMG_2040
  290.32-292.12 s, so the blast is the first thing heard at 0:00 and runs straight into the h2 picture (J-cut); y1 (IMG_2063)
  has a bystander's "Damn" at local 1.52 s, so its sound is dipped out 1.30-1.90 s; y2 (IMG_0012_1_12, near-silent) gets the
  rinse from IMG_0012_1_13 1.00-3.50 s (same Nissan, same rinse, same day), fading out as the detailer walks off.
  Every shot is levelled to the same loudness (ebur128 on its own piece, gain capped at +14 dB), then shaped: the nat bed sits
  at NAT_UNDER under the voice and rises to NAT_GAP in VO pauses longer than 0.25 s (120 ms ramps); 0:00 to the first word
  is the blast at NAT_OPEN.
- Music: assets/audio/music/bed1_ext.wav (reel-orlando's bed1, 110 BPM, lengthened by two bars with tools/extend_bed.py so
  its own end falls after the film), ducked under the voice; it plays to the downbeat at MUSIC_END_BEAT and that bar rings
  down to silence exactly at 25.000 s (no early ring-out).
- Master: integrated loudness to -14 LUFS, then a 4x-oversampled limiter (true peak <= -1 dBTP), trimmed to 25.000 s."""
import json, os, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "assets/audio/mix.m4a"
SR = 48000
C = json.load(open("tools/cues.json")); FILM = C["film_end"]; N = int(round(FILM * SR)); CUT = C["cuts"]; ORDER = list(CUT)
NAT_UNDER, NAT_GAP, NAT_OPEN = -27.0, -20.5, -16.0       # LUFS of the levelled nat bed (before the master gain)
MUSIC_UNDER, MUSIC_GAP = -31.0, -27.0                     # LUFS of the bed under the voice / in pauses
MUSIC_END_BEAT = 24.19                                    # a downbeat of the extended bed (phase 0.185 s, 110 BPM)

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

# ---- VO
vo = np.zeros((N, 2), np.float32)
for sgm in C["segments"]:
    x = load(f"assets/audio/vo/{sgm['file']}.mp3", sgm["src_from"], round(sgm["src_to"] - sgm["src_from"], 3))
    n = len(x); fi, fo = int(0.015 * SR), int(0.03 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    a = int(round(sgm["at"] * SR)); vo[a:a + n] += x[:max(0, min(n, N - a))]
p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "highpass=f=80,acompressor=threshold=0.12:ratio=3:attack=5:release=120:makeup=1.5", "-f", "f32le", "-"],
                   input=vo.tobytes(), capture_output=True, check=True).stdout
vo = np.frombuffer(p, np.float32).reshape(-1, 2)[:N].copy()

# speech activity (from the placed words), pauses under 0.25 s bridged
act = np.zeros(N, bool)
ws = sorted((w["start"], w["end"]) for w in C["words"])
spans = []
for a, b in ws:
    a, b = a - 0.05, b + 0.08
    if spans and a - spans[-1][1] < 0.25: spans[-1][1] = max(spans[-1][1], b)
    else: spans.append([a, b])
for a, b in spans: act[int(a * SR):int(b * SR)] = True

def ramp(mask_db, ms=120):
    k = int(ms / 1000 * SR); ker = np.ones(k) / k
    return np.convolve(mask_db, ker, "same")

# ---- nat sound
FOOT = {"h1": "h1-dirty-door", "h2": "h2-blast-door", "d1": "d1-foam-door", "d2": "d2-rim-brush", "d3": "d3-carpet-scrub",
        "d4": "d4-hand-wash", "p1": "p1-roof-wipe", "p2": "p2-gloss-quarter", "w1": "w1-door-rinse", "w2": "w2-hand-wash",
        "w3": "w3-door-jamb", "y1": "y1-clean-reveal", "y2": "y2-house"}
XF = 0.04
nat = np.zeros((N, 2), np.float32)
for i, k in enumerate(ORDER[:-1]):
    t0, t1 = CUT[k], CUT[ORDER[i + 1]]; L = t1 - t0 + XF
    if k == "h1":
        x = load(os.path.join(S, "winter/src/IMG_2040_286.mp4"), 6.12 - (t1 - t0), L)
    elif k == "y2":
        x = load(os.path.join(S, "hp/proxy/IMG_0012_1_13.mp4"), 1.0, L)
        x *= np.clip(np.linspace(1.6, -0.2, len(x)), 0, 1)[:, None] ** 1.5          # fades as he walks off
    else:
        x = load(f"assets/footage/{FOOT[k]}.mp4", 0, L)
    if k == "y1":
        g = np.ones(len(x)); a, b, r = int(1.30 * SR), int(1.90 * SR), int(0.08 * SR)
        g[a:b] = 0; g[a - r:a] = np.linspace(1, 0, r); g[b:b + r] = np.linspace(0, 1, r); x *= g[:, None]
    lv = lufs(x); gain = min(14.0, -23.0 - lv); x *= db(gain)
    f = int(XF * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    a = int(round(t0 * SR)) - (f // 2 if i else 0); a = max(0, a); n = min(len(x), N - a); nat[a:a + n] += x[:n]
    print(f"nat {k:3s} {t0:6.3f}-{t1:6.3f}  piece {lv:6.1f} LUFS  gain {gain:+5.1f} dB")
first = min(w["start"] for w in C["words"])
nat_db = np.where(act, NAT_UNDER, NAT_GAP).astype(np.float64)
nat_db[:int((first - 0.03) * SR)] = NAT_OPEN
nat *= db(ramp(nat_db) - (-23.0))[:, None]

# ---- music
mus = load("assets/audio/music/bed1_ext.wav")[:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
ml = lufs(mus); mus *= db(-23.0 - ml)
mus_db = ramp(np.where(act, MUSIC_UNDER, MUSIC_GAP).astype(np.float64), 200)
mus *= db(mus_db - (-23.0))[:, None]
mus[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
e0 = int(MUSIC_END_BEAT * SR); tail = N - e0
mus[e0:] *= (np.linspace(1, 0, tail) ** 2)[:, None]       # the last bar rings down to silence at 25.000 s

mix = vo + nat + mus
print(f"stems: vo {lufs(vo):.1f}  nat {lufs(nat):.1f}  music {lufs(mus):.1f}  sum {lufs(mix):.1f} LUFS")
mix *= db(-14.0 - lufs(mix))
p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", f"aresample=192000,alimiter=limit={db(-2.2):.4f}:attack=1:release=60:level=false,aresample={SR},atrim=0:{FILM}",
                    "-c:a", "aac", "-b:a", "192k", out], input=mix.astype(np.float32).tobytes())
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"wrote {out}", " | ".join(l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:"))))
