"""DetailerOS — "Detailer #101 pays double." (founding-price reel, 19.5 s, cut to the music's hits)

The offer: the first 100 detailers onboarded are grandfathered at $50 a month; everyone after pays $100.
Hook first (written with the video-hooks skill, see README.md), then what they'd be paying for (the app, four
real screens), the $50 for the first hundred, the $100 for everyone after, the push, and an offer end card.

usage: python3 make.py <footage_dir> <work_dir> <out.mp4>
  <footage_dir>  tim/ (5/1 Content Day), dos/ (booking.mp4, storefront.mp4), cs/index.txt
Reuses the drawing and segment helpers of ../reel-detaileros-packages/make.py (and, through it, ../reels-night/build.py).

The bed is 120 BPM with a hit after a short gap every 4 s; it is started 4.03 s in so those hits land on
2 s (the app), 6 s (the offer), 10 s (everyone after), 14 s (the push) and its final hit on 16 s (the end card).
All type and graphics are one overlay timeline (overlay_at) drawn over the whole cut.
"""
import importlib.util, json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT, WORK, OUT = sys.argv[1:4]
_spec = importlib.util.spec_from_file_location("pkgreel", os.path.join(HERE, "../reel-detaileros-packages/make.py"))
pk = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(pk)        # shared helpers (reads the same argv)
from PIL import Image, ImageDraw, ImageFilter                                    # noqa: E402

b = pk.b
A = os.path.join(HERE, "audio")
W, H, FPS = pk.W, pk.H, pk.FPS
NAVY, ORANGE, WHITE, INK, GREY = pk.NAVY, pk.ORANGE, pk.WHITE, pk.INK, pk.GREY
font, tw, text_img, shadowed, tag_img, put, slam, flash, plate = pk.font, pk.tw, pk.text_img, pk.shadowed, pk.tag_img, pk.put, pk.slam, pk.flash, pk.plate
pr, out3, back, T = pk.pr, pk.out3, pk.back, pk.T
P700 = pk.P700

# ---------- the timeline (seconds) ----------
T_APP, T_OFFER, T_TURN, T_SAME, T_BE, T_SNAP, T_END, END_D = 2.0, 6.0, 10.0, 12.0, 14.0, 15.3, 16.0, 3.5
DUR = T_END + END_D
# moments that sit on the narrator's words
T_100, T_101, T_2X = 0.33, 0.66, 1.32            # "…number ONE-OH-ONE pays DOUBLE"
T_ONB, T_GF, T_50 = 7.20, 7.88, 8.86             # "…ONBOARDED get GRANDFATHERED at FIFTY dollars a month"
T_HUNDRED = 10.94                                # "everyone after pays a HUNDRED"
T_HALF = 12.96                                   # "same app. HALF the price."
T_CLAIM = 17.64                                  # "CLAIM your spot."
# the app, one real screen per second: (label, recording, source time, options)
SCREENS = [("Packages", pk.STORE, 20.55, {}), ("Scheduling", pk.STORE, 52.5, {}), ("Quotes", pk.BOOK, 13.9, {}),
           ("Payments", pk.STORE, 61.35, dict(blurs=pk.ADDR_BLUR))]
COLS, ROWS, PITCH, GY0 = 20, 5, 46, 668          # the hundred spots
GX0 = (W - (COLS - 1) * PITCH) / 2
SCRIM = Image.new("RGBA", (W, H), (6, 10, 36, 150))


# ---------- graphics ----------
def chip(text, hot=False, size=76):
    f = font(size); w = int(tw(text, f)) + 100; h = int(size * 1.8)
    im, m = shadowed(w, h, h // 2, fill=(ORANGE if hot else WHITE) + (255,), blur=10, drop=8)
    ImageDraw.Draw(im).text((m + 50, m + h / 2 - size * 0.74), text, font=f, fill=(WHITE if hot else NAVY) + (255,))
    return im


def sticker(text, r=78):
    """A round navy sticker with a white ring (drawn 4x and scaled down so the edge is clean)."""
    s = 4; n = (r * 2 + 40) * s; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((c - r * s, c - r * s + 8 * s, c + r * s, c + r * s + 8 * s), fill=(0, 0, 20, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8 * s))); d = ImageDraw.Draw(im)
    d.ellipse((c - r * s, c - r * s, c + r * s, c + r * s), fill=WHITE + (255,))
    d.ellipse((c - (r - 9) * s, c - (r - 9) * s, c + (r - 9) * s, c + (r - 9) * s), fill=NAVY + (255,))
    f = font(int(r * 0.92) * s); d.text((c - tw(text, f) / 2, c - f.size * 0.74), text, font=f, fill=WHITE + (255,))
    return im.resize((n // s, n // s), Image.LANCZOS).rotate(-10, resample=Image.BICUBIC)


def dot(col, r=15):
    s = 4; n = (r * 2 + 4) * s; im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((2 * s, 2 * s, n - 2 * s, n - 2 * s), fill=col + (255,))
    return im.resize((n // s, n // s), Image.LANCZOS)


def gf_pill(size=62):
    """'Grandfathered', with a padlock."""
    text = "Grandfathered"; f = font(size); w = int(tw(text, f)) + 176; h = int(size * 1.9)
    im, m = shadowed(w, h, h // 2, blur=10, drop=8); d = ImageDraw.Draw(im)
    cx, cy = m + 74, m + h / 2 + 8
    d.arc((cx - 16, cy - 40, cx + 16, cy - 2), 180, 360, fill=ORANGE + (255,), width=9)
    d.rounded_rectangle((cx - 24, cy - 20, cx + 24, cy + 18), 8, fill=ORANGE + (255,))
    d.text((m + 116, m + h / 2 - size * 0.74), text, font=f, fill=NAVY + (255,))
    return im


def price_img(amount, col, size=300):
    """$50/mo: the figure large, '/mo' small on the same baseline, outlined and shadowed for footage."""
    fa, fm = font(size), font(int(size * 0.36)); a = f"${amount}"; wa, wm = int(tw(a, fa)), int(tw("/mo", fm)); pad = 60
    w, h = wa + wm + 16 + pad * 2, int(size * 1.3) + pad * 2

    def draw(ca, cm, dy=0, stroke=0):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((pad, pad + dy), a, font=fa, fill=ca, stroke_width=stroke, stroke_fill=INK + (255,) if stroke else None)
        d.text((pad + wa + 16, pad + dy + size * 0.672), "/mo", font=fm, fill=cm, stroke_width=stroke * 6 // 10, stroke_fill=INK + (255,) if stroke else None)
        return im
    out = draw((0, 0, 0, 220), (0, 0, 0, 220), 6).filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(out, draw(col + (255,), WHITE + (255,), 0, 10))


def offer_card(label, amount, hot, picked=False):
    w, h = 478, 420
    im, m = shadowed(w, h, 44, blur=20, drop=12, dark=140); d = ImageDraw.Draw(im)
    if picked:
        d.rounded_rectangle((m, m, m + w, m + h), 44, outline=ORANGE + (255,), width=10)
    fl = font(50, P700); d.text((m + (w - tw(label, fl)) / 2, m + 50), label, font=fl, fill=(NAVY if hot else GREY) + (255,))
    fa, fm = font(138), font(48, P700); a = f"${amount}"; wa, wm = tw(a, fa), tw("/mo", fm); x = m + (w - wa - wm - 8) / 2
    d.text((x, m + 140), a, font=fa, fill=(ORANGE if hot else NAVY) + (255,))
    d.text((x + wa + 8, m + 140 + (138 - 48) * 1.05), "/mo", font=fm, fill=GREY + (255,))
    if picked:                               # a tick on the corner
        cx, cy = m + w - 30, m + 30
        d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=ORANGE + (255,), outline=WHITE + (255,), width=6)
        d.line((cx - 17, cy + 1, cx - 5, cy + 14, cx + 18, cy - 13), fill=WHITE + (255,), width=9, joint="curve")
    return im


def cta_btn(text="Claim your spot", size=76):
    f = font(size); w = int(tw(text, f)) + 160; h = 180; m = 80
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0)); gl = im.copy()
    ImageDraw.Draw(gl).rounded_rectangle((m, m, m + w, m + h), 58, fill=(255, 120, 20, 190))
    im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(28))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + w, m + h), 58, fill=ORANGE + (255,))
    d.text((m + (w - tw(text, f)) / 2, m + h / 2 - size * 0.74), text, font=f, fill=WHITE + (255,))
    return im


L = {}


def layers():
    L["hook"] = text_img(["Detailer [[#101]]", "pays double."], 132, stroke=9)
    L["c99"], L["c100"], L["c101"] = chip("#99", size=66), chip("#100", size=66), chip("#101", hot=True, size=66)
    L["2x"] = sticker("2X")
    for name, *_ in SCREENS:
        L[name] = tag_img(name, 62)
    L["first"] = text_img(["First [[100]] detailers"], 100, stroke=6)
    L["onb"] = text_img(["onboarded"], 78, stroke=5)
    L["dot_w"], L["dot_o"] = dot((236, 240, 255)), dot(ORANGE)
    L["gf"] = gf_pill()
    L["p50"], L["p100"] = price_img(50, ORANGE), price_img(100, WHITE)
    L["everyone"] = text_img(["Everyone [[after]]"], 112, stroke=6)
    L["marq"] = [chip(f"#{n}", hot=(n == 101), size=70) for n in range(101, 110)]
    L["same"] = text_img(["Same app."], 124, stroke=6); L["half"] = text_img(["[[Half the price.]]"], 124, stroke=6)
    L["card50"], L["card50p"] = offer_card("First 100", 50, True), offer_card("First 100", 50, True, picked=True)
    L["card100"] = offer_card("Everyone after", 100, False)
    L["be"] = text_img(["Be one of", "[[the 100.]]"], 156, stroke=10)
    # end card
    L["logo"] = pk.logo_img(1.15)
    L["e_first"] = text_img(["First [[100]] detailers"], 92)
    L["e_p50"] = price_img(50, ORANGE, 250)
    L["e_after"] = text_img(["After that, $100/mo."], 60)
    L["btn"] = cta_btn()
    s = Image.open(os.path.join(pk.LAYERS, "s5_search.png")).convert("RGBA")       # "Search Detailer-OS in the App Store"
    L["search"] = s.resize((int(s.width * 1.1), int(s.height * 1.1)), Image.LANCZOS)


def pop(fr, layer, cx, cy, t, t0, s0=1.4, d=0.17):
    """Scale-in with overshoot at t0."""
    p = pr(t, t0, d)
    if p > 0:
        put(fr, layer, cx, cy, slam(p, s0), min(1, p * 3))


def rise(fr, layer, cx, cy, t, t0, dy=50, d=0.2):
    p = pr(t, t0, d)
    if p > 0:
        put(fr, layer, cx, cy + dy * (1 - out3(p)), 1.0, min(1, p * 2.5))


def grid(fr, t):
    """A hundred spots pop in, then lock in orange when the price is grandfathered."""
    for i in range(COLS * ROWS):
        r, c = divmod(i, COLS); a = pr(t, T_OFFER + 0.03 + 0.0095 * i, 0.14)
        if a <= 0:
            continue
        k = pr(t, T_GF + 0.0055 * i, 0.18)
        s = (0.3 + 0.7 * back(a, 2.5)) if a < 1 else 1.0 + (0.4 * math.sin(math.pi * k) if 0 < k < 1 else 0)
        put(fr, L["dot_o" if k > 0 else "dot_w"], GX0 + c * PITCH, GY0 + r * PITCH, s, min(1, a * 3))


def overlay_at(t):
    """Everything drawn over (or instead of) the footage. Returns RGBA."""
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T_APP:                                            # the hook
        put(fr, L["hook"], W / 2, 985, slam(pr(t, -0.08, 0.2)))
        gap = 26; ws = [L[k].width - 80 for k in ("c99", "c100", "c101")]; x = (W - sum(ws) - gap * 2) / 2 - 24
        for k, w, t0 in zip(("c99", "c100", "c101"), ws, (-0.2, T_100, T_101)):
            bump = 1 + 0.14 * (1 - pr(t, T_2X, 0.3)) if (k == "c101" and t >= T_2X) else 1.0
            p = pr(t, t0, 0.17)
            if p > 0:
                put(fr, L[k], x + w / 2, 1290, slam(p, 1.5) * bump, min(1, p * 3))
            if k == "c101":
                pop(fr, L["2x"], x + w + 30, 1290 - 58, t, T_2X, 2.0, 0.2)
            x += w + gap
    elif t < T_OFFER:                                        # the app: a label per screen
        i = min(len(SCREENS) - 1, int(t - T_APP)); pop(fr, L[SCREENS[i][0]], W / 2, 476, t, T_APP + i, 1.45, 0.16)
        if t < T_APP + 0.1:
            flash(fr, 0.8 * (1 - (t - T_APP) / 0.1))
    elif t < T_TURN:                                         # the first hundred
        fr.alpha_composite(SCRIM)
        pop(fr, L["first"], W / 2, 432, t, T_OFFER, 1.35)
        rise(fr, L["onb"], W / 2, 548, t, T_ONB, 30, 0.16)
        grid(fr, t)
        pop(fr, L["gf"], W / 2, 985, t, T_GF, 1.5)
        pop(fr, L["p50"], W / 2, 1205, t, T_50, 1.7, 0.2)
        flash(fr, 0.8 * (1 - (t - T_OFFER) / 0.1))
    elif t < T_SAME:                                         # everyone after
        u = t - T_TURN; fr.alpha_composite(SCRIM)
        pop(fr, L["everyone"], W / 2, 432, t, T_TURN, 1.35)
        for k, c in enumerate(L["marq"]):                    # #101, #102, #103 … keep coming
            x = 230 + 330 * k - 260 * u
            if -200 < x < W + 200:
                put(fr, c, x, 720, 1.0, pr(u, 0.0, 0.12))
        if t < T_HUNDRED:
            put(fr, L["p50"], W / 2, 1205)
        else:                                                # the price rolls over
            p = pr(t, T_HUNDRED, 0.2)
            put(fr, L["p50"], W / 2, 1205 - 150 * out3(p), 1.0, 1 - min(1, p * 2.2))
            put(fr, L["p100"], W / 2 + 7 * math.sin((t - T_HUNDRED) * 80) * max(0, 1 - pr(t, T_HUNDRED, 0.4)), 1205, slam(p, 1.8), min(1, p * 3))
    elif t < T_BE:                                           # same app, half the price
        fr.alpha_composite(SCRIM); picked = t >= T_HALF
        pop(fr, L["same"], W / 2, 420, t, T_SAME, 1.3)
        pop(fr, L["half"], W / 2, 560, t, T_HALF, 1.4)
        for x, key, t0 in ((W / 2 - 250, "card50", T_SAME + 0.05), (W / 2 + 250, "card100", T_SAME + 0.13)):
            p = pr(t, t0, 0.24)
            if p <= 0:
                continue
            if key == "card50":
                s = 1.0 + (0.05 + 0.07 * (1 - pr(t, T_HALF, 0.28)) if picked else 0)
                put(fr, L["card50p" if picked else "card50"], x, 975 + 80 * (1 - out3(p)), s, min(1, p * 2.5))
            else:
                put(fr, L[key], x, 975 + 80 * (1 - out3(p)), 1.0 - (0.04 * pr(t, T_HALF, 0.2) if picked else 0),
                    min(1, p * 2.5) * (1 - 0.45 * pr(t, T_HALF, 0.2) if picked else 1))
    elif t < T_END:                                          # the push; the text bumps when the frame freezes
        s = 1 + 0.08 * (1 - pr(t, T_SNAP, 0.25)) if t >= T_SNAP else 1.0
        p = pr(t, T_BE, 0.2); put(fr, L["be"], W / 2, 1190, slam(p, 1.4) * s, min(1, p * 3))
        if t >= T_SNAP:
            flash(fr, 0.85 * (1 - (t - T_SNAP) / 0.12))
    else:                                                    # the offer card
        u = t - T_END; fr = plate()
        lp = pr(u, 0.03, 0.3); put(fr, L["logo"], W / 2, 430, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1.0, min(1, lp * 3))
        rise(fr, L["e_first"], W / 2, 690, u, 0.3, 50)
        pop(fr, L["e_p50"], W / 2, 905, u, 0.48, 1.5, 0.2)
        pop(fr, L["gf"], W / 2, 1112, u, 0.8, 1.4)
        rise(fr, L["e_after"], W / 2, 1232, u, 1.05, 30)
        if u >= T_CLAIM - T_END - 0.04:
            p = pr(u, T_CLAIM - T_END - 0.04, 0.2); pulse = 1 + 0.025 * math.sin(max(0, u - (T_CLAIM - T_END) - 0.2) * 5.0)
            put(fr, L["btn"], W / 2, 1404, slam(p, 1.35) * (pulse if p >= 1 else 1), min(1, p * 3))
        rise(fr, L["search"], W / 2, 1540, u, T_CLAIM - T_END + 0.22, 20)
        flash(fr, 1 - u / 0.13)
    return fr


# ---------- segment builders ----------
def seg_clip(out, src, ss, d, zoom=1.0, ax=0.5, ay=0.5, grade="", slow=1.0, still=False):
    """Footage, tone-mapped if HLG, no push-in. slow: >1 stretches the source. still: hold the one frame at ss."""
    zw, zh = int(W * zoom / 2) * 2, int(H * zoom / 2) * 2
    vf = ((b.HLG if b.is_hlg(src) else "format=yuv420p") + (f",setpts={slow}*PTS" if slow != 1 else "")
          + f",scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,crop={zw}:{zh},crop={W}:{H}:{int((zw-W)*ax)}:{int((zh-H)*ay)},fps=30" + grade)
    if still:
        png = out + ".png"; b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-vf", vf, "-frames:v", "1", png])
        b.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", png, "-vf", "format=yuv420p", *b.ENC, "-frames:v", str(round(d * FPS)), out])
        return
    b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d / slow + 0.3), "-i", src, "-vf", vf + ",format=yuv420p", *b.ENC,
           "-frames:v", str(round(d * FPS)), out])


def phone_bg(path, lines):
    """The brand plate with a two-line headline and the phone frame."""
    img = plate(); tx = text_img(lines, 80, max_w=980); img.alpha_composite(tx, ((W - tx.width) // 2, 92))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((b.PH_X - 22, b.PH_Y + 12, b.PH_X + b.PH_W + 22, b.PH_Y + b.PH_H + 64), 96, fill=(0, 0, 20, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(36))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((b.PH_X - 23, b.PH_Y - 23, b.PH_X + b.PH_W + 23, b.PH_Y + b.PH_H + 23), 95, fill=(96, 118, 176, 255))
    d.rounded_rectangle((b.PH_X - 20, b.PH_Y - 20, b.PH_X + b.PH_W + 20, b.PH_Y + b.PH_H + 20), 92, fill=(18, 20, 28, 255))
    img.convert("RGB").save(path)


# ---------- the cut ----------
# (kind, start time, ...): "clip" / "still" src, source time, opts · "phone" src, source time, opts · "blank"
SHOTS = ([("clip", 0.0, T(4), 0.72, dict(zoom=1.25, ax=0.75, ay=0.05))]                    # the detailer turns to the lens
         + [("phone", T_APP + i, src, ss, o) for i, (_, src, ss, o) in enumerate(SCREENS)]
         + [("clip", T_OFFER, T(22), 1.5, {}),                                              # foam cannon across the car
            ("clip", T_TURN, T(15), 4.0, {}),                                               # foam running down the doors
            ("clip", T_SAME, T(106), 0.4, {}),                                              # the finished side, glossy
            ("clip", T_BE, T(5), 2.5, {}),                                                  # he stands up laughing…
            ("still", T_SNAP, T(5), 3.8, dict(zoom=1.06, ay=0.3)),                          # …and the frame holds on the smile
            ("blank", T_END)])
# narrator: (file, time the clip starts); each clip's speech begins 0.02 s in
VO = [("h1", 0.0), ("h2", T_APP + 0.08), ("o1", T_OFFER + 0.06), ("o3", T_TURN + 0.08), ("c1", T_SAME - 0.02), ("c2", T_BE + 0.08), ("e1", T_END + 0.3)]
# effects: (name, time, gain[, pitch]) — short and low wherever the narrator is speaking
SFX = [("tick", 0.0, 0.3), ("tick", T_100, 0.3, 1.12), ("pop", T_101, 0.4), ("pop", T_2X, 0.45, 1.3),
       ("whoosh", T_APP - 0.1, 0.5), ("impact", T_APP, 0.5),
       ("tick", T_APP + 1, 0.45), ("tick", T_APP + 2, 0.45, 1.12), ("tick", T_APP + 3, 0.45, 1.26), ("kaching", T_APP + 3.45, 0.3),
       ("whoosh", T_OFFER - 0.1, 0.5), ("impact", T_OFFER, 0.5), ("tap", T_GF, 0.4), ("impact", T_50, 0.4),
       ("whoosh", T_TURN - 0.08, 0.45), ("impact", T_HUNDRED, 0.5),
       ("whoosh", T_SAME - 0.08, 0.4), ("tap", T_HALF, 0.5), ("impact", T_BE, 0.4), ("tap", T_SNAP, 0.5, 1.3),
       ("whoosh", T_END - 0.08, 0.55), ("impact", T_END, 0.4), ("pop", T_CLAIM, 0.35)]
MUSIC_IN, TEMPO = 4.03, 1.0025              # start on the track's ninth beat; 0.25 % faster puts its hits on whole seconds

if __name__ == "__main__":
    starts = [s[1] for s in SHOTS] + [DUR]
    mask = os.path.join(WORK, "mask.png"); b.phone_mask(mask)
    bg = os.path.join(WORK, "phone_bg.png"); phone_bg(bg, ["The app that runs your", "[[whole detailing business.]]"])
    parts = []
    for i, s in enumerate(SHOTS):
        kind, t0 = s[0], s[1]; d = starts[i + 1] - t0; out = os.path.join(WORK, f"{i:02d}.mp4")
        if kind in ("clip", "still"):
            seg_clip(out, s[2], s[3], d, still=(kind == "still"), **s[4])
        elif kind == "phone":
            b.seg_phone(out, s[2], s[3], d, bg, mask, **s[4])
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
    # the bed ducks under voice and effects; its final hit is the end card, which then plays over the tail
    args = ["-i", video, "-i", os.path.join(A, "music.mp3")]
    fc = (f"[1:a]atrim={MUSIC_IN}:{MUSIC_IN + (DUR + 0.3) * TEMPO:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO},afade=t=in:d=0.015,"
          f"volume=0.62,apad=whole_dur={DUR}[bed];")
    i, lab = 2, ""
    for e in SFX:
        name, at, gain = e[:3]; rate = e[3] if len(e) > 3 else 1.0
        p = next(q for q in (os.path.join(pk.CRAFT_SFX, name + ".wav"), os.path.join(pk.OLD_SFX, name + ".wav")) if os.path.exists(q))
        args += ["-i", p]; ms = int(max(0, at) * 1000)
        pitch = f"asetrate={int(44100 * rate)},aresample=44100," if rate != 1.0 else ""
        fc += f"[{i}:a]{pitch}aformat=sample_rates=44100:channel_layouts=stereo,volume={gain},adelay={ms}|{ms}[s{i}];"; lab += f"[s{i}]"; i += 1
    fc += f"{lab}amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=1.3,asplit[sfx][sc];"
    vl = ""
    for name, at in VO:
        args += ["-i", os.path.join(A, "vo", name + ".wav")]; ms = int(at * 1000)
        fc += f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[v{i}];"; vl += f"[v{i}]"; i += 1
    fc += (f"{vl}amix=inputs={len(VO)}:normalize=0:duration=longest,apad=whole_dur={DUR},highpass=f=80,"
           "acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=2.2,asplit=3[vo][vsc][vsc2];"
           "[sfx][vsc2]sidechaincompress=threshold=0.03:ratio=4:attack=5:release=160[sfxd];"
           "[bed][sc]sidechaincompress=threshold=0.03:ratio=4:attack=4:release=200[b1];"
           "[b1][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=10:release=250[b2];"
           "[b2][sfxd][vo]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8,aresample=44100[a]")
    # two-pass loudness: mix to a WAV, measure it, then apply one fixed gain so the whole reel sits at -14 LUFS
    wav = os.path.join(WORK, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[a]", "-t", str(DUR), wav], check=True)
    rep = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(json.loads(re.search(r"\{[^{}]*\}", rep, re.S).group(0))["input_i"]); gain = max(-6.0, min(8.0, -14.0 - lufs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", OUT], check=True)
    print(f"mixed {OUT} (measured {lufs:.1f} LUFS, gain {gain:+.1f} dB)")
