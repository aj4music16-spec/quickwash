"""DetailerOS — "You're mid-detail. Your next job just booked itself." (software reel with a launch offer, 21.5 s)

A reel about the software: the hook is what it does for a detailer, the body is the app itself (customers pick a
package, pick a time and pay on the storefront; quotes and invoices go out in a tap; a notification when it's
paid), and the close is the price: $100 a month, half off for the first 100 detailers, grandfathered.
The hook was written with the video-hooks skill (see README.md).

usage: python3 make.py <footage_dir> <work_dir> <out.mp4>
  <footage_dir>  tim/ (5/1 Content Day, one shot), dos/ (booking.mp4, storefront.mp4), cs/index.txt
Reuses the drawing and segment helpers of ../reel-detaileros-packages/make.py (and, through it, ../reels-night/build.py)
and the client's own DetailerOS stills in ../reel-detaileros/assets/layers (notification icon, proposal phone, payment card).

The bed is 120 BPM with a hit after a short gap every 4 s; started 2.02 s in, its hits land on 0, 4, 8, 12 and
16 s (the section changes) and its final hit on 18 s (the end card).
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
P600, P700 = pk.P600, pk.P700
layer = lambda name: Image.open(os.path.join(pk.LAYERS, name + ".png"))

# ---------- the timeline (seconds) ----------
T_LOGO, T_STORE, T_TIME, T_PAY, T_QUOTE, T_INV, T_PAID, T_PRICE, T_SALE, T_END, END_D = 3.0, 4.0, 5.25, 6.0, 8.0, 9.0, 10.0, 12.0, 16.0, 18.0, 3.5
DUR = T_END + END_D
# moments that sit on the narrator's words (or in the pauses between them)
T_BUZZ, T_CARD2 = 1.0, 1.2                       # "You're mid-detail." (buzz) "YOUR next job just booked itself."
T_TAPPAY, T_OWN = 6.3, 6.75                      # "…and PAY. On your OWN storefront."
T_SEND = 8.45                                    # "send QUOTES and invoices in a tap"
T_CHECK, T_PAIDWORD = 10.3, 11.0                 # "get notified when you're PAID"
T_FIRST, T_HALF = 13.8, 14.86                    # "the FIRST hundred detailers get HALF off"
T_GF = 17.18                                     # "fifty a month. GRANDFATHERED."
T_CLAIM = 19.64                                  # "CLAIM your spot."
HEAD_STORE = [["Your customers", "[[pick a package.]]"], ["Your customers", "[[pick a time.]]"], ["Your customers", "[[and pay.]]"]]
HEAD_QI = ["Send quotes and invoices", "[[in a tap.]]"]
HEAD_PAID = ["Get notified", "[[when you're paid.]]"]
PAY_BTN = (b.PH_X + 331, b.PH_Y + 708)           # the Apple Pay button in the checkout recording, in frame pixels
COLS, ROWS, PITCH, GY0 = 20, 5, 46, 1112         # the hundred spots
GX0 = (W - (COLS - 1) * PITCH) / 2
P_SIZE = 300                                     # the big price


# ---------- graphics ----------
def sticker_stamp(text="HALF OFF", size=100):
    f = font(size); w = int(tw(text, f)) + 90; h = int(size * 1.55)
    im, m = shadowed(w, h, 26, fill=ORANGE + (255,), blur=14, drop=10, dark=160); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m + 9, m + 9, m + w - 9, m + h - 9), 18, outline=WHITE + (255,), width=5)
    d.text((m + 45, m + h / 2 - size * 0.74), text, font=f, fill=WHITE + (255,))
    return im.rotate(7, expand=True, resample=Image.BICUBIC)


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


def price_geom(amount, size=P_SIZE):
    fa, fm = font(size), font(int(size * 0.36)); a = f"${amount}"; wa, wm = int(tw(a, fa)), int(tw("/mo", fm)); pad = 60
    return fa, fm, a, wa, wm, pad, wa + wm + 16 + pad * 2, int(size * 1.3) + pad * 2


def price_img(amount, col, size=P_SIZE, struck=False):
    """$100/mo: the figure large, '/mo' small on the same baseline, outlined and shadowed. struck: with a line through it."""
    fa, fm, a, wa, wm, pad, w, h = price_geom(amount, size)

    def draw(ca, cm, dy=0, stroke=0):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((pad, pad + dy), a, font=fa, fill=ca, stroke_width=stroke, stroke_fill=INK + (255,) if stroke else None)
        d.text((pad + wa + 16, pad + dy + size * 0.672), "/mo", font=fm, fill=cm, stroke_width=stroke * 6 // 10, stroke_fill=INK + (255,) if stroke else None)
        return im
    out = draw((0, 0, 0, 220), (0, 0, 0, 220), 6).filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(out, draw(col + (255,), (WHITE if not struck else col) + (255,), 0, 10))
    if struck:
        out.alpha_composite(strike(amount, 1.0, size))
    return out


def strike(amount, p, size=P_SIZE):
    """The line through the old price, drawn from the left up to fraction p."""
    fa, fm, a, wa, wm, pad, w, h = price_geom(amount, size); im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if p <= 0:
        return im
    x0, y0, x1, y1 = pad - 26, pad + size * 0.80, pad + wa + 26, pad + size * 0.60
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p; d = ImageDraw.Draw(im); r = size * 0.045
    for col, k in ((INK + (255,), 1.7), (ORANGE + (255,), 1.0)):
        d.line((x0, y0, xe, ye), fill=col, width=int(r * 2 * k))
        for cx, cy in ((x0, y0), (xe, ye)):
            d.ellipse((cx - r * k, cy - r * k, cx + r * k, cy + r * k), fill=col)
    return im


def cta_btn(text="Claim your spot", size=76):
    f = font(size); w = int(tw(text, f)) + 160; h = 180; m = 80
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0)); gl = im.copy()
    ImageDraw.Draw(gl).rounded_rectangle((m, m, m + w, m + h), 58, fill=(255, 120, 20, 190))
    im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(28))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + w, m + h), 58, fill=ORANGE + (255,))
    d.text((m + (w - tw(text, f)) / 2, m + h / 2 - size * 0.74), text, font=f, fill=WHITE + (255,))
    return im


def banner():
    """The phone notification: the app icon from the client's own still, and the job that just came in."""
    w, h = 964, 200
    im, m = shadowed(w, h, 54, fill=(246, 247, 251, 242), blur=22, drop=14, dark=160); d = ImageDraw.Draw(im)
    ic = layer("s1_notif").convert("RGBA").crop((50, 54, 172, 178)).resize((132, 134), Image.LANCZOS)
    mask = Image.new("L", ic.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, ic.width - 1, ic.height - 1), 30, fill=255)
    im.paste(ic, (m + 32, m + 33), mask)
    d.text((m + 196, m + 28), "Alex's Full Detail", font=font(52), fill=(18, 22, 44, 255))
    d.text((m + 196, m + 104), "Booked and paid  ·  $250.00", font=font(42, P600), fill=(52, 58, 84, 255))
    fn = font(34, P600); d.text((m + w - 40 - tw("now", fn), m + 36), "now", font=fn, fill=GREY + (255,))
    return im


def proposal_card():
    """The client's proposal-screen render (it has its own white ground) set on a rounded white card."""
    ph = layer("s2_phone").convert("RGB"); ph = ph.crop((6, 6, ph.width - 6, ph.height - 6)); ground = ph.getpixel((8, 8))
    w, h = ph.width + 20, ph.height + 20
    im, m = shadowed(w, h, 56, fill=ground + (255,), blur=26, drop=16, dark=160)
    mask = Image.new("L", ph.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 46, fill=255)
    im.paste(ph, (m + 10, m + 10), mask)
    return im


def pay_cards(scale=1.5):
    """The client's payment card in three states: plain, with the tick, with PAID."""
    base = layer("s3_card").convert("RGBA")
    chk = layer("s3_check").convert("RGBA"); chk = chk.crop((4, 4, chk.width - 4, chk.height - 4))
    paid = layer("s3_paid").convert("RGBA"); paid = paid.crop((4, 4, paid.width - 4, paid.height - 4))
    v2 = base.copy(); v2.alpha_composite(chk, (162 + 4, 102 + 4)); v3 = v2.copy(); v3.alpha_composite(paid, (114 + 4, 348 + 4))
    out = []
    for v in (base, v2, v3):
        v = v.resize((int(v.width * scale), int(v.height * scale)), Image.LANCZOS); m = 50
        im = Image.new("RGBA", (v.width + m * 2, v.height + m * 2), (0, 0, 0, 0)); sh = im.copy()
        ImageDraw.Draw(sh).rounded_rectangle((m + 6, m + 20, m + v.width - 6, m + v.height + 14), 44, fill=(0, 0, 20, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(26))); im.alpha_composite(v, (m, m)); out.append(im)
    return out


L, _heads = {}, {}


def head_img(lines):
    k = tuple(lines)
    if k not in _heads:
        _heads[k] = text_img(lines, 80, max_w=980)
    return _heads[k]


def put_head(img, lines):
    tx = head_img(lines); img.alpha_composite(tx, ((W - tx.width) // 2, 92))


def layers():
    L["mid"] = text_img(["You're mid-detail."], 118, stroke=9)
    L["booked"] = text_img(["Your next job", "[[just booked itself.]]"], 104, stroke=9)
    L["banner"] = banner()
    L["thats"] = text_img(["That's"], 100)
    L["logo_big"], L["logo_sm"], L["logo_end"] = pk.logo_img(1.3), pk.logo_img(0.7), pk.logo_img(1.15)
    L["own"] = tag_img("On your own storefront", 56)
    L["t_quotes"], L["t_inv"] = tag_img("Quotes", 62), tag_img("Invoices", 62)
    L["proposal"] = proposal_card()
    L["pay"] = pay_cards()
    L["p100"], L["p100x"] = price_img(100, WHITE), price_img(100, (196, 204, 230), struck=True)
    L["p50"] = price_img(50, ORANGE, 330)
    L["stamp"] = sticker_stamp()
    L["first"] = text_img(["First [[100]] detailers"], 96)
    L["dot_w"], L["dot_o"] = dot((236, 240, 255)), dot(ORANGE)
    L["gf"] = gf_pill()
    L["e_first"] = text_img(["First [[100]] detailers"], 92)
    L["e_p50"] = price_img(50, ORANGE, 250)
    L["btn"] = cta_btn()
    s = layer("s5_search").convert("RGBA")                                         # "Search Detailer-OS in the App Store"
    L["search"] = s.resize((int(s.width * 1.1), int(s.height * 1.1)), Image.LANCZOS)


def pop(fr, layer_, cx, cy, t, t0, s0=1.4, d=0.17):
    """Scale-in with overshoot at t0."""
    p = pr(t, t0, d)
    if p > 0:
        put(fr, layer_, cx, cy, slam(p, s0), min(1, p * 3))


def rise(fr, layer_, cx, cy, t, t0, dy=50, d=0.2):
    p = pr(t, t0, d)
    if p > 0:
        put(fr, layer_, cx, cy + dy * (1 - out3(p)), 1.0, min(1, p * 2.5))


def ripple(fr, cx, cy, t, t0, d=0.42):
    """A tap: a dot and a ring that opens and fades. Drawn on its own layer, then composited."""
    p = pr(t, t0, d)
    if 0 < p < 1:
        ly = Image.new("RGBA", (280, 280), (0, 0, 0, 0)); dr = ImageDraw.Draw(ly); r = 26 + 92 * out3(p); a = 1 - p
        dr.ellipse((140 - r, 140 - r, 140 + r, 140 + r), outline=(255, 255, 255, int(255 * a)), width=11)
        dr.ellipse((140 - r - 3, 140 - r - 3, 140 + r + 3, 140 + r + 3), outline=(255, 110, 14, int(200 * a)), width=4)
        dr.ellipse((118, 118, 162, 162), fill=(255, 255, 255, int(210 * a)))
        fr.alpha_composite(ly, (int(cx - 140), int(cy - 140)))


def grid(fr, t, t_in, t_hot):
    """A hundred spots pop in at t_in and turn orange at t_hot."""
    for i in range(COLS * ROWS):
        r, c = divmod(i, COLS); a = pr(t, t_in + 0.0095 * i, 0.14)
        if a <= 0:
            continue
        k = pr(t, t_hot + 0.0055 * i, 0.18)
        s = (0.3 + 0.7 * back(a, 2.5)) if a < 1 else 1.0 + (0.4 * math.sin(math.pi * k) if 0 < k < 1 else 0)
        put(fr, L["dot_o" if k > 0 else "dot_w"], GX0 + c * PITCH, GY0 + r * PITCH, s, min(1, a * 3))


def overlay_at(t):
    """Everything drawn over (or instead of) the footage and the phone shots. Returns RGBA."""
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T_LOGO:                                           # the hook: mid-detail, the phone buzzes
        if t < T_CARD2:
            put(fr, L["mid"], W / 2, 1215, slam(pr(t, -0.08, 0.2)))
        else:
            pop(fr, L["booked"], W / 2, 1215, t, T_CARD2, 1.35, 0.16)
        if t >= T_BUZZ:
            p = pr(t, T_BUZZ, 0.3); y = -170 + (345 + 170) * back(p, 1.3) if p < 1 else 345
            jx = 8 * math.sin((t - T_BUZZ) * 95) * (1 - pr(t, T_BUZZ + 0.3, 0.45)) if t > T_BUZZ + 0.3 else 0
            put(fr, L["banner"], W / 2 + jx, y)
    elif t < T_STORE:                                        # the answer
        u = t - T_LOGO; fr = plate()
        rise(fr, L["thats"], W / 2, 735, t, T_LOGO, 30, 0.12)
        lp = pr(u, 0.1, 0.28); put(fr, L["logo_big"], W / 2, 905, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1 + 0.012 * (u - 0.38), min(1, lp * 3))
        flash(fr, 1 - u / 0.12)
    elif t < T_QUOTE:                                        # the storefront (phone shots; the headline is in each plate)
        ripple(fr, *PAY_BTN, t, T_TAPPAY)
        pop(fr, L["own"], W / 2, 476, t, T_OWN, 1.45, 0.16)
        flash(fr, 0.7 * (1 - (t - T_STORE) / 0.1))
    elif t < T_INV:                                          # the quote
        fr = plate(); put_head(fr, HEAD_QI); c = L["proposal"]; p = pr(t, T_QUOTE, 0.22)
        put(fr, c, W / 2, 412 - 40 + c.height / 2 + 70 * (1 - out3(p)), 1.0, min(1, p * 2.5))
        pop(fr, L["t_quotes"], W / 2, 412, t, T_QUOTE + 0.08, 1.45, 0.16)
        ripple(fr, W / 2 - (c.width - 80) / 2 + 10 + 561, 412 + 10 + 949, t, T_SEND)
    elif t < T_PAID:                                         # the invoice (a phone shot)
        pop(fr, L["t_inv"], W / 2, 476, t, T_INV, 1.45, 0.16)
    elif t < T_PRICE:                                        # paid
        fr = plate(); put_head(fr, HEAD_PAID); v1, v2, v3 = L["pay"]; p = pr(t, T_PAID, 0.2)
        s = slam(p, 1.4) * (1 + 0.07 * (1 - pr(t, T_PAIDWORD, 0.3)) if t >= T_PAIDWORD else 1.0)
        jx = 8 * math.sin((t - T_PAID) * 95) * (1 - pr(t, T_PAID + 0.2, 0.4)) if t > T_PAID + 0.2 else 0
        put(fr, v1, W / 2 + jx, 1010, s, min(1, p * 3))
        put(fr, v2, W / 2 + jx, 1010, s, pr(t, T_CHECK, 0.14)); put(fr, v3, W / 2 + jx, 1010, s, pr(t, T_PAIDWORD, 0.12))
        flash(fr, 0.6 * (1 - (t - T_PAID) / 0.1))
    elif t < T_END:                                          # the price, then the offer
        fr = plate(); put(fr, L["logo_sm"], W / 2, 330)
        if t < T_SALE:
            p = pr(t, T_PRICE, 0.2); im = L["p100"]
            if t >= T_HALF:
                im = im.copy(); im.alpha_composite(strike(100, out3(pr(t, T_HALF, 0.16))))
            py = 860 - 220 * out3(pr(t, T_FIRST - 0.08, 0.26))           # centred, then it makes room for the offer
            put(fr, im, W / 2, py, slam(p, 1.7), min(1, p * 3))
            pop(fr, L["stamp"], W / 2 + 160, 818, t, T_HALF + 0.05, 2.2, 0.2)
            flash(fr, 0.8 * (1 - (t - T_PRICE) / 0.12))
        else:                                                # the old price steps back, the new one lands
            p = out3(pr(t, T_SALE, 0.22))
            put(fr, L["p100x"], W / 2 - 150 * p, 640 - 140 * p, 1 - 0.58 * p)
            put(fr, L["stamp"], W / 2 + 160 + 30 * p, 818 - 318 * p, 1 - 0.5 * p)
            pop(fr, L["p50"], W / 2, 735, t, T_SALE, 1.8, 0.2)
            pop(fr, L["gf"], W / 2, 1410, t, T_GF, 1.5)
            flash(fr, 0.8 * (1 - (t - T_SALE) / 0.12))
        pop(fr, L["first"], W / 2, 1022, t, T_FIRST, 1.3)
        grid(fr, t, T_FIRST + 0.03, T_SALE + 0.05)
    else:                                                    # the offer card
        u = t - T_END; fr = plate()
        lp = pr(u, 0.03, 0.3); put(fr, L["logo_end"], W / 2, 430, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1.0, min(1, lp * 3))
        rise(fr, L["e_first"], W / 2, 665, u, 0.3, 50)
        p = pr(u, 0.42, 0.2)
        if p > 0:
            put(fr, L["p100x"], W / 2 - 150, 790, 0.36, min(1, p * 2.5)); put(fr, L["stamp"], W / 2 + 180, 790, 0.47, min(1, p * 2.5))
        pop(fr, L["e_p50"], W / 2, 955, u, 0.55, 1.5, 0.2)
        pop(fr, L["gf"], W / 2, 1160, u, 0.85, 1.4)
        if u >= T_CLAIM - T_END - 0.04:
            p = pr(u, T_CLAIM - T_END - 0.04, 0.2); pulse = 1 + 0.025 * math.sin(max(0, u - (T_CLAIM - T_END) - 0.2) * 5.0)
            put(fr, L["btn"], W / 2, 1352, slam(p, 1.35) * (pulse if p >= 1 else 1), min(1, p * 3))
        rise(fr, L["search"], W / 2, 1488, u, T_CLAIM - T_END + 0.22, 20)
        flash(fr, 1 - u / 0.13)
    return fr


# ---------- segment builders ----------
def seg_clip(out, src, ss, d, zoom=1.0, ax=0.5, ay=0.5, grade=""):
    """Footage, tone-mapped if HLG, no push-in."""
    zw, zh = int(W * zoom / 2) * 2, int(H * zoom / 2) * 2
    vf = ((b.HLG if b.is_hlg(src) else "format=yuv420p")
          + f",scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,crop={zw}:{zh},crop={W}:{H}:{int((zw-W)*ax)}:{int((zh-H)*ay)},fps=30" + grade)
    b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d + 0.3), "-i", src, "-vf", vf + ",format=yuv420p", *b.ENC,
           "-frames:v", str(round(d * FPS)), out])


def phone_bg(path, lines):
    """The brand plate with a two-line headline and the phone frame."""
    img = plate(); put_head(img, lines)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((b.PH_X - 22, b.PH_Y + 12, b.PH_X + b.PH_W + 22, b.PH_Y + b.PH_H + 64), 96, fill=(0, 0, 20, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(36))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((b.PH_X - 23, b.PH_Y - 23, b.PH_X + b.PH_W + 23, b.PH_Y + b.PH_H + 23), 95, fill=(96, 118, 176, 255))
    d.rounded_rectangle((b.PH_X - 20, b.PH_Y - 20, b.PH_X + b.PH_W + 20, b.PH_Y + b.PH_H + 20), 92, fill=(18, 20, 28, 255))
    img.convert("RGB").save(path)


# ---------- the cut ----------
# (kind, start time, ...): "clip" src, source time, opts · "phone" src, source time, headline, opts · "blank" (the overlay draws it all)
SHOTS = [("clip", 0.0, T(85), 1.5, dict(zoom=1.3, ax=0.45, ay=0.15)),                       # hand-washing the hood (the crop loses the plate)
         ("blank", T_LOGO),
         ("phone", T_STORE, pk.STORE, 20.55, HEAD_STORE[0], {}),                             # a package is tapped and opens
         ("phone", T_TIME, pk.STORE, 52.85, HEAD_STORE[1], {}),                              # a date is picked
         ("phone", T_PAY, pk.STORE, 61.2, HEAD_STORE[2], dict(blurs=pk.ADDR_BLUR)),          # checkout, Apple Pay (address blurred)
         ("blank", T_QUOTE),                                                                 # the proposal card
         ("phone", T_INV, pk.BOOK, 14.0, HEAD_QI, {}),                                       # the invoice-link checkout
         ("blank", T_PAID)]                                                                  # paid, price, offer, end card
# narrator: (file, time the clip starts); each clip's speech begins 0.02 s in
VO = [("h1", 0.0), ("d0", T_LOGO), ("s1", T_STORE + 0.08), ("q1", T_QUOTE + 0.06), ("p1", T_PRICE + 0.04), ("p2", 13.7), ("p3", T_SALE + 0.04),
      ("e1", T_END + 0.3)]
# effects: (name, time, gain[, pitch]) — the buzzes and the till sit in the narrator's pauses
SFX = [("foam_short", 0.0, 0.22), ("buzz", T_BUZZ - 0.04, 0.6),
       ("whoosh", T_LOGO - 0.08, 0.5), ("impact", T_LOGO + 0.1, 0.5),
       ("impact", T_STORE, 0.4), ("tick", T_TIME, 0.45), ("tick", T_PAY, 0.45, 1.12), ("tap", T_TAPPAY, 0.5),
       ("whoosh", T_QUOTE - 0.08, 0.45), ("impact", T_QUOTE, 0.35), ("tap", T_SEND, 0.5), ("tick", T_INV, 0.45),
       ("buzz", T_PAID - 0.02, 0.55), ("kaching", 11.32, 0.45),
       ("whoosh", T_PRICE - 0.08, 0.5), ("impact", T_PRICE, 0.55), ("impact", T_HALF + 0.05, 0.45),
       ("whoosh", T_SALE - 0.08, 0.5), ("impact", T_SALE, 0.5), ("tap", T_GF, 0.4),
       ("whoosh", T_END - 0.08, 0.55), ("impact", T_END, 0.4), ("pop", T_CLAIM, 0.35)]
MUSIC_IN, TEMPO = 2.02, 1.0025              # start on the track's first big hit; 0.25 % faster puts the rest on whole seconds

if __name__ == "__main__":
    starts = [s[1] for s in SHOTS] + [DUR]
    mask = os.path.join(WORK, "mask.png"); b.phone_mask(mask)
    parts = []
    for i, s in enumerate(SHOTS):
        kind, t0 = s[0], s[1]; d = starts[i + 1] - t0; out = os.path.join(WORK, f"{i:02d}.mp4")
        if kind == "clip":
            seg_clip(out, s[2], s[3], d, **s[4])
        elif kind == "phone":
            bg = os.path.join(WORK, f"bg{i:02d}.png"); phone_bg(bg, s[4]); b.seg_phone(out, s[2], s[3], d, bg, mask, **s[5])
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
    fc = (f"[1:a]atrim={MUSIC_IN}:{MUSIC_IN + (DUR + 0.3) * TEMPO:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO},afade=t=in:d=0.01,"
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
