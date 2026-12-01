"""DetailerOS — "You got into detailing for this." (director's cut style, ~18 s)

Hook on the craft, hard cut to the busywork ("Not this."), then real detailers explain DetailerOS in their
own words over the real app, ending on the brand end card.

usage: python3 make.py <footage_dir> <work_dir> <out.mp4>
  <footage_dir>  tim/ (5/1 Content Day), dos/ (jp.mp4, matthew.mp4, booking.mp4, storefront.mp4), cs/index.txt
Reuses helpers from ../reels-night/build.py. Voice and effect cues are markers inside SHOTS.
"""
import math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT, WORK, OUT = sys.argv[1:4]
sys.argv = [sys.argv[0], FOOT, WORK]
sys.path.insert(0, os.path.join(HERE, "../reels-night"))
import build as b                                              # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont      # noqa: E402

os.makedirs(WORK, exist_ok=True)
A = os.path.join(HERE, "audio")
OLD_SFX = os.path.join(HERE, "../reel-detaileros/assets/audio")
LAYERS = os.path.join(HERE, "../reel-detaileros/assets/layers")
P800 = os.path.join(HERE, "fonts/poppins-latin-800-normal.woff")
W, H = 1080, 1920
NAVY, ORANGE, WHITE = (13, 20, 64), (255, 110, 14), (255, 255, 255)
T = b.T
DOS = lambda n: os.path.join(FOOT, "dos", n + ".mp4")
back = lambda p, s=1.8: 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
pr = lambda t, t0, d: min(1, max(0, (t - t0) / d))


# ---------- graphics ----------
def font(size):
    return ImageFont.truetype(P800, size)


def text_img(lines, size, fill=WHITE, max_w=980, stroke=0, stroke_fill=(0, 0, 0), shadow=True):
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 36 and max(d0.textlength(ln, font=font(size)) for ln in lines) > max_w:
        size -= 4
    f = font(size); lh = int(size * 1.18); pad = 40
    w = int(max(d0.textlength(ln, font=f) for ln in lines)) + pad * 2; h = lh * len(lines) + pad * 2

    def draw(col, dy=0):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            d.text(((w - d0.textlength(ln, font=f)) / 2, pad + i * lh + dy), ln, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)
        return im
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        out = Image.alpha_composite(out, draw((0, 0, 0, 215), 4).filter(ImageFilter.GaussianBlur(10)))
        out = Image.alpha_composite(out, draw((0, 0, 0, 200), 2).filter(ImageFilter.GaussianBlur(2)))
    return Image.alpha_composite(out, draw(fill + (255,)))


def tag_img(text):
    """Small white name tag for the speaker's business."""
    f = font(38); d0 = ImageDraw.Draw(Image.new("RGB", (8, 8))); tw = int(d0.textlength(text, font=f))
    w, h = tw + 96, 76; im = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 14, 10 + w, 14 + h), 38, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 6, 10 + w, 6 + h), 38, fill=(255, 255, 255, 250))
    d.ellipse((34, 6 + h / 2 - 9, 52, 6 + h / 2 + 9), fill=ORANGE + (255,)); d.text((68, 6 + 12), text, font=f, fill=NAVY + (255,))
    return im


def cap_png(path, text=None, tag=None, y=1240, size=72):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if tag:
        tl = tag_img(tag); img.alpha_composite(tl, ((W - tl.width) // 2, y - tl.height - 4))
    if text:
        tx = text_img(text.split("\n"), size); img.alpha_composite(tx, ((W - tx.width) // 2, y - 30))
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
    else:                                   # partly off-frame
        frame.paste(l, (x, y), l)


def plate():
    return Image.open(os.path.join(LAYERS, "s5_plate.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)


# ---------- segment builders ----------
def seg_clip(out, src, ss, d, cap=None, zoom=1.0, ax=0.5, ay=0.5, grade="", push=0.0):
    """push: extra scale reached by the end of the shot (0.08 = an 8% push-in), for energy on very short shots."""
    zw, zh = int(W * zoom / 2) * 2, int(H * zoom / 2) * 2
    vf = ((b.HLG if b.is_hlg(src) else "format=yuv420p") + f",scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={zw}:{zh},crop={W}:{H}:{int((zw-W)*ax)}:{int((zh-H)*ay)},fps=30" + grade)
    if push:
        z = f"(1+{push}*t/{d})"; vf += f",scale=eval=frame:w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':flags=bilinear,crop={W}:{H}"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d + 0.2), "-i", src]; fc = f"[0:v:0]{vf}[v0]"; last = "v0"
    if cap and os.path.isdir(cap):          # animated overlay: a PNG sequence
        cmd += ["-framerate", "30", "-i", os.path.join(cap, "f%04d.png")]; fc += ";[v0][1:v]overlay=0:0[v1]"; last = "v1"
    elif cap:
        cmd += ["-loop", "1", "-t", str(d), "-i", cap]; fc += ";[v0][1:v]overlay=0:0[v1]"; last = "v1"
    b.run(cmd + ["-filter_complex", fc + f";[{last}]format=yuv420p[v]", "-map", "[v]", *b.ENC, "-t", str(d), out])


def chaos_frames(fd, d, k=1.0, big_at=0.14):
    """The busywork: DMs, missed calls, an unpaid invoice and a double booking piling up, with 'Not this.' on top."""
    os.makedirs(fd, exist_ok=True); f1, f2 = font(50), font(44)
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))

    def bubble(text):
        w = int(d0.textlength(text, font=f1)) + 84; im = Image.new("RGBA", (w, 124), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, w - 1, 118), 58, fill=(48, 52, 70, 250)); dd.text((42, 24), text, font=f1, fill=WHITE + (255,)); return im

    def badge(text):
        w = int(d0.textlength(text, font=f2)) + 70; im = Image.new("RGBA", (w, 96), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, w - 1, 90), 45, fill=(232, 56, 48, 255)); dd.text((35, 16), text, font=f2, fill=WHITE + (255,)); return im

    def sticky(l1, l2):
        im = Image.new("RGBA", (440, 230), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rectangle((0, 0, 439, 229), fill=(255, 221, 87, 255)); dd.text((30, 34), l1, font=f2, fill=(40, 34, 10, 255)); dd.text((30, 110), l2, font=font(66), fill=(214, 40, 30, 255)); return im

    def chip(l1, l2):
        w = 520; im = Image.new("RGBA", (w, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, w - 1, 164), 26, fill=(255, 255, 255, 250)); dd.rounded_rectangle((0, 0, 16, 164), 8, fill=(232, 56, 48, 255))
        dd.text((40, 22), l1, font=f2, fill=(214, 40, 30, 255)); dd.text((40, 88), l2, font=font(40), fill=(70, 76, 100, 255)); return im
    # (spawn time, layer, centre x, centre y, rotation)
    els = [(0.00, bubble("u free saturday??"), 330, 520, -3), (0.12, badge("3 missed calls"), 800, 390, 4),
           (0.24, bubble("how much for an SUV"), 720, 700, 2), (0.38, sticky("INVOICE #12", "UNPAID"), 300, 1160, -7),
           (0.52, bubble("can I pay u next week?"), 400, 1400, 3), (0.66, chip("DOUBLE BOOKED", "Thursday · 9:00 AM"), 760, 1250, 5),
           (0.80, bubble("what's ur address again"), 690, 1560, -2), (0.95, badge("47 unread"), 250, 340, -5),
           (1.10, bubble("did u get my payment?"), 380, 800, 4), (1.28, bubble("wya??"), 840, 1010, -6)]
    els = [(t0 * k, im.rotate(rot, expand=True, resample=Image.BICUBIC), cx, cy) for t0, im, cx, cy, rot in els]   # k < 1 = faster pile-up
    big = text_img(["Not this."], 210, stroke=10, stroke_fill=(10, 10, 20))
    for n in range(int(round(d * 30))):
        t = n / 30; fr = Image.new("RGBA", (W, H), (150, 10, 10, int(60 * t / d)))
        amp = 3 + 10 * t / d; dx, dy = amp * math.sin(t * 71), amp * math.cos(t * 53)
        for t0, im, cx, cy in els:
            if t >= t0:
                p = pr(t, t0, 0.13); put(fr, im, cx + dx, cy + dy, 0.5 + 0.5 * back(p), min(1, p * 3))
        p = pr(t, big_at, 0.17)                      # "Not this." slams in with the narrator
        if p > 0:
            put(fr, big, W / 2, 930, 1.7 - 0.7 * back(p, 2.0) if p < 1 else 1.0, min(1, p * 3))
        if t > d - 0.07:
            fr = Image.alpha_composite(fr, Image.new("RGBA", (W, H), (255, 255, 255, int(255 * pr(t, d - 0.07, 0.07)))))
        fr.save(os.path.join(fd, f"f{n:04d}.png"), compress_level=1)


def seg_sting(out, d):
    """DetailerOS wordmark slams in on the brand blue: 'handles the rest.'"""
    fd = out + "_frames"; os.makedirs(fd, exist_ok=True); bg = plate().convert("RGBA")
    logo = Image.open(os.path.join(LAYERS, "s5_logo.png")).convert("RGBA")
    r = logo.getchannel("R"); logo.putalpha(r.point(lambda v: max(0, min(255, int((v - 60) * 255 / 110)))))   # keep white/orange letters only
    logo = logo.resize((int(logo.width * 1.3), int(logo.height * 1.3)), Image.LANCZOS)
    txt = text_img(["handles the rest."], 96)
    for n in range(int(round(d * 30))):
        t = n / 30; fr = bg.copy()
        lp = pr(t, 0.03, 0.3); put(fr, logo, W / 2, 800, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1 + 0.012 * (t - 0.33), min(1, lp * 3))
        tp = pr(t, 0.3, 0.22); put(fr, txt, W / 2, 985 + 50 * (1 - tp) ** 3, 1.0, min(1, tp * 2.5))
        if t < 0.13:
            fr = Image.alpha_composite(fr, Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - t / 0.13)))))
        fr.convert("RGB").save(os.path.join(fd, f"f{n:04d}.jpg"), quality=93)
    b.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(fd, "f%04d.jpg"), *b.ENC, "-t", str(d), out])


def phone_bg(path, head, head2=None):
    img = plate().convert("RGBA"); y = 150
    for ln, col in ((head, WHITE), (head2, ORANGE)):
        if ln:
            tx = text_img([ln], 124, fill=col, max_w=940); img.alpha_composite(tx, ((W - tx.width) // 2, y - 40)); y += 132
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((b.PH_X - 22, b.PH_Y + 12, b.PH_X + b.PH_W + 22, b.PH_Y + b.PH_H + 64), 96, fill=(0, 0, 20, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(36))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((b.PH_X - 23, b.PH_Y - 23, b.PH_X + b.PH_W + 23, b.PH_Y + b.PH_H + 23), 95, fill=(96, 118, 176, 255))
    d.rounded_rectangle((b.PH_X - 20, b.PH_Y - 20, b.PH_X + b.PH_W + 20, b.PH_Y + b.PH_H + 20), 92, fill=(18, 20, 28, 255))
    img.convert("RGB").save(path)


def seg_phone(out, src, ss, d, bg, mask, blurs=(), still=False):
    """Screen recording (or one frozen frame of it) inside a phone on the brand blue. blurs: boxes in phone pixels."""
    if still:
        png = out + ".still.png"; b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-frames:v", "1", png])
        pre = ["-loop", "1", "-t", str(d), "-i", png]
    else:
        pre = ["-ss", str(ss), "-t", str(d + 0.2), "-i", src]
    fc = (f"[0:v]fps=30,scale={b.PH_W}:{b.PH_H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={b.PH_W}:{b.PH_H}:0:0,format=rgba[s0];"); last = "s0"
    for k, (x, y, w, h) in enumerate(blurs):
        fc += f"[{last}]split[a{k}][b{k}];[b{k}]crop={w}:{h}:{x}:{y},gblur=sigma=20[c{k}];[a{k}][c{k}]overlay={x}:{y}[s{k+1}];"; last = f"s{k+1}"
    fc += f"[2:v]format=gray[m];[{last}][m]alphamerge[sm];[1:v][sm]overlay={b.PH_X}:{b.PH_Y},format=yuv420p[v]"
    b.run(["ffmpeg", "-v", "error", "-y", *pre, "-loop", "1", "-t", str(d), "-i", bg, "-loop", "1", "-t", str(d), "-i", mask,
           "-filter_complex", fc, "-map", "[v]", *b.ENC, "-t", str(d), out])


# ---------- the cut ----------
HOOK = dict(text="You got into detailing\nfor this.", y=1150, size=92)
MAT, JP = "Matthew's Mobile Details", "JP Auto Detailing"
JPB = dict(tag=JP, text="“DetailerOS will send me\nclients within my area.”")
# names, addresses and the signed-in staff name on the calendar screen (phone pixels)
CAL_BLUR = [(120, 163, 222, 40), (182, 802, 275, 42), (182, 870, 426, 42), (182, 942, 275, 42), (182, 1010, 426, 42), (182, 1202, 275, 46)]
SF_BLUR = [(28, 110, 300, 50)]      # "From <contact name>" banner iOS shows when a link is opened from Messages
SHOTS = [
    # hook — the craft
    ("sfx", "foam_short", 0.0, 0.4), ("vo", "n1f", 0.0),
    ("clip", T(22), 3.2, 0.3, HOOK, dict(push=0.08)), ("clip", T(15), 9.5, 0.3, HOOK, dict(push=0.08)),
    ("clip", T(85), 1.6, 0.3, HOOK, dict(zoom=1.14, ay=0.0, push=0.08)), ("clip", T(16), 0.9, 0.3, HOOK, dict(push=0.08)),
    ("clip", T(106), 0.6, 0.3, HOOK, dict(push=0.08)),
    # "Not this." — the busywork
    # scratch on the cut, "Not this." right after it, notification spam before and after the line (never on it)
    ("sfx", "scratch_short", -0.03, 0.6), ("vo", "n2", 0.28),
    ("sfx", "ding", 0.02, 0.4, 1.0), ("sfx", "ding", 0.15, 0.4, 1.15),
    ("sfx", "ding", 0.84, 0.45, 0.92), ("sfx", "buzz", 0.88, 0.55), ("sfx", "ding", 0.97, 0.45, 1.22), ("sfx", "ding", 1.1, 0.45, 1.3),
    ("chaos", T(2), 1.0, 1.3),
    # DetailerOS handles the rest
    ("sfx", "whoosh", -0.1, 0.6), ("sfx", "impact", 0.0, 0.85), ("vo", "n3f", 0.06),
    ("sting", 1.2),
    # real detailers, in their own words
    ("live", "m1", 0.0),
    ("clip", DOS("matthew"), 8.70, 1.05, dict(tag=MAT, text="“I use it for everything.”")),
    ("live", "jpa", 0.0),
    ("clip", DOS("jp"), 8.35, 0.8, dict(tag=JP, text="“I can schedule appointments…”")),
    ("sfx", "tick", 0.0, 0.5), ("phone", DOS("booking"), 0.7, 0.85, ("Scheduling.", None), dict(blurs=CAL_BLUR, still=True)),
    ("sfx", "tick", 0.0, 0.5), ("phone", DOS("booking"), 10.7, 0.8, ("Quotes.", None), {}),
    ("sfx", "tick", 0.0, 0.5), ("sfx", "kaching", 0.1, 0.22), ("phone", DOS("booking"), 13.4, 0.85, ("Invoices.", None), {}),
    ("sfx", "pop", 0.0, 0.45), ("phone", DOS("storefront"), 0.2, 0.55, ("Storefront.", None), dict(blurs=SF_BLUR)),
    ("phone", DOS("storefront"), 10.5, 0.7, ("Storefront.", None), {}),
    ("live", "jpb", 0.0),
    ("clip", T(41), 1.0, 0.9, JPB), ("clip", T(44), 0.6, 0.85, JPB), ("clip", T(81), 1.0, 0.9, JPB),
    ("live", "m2", 0.0),
    ("clip", DOS("matthew"), 26.95, 2.1, dict(tag=MAT, text="“It’s also completely free.\nWhich is the best part.”")),
    # end card
    ("sfx", "whoosh", -0.08, 0.55), ("sfx", "impact", 0.0, 0.7), ("vo", "n4", 0.14),
    ("end", 3.45),
]
MUSIC_BEAT_AT = 20.76      # where the beat section starts in audio/music.mp3 (a kick); its last hit then lands on the end card

mask = os.path.join(WORK, "mask.png"); b.phone_mask(mask)
files, t, vo, live, sfx, caps, sting_t, chaos_t = [], 0.0, [], [], [], {}, None, None
for i, s in enumerate(SHOTS):
    kind = s[0]
    if kind == "vo":
        vo.append((os.path.join(A, "vo", s[1] + ".wav"), t + s[2])); continue
    if kind == "live":
        live.append((os.path.join(A, "live", s[1] + ".wav"), t + s[2])); continue
    if kind == "sfx":
        sfx.append((s[1], max(0, t + s[2]), s[3], s[4] if len(s) > 4 else 1.0)); continue
    out = os.path.join(WORK, f"{i:02d}.mp4")
    if kind == "clip":
        src, ss, d, cap = s[1:5]; key = repr(cap)
        if key not in caps:
            caps[key] = os.path.join(WORK, f"cap{len(caps):02d}.png"); cap_png(caps[key], **cap)
        seg_clip(out, src, ss, d, caps[key], **(s[5] if len(s) > 5 else {}))
    elif kind == "chaos":
        _, src, ss, d = s; chaos_t = t; fd = os.path.join(WORK, f"chaos_{int(d*100)}b"); chaos_frames(fd, d, k=d / 2.0, big_at=0.27)
        seg_clip(out, src, ss, d, fd, grade=",eq=brightness=-0.2:saturation=0.45,gblur=sigma=4")
    elif kind == "sting":
        d = s[1]; sting_t = t; seg_sting(out, d)
    elif kind == "phone":
        _, src, ss, d, (h1, h2), opt = s; bg = os.path.join(WORK, f"bg_{h1.strip('.').replace(' ', '_')}.png")
        if not os.path.exists(bg):
            phone_bg(bg, h1, h2)
        seg_phone(out, src, ss, d, bg, mask, **opt)
    elif kind == "end":
        d = s[1]; b.seg_dos_end(out, d)
    t += d; files.append(out)
dur = t
lst = os.path.join(WORK, "list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
video = os.path.join(WORK, "video.mp4"); b.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])
print(f"cut {len(files)} shots, {dur:.2f}s; beat drops at {sting_t:.2f}")
print("vo", [(os.path.basename(p), round(x, 2)) for p, x in vo + live])

# ---------- audio ----------
# music: soft opening chord under the hook, silence for the record-scratch gag, then the beat from the sting to the end
beat_len = dur - sting_t
args = ["-i", video, "-i", os.path.join(A, "music.mp3"), "-i", os.path.join(A, "music.mp3")]
fc = (f"[1:a]atrim=0:{sting_t},asetpts=PTS-STARTPTS,volume=1.5,afade=t=out:st={chaos_t-0.04:.2f}:d=0.12[intro];"
      f"[2:a]atrim={MUSIC_BEAT_AT}:{MUSIC_BEAT_AT+beat_len+0.2},asetpts=PTS-STARTPTS,volume=0.62,afade=t=in:d=0.01[beat];"
      f"[intro][beat]concat=n=2:v=0:a=1,apad=whole_dur={dur}[bed];")
i, lab = 3, ""
for name, at, g, rate in sfx:
    p = os.path.join(A, "sfx", name + ".wav"); p = p if os.path.exists(p) else os.path.join(OLD_SFX, name + ".wav")
    args += ["-i", p]; ms = int(at * 1000)
    pitch = f"asetrate={int(44100*rate)},aresample=44100," if rate != 1.0 else ""
    fc += f"[{i}:a]{pitch}aformat=sample_rates=44100:channel_layouts=stereo,volume={g},adelay={ms}|{ms}[s{i}];"; lab += f"[s{i}]"; i += 1
fc += f"{lab}amix=inputs={len(sfx)}:normalize=0:duration=longest,apad=whole_dur={dur},volume=1.3,asplit[sfx][sc];"
vl = ""
for p, at in vo + live:
    args += ["-i", p]; ms = int(at * 1000)
    fc += f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[v{i}];"; vl += f"[v{i}]"; i += 1
fc += (f"{vl}amix=inputs={len(vo)+len(live)}:normalize=0:duration=longest,apad=whole_dur={dur},highpass=f=80,"
       "acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=2.2,asplit=3[vo][vsc][vsc2];"
       "[sfx][vsc2]sidechaincompress=threshold=0.03:ratio=4:attack=5:release=160[sfxd];"
       "[bed][sc]sidechaincompress=threshold=0.03:ratio=4:attack=4:release=200[b1];"
       "[b1][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=10:release=250[b2];"
       "[b2][sfxd][vo]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8,aresample=44100[a]")
# two-pass loudness: mix to a WAV, measure it, then apply one fixed gain so the whole reel sits at -14 LUFS
import json, re
wav = os.path.join(WORK, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[a]", "-t", str(dur), wav], check=True)
rep = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = float(json.loads(re.search(r"\{[^{}]*\}", rep, re.S).group(0))["input_i"]); gain = max(-6.0, min(8.0, -14.0 - lufs))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", OUT], check=True)
print(f"mixed {OUT} (measured {lufs:.1f} LUFS, gain {gain:+.1f} dB)")
