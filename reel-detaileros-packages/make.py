"""DetailerOS — "How many packages should you offer?" (advice reel, 24.8 s, cut to the beat)

A new detailer's question, the wrong answer (a ten-row menu), the right one (three: small, medium, large),
then the upsell (a ticket that grows as add-ons go on), and DetailerOS as the app that runs it:
packages, add-ons, scheduling, quotes, payment.

usage: python3 make.py <footage_dir> <work_dir> <out.mp4>
  <footage_dir>  tim/ (5/1 Content Day), jc/ (Jersey City Durango), dos/ (booking.mp4, storefront.mp4), cs/index.txt
Reuses helpers in ../reels-night/build.py and the brand plate, logo and effects in ../reel-detaileros.

Every cut sits on the music's half-beat grid (90 BPM, 10 frames per half beat); the track's last hit is the end card.
All type over footage is drawn on one global overlay timeline (overlay_at), so the ticket persists across cuts.
"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT, WORK, OUT = sys.argv[1:4]
sys.argv = [sys.argv[0], FOOT, WORK]
sys.path.insert(0, os.path.join(HERE, "../reels-night"))
import build as b                                              # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont      # noqa: E402

os.makedirs(WORK, exist_ok=True)
A = os.path.join(HERE, "audio")
OLD_SFX = os.path.join(HERE, "../reel-detaileros/assets/audio")
CRAFT_SFX = os.path.join(HERE, "../reel-detaileros-craft/audio/sfx")
END_VO = os.path.join(HERE, "../reel-detaileros-matthew/audio/vo/t4.wav")     # "DetailerOS. Get started free."
LAYERS = os.path.join(HERE, "../reel-detaileros/assets/layers")
P800 = os.path.join(HERE, "../reel-detaileros-craft/fonts/poppins-latin-800-normal.woff")
P700 = os.path.join(HERE, "../reels-night/fonts/poppins-latin-700-normal.woff")
P600 = os.path.join(HERE, "../reels-night/fonts/poppins-latin-600-normal.woff")
W, H, FPS = 1080, 1920, 30
NAVY, ORANGE, WHITE, INK, GREY = (13, 20, 64), (255, 110, 14), (255, 255, 255), (8, 10, 28), (104, 112, 140)
T, J = b.T, b.J
STORE, BOOK = os.path.join(FOOT, "dos", "storefront.mp4"), os.path.join(FOOT, "dos", "booking.mp4")
back = lambda p, s=1.8: 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
pr = lambda t, t0, d: min(1, max(0, (t - t0) / d))
out3 = lambda p: 1 - (1 - p) ** 3
g = lambda half_beats: half_beats / 3.0                      # seconds at a half-beat count (90 BPM: half beat = 1/3 s)

# ---------- the timeline (seconds; every value is a multiple of a half beat) ----------
T_GAG, T_THREE, T_S, T_M, T_L, T_MENU = g(8), g(12), g(16), g(18), g(20), g(22)
T_ADD, T_RAIN, T_PUNCH, T_DOS, T_PHONES, T_END = g(27), g(33), g(38), g(42), g(46), g(64)
END_D = 3.45
# the ticket: (line, price, time it lands). Names and prices are the add-ons in the storefront recording.
TICKET = [("Medium package", 199, T_ADD), ("Stain extraction", 50, T_ADD + 0.4), ("Leather conditioning", 60, T_ADD + 1.4),
          ("Engine bay", 50, T_RAIN), ("Headlight restoration", 50, T_RAIN + g(1)), ("Clay bar & decon", 70, T_RAIN + g(2))]
TOTAL = sum(p for _, p, _ in TICKET)
MENU10 = [("Bronze", 49), ("Silver", 79), ("Gold", 99), ("Platinum", 149), ("Diamond", 199), ("Elite", 249),
          ("Executive", 299), ("Presidential", 349), ("Ultimate", 399), ("Ultimate Plus", 449)]
SIZES = [("Small.", "Express wash", T_S), ("Medium.", "Wash + interior", T_M), ("Large.", "Full detail", T_L)]


# ---------- graphics ----------
def font(size, path=P800):
    return ImageFont.truetype(path, size)


D0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
tw = lambda s, f: D0.textlength(s, font=f)


def segs(line):
    """'plain [[accent]] plain' -> [(text, colour)]"""
    return [(p[2:-2], ORANGE) if p.startswith("[[") else (p, None) for p in re.split(r"(\[\[.*?\]\])", line) if p]


def text_img(lines, size, fill=WHITE, max_w=980, shadow=True, stroke=0):
    """Centred lines; [[...]] is orange. stroke: dark outline for type that sits over footage."""
    plain = [re.sub(r"\[\[|\]\]", "", ln) for ln in lines]
    while size > 36 and max(tw(ln, font(size)) for ln in plain) > max_w:
        size -= 4
    f = font(size); lh = int(size * 1.18); pad = 40 + stroke
    w = int(max(tw(ln, f) for ln in plain)) + pad * 2; h = lh * len(lines) + pad * 2

    def draw(col, dy=0):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            x = (w - tw(plain[i], f)) / 2
            for txt, c in segs(ln):
                d.text((x, pad + i * lh + dy), txt, font=f, fill=col if col else ((c or fill) + (255,)),
                       stroke_width=stroke, stroke_fill=col if col else INK + (255,)); x += tw(txt, f)
        return im
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        out = Image.alpha_composite(out, draw((0, 0, 0, 215), 4).filter(ImageFilter.GaussianBlur(10)))
        out = Image.alpha_composite(out, draw((0, 0, 0, 200), 2).filter(ImageFilter.GaussianBlur(2)))
    return Image.alpha_composite(out, draw(None))


def shadowed(w, h, radius, fill=WHITE + (255,), blur=16, drop=10, dark=120, m=40):
    """A rounded card with a soft drop shadow; returns the image and its margin."""
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + drop, m + w, m + h + drop), radius, fill=(0, 0, 20, dark))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), radius, fill=fill)
    return im, m


def tag_img(text, size=44):
    f = font(size); w = int(tw(text, f)) + 104; h = int(size * 2)
    im, m = shadowed(w, h, h // 2, blur=8, drop=8); d = ImageDraw.Draw(im)
    d.ellipse((m + 30, m + h / 2 - 10, m + 50, m + h / 2 + 10), fill=ORANGE + (255,))
    d.text((m + 70, m + h / 2 - size * 0.74), text, font=f, fill=NAVY + (255,))
    return im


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


def slam(p, s0=1.45, bk=2.0):
    return s0 - (s0 - 1) * back(p, bk) if p < 1 else 1.0


def flash(fr, a):
    if a > 0:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * min(1, a)))))


_plate = None


def plate():
    global _plate
    if _plate is None:
        _plate = Image.open(os.path.join(LAYERS, "s5_plate.jpg")).convert("RGBA").resize((W, H), Image.LANCZOS)
    return _plate.copy()


def logo_img(scale=1.3):
    logo = Image.open(os.path.join(LAYERS, "s5_logo.png")).convert("RGBA")
    logo.putalpha(logo.getchannel("R").point(lambda v: max(0, min(255, int((v - 60) * 255 / 110)))))   # keep the white/orange letters only
    return logo.resize((int(logo.width * scale), int(logo.height * scale)), Image.LANCZOS)


def menu_sheet():
    """The wrong answer: a ten-row price menu, taller than the screen."""
    rh, head = 172, 230; w, h = 900, head + rh * len(MENU10) + 50
    im, m = shadowed(w, h, 44, blur=24, drop=14, dark=150); d = ImageDraw.Draw(im)
    d.text((m + 60, m + 56), "OUR PACKAGES", font=font(64), fill=NAVY + (255,))
    d.text((m + 62, m + 138), "Pick one…", font=font(40, P600), fill=GREY + (255,))
    for i, (name, price) in enumerate(MENU10):
        y = m + head + i * rh
        d.line((m + 60, y, m + w - 60, y), fill=(224, 228, 240, 255), width=3)
        d.text((m + 60, y + 46), name, font=font(60), fill=NAVY + (255,))
        ps = f"${price}"; d.text((m + w - 60 - tw(ps, font(56, P700)), y + 50), ps, font=font(56, P700), fill=GREY + (255,))
    return im


def size_card(letter, title, sub, picked=False):
    w, h = 880, 200
    im, m = shadowed(w, h, 44); d = ImageDraw.Draw(im)
    if picked:
        d.rounded_rectangle((m, m, m + w, m + h), 44, outline=ORANGE + (255,), width=9)
    d.ellipse((m + 40, m + 40, m + 160, m + 160), fill=(ORANGE if picked else NAVY) + (255,))
    f = font(70); d.text((m + 100 - tw(letter, f) / 2, m + 100 - 52), letter, font=f, fill=WHITE + (255,))
    d.text((m + 196, m + 34), title, font=font(70), fill=NAVY + (255,))
    d.text((m + 198, m + 122), sub, font=font(40, P600), fill=GREY + (255,))
    if picked:                               # a tick on the right
        cx, cy = m + w - 96, m + h / 2
        d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), fill=ORANGE + (255,))
        d.line((cx - 17, cy + 1, cx - 5, cy + 14, cx + 18, cy - 13), fill=WHITE + (255,), width=9, joint="curve")
    return im


def ticket_img(t):
    """The ticket at time t: lines land one by one, the card grows and the total counts up."""
    rh, top, w = 74, 32, 900
    rows = [(i, name, price, t0) for i, (name, price, t0) in enumerate(TICKET) if t >= t0]
    grow = sum(1.0 if i == 0 else out3(pr(t, t0, 0.14)) for i, _, _, t0 in rows)   # rows as a smooth count
    h = int(top + rh * grow + 20 + 116 + 12)
    im, m = shadowed(w, h, 40, blur=20, drop=12, dark=140); d = ImageDraw.Draw(im)
    total = float(TICKET[0][1]); bump = 0.0
    for i, name, price, t0 in rows:
        y = m + top + rh * i; ly = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(ly); a = 1.0
        if i == 0:
            dl.text((m + 48, y + 4), name, font=font(52), fill=NAVY + (255,)); ps = f"${price}"; pf = font(52)
        else:                                # the line fades in once the card has opened room for it
            a = pr(t, t0 + 0.07, 0.13); total += price * out3(pr(t, t0, 0.3)); bump = max(bump, 1 - pr(t, t0, 0.32))
            dl.text((m + 48, y + 2), "+", font=font(52), fill=ORANGE + (255,)); dl.text((m + 98, y + 8), name, font=font(46, P700), fill=NAVY + (255,))
            ps = f"+${price}"; pf = font(48)
        dl.text((m + w - 48 - tw(ps, pf), y + 6), ps, font=pf, fill=NAVY + (255,))
        if a < 1:                            # (drawing with a transparent fill would punch holes in the card)
            ly.putalpha(ly.getchannel("A").point(lambda v, a=a: int(v * a)))
        im.alpha_composite(ly)
    d = ImageDraw.Draw(im)
    y = m + h - 116 - 12
    d.line((m + 48, y, m + w - 48, y), fill=(214, 220, 236, 255), width=3)
    d.text((m + 48, y + 34), "TOTAL", font=font(50), fill=NAVY + (255,))
    big = (1 - pr(t, T_RAIN + g(3), 0.4)) if t >= T_RAIN + g(3) else 0.0          # the final total lands harder
    f = font(int(86 * (1 + 0.12 * bump + 0.2 * big)))
    ts = f"${int(round(total))}"; d.text((m + w - 48 - tw(ts, f), y + 62 - f.size * 0.64), ts, font=f, fill=ORANGE + (255,))
    return im, m


def jump_pill():
    """$199 -> $479"""
    a, c = f"${TICKET[0][1]}", f"${TOTAL}"; fa, fc = font(70), font(84)
    wa, wc = int(tw(a, fa)), int(tw(c, fc)); w, h = wa + wc + 250, 150
    im, m = shadowed(w, h, 75, blur=14, drop=10); d = ImageDraw.Draw(im)
    d.text((m + 54, m + h / 2 - 52), a, font=fa, fill=NAVY + (255,))
    x = m + 54 + wa + 30; y = m + h / 2
    d.line((x, y, x + 78, y), fill=ORANGE + (255,), width=12); d.polygon([(x + 66, y - 26), (x + 100, y), (x + 66, y + 26)], fill=ORANGE + (255,))
    d.text((m + w - 54 - wc, m + h / 2 - 62), c, font=fc, fill=ORANGE + (255,))
    return im


L = {}


def layers():
    L["new_big"] = text_img(["New detailer?"], 124, stroke=8)
    L["new_tag"] = tag_img("New detailer?")
    L["question"] = text_img(["[[How many packages]]", "should you offer?"], 96, stroke=8)
    L["sheet"] = menu_sheet()
    L["not10"] = text_img(["Not 10."], 250, stroke=14).rotate(5, expand=True, resample=Image.BICUBIC)
    L["three"] = text_img(["3"], 700, fill=ORANGE, max_w=1000)
    L["packages"] = text_img(["packages."], 150)
    for word, sub, _ in SIZES:
        L[word] = text_img([f"[[{word}]]"], 210, stroke=12); L[sub] = text_img([sub], 70, stroke=7)
    L["menu_head"] = text_img(["3 packages."], 124)
    L["cards"] = [size_card(w[0], w[:-1], s) for w, s, _ in SIZES]
    L["card_m"] = size_card("M", "Medium", "Wash + interior", picked=True)
    L["easy1"] = text_img(["Easy to pick."], 88); L["easy2"] = text_img(["[[Easy to price.]]"], 88)
    L["cap_add"] = text_img(["Then give them", "[[tons of options.]]"], 88, stroke=8)
    L["cap_rain"] = text_img(["Every add-on", "[[grows the ticket.]]"], 88, stroke=8)
    L["jump"] = jump_pill()
    L["cap_punch"] = text_img(["Same driveway.", "[[Bigger ticket.]]"], 100, stroke=8)
    L["logo"] = logo_img(); L["runs"] = text_img(["runs all of it."], 100)


def overlay_at(t):
    """Everything drawn over (or instead of) the footage from 0 to T_PHONES. Returns RGBA."""
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T_GAG:                                            # hook: the question
        if t < 1.0:
            put(fr, L["new_big"], W / 2, 1100, slam(pr(t, -0.08, 0.2)))
        else:
            put(fr, L["new_tag"], W / 2, 1010, 1.0, pr(t, 1.0, 0.1))
            p = pr(t, 1.0, 0.18); put(fr, L["question"], W / 2, 1215, slam(p, 1.35), min(1, p * 3))
    elif t < T_THREE:                                        # the wrong answer: a menu that never ends
        u = t - T_GAG; d = T_THREE - T_GAG; fr = plate()
        fr.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 24, 150)))
        sp = pr(u, 0.0, 0.5); scroll = 760 * (sp * sp * (3 - 2 * sp))          # scrolls through all ten, then stops dead
        amp = 9 * max(0, 1 - pr(u, 0.5, 0.3)) * (u >= 0.5)                      # the stamp shakes it
        put(fr, L["sheet"], W / 2 + amp * math.sin(u * 90), 210 + L["sheet"].height / 2 - 40 - scroll + amp * math.cos(u * 70))
        p = pr(u, 0.5, 0.16)
        if p > 0:
            fr.alpha_composite(Image.new("RGBA", (W, H), (6, 8, 30, int(150 * min(1, p * 2)))))
            put(fr, L["not10"], W / 2, 940, 1.8 - 0.8 * back(p, 2.0) if p < 1 else 1.0, min(1, p * 3))
        flash(fr, pr(u, d - 0.07, 0.07) if u > d - 0.07 else 0)
    elif t < T_S:                                            # the right answer
        u = t - T_THREE; fr = plate()
        p = pr(u, 0.02, 0.26); put(fr, L["three"], W / 2, 760, 1.6 - 0.6 * back(p, 2.0) if p < 1 else 1 + 0.02 * (u - 0.28), min(1, p * 3))
        p = pr(u, g(1), 0.2); put(fr, L["packages"], W / 2, 1180 + 60 * (1 - out3(p)), 1.0, min(1, p * 2.5))
        flash(fr, 1 - u / 0.13)
    elif t < T_MENU:                                         # small / medium / large over the work
        word, sub, t0 = [s for s in SIZES if t >= s[2]][-1]; p = pr(t, t0, 0.15)
        put(fr, L[word], W / 2, 960, slam(p, 1.5), min(1, p * 3))
        p = pr(t, t0 + 0.08, 0.15); put(fr, L[sub], W / 2, 1150 + 30 * (1 - out3(p)), 1.0, min(1, p * 2.5))
    elif t < T_ADD:                                          # the menu: three cards
        u = t - T_MENU; fr = plate()
        p = pr(u, 0.0, 0.2); put(fr, L["menu_head"], W / 2, 380, slam(p, 1.3), min(1, p * 3))
        pick = u >= g(4)                                     # Medium gets picked on the last beat
        for i, card in enumerate(L["cards"]):
            p = pr(u, 0.04 + 0.07 * i, 0.26); c = L["card_m"] if (pick and i == 1) else card
            s = 1.0 + (0.05 * (1 - pr(u, g(4), 0.25)) + 0.02 if (pick and i == 1) else 0)
            put(fr, c, W / 2, 660 + 232 * i + 90 * (1 - out3(p)), s, min(1, p * 2.5))
        p = pr(u, 0.14, 0.16); put(fr, L["easy1"], W / 2, 1385, slam(p, 1.25), min(1, p * 3))
        p = pr(u, 0.86, 0.16); put(fr, L["easy2"], W / 2, 1490, slam(p, 1.25), min(1, p * 3))
    elif t < T_PUNCH:                                        # add-ons: the ticket grows
        im, m = ticket_img(t); p = pr(t, T_ADD, 0.2)
        put(fr, im, 90 - m + im.width / 2, 236 - m + im.height / 2 + 50 * (1 - out3(p)), 1.0, min(1, p * 2.5))
        cap = L["cap_add"] if t < T_RAIN else L["cap_rain"]; t0 = T_ADD + 0.05 if t < T_RAIN else T_RAIN
        p = pr(t, t0, 0.16); put(fr, cap, W / 2, 1330, slam(p, 1.25), min(1, p * 3))
    elif t < T_DOS:                                          # the punchline
        p = pr(t, T_PUNCH, 0.18); put(fr, L["jump"], W / 2, 330, slam(p, 1.4), min(1, p * 3))
        p = pr(t, T_PUNCH + 0.1, 0.16); put(fr, L["cap_punch"], W / 2, 1290, slam(p, 1.25), min(1, p * 3))
    else:                                                    # DetailerOS runs all of it
        u = t - T_DOS; fr = plate()
        lp = pr(u, 0.03, 0.3); put(fr, L["logo"], W / 2, 800, 1.5 - 0.5 * back(lp, 2.0) if lp < 1 else 1 + 0.012 * (u - 0.33), min(1, lp * 3))
        tp = pr(u, 0.3, 0.22); put(fr, L["runs"], W / 2, 985 + 50 * (1 - tp) ** 3, 1.0, min(1, tp * 2.5))
        flash(fr, 1 - u / 0.13)
    return fr


# ---------- segment builders ----------
def seg_clip(out, src, ss, d, zoom=1.0, ax=0.5, ay=0.5, grade="", push=0.0):
    """Footage, tone-mapped if HLG. push: extra scale reached by the end of the shot, for energy on short shots."""
    zw, zh = int(W * zoom / 2) * 2, int(H * zoom / 2) * 2
    vf = ((b.HLG if b.is_hlg(src) else "format=yuv420p") + f",scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={zw}:{zh},crop={W}:{H}:{int((zw-W)*ax)}:{int((zh-H)*ay)},fps=30" + grade)
    if push:
        z = f"(1+{push}*t/{d})"; vf += f",scale=eval=frame:w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':flags=bilinear,crop={W}:{H}"
    b.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d + 0.3), "-i", src, "-vf", vf + ",format=yuv420p", *b.ENC, "-frames:v", str(round(d * FPS)), out])


def seg_blank(out, d):
    """Navy filler under the fully drawn sections (the overlay covers it)."""
    b.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0d1440:s={W}x{H}:r=30", *b.ENC, "-frames:v", str(round(d * FPS)), out])


def phone_bg(path, head):
    img = plate(); tx = text_img([head], 124, max_w=940); img.alpha_composite(tx, ((W - tx.width) // 2, 110))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((b.PH_X - 22, b.PH_Y + 12, b.PH_X + b.PH_W + 22, b.PH_Y + b.PH_H + 64), 96, fill=(0, 0, 20, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(36))); d = ImageDraw.Draw(img)
    d.rounded_rectangle((b.PH_X - 23, b.PH_Y - 23, b.PH_X + b.PH_W + 23, b.PH_Y + b.PH_H + 23), 95, fill=(96, 118, 176, 255))
    d.rounded_rectangle((b.PH_X - 20, b.PH_Y - 20, b.PH_X + b.PH_W + 20, b.PH_Y + b.PH_H + 20), 92, fill=(18, 20, 28, 255))
    img.convert("RGB").save(path)


# ---------- the cut ----------
PUSH = dict(push=0.07)
ADDR_BLUR = [(170, 80, 470, 78)]            # the customer address on the checkout screen (phone pixels)
# (kind, start time, ...): "clip" src, source time, opts · "blank" · "phone" src, source time, headline, opts · "end"
SHOTS = [
    ("clip", 0.0, T(67), 1.7, PUSH), ("clip", g(2), T(17), 1.5, PUSH), ("clip", g(4), T(20), 3.3, PUSH), ("clip", g(6), T(71), 2.0, PUSH),
    ("blank", T_GAG),                                                           # menu gag + "3 packages."
    ("clip", T_S, T(81), 0.7, PUSH), ("clip", T_M, T(98), 3.6, dict(push=0.07, grade=",eq=brightness=0.05:contrast=1.05")),
    ("clip", T_L, T(101), 0.3, PUSH),
    ("blank", T_MENU),                                                          # the three cards
    ("clip", T_ADD, J(53), 3.5, dict(zoom=1.08, ay=0.25)), ("clip", T_ADD + 1.0, J(43), 90.7, dict(zoom=1.08, ay=0.3)),
    ("clip", T_RAIN, T(72), 2.5, dict(zoom=1.3, ax=0.0, ay=0.75)), ("clip", T_RAIN + g(2.5), T(104), 1.0, dict(zoom=1.1, ay=0.6, push=0.05)),
    ("clip", T_PUNCH, T(1), 3.35, dict(push=0.05)),
    ("blank", T_DOS),                                                           # DetailerOS sting
    ("phone", T_PHONES, STORE, 20.55, "Packages.", {}), ("phone", g(50), STORE, 24.75, "Add-ons.", {}),
    ("phone", g(54), STORE, 52.5, "Scheduling.", {}), ("phone", g(57), BOOK, 13.0, "Quotes.", {}),
    ("phone", g(60), STORE, 61.35, "Payment.", dict(blurs=ADDR_BLUR)),
    ("end", T_END),
]
# narrator: (file, time the clip starts). List lines are cut into words so each lands on its own cut.
VO = [("h1", 0.12), ("h2", T_GAG + 0.53), ("three", T_THREE + 0.1), ("small", T_S - 0.02), ("medium", T_M + 0.03), ("large", T_L + 0.02),
      ("h4", T_MENU + 0.12), ("a1", T_ADD + 0.08), ("a2", T_PUNCH + 0.18), ("d1", T_DOS + 0.1),
      ("packages", T_PHONES + 0.08), ("addons", g(50) + 0.01), ("scheduling", g(54) - 0.01), ("quotes", g(57) + 0.04), ("payment", g(60) + 0.06),
      (END_VO, T_END + 0.25)]
# effects: (name, time, gain[, pitch]) — kept off the narrator's words
SFX = ([("foam_short", 0.0, 0.3), ("scratch_short", T_GAG - 0.03, 0.55)]
       + [("tick", T_GAG + 0.05 + 0.075 * i, 0.38, 1.0 + 0.09 * i) for i in range(6)]
       + [("whoosh", T_THREE - 0.1, 0.55), ("impact", T_THREE, 0.6), ("pop", T_THREE + g(1), 0.4),
          ("tick", T_S, 0.4), ("tick", T_M, 0.4, 1.12), ("tick", T_L, 0.4, 1.26),
          ("whoosh", T_MENU - 0.06, 0.4), ("tap", T_MENU + g(4), 0.55),
          ("pop", TICKET[1][2], 0.4), ("pop", TICKET[2][2], 0.4, 1.12), ("pop", TICKET[3][2], 0.5, 1.26), ("pop", TICKET[4][2], 0.5, 1.41),
          ("pop", TICKET[5][2], 0.5, 1.59), ("kaching", T_RAIN + g(3), 0.5),
          ("whoosh", T_DOS - 0.1, 0.6), ("impact", T_DOS, 0.6),
          ("tick", T_PHONES, 0.5), ("tick", g(50), 0.5), ("tick", g(54), 0.5), ("tick", g(57), 0.5), ("tick", g(60), 0.5), ("kaching", g(60) + 0.5, 0.22),
          ("whoosh", T_END - 0.08, 0.55), ("impact", T_END, 0.4)])

if __name__ == "__main__":
    DUR = T_END + END_D
    starts = [s[1] for s in SHOTS] + [DUR]
    mask = os.path.join(WORK, "mask.png"); b.phone_mask(mask)
    part_a, part_b = [], []
    for i, s in enumerate(SHOTS):
        kind, t0 = s[0], s[1]; d = starts[i + 1] - t0; out = os.path.join(WORK, f"{i:02d}.mp4")
        if kind == "clip":
            seg_clip(out, s[2], s[3], d, **s[4])
        elif kind == "blank":
            seg_blank(out, d)
        elif kind == "phone":
            bg = os.path.join(WORK, f"bg{i:02d}.png"); phone_bg(bg, s[4]); b.seg_phone(out, s[2], s[3], d, bg, mask, **s[5])
        elif kind == "end":
            b.seg_dos_end(out, END_D)
        (part_a if t0 < T_PHONES - 1e-6 else part_b).append(out)

    def concat(files, out):
        lst = out + ".txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
        b.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])

    # the overlay timeline, drawn once over the first part
    layers(); od = os.path.join(WORK, "ov"); os.makedirs(od, exist_ok=True); n_a = round(T_PHONES * FPS)
    for n in range(n_a):
        overlay_at(n / FPS).save(os.path.join(od, f"f{n:04d}.png"), compress_level=1)
    a_raw, a_out = os.path.join(WORK, "a_raw.mp4"), os.path.join(WORK, "a.mp4"); concat(part_a, a_raw)
    b.run(["ffmpeg", "-v", "error", "-y", "-i", a_raw, "-framerate", "30", "-i", os.path.join(od, "f%04d.png"),
           "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", *b.ENC, "-frames:v", str(n_a), a_out])
    video = os.path.join(WORK, "video.mp4"); concat([a_out] + part_b, video)
    print(f"cut {len(SHOTS)} shots, {DUR:.2f}s")

    # ---------- audio ----------
    # music runs from the top (its last hit is the end card) and drops out under the menu gag; it ducks under voice and effects
    args = ["-i", video, "-i", os.path.join(A, "music.mp3")]
    fc = (f"[1:a]atrim=0:{DUR + 0.2},asetpts=PTS-STARTPTS,volume=0.62,"
          f"volume='if(between(t,{T_GAG - 0.04:.3f},{T_THREE - 0.02:.3f}),0.07,1)':eval=frame,apad=whole_dur={DUR}[bed];")
    i, lab = 2, ""
    for e in SFX:
        name, at, gain = e[:3]; rate = e[3] if len(e) > 3 else 1.0
        p = next(q for q in (os.path.join(CRAFT_SFX, name + ".wav"), os.path.join(OLD_SFX, name + ".wav")) if os.path.exists(q))
        args += ["-i", p]; ms = int(max(0, at) * 1000)
        pitch = f"asetrate={int(44100 * rate)},aresample=44100," if rate != 1.0 else ""
        fc += f"[{i}:a]{pitch}aformat=sample_rates=44100:channel_layouts=stereo,volume={gain},adelay={ms}|{ms}[s{i}];"; lab += f"[s{i}]"; i += 1
    fc += f"{lab}amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=1.3,asplit[sfx][sc];"
    vl = ""
    for name, at in VO:
        args += ["-i", name if os.path.isabs(name) else os.path.join(A, "vo", name + ".wav")]; ms = int(at * 1000)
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
