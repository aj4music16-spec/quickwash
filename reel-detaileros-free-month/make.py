"""DetailerOS — "Don't pay for detailing software." (first month free, 21 s)

The offer is the subject: sign up now and the first month is free. The hook tells a detailer not to pay; the
body runs through what they would not be paying for (storefront, online booking, quotes, invoices), each
stamped $0; "Not this month." turns it; the offer lands on the drop.
The hook was written with the video-hooks skill (see README.md).

usage: python3 make.py <footage_dir> <work_dir> <out.mp4>
  <footage_dir>  tim/ (5/1 Content Day, one shot), dos/ (booking.mp4, storefront.mp4), cs/index.txt
Reuses the helpers of ../reel-detaileros-first-100/make.py (and, through it, the packages reel and
../reels-night/build.py) and the client's own DetailerOS stills in ../reel-detaileros/assets/layers.

The bed is 120 BPM. Its bars are stretched to exactly 2 s, so every section change is on a downbeat; the
"Not this month." bar is the same music filtered down to a murmur, then silence, then the track's own
re-entry is the drop at 12 s (the narrator's "Sign up for" is the pickup into it) and its final hit is at 20 s.
All type and graphics are one overlay timeline (overlay_at) drawn over the whole cut.
"""
import importlib.util, json, math, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT, WORK, OUT = sys.argv[1:4]
_spec = importlib.util.spec_from_file_location("first100", os.path.join(HERE, "../reel-detaileros-first-100/make.py"))
f1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(f1)        # shared helpers (reads the same argv)
from PIL import Image, ImageDraw, ImageFilter                                    # noqa: E402

pk = f1.pk; b = pk.b
A = os.path.join(HERE, "audio")
W, H, FPS = pk.W, pk.H, pk.FPS
NAVY, ORANGE, WHITE, INK, GREY = pk.NAVY, pk.ORANGE, pk.WHITE, pk.INK, pk.GREY
font, tw, text_img, shadowed, tag_img, put, slam, flash, plate = pk.font, pk.tw, pk.text_img, pk.shadowed, pk.tag_img, pk.put, pk.slam, pk.flash, pk.plate
pr, out3, back, T = pk.pr, pk.out3, pk.back, pk.T
pop, rise, ripple, put_head = f1.pop, f1.rise, f1.ripple, f1.put_head

# ---------- the timeline (seconds) ----------
T_B = [2.0, 4.0, 6.0, 8.0]                       # the four "Not for …" bars
T_PAYSHOT, T_PAIDSHOT = 5.0, 9.0                 # the second shot inside bars 2 and 4
T_NOT, T_OFFER, T_END, DUR = 10.0, 12.0, 16.0, 20.8
STAMP = 1.25                                     # the $0 sticker lands this long into each bar, just after the line
# moments that sit on the narrator's words
T_THIS = 10.23                                   # "NOT this month."
T_NOW, T_FIRST, T_FREE = 12.9, 13.44, 14.0       # "…DetailerOS NOW, and your FIRST month is FREE."
T_ZERO = 15.0
T_SEARCH, T_START = 16.6, 18.76                  # "SEARCH DetailerOS in the App Store, and START your free month."
T_LAST = 20.0                                    # the track's final hit
HEADS = [["Not for", "[[your storefront.]]"], ["Not for", "[[online booking.]]"], ["Not for", "[[quotes.]]"], ["Not for", "[[invoices.]]"]]
PKG_ROW = (540, 1042)                            # the package that gets tapped in the storefront recording, in frame pixels
PAY_BTN = (b.PH_X + 331, b.PH_Y + 708)           # the Apple Pay button in the checkout recording
STICK = (892, 480)                               # where the $0 sticker lands: the phone's top right corner
CARD_Y = 412                                     # top of the proposal card


# ---------- graphics ----------
def burst(text="$0", r=118, pts=18, rot=-12):
    """A price sticker: an orange starburst with the price in white."""
    s = 3; n = (r * 2 + 90) * s; c = n / 2; R = r * s
    poly = [(c + (R if k % 2 == 0 else R * 0.87) * math.cos(math.pi * k / pts), c + (R if k % 2 == 0 else R * 0.87) * math.sin(math.pi * k / pts))
            for k in range(pts * 2)]
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x, y + 9 * s) for x, y in poly], fill=(0, 0, 20, 190))
    im = sh.filter(ImageFilter.GaussianBlur(9 * s)); d = ImageDraw.Draw(im)
    d.polygon(poly, fill=ORANGE + (255,))
    d.ellipse((c - R * 0.76, c - R * 0.76, c + R * 0.76, c + R * 0.76), outline=WHITE + (255,), width=4 * s)
    size = int(r * 0.80) * s; f = font(size)
    d.text((c - tw(text, f) / 2 - 2 * s, c - size * 0.74), text, font=f, fill=WHITE + (255,))
    return im.resize((n // s, n // s), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC)


def cal_tile(w=310, h=330):
    """A calendar page: MONTH 1."""
    im, m = shadowed(w, h, 46, blur=22, drop=14, dark=170); d = ImageDraw.Draw(im)
    band = Image.new("RGBA", (w, 100), ORANGE + (255,)); mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 46, fill=255)
    im.paste(band, (m, m), mask.crop((0, 0, w, 100)))
    f = font(48); d.text((m + (w - tw("MONTH", f)) / 2, m + 50 - 48 * 0.74), "MONTH", font=f, fill=WHITE + (255,))
    f = font(200); d.text((m + (w - tw("1", f)) / 2 - 4, m + 100 + (h - 100) / 2 - 200 * 0.74), "1", font=f, fill=NAVY + (255,))
    return im


L = {}


def layers():
    L["hook"] = text_img(["Don't pay for", "[[detailing software.]]"], 104, stroke=9)
    L["zero"], L["zero_big"] = burst(), burst(r=150, rot=10)
    L["proposal"] = f1.proposal_card()
    L["pay"] = f1.pay_cards()
    L["tile"] = cal_tile()
    L["notthis"] = text_img(["Not", "[[this month.]]"], 170, max_w=980)
    L["logo_big"], L["logo_end"] = pk.logo_img(1.25), pk.logo_img(1.15)
    L["signup"] = text_img(["Sign up now."], 122)
    L["first"] = text_img(["First month"], 132)
    L["free"] = text_img(["[[FREE]]"], 380, max_w=960, stroke=12)
    L["e_line"] = text_img(["First month [[free.]]"], 112, max_w=980)
    L["e_search"] = text_img(["Search [[Detailer-OS]]", "in the App Store"], 74)
    L["btn"] = f1.cta_btn("Start your free month", 64)


_rng = random.Random(11)
PARTS = [(_rng.uniform(0, 2 * math.pi), _rng.uniform(420, 980), _rng.choice([ORANGE, WHITE, (255, 196, 128)]), _rng.uniform(9, 21), _rng.uniform(0, 0.07))
         for _ in range(54)]


def confetti(fr, cx, cy, t, t0, life=1.0):
    """A burst of dots thrown out from (cx, cy) that fall and fade. Drawn on its own layer, then composited."""
    u = t - t0
    if not 0 < u < life:
        return
    ly = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ly)
    for ang, dist, col, sz, dl in PARTS:
        p = (u - dl) / (life - dl)
        if p <= 0:
            continue
        q = out3(min(1.0, p * 1.25)); x = cx + math.cos(ang) * dist * q; y = cy + math.sin(ang) * dist * q * 0.85 + 300 * p * p
        r = sz * (1 - 0.35 * p); d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * (1 - p) ** 0.6),))
    fr.alpha_composite(ly)


def overlay_at(t):
    """Everything drawn over (or instead of) the footage and the phone shots. Returns RGBA."""
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T_B[0]:                                           # the hook
        put(fr, L["hook"], W / 2, 1335, slam(pr(t, -0.08, 0.2)))
    elif t < T_NOT:                                          # what you would not be paying for
        k = min(3, int((t - T_B[0]) // 2)); t0 = T_B[k]
        if k == 0:                                           # storefront (a phone shot; the headline is in its plate)
            ripple(fr, *PKG_ROW, t, t0 + 0.2)
        elif k == 1:                                         # a date is picked, then Apple Pay
            ripple(fr, *PAY_BTN, t, T_PAYSHOT + 0.5)
        elif k == 2:                                         # the quote
            fr = plate(); put_head(fr, HEADS[k]); c = L["proposal"]; p = pr(t, t0, 0.2)
            put(fr, c, W / 2, CARD_Y - 40 + c.height / 2 + 70 * (1 - out3(p)), 1.0, min(1, p * 2.5))
            ripple(fr, W / 2 - (c.width - 80) / 2 + 10 + 561, CARD_Y + 10 + 949, t, t0 + 1.0)
        elif t >= T_PAIDSHOT:                                # the invoice (a phone shot), then it is paid
            fr = plate(); put_head(fr, HEADS[k]); v1, v2, v3 = L["pay"]; p = pr(t, T_PAIDSHOT, 0.18)
            s = slam(p, 1.4) * (1 + 0.07 * (1 - pr(t, T_PAIDSHOT + 0.5, 0.3)) if t >= T_PAIDSHOT + 0.5 else 1.0)
            put(fr, v2, W / 2, 1040, s, min(1, p * 3)); put(fr, v3, W / 2, 1040, s, pr(t, T_PAIDSHOT + 0.5, 0.12))
        pop(fr, L["zero"], *STICK, t, t0 + STAMP, 2.6, 0.15)
        flash(fr, 0.6 * (1 - (t - t0) / 0.1))
    elif t < T_OFFER:                                        # the turn
        fr = plate(); p = pr(t, T_NOT, 0.2)
        put(fr, L["tile"], W / 2, 640, slam(p, 1.6), min(1, p * 3))
        pop(fr, L["notthis"], W / 2, 1090, t, T_THIS, 1.3, 0.16)
        flash(fr, 0.7 * (1 - (t - T_NOT) / 0.1))
    elif t < T_END:                                          # the offer, on the drop
        u = t - T_OFFER; fr = plate()
        lp = pr(u, 0.0, 0.26); put(fr, L["logo_big"], W / 2, 400, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1.0, min(1, lp * 3))
        pop(fr, L["signup"], W / 2, 622, t, T_NOW, 1.3, 0.16)
        pop(fr, L["first"], W / 2, 858, t, T_FIRST, 1.3, 0.16)
        if t >= T_FREE:
            p = pr(t, T_FREE, 0.18); put(fr, L["free"], W / 2, 1130, slam(p, 2.2) * (1 + 0.012 * (t - T_FREE)), min(1, p * 3))
            confetti(fr, W / 2, 1130, t, T_FREE)
            flash(fr, 0.85 * (1 - (t - T_FREE) / 0.14))
        pop(fr, L["zero_big"], 868, 1408, t, T_ZERO, 2.6, 0.15)
        flash(fr, 1 - u / 0.12)
    else:                                                    # the end card
        u = t - T_END; fr = plate()
        lp = pr(u, 0.03, 0.3); put(fr, L["logo_end"], W / 2, 590, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1.0, min(1, lp * 3))
        rise(fr, L["e_line"], W / 2, 825, u, 0.25, 50)
        rise(fr, L["e_search"], W / 2, 1090, t, T_SEARCH, 40)
        if t >= T_START - 0.04:
            p = pr(t, T_START - 0.04, 0.2); last = 0.09 * (1 - pr(t, T_LAST, 0.5)) if t >= T_LAST else 0
            pulse = 1 + 0.022 * math.sin(max(0, t - T_START - 0.2) * 5.0) + last
            put(fr, L["btn"], W / 2, 1385, slam(p, 1.35) * (pulse if p >= 1 else 1), min(1, p * 3))
        if t >= T_LAST:
            flash(fr, 0.45 * (1 - (t - T_LAST) / 0.16))
        flash(fr, 1 - u / 0.13)
    return fr


# ---------- the cut ----------
# (kind, start time, ...): "clip" src, source time, opts · "phone" src, source time, headline, opts · "blank" (the overlay draws it all)
SHOTS = [("clip", 0.0, T(1), 1.05, dict(zoom=1.85, ax=0.56, ay=0.24, grade=",eq=brightness=0.07:contrast=1.14:saturation=1.22")),  # in the van, laughing
         ("phone", T_B[0], pk.STORE, 20.55, HEADS[0], {}),                                   # a package is tapped and opens
         ("phone", T_B[1], pk.STORE, 52.85, HEADS[1], {}),                                   # a date is picked
         ("phone", T_PAYSHOT, pk.STORE, 61.2, HEADS[1], dict(blurs=pk.ADDR_BLUR)),           # checkout, Apple Pay (address blurred)
         ("blank", T_B[2]),                                                                  # the proposal card
         ("phone", T_B[3], pk.BOOK, 14.0, HEADS[3], {}),                                     # the invoice-link checkout
         ("blank", T_PAIDSHOT)]                                                              # paid, the turn, the offer, the end card
# narrator: (file, time the clip starts); each clip's speech begins 0.02 s in
VO = [("h1", 0.0), ("n1", T_B[0] + 0.04), ("n2", T_B[1] + 0.04), ("n3", T_B[2] + 0.04), ("n4", T_B[3] + 0.04), ("t1", T_THIS - 0.02),
      ("o1", 11.70), ("e1", T_SEARCH - 0.02)]
# effects: (name, time, gain[, pitch]) — the stamps land in the gaps between the lines
SFX = [("whoosh", T_B[0] - 0.08, 0.4), ("tap", T_B[0] + 0.2, 0.4), ("stamp", T_B[0] + STAMP, 0.65),
       ("tick", T_B[1], 0.4), ("tick", T_PAYSHOT, 0.4, 1.12), ("stamp", T_B[1] + STAMP, 0.65), ("tap", T_PAYSHOT + 0.5, 0.45),
       ("whoosh", T_B[2] - 0.08, 0.4), ("tap", T_B[2] + 1.0, 0.45), ("stamp", T_B[2] + STAMP, 0.65),
       ("tick", T_B[3], 0.4), ("tick", T_PAIDSHOT, 0.4, 1.12), ("stamp", T_B[3] + STAMP, 0.65), ("kaching", T_PAIDSHOT + 0.5, 0.4),
       ("impact", T_NOT, 0.5),
       ("impact", T_FREE, 0.3), ("ding", T_FREE + 0.3, 0.4), ("stamp", T_ZERO, 0.7),
       ("whoosh", T_END - 0.08, 0.45), ("impact", T_END, 0.35)]
# the bed: (track time of the opening downbeat, track time of the re-entry used as the drop), and the stretch
# that makes its 2.005 s bars exactly 2 s
MUSIC_A, MUSIC_B, TEMPO = 1.020, 25.076, 1.0025
SFX_DIRS = (os.path.join(A, "sfx"), pk.CRAFT_SFX, pk.OLD_SFX)

if __name__ == "__main__":
    starts = [s[1] for s in SHOTS] + [DUR]
    mask = os.path.join(WORK, "mask.png"); b.phone_mask(mask)
    parts = []
    for i, s in enumerate(SHOTS):
        kind, t0 = s[0], s[1]; d = starts[i + 1] - t0; out = os.path.join(WORK, f"{i:02d}.mp4")
        if kind == "clip":
            f1.seg_clip(out, s[2], s[3], d, **s[4])
        elif kind == "phone":
            bg = os.path.join(WORK, f"bg{i:02d}.png"); f1.phone_bg(bg, s[4]); b.seg_phone(out, s[2], s[3], d, bg, mask, **s[5])
        else:
            pk.seg_blank(out, d)
        parts.append(out)
    raw = os.path.join(WORK, "raw.mp4"); lst = raw + ".txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in parts))
    b.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw])

    layers(); od = os.path.join(WORK, "ov"); os.makedirs(od, exist_ok=True); n = round(DUR * FPS)
    for k in range(n):
        overlay_at(k / FPS).save(os.path.join(od, f"f{k:04d}.png"), compress_level=1)
    video = os.path.join(WORK, "video.mp4")
    b.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-framerate", "30", "-i", os.path.join(od, "f%04d.png"),
           "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", *b.ENC, "-frames:v", str(n), video])
    print(f"cut {len(SHOTS)} shots, {DUR:.2f}s")

    # ---------- audio ----------
    # the bed in two pieces. A: the opening up to the drop; inside the "Not this month." bar it crossfades to a
    # low-passed, quieter copy of itself and then cuts to silence. B: the track's own re-entry, which runs to its final hit.
    args = ["-i", video, "-i", os.path.join(A, "music.mp3")]
    fc = (f"[1:a]asplit=2[ma][mb];"
          f"[ma]atrim={MUSIC_A}:{MUSIC_A + (T_OFFER + 0.2) * TEMPO:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO},asplit=2[dry][wet];"
          f"[dry]volume='clip(({T_NOT + 0.30}-t)/0.15,0,1)':eval=frame[dry2];"
          f"[wet]lowpass=f=600,lowpass=f=600,volume='0.3*clip((t-{T_NOT + 0.15})/0.15,0,1)*clip(({T_OFFER - 0.14}-t)/0.04,0,1)':eval=frame[wet2];"
          f"[dry2][wet2]amix=inputs=2:normalize=0:duration=longest,atrim=0:{T_OFFER},asetpts=PTS-STARTPTS[A];"
          f"[mb]atrim={MUSIC_B}:{MUSIC_B + (DUR - T_OFFER + 0.3) * TEMPO:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO}[B];"
          f"[A][B]concat=n=2:v=0:a=1,afade=t=in:d=0.01,afade=t=out:st={DUR - 0.45}:d=0.45,volume=0.62,apad=whole_dur={DUR}[bed];")
    i, lab = 2, ""
    for e in SFX:
        name, at, gain = e[:3]; rate = e[3] if len(e) > 3 else 1.0
        p = next(q for q in (os.path.join(d, name + ".wav") for d in SFX_DIRS) if os.path.exists(q))
        args += ["-i", p]; ms = int(max(0, at) * 1000)
        pitch = f"asetrate={int(44100 * rate)},aresample=44100," if rate != 1.0 else ""
        fc += f"[{i}:a]{pitch}aformat=sample_rates=44100:channel_layouts=stereo,volume={gain},adelay={ms}|{ms}[s{i}];"; lab += f"[s{i}]"; i += 1
    fc += f"{lab}amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=1.3,asplit[sfx][sc];"
    vl = ""
    for name, at in VO:
        args += ["-i", os.path.join(A, "vo", name + ".wav")]; ms = int(at * 1000)
        fc += f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[v{i}];"; vl += f"[v{i}]"; i += 1
    fc += (f"{vl}amix=inputs={len(VO)}:normalize=0:duration=longest,apad=whole_dur={DUR},highpass=f=80,"
           "acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=2.2,asplit=3[vo][vsc0][vsc2];"
           # the voice ducks the bed, except through the pickup into the drop, so the drop lands at full level
           f"[vsc0]volume='1-between(t,{T_OFFER - 0.5},{T_OFFER + 0.10})':eval=frame[vsc];"
           "[sfx][vsc2]sidechaincompress=threshold=0.03:ratio=4:attack=5:release=160[sfxd];"
           "[bed][sc]sidechaincompress=threshold=0.03:ratio=4:attack=4:release=200[b1];"
           "[b1][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=10:release=250[b2];"
           "[b2][sfxd][vo]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8,aresample=44100[a]")
    # two-pass loudness: mix to a WAV, measure it, then apply one fixed gain so the whole reel sits at -14 LUFS
    wav = os.path.join(WORK, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[a]", "-t", str(DUR), wav], check=True)
    rep = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(json.loads(re.search(r"\{[^{}]*\}", rep, re.S).group(0))["input_i"]); gain = max(-6.0, min(8.0, -14.0 - lufs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.78:level=disabled",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", OUT], check=True)
    print(f"mixed {OUT} (measured {lufs:.1f} LUFS, gain {gain:+.1f} dB)")
