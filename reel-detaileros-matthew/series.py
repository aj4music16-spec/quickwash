"""Detailers on DetailerOS — Matthew's Mobile Details (3-part series, plus one consolidated cut: "full").

Every episode opens cold on Matthew's own line, uses only his selfie video, the real app and type, and
ends on the DetailerOS end card. No line of his is used twice across the series.

usage: python3 series.py <footage_dir> <work_dir> <dist_dir> [episode ...]
  <footage_dir>/dos/  matthew.mp4, booking.mp4, storefront.mp4 (from the Drive "DetailerOS Ads" folder)
Reuses helpers in ../reels-night/build.py, fonts in ../reel-detaileros-craft/fonts, music in ../reel-detaileros-craft/audio.
"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT, WORK, DIST = sys.argv[1:4]
ONLY = sys.argv[4:]
sys.argv = [sys.argv[0], FOOT, WORK]
sys.path.insert(0, os.path.join(HERE, "../reels-night"))
import build as b                                              # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont      # noqa: E402

A = os.path.join(HERE, "audio")
MUSIC = os.path.join(HERE, "../reel-detaileros-craft/audio/music.mp3")
SFX = os.path.join(HERE, "../reel-detaileros/assets/audio")
LAYERS = os.path.join(HERE, "../reel-detaileros/assets/layers")
P800 = os.path.join(HERE, "../reel-detaileros-craft/fonts/poppins-latin-800-normal.woff")
W, H = 1080, 1920
NAVY, ORANGE, WHITE = (13, 20, 64), (255, 122, 26), (255, 255, 255)
MAT = os.path.join(FOOT, "dos", "matthew.mp4")
BOOK = os.path.join(FOOT, "dos", "booking.mp4")
STORE = os.path.join(FOOT, "dos", "storefront.mp4")
back = lambda p, s=1.8: 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
pr = lambda t, t0, d: min(1, max(0, (t - t0) / d))
# music: the beat section of the shared track; each episode ends on the track's own final hit, with a 2.8 s end card.
MUSIC_END, END = 35.5, 2.8


# ---------- graphics ----------
def font(size):
    return ImageFont.truetype(P800, size)


def segs(line):
    """'plain [[accent]] plain' -> [(text, colour)]"""
    return [(p[2:-2], ORANGE) if p.startswith("[[") else (p, None) for p in re.split(r"(\[\[.*?\]\])", line) if p]


def text_img(lines, size, fill=WHITE, max_w=980, shadow=True, stroke=0):
    """stroke: dark outline width, for captions that sit over footage."""
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8))); plain = [re.sub(r"\[\[|\]\]", "", ln) for ln in lines]
    while size > 36 and max(d0.textlength(ln, font=font(size)) for ln in plain) > max_w:
        size -= 4
    f = font(size); lh = int(size * 1.18); pad = 40
    w = int(max(d0.textlength(ln, font=f) for ln in plain)) + pad * 2; h = lh * len(lines) + pad * 2

    def draw(col, dy=0):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            x = (w - d0.textlength(plain[i], font=f)) / 2
            for txt, c in segs(ln):
                d.text((x, pad + i * lh + dy), txt, font=f, fill=col if col else ((c or fill) + (255,)),
                       stroke_width=stroke, stroke_fill=col if col else (8, 10, 28, 255)); x += d0.textlength(txt, font=f)
        return im
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        out = Image.alpha_composite(out, draw((0, 0, 0, 215), 4).filter(ImageFilter.GaussianBlur(10)))
        out = Image.alpha_composite(out, draw((0, 0, 0, 200), 2).filter(ImageFilter.GaussianBlur(2)))
    return Image.alpha_composite(out, draw(None))


def pill(text, size=38, bg=(255, 255, 255, 250), fg=NAVY, dot=True):
    f = font(size); d0 = ImageDraw.Draw(Image.new("RGB", (8, 8))); plain = re.sub(r"\[\[|\]\]", "", text)
    tw = int(d0.textlength(plain, font=f)); h = int(size * 2); w = tw + (96 if dot else 64)
    im = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 14, 10 + w, 14 + h), h // 2, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 6, 10 + w, 6 + h), h // 2, fill=bg); x = 10 + (68 - 10 if dot else 32)
    if dot:
        d.ellipse((34, 6 + h / 2 - 9, 52, 6 + h / 2 + 9), fill=ORANGE + (255,))
    for txt, c in segs(text):
        d.text((x, 6 + h / 2 - size * 0.74), txt, font=f, fill=(c or fg) + (255,)); x += d0.textlength(txt, font=f)
    return im


SERIES = "Detailers on [[DetailerOS]]"
NAME = "Matthew's Mobile Details"


def cap_png(path, text=None, tag=False, chip=True, y=1240, size=74):
    """Overlay for an on-camera shot: series chip (top), business name tag and the spoken line."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if chip:
        c = pill(SERIES, 34, bg=NAVY + (240,), fg=WHITE, dot=False); img.alpha_composite(c, ((W - c.width) // 2, 150))
    if tag:
        tl = pill(NAME); img.alpha_composite(tl, ((W - tl.width) // 2, y - tl.height - 4))
    if text:
        tx = text_img(text.split("\n"), size, stroke=6); img.alpha_composite(tx, ((W - tx.width) // 2, y - 30))
    img.save(path)


def put(frame, layer, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0:
        return
    l = layer if scale == 1 else layer.resize((max(2, int(layer.width * scale)), max(2, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 1:
        l = l.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a * alpha)))
    x, y = int(cx - l.width / 2), int(cy - l.height / 2)
    if x >= 0 and y >= 0 and x + l.width <= W and y + l.height <= H:
        frame.alpha_composite(l, (x, y))
    else:
        frame.paste(l, (x, y), l)


def plate():
    return Image.open(os.path.join(LAYERS, "s5_plate.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)


# ---------- segment builders ----------
def seg_cam(out, ss, d, cap, zoom=1.0):
    """Matthew on camera. zoom alternates between consecutive lines for jump-cut energy."""
    zw, zh = int(W * zoom / 2) * 2, int(H * zoom / 2) * 2
    vf = ((b.HLG if b.is_hlg(MAT) else "format=yuv420p") + f",scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={zw}:{zh},crop={W}:{H}:{(zw-W)//2}:{int((zh-H)*0.35)},fps=30")
    b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d + 0.2), "-i", MAT, "-loop", "1", "-t", str(d), "-i", cap,
           "-filter_complex", f"[0:v:0]{vf}[v0];[v0][1:v]overlay=0:0,format=yuv420p[v]", "-map", "[v]", *b.ENC, "-t", str(d), out])


def phone_bg(path, head):
    img = plate().convert("RGBA"); tx = text_img([head], 124, max_w=940); img.alpha_composite(tx, ((W - tx.width) // 2, 110))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((b.PH_X - 22, b.PH_Y + 12, b.PH_X + b.PH_W + 22, b.PH_Y + b.PH_H + 64), 96, fill=(0, 0, 20, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(36))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((b.PH_X - 23, b.PH_Y - 23, b.PH_X + b.PH_W + 23, b.PH_Y + b.PH_H + 23), 95, fill=(96, 118, 176, 255))
    d.rounded_rectangle((b.PH_X - 20, b.PH_Y - 20, b.PH_X + b.PH_W + 20, b.PH_Y + b.PH_H + 20), 92, fill=(18, 20, 28, 255))
    img.convert("RGB").save(path)


def card_frames(out, d, items):
    """Type on the brand blue. items: (time, text, size, centre y) — each line slams in at its time."""
    fd = out + "_frames"; os.makedirs(fd, exist_ok=True); bg = plate().convert("RGBA")
    logo = Image.open(os.path.join(LAYERS, "s5_logo.png")).convert("RGBA")
    logo.putalpha(logo.getchannel("R").point(lambda v: max(0, min(255, int((v - 60) * 255 / 110)))))   # keep the white/orange letters only
    bg.alpha_composite(logo, ((W - logo.width) // 2, 560))
    lays = [(t0, text_img([txt], size), y) for t0, txt, size, y in items]
    for n in range(int(round(d * 30))):
        t = n / 30; fr = bg.copy()
        for t0, im, y in lays:
            p = pr(t, t0, 0.2)
            if p > 0:
                put(fr, im, W / 2, y, 1.45 - 0.45 * back(p, 2.0) if p < 1 else 1 + 0.01 * (t - t0), min(1, p * 3))
        fr.convert("RGB").save(os.path.join(fd, f"f{n:04d}.jpg"), quality=93)
    b.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(fd, "f%04d.jpg"), *b.ENC, "-t", str(d), out])


# ---------- episodes ----------
# shot kinds: ("cam", src_time, dur, caption, opts) · ("phone", file, src_time, dur, headline) · ("card", dur, items) · ("end",)
# cue markers: ("live", clip, offset) Matthew's audio · ("vo", clip, offset) narrator · ("sfx", name, offset, gain)
EPISODES = {
    "1-everything": [
        ("live", "everything", 0.0),
        ("cam", 8.72, 1.02, dict(text="“I use it for [[everything.]]”", tag=True, size=84), dict(zoom=1.0)),
        ("live", "intro", 0.0),
        ("cam", 1.48, 1.97, dict(text="“This is Matthew with\n[[Matthew’s Mobile Details.]]”"), dict(zoom=1.1)),
        ("live", "features", 0.0),
        ("sfx", "tick", 0.0, 0.5), ("phone", BOOK, 10.7, 1.14, "Bookings."),
        ("sfx", "tick", 0.0, 0.5), ("phone", BOOK, 13.4, 1.12, "Invoices."),
        ("sfx", "pop", 0.0, 0.45), ("phone", STORE, 10.1, 1.88, "Storefront."),
        ("cam", 14.19, 1.73, dict(text="“…on my own\n[[personalized packages.]]”", tag=True), dict(zoom=1.0)),
        ("vo", "t1", 0.2), ("end",),
    ],
    "2-extra-work": [
        ("live", "extra", 0.0),
        ("cam", 17.57, 1.93, dict(text="“I can also pick up\n[[additional work]]…”", tag=True, size=84), dict(zoom=1.0)),
        ("cam", 19.50, 2.35, dict(text="“…to make that [[extra money]]\nwhenever I need it most.”", tag=True), dict(zoom=1.1)),
        ("live", "accept", 0.0),
        ("cam", 21.88, 2.52, dict(text="“I’m able to either\n[[accept or deny]] them…”", tag=True), dict(zoom=1.0)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 24.40, 0.80, dict(text="[[Pricing.]]", size=160, y=1180), dict(zoom=1.12)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 25.20, 0.60, dict(text="[[Location.]]", size=160, y=1180), dict(zoom=1.0)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 25.80, 0.65, dict(text="[[Distance.]]", size=160, y=1180), dict(zoom=1.12)),
        ("vo", "t2", 0.2), ("end",),
    ],
    "3-free": [
        ("live", "free", 0.0),
        ("cam", 26.95, 1.20, dict(text="“It’s also\n[[completely free.]]”", tag=True, size=92), dict(zoom=1.0)),
        ("cam", 28.15, 0.90, dict(text="“Which is the [[best part.]]”", tag=True, size=84), dict(zoom=1.1)),
        ("sfx", "whoosh", -0.08, 0.5), ("vo", "t3", 0.12),
        ("card", 2.0, [(0.1, "No upfront costs.", 104, 900), (0.95, "No [[hidden fees.]]", 104, 1050)]),
        ("live", "recommend", 0.0),
        ("cam", 29.98, 2.77, dict(text="“It’s completely free, and\nI [[really recommend it.]]”", tag=True), dict(zoom=1.0)),
        ("vo", "t4", 0.2), ("end",),
    ],
    # all three parts as one continuous video, in the order Matthew says things, with a single end card
    "full": [
        ("live", "everything", 0.0),
        ("cam", 8.72, 1.02, dict(text="“I use it for [[everything.]]”", tag=True, size=84), dict(zoom=1.0)),
        ("live", "intro", 0.0),
        ("cam", 1.48, 1.97, dict(text="“This is Matthew with\n[[Matthew’s Mobile Details.]]”"), dict(zoom=1.1)),
        ("live", "features", 0.0),
        ("sfx", "tick", 0.0, 0.5), ("phone", BOOK, 10.7, 1.14, "Bookings."),
        ("sfx", "tick", 0.0, 0.5), ("phone", BOOK, 13.4, 1.12, "Invoices."),
        ("sfx", "pop", 0.0, 0.45), ("phone", STORE, 10.1, 1.88, "Storefront."),
        ("cam", 14.19, 1.73, dict(text="“…on my own\n[[personalized packages.]]”", tag=True), dict(zoom=1.0)),
        ("live", "extra", 0.0),
        ("cam", 17.57, 1.93, dict(text="“I can also pick up\n[[additional work]]…”", tag=True, size=84), dict(zoom=1.1)),
        ("cam", 19.50, 2.35, dict(text="“…to make that [[extra money]]\nwhenever I need it most.”", tag=True), dict(zoom=1.0)),
        ("live", "accept", 0.0),
        ("cam", 21.88, 2.52, dict(text="“I’m able to either\n[[accept or deny]] them…”", tag=True), dict(zoom=1.1)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 24.40, 0.80, dict(text="[[Pricing.]]", size=160, y=1180), dict(zoom=1.0)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 25.20, 0.60, dict(text="[[Location.]]", size=160, y=1180), dict(zoom=1.12)),
        ("sfx", "pop", 0.04, 0.45), ("cam", 25.80, 0.65, dict(text="[[Distance.]]", size=160, y=1180), dict(zoom=1.0)),
        ("live", "free", 0.0),
        ("cam", 26.95, 1.20, dict(text="“It’s also\n[[completely free.]]”", tag=True, size=92), dict(zoom=1.1)),
        ("cam", 28.15, 0.90, dict(text="“Which is the [[best part.]]”", tag=True, size=84), dict(zoom=1.0)),
        ("live", "recommend_short", 0.0),
        ("cam", 31.52, 1.22, dict(text="“I [[really recommend it.]]”", tag=True, size=92), dict(zoom=1.1)),
        ("vo", "t4", 0.25), ("end",),
    ],
}
# per-episode overrides: the full cut has its own 24.5 s music track and a longer end card so the track's final hit lands on it
CONFIG = {"full": dict(music=os.path.join(HERE, "audio/music_full.mp3"), music_end=24.5, end=3.45)}


def build(name, shots):
    wd = os.path.join(WORK, name); os.makedirs(wd, exist_ok=True)
    mask = os.path.join(wd, "mask.png"); b.phone_mask(mask)
    body = sum(s[2] for s in shots if s[0] == "cam") + sum(s[3] for s in shots if s[0] == "phone") + sum(s[1] for s in shots if s[0] == "card")
    cfg = CONFIG.get(name, {}); music = cfg.get("music", MUSIC); end_d = cfg.get("end", END)
    start = max(0.0, round(cfg.get("music_end", MUSIC_END) - body - end_d, 2))     # cut the music so its own final hit lands on the end card
    files, t, voice, sfx = [], 0.0, [], [("whoosh", body - 0.08, 0.55), ("impact", body, 0.7)]
    for i, s in enumerate(shots):
        kind = s[0]
        if kind in ("live", "vo"):
            voice.append((os.path.join(A, kind, s[1] + ".wav"), t + s[2])); continue
        if kind == "sfx":
            sfx.append((s[1], max(0, t + s[2]), s[3])); continue
        out = os.path.join(wd, f"{i:02d}.mp4")
        if kind == "cam":
            _, ss, d, cap, opt = s; png = os.path.join(wd, f"cap{i:02d}.png"); cap_png(png, **cap); seg_cam(out, ss, d, png, **opt)
        elif kind == "phone":
            _, src, ss, d, head = s; bg = os.path.join(wd, f"bg{i:02d}.png"); phone_bg(bg, head); b.seg_phone(out, src, ss, d, bg, mask)
        elif kind == "card":
            _, d, items = s; card_frames(out, d, items)
        elif kind == "end":
            d = end_d; b.seg_dos_end(out, d)
        t += d; files.append(out)
    dur = t
    lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    video = os.path.join(wd, "video.mp4"); b.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    # audio: music ducks under voice and effects; effects duck under voice; two-pass loudness to -14 LUFS
    args = ["-i", video, "-i", music]
    fc = f"[1:a]atrim={start}:{start + dur + 0.2},asetpts=PTS-STARTPTS,volume=0.62,afade=t=in:d=0.04,apad=whole_dur={dur}[bed];"
    i, lab = 2, ""
    for nm, at, g in sfx:
        args += ["-i", os.path.join(SFX, nm + ".wav")]; ms = int(at * 1000)
        fc += f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}];"; lab += f"[s{i}]"; i += 1
    fc += f"{lab}amix=inputs={len(sfx)}:normalize=0:duration=longest,apad=whole_dur={dur},volume=1.3,asplit[sfx][sc];"
    vl = ""
    for p, at in voice:
        args += ["-i", p]; ms = int(at * 1000)
        fc += f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[v{i}];"; vl += f"[v{i}]"; i += 1
    fc += (f"{vl}amix=inputs={len(voice)}:normalize=0:duration=longest,apad=whole_dur={dur},highpass=f=80,"
           "acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=2.2,asplit=3[vo][vsc][vsc2];"
           "[sfx][vsc2]sidechaincompress=threshold=0.03:ratio=4:attack=5:release=160[sfxd];"
           "[bed][sc]sidechaincompress=threshold=0.03:ratio=4:attack=4:release=200[b1];"
           "[b1][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=10:release=250[b2];"
           "[b2][sfxd][vo]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8,aresample=44100[a]")
    wav = os.path.join(wd, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[a]", "-t", str(dur), wav], check=True)
    rep = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(json.loads(re.search(r"\{[^{}]*\}", rep, re.S).group(0))["input_i"]); gain = max(-6.0, min(8.0, -14.0 - lufs))
    final = os.path.join(DIST, f"detaileros-matthew-{name}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", final], check=True)
    print(f"{name}: {dur:.2f}s, end card {end_d}s, music from {start}, voice {[(os.path.basename(p)[:-4], round(x, 2)) for p, x in voice]}, {lufs:.1f} LUFS {gain:+.1f} dB")


if __name__ == "__main__":
    for name, shots in EPISODES.items():
        if not ONLY or name in ONLY:
            build(name, shots)
