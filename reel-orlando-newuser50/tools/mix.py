"""Premix for "New users: 50% off every package" (reel-orlando-newuser50; Orlando variant of reel-nj-newuser50): nat sound from the shots + Liam's VO (placed from
tools/cues.json) + reel-race's ElevenLabs bed2 (~127.7 BPM electronic pop, reused, no new generation).
Usage: python3 -I tools/mix.py <scratchpad dir> [out.m4a]      (adapted from reel-winter/tools/mix.py)

- VO: the phrases of each take placed at their cue (tools/vo_plan.py), 15 ms / 30 ms edge fades, high-pass 80 Hz, gentle
  compressor.
- Nat sound: each shot's own clip audio (the trimmed footage keeps it) laid on the picture cuts with 40 ms crossfades, levelled
  per shot (ebur128, gain capped at +14 dB), NAT_UNDER under the voice, NAT_GAP in VO pauses > 0.25 s, NAT_OPEN before the first
  word. DIPS mutes stretches of a shot's sound that carry bystander speech (found by Scribe on the nat stem).
- Music: assets/audio/music/bed2.mp3 (26.04 s; its groove stops on the downbeat at END_SRC = 22.53 s and the rest is its own
  decay). Revision 3: the film is longer than the groove, so whole bars are repeated from the steady middle (extend(): the cut
  point and bar length are matched on the 10 ms envelope over 3 s and on the waveform over 40 ms, joined with a 40 ms equal-power
  crossfade, as reel-race/tools/extend_bed.py). The bed is started at BED_IN so that its own final downbeat lands at FILM - RING:
  it plays at full groove (ducked under the voice) to the end, and its natural decay rings down to silence on the last sample.
- Master: integrated loudness to -14 LUFS, then a 4x-oversampled limiter (true peak <= -1 dBTP), trimmed to the film length."""
import json, os, subprocess, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "assets/audio/mix.m4a"
SR = 48000
C = json.load(open("tools/cues.json")); FILM = C["film_end"]; N = int(round(FILM * SR)); CUT = C["cuts"]; ORDER = list(CUT)
NAT_UNDER, NAT_GAP, NAT_OPEN = -29.0, -23.0, -21.0       # LUFS of the levelled nat bed (before the master gain)
MUSIC_UNDER, MUSIC_GAP = -28.5, -24.0                     # LUFS of the bed under the voice / in pauses
BEAT0, BEAT = 0.025, 60 / 127.7                           # bed2 beat grid (onset autocorrelation)
BAR = 4 * BEAT
END_SRC = 22.53                                           # bed2's final downbeat (the groove stops here; then its own decay)
RING = 0.40                                               # the final downbeat rings down over this
MUSIC_END_BEAT = FILM - RING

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
FOOT = {"h1": "h1-grille-van", "v1": "v1-van-reveal", "c1": "c1-rinse-gloss", "p1": "p1-foam-handwash", "p2": "p2-interior-door",
        "p3": "p3-roof-finish", "c2": "c2-clean-front", "a1": "a1-rinse-blur", "e1": "e1-hero-van"}
TRIM = {"a1": -7.0}                                      # dB: the rinse sits further back behind the app screens
DIPS = {"c2": [(0.0, 2.9)]}                               # shot -> [(local from, local to)] bystander speech muted (c2: "sometimes. Um, they play" throughout)
XF = 0.04
nat = np.zeros((N, 2), np.float32)
for i, k in enumerate(ORDER[:-1]):
    t0, t1 = CUT[k], CUT[ORDER[i + 1]]; L = t1 - t0 + XF
    x = load(f"assets/footage/{FOOT[k]}.mp4", 0, L)
    for (da, dbb) in DIPS.get(k, []):
        g = np.ones(len(x)); a_, b_, r = int(da * SR), int(dbb * SR), int(0.08 * SR)
        g[a_:b_] = 0; g[max(0, a_ - r):a_] = np.linspace(1, 0, a_ - max(0, a_ - r)); g[b_:b_ + r] = np.linspace(0, 1, len(g[b_:b_ + r])); x *= g[:, None]
    lv = lufs(x); gain = min(14.0, -23.0 - lv) + TRIM.get(k, 0.0); x *= db(gain)
    f = int(XF * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    a = int(round(t0 * SR)) - (f // 2 if i else 0); a = max(0, a); n = min(len(x), N - a); nat[a:a + n] += x[:n]
    print(f"nat {k:3s} {t0:6.3f}-{t1:6.3f}  piece {lv:6.1f} LUFS  gain {gain:+5.1f} dB")
first = min(w["start"] for w in C["words"])
nat_db = np.where(act, NAT_UNDER, NAT_GAP).astype(np.float64)
nat_db[:int((first - 0.03) * SR)] = NAT_OPEN
nat *= db(ramp(nat_db) - (-23.0))[:, None]
nt = int(RING * SR); nat[-nt:] *= (np.linspace(1, 0, nt) ** 2)[:, None]   # the rinse fades with the music's last beat

# ---- music
def extend(x, add):
    """Repeat `add` seconds (whole bars) of the steady middle: cut at t1 in 10-14 s, jump back to t2 = t1 - L (L within 30 ms of
    `add`), best envelope match over the next 3 s, refined to the sample on the waveform; 40 ms equal-power crossfade."""
    m = x.mean(1); hop = SR // 100; env = np.sqrt(np.convolve(m ** 2, np.ones(hop) / hop, "same"))[::hop]
    def ec(a, b, n=300):
        A, B = env[a:a + n] - env[a:a + n].mean(), env[b:b + n] - env[b:b + n].mean()
        return float((A * B).sum() / (np.linalg.norm(A) * np.linalg.norm(B) + 1e-9))
    best = max((ec(int(t1 * 100), int((t1 - L) * 100)), t1, L) for t1 in np.arange(10.0, 14.0, 0.01) for L in np.arange(add - 0.03, add + 0.031, 0.005))
    _, t1, L = best; i1 = int(t1 * SR); w = int(0.04 * SR); a = m[i1:i1 + w]
    i2 = max(((float((a * m[j:j + w]).sum() / (np.linalg.norm(a) * np.linalg.norm(m[j:j + w]) + 1e-9)), j)
              for j in range(int((t1 - L) * SR) - int(0.012 * SR), int((t1 - L) * SR) + int(0.012 * SR))))[1]
    f = int(0.04 * SR); tt = np.linspace(0, np.pi / 2, f)[:, None]
    y = np.concatenate([x[:i1 - f], x[i1 - f:i1] * np.cos(tt) + x[i2:i2 + f] * np.sin(tt), x[i2 + f:]])
    print(f"bed: cut {t1:.2f} s -> back to {i2 / SR:.3f} s (repeat {(i1 - i2) / SR:.3f} s, envelope r {best[0]:.3f}); {len(y) / SR:.2f} s")
    return y.astype(np.float32), (i1 - i2) / SR
bed = load("assets/audio/music/bed2.mp3"); end_src = END_SRC
nbars = int(np.ceil((FILM - RING - END_SRC) / BAR)) if FILM - RING > END_SRC else 0
if nbars: bed, rep = extend(bed, nbars * BAR); end_src += rep
BED_IN = round(end_src - (FILM - RING), 4)                # source time of film 0 (>= 0)
print(f"bed: {nbars} bar(s) repeated; final downbeat at source {end_src:.3f} s -> film {FILM - RING:.3f} s; starts at source {BED_IN:.3f} s")
mus = bed[int(round(BED_IN * SR)):][:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
ml = lufs(mus); mus *= db(-23.0 - ml)
mus_db = ramp(np.where(act, MUSIC_UNDER, MUSIC_GAP).astype(np.float64), 200)
mus *= db(mus_db - (-23.0))[:, None]
mus[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
e0 = int(MUSIC_END_BEAT * SR); tail = N - e0
mus[e0:] *= (np.linspace(1, 0, tail) ** 1.5)[:, None]    # the final downbeat's own decay, faded to silence on the last sample

# ---- UI sounds in the app section (reel-apptech's tap / success): taps on QuickWash $99, Book This Slot, Have a Promo Code?;
# the success chime when NEWUSER50 is applied (on "code")
Q = C["cues"]
SFX = [("tap", Q["package"], -22.0), ("tap", Q["tapslot"], -22.0), ("tap", Q["tappromo"], -22.0), ("success", Q["code"], -20.0)]   # peak dBFS before the master
sfx = np.zeros((N, 2), np.float32)
for nm, t, g in SFX:
    x = load(f"assets/audio/sfx/{nm}.mp3"); x *= db(g) / (np.abs(x).max() + 1e-9)
    a = int(t * SR); n = min(len(x), N - a); sfx[a:a + n] += x[:n]
mix = vo + nat + mus + sfx
if os.environ.get("STEMS"):
    for nm, st_ in (("vo", vo), ("nat", nat), ("mus", mus)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(os.environ["STEMS"], f"{nm}.wav")], input=st_.astype(np.float32).tobytes())
print(f"stems: vo {lufs(vo):.1f}  nat {lufs(nat):.1f}  music {lufs(mus):.1f}  sum {lufs(mix):.1f} LUFS")
mix *= db(-14.0 - lufs(mix))
p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", f"aresample=192000,alimiter=limit={db(-2.2):.4f}:attack=1:release=60:level=false,aresample={SR},atrim=0:{FILM}",
                    "-c:a", "aac", "-b:a", "192k", out], input=mix.astype(np.float32).tobytes())
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"wrote {out}", " | ".join(l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:"))))
