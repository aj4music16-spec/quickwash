#!/usr/bin/env python3
"""Premix for OS01, one file per hook: assets/audio/mix_A.m4a and mix_B.m4a. Usage: python3 -I tools/mix.py
- VO: Chris (eleven_v3) take vo_t1, one piece placed at cues.vo.at, high-pass 80 Hz + gentle compressor; nothing stretched.
- Nat sound: each work shot's own sound (hook / t1 / t2, 0 - 9.4 s), each levelled to the same loudness, 40 ms crossfades at
  cuts, NAT_UNDER under the voice, NAT_OPEN before the first word; it fades out over the last 0.25 s of t2. The screen
  recordings carry NO sound (their audio is never read).
- Music: reel-orlando's bed1_ext.wav (ElevenLabs instrumental, 110 BPM), played from MUSIC_OFFSET so that its own written ending
  (last hit ~29.9 s, rung out by ~30.3 s) lands on the end of the film; MUSIC_UNDER under the VO, MUSIC_GAP after it (150 ms ramps).
- Master: one gain (measured on mix A) brings it to -14 LUFS for BOTH hooks, so everything after the hook is sample-identical;
  then a 4x-oversampled limiter (true peak <= -1 dBTP)."""
import json, os, subprocess
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SR = 48000; C = json.load(open("tools/cues.json")); FILM = C["film_end"]; N = int(round(FILM * SR)); cut = C["cuts"]
NAT_UNDER, NAT_OPEN = -27.0, -21.0
MUSIC_UNDER, MUSIC_GAP = -30.0, -21.0
MUSIC_OFFSET = 6.8

def load(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t is not None else []) + \
          ["-i", path, "-vn"] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    v = [l for l in p.splitlines() if l.strip().startswith("I:")]; return float(v[-1].split()[1]) if v else -70.0
def db(g): return 10 ** (g / 20)
def place(dst, x, t):
    a = int(round(t * SR)); n = max(0, min(len(x), len(dst) - a)); dst[a:a + n] += x[:n]
def ramp_env(spans_on, lo, hi, r=0.15):        # gain curve: lo inside spans, hi outside, linear ramps of r s
    g = np.full(N, hi, np.float32); t = np.arange(N) / SR
    for a, b in spans_on:
        m = np.clip(np.minimum((t - (a - r)) / r, ((b + r) - t) / r), 0, 1)
        g = np.minimum(g, hi + (lo - hi) * m.astype(np.float32))
    return g

# VO
vo = np.zeros((N, 2), np.float32); place(vo, load(f"assets/audio/vo/{C['vo']['file']}.mp3"), C["vo"]["at"])
vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
      "highpass=f=80,acompressor=threshold=0.12:ratio=3:attack=5:release=120:makeup=1.5", "-f", "f32le", "-"],
      input=vo.tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N].copy()
spans = []
for w in C["words"]:
    a, b = w["start"] - 0.05, w["end"] + 0.1
    if spans and a - spans[-1][1] < 0.6: spans[-1][1] = b
    else: spans.append([a, b])
first = C["words"][0]["start"]

# music
mu = np.zeros((N, 2), np.float32); m = load("assets/audio/music/bed1_ext.wav", MUSIC_OFFSET, FILM)
m *= db(MUSIC_GAP - lufs(m)); place(mu, m, 0.0)
mg = ramp_env(spans, db(MUSIC_UNDER - MUSIC_GAP), 1.0); mu *= mg[:, None]
fo = int(0.04 * SR); mu[-fo:] *= np.linspace(1, 0, fo)[:, None]

def nat(hook_file):
    out = np.zeros((N, 2), np.float32); X = 0.04
    shots = [(hook_file, 0.0, cut["t1"]), ("t1-carpet-scrub", cut["t1"], cut["t2"]), ("t2-foam-cannon", cut["t2"], cut["u1"])]
    for name, a, b in shots:
        x = load(f"assets/footage/{name}.mp4", 0, round(b - a + X, 3))
        L = lufs(x); x *= db(min(14, NAT_UNDER - L)) if L > -60 else 0
        fi = int(X * SR); x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fi:] *= np.linspace(1, 0, fi)[:, None]
        if name.startswith("t2"): k = int(0.25 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
        place(out, x, a)
    t = np.arange(N) / SR
    g = np.where(t < first - 0.15, db(NAT_OPEN - NAT_UNDER), np.where(t < first, np.interp(t, [first - 0.15, first], [db(NAT_OPEN - NAT_UNDER), 1.0]), 1.0))
    return out * g[:, None].astype(np.float32)

mixes = {h: vo + mu + nat(f) for h, f in (("A", "hA-rim-brush"), ("B", "hB-blast-door"))}
gain = db(-14.0 - lufs(mixes["A"]))
for h, x in mixes.items():
    x = x * gain; out = f"assets/audio/mix_{h}.m4a"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "aresample=192000,alimiter=limit=0.776:attack=3:release=60:level=false,aresample=48000",
                    "-t", f"{FILM:.3f}", "-c:a", "aac", "-b:a", "256k", out], input=x.astype(np.float32).tobytes(), check=True)
    print(h, out, "pre-limit LUFS", round(lufs(x), 2))
