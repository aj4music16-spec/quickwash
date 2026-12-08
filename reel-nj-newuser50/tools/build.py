"""Write index.html and compositions/*.html from tools/cues.json (made by tools/vo_plan.py), so every cut and every graphic sits
on the frame of its spoken word.  Usage: python3 -I tools/build.py   (then: npx hyperframes@0.9.27 check)
Edit copy and styling here, not in the generated HTML. (Pattern: reel-orlando/tools/build.py.)"""
import json, math, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); cut = C["cuts"]; q = C["cues"]; END = C["film_end"]
fr = lambda t: round(t * 30)
s = lambda t: f"{math.floor(fr(t) / 30 * 1e4 + 1e-9) / 1e4:.4f}".rstrip("0").rstrip(".")     # a start never rounds late
d = lambda a, b: f"{(fr(b) - fr(a)) / 30 + 0.002:.4f}".rstrip("0").rstrip(".")              # back-to-back pieces overlap 2 ms
ORDER = ["h1", "p1", "p2", "p3", "v1", "c1", "e1", "end"]
FILE = {"h1": "h1-grille-van", "p1": "p1-foam-handwash", "p2": "p2-interior-door", "p3": "p3-roof-finish",
        "v1": "v1-van-reveal", "c1": "c1-rinse-gloss", "e1": "e1-hero-van"}
NOTE = {"h1": "detailer mitt-washing the foamed grille, QuickWash van behind (IMG_6406 7.60 s, plate blurred)",
        "p1": "QuickWash: detailer hand-washing the foamed Volvo, wide (IMG_6405 1.00 s)",
        "p2": "Detail: detailer (QuickWash hoodie) working the interior through the open driver door (IMG_2032 0.00 s)",
        "p3": "Full Detail: detailer finishing the roof, wet glossy hood, Manhattan skyline (IMG_3734 1.20 s, plate blurred)",
        "v1": "dolly past the QuickWash van logo to the detailer at the Durango (IMG_3730 0.40 s, plate blurred)",
        "c1": "rinse strips the foam to gloss, QuickWash van behind (IMG_6398 16.20 s, plate blurred)",
        "e1": "the clean wet Volvo front, QuickWash van behind (IMG_6399 15.30 s, plate blurred)"}
nxt = {k: cut[ORDER[i + 1]] for i, k in enumerate(ORDER[:-1])}

HEAD = """<template>
  <style>
    #root { position: absolute; inset: 0; overflow: hidden; background: #000; }
    .shot { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; }
    /* legibility without slabs: gentle navy gradient scrims over the footage + a soft text shadow */
    .tscrim { position: absolute; left: 0; top: 0; width: 1080px; height: 1000px; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 40, 0.62) 0%, rgba(0, 0, 40, 0.42) 50%, rgba(0, 0, 40, 0) 100%); }
    .bscrim { position: absolute; left: 0; top: 760px; width: 1080px; height: 1160px; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 40, 0) 0%, rgba(0, 0, 40, 0.5) 22%, rgba(0, 0, 40, 0.66) 50%, rgba(0, 0, 40, 0.6) 100%); }
    .txt { position: absolute; z-index: 3; font-family: Poppins, sans-serif; color: #ffffff;
      text-shadow: 0 3px 18px rgba(0, 0, 20, 0.55), 0 1px 2px rgba(0, 0, 20, 0.5); }
    .txt span { display: block; white-space: nowrap; }
    .chip { position: absolute; z-index: 3; height: 68px; padding: 0 28px 0 22px; display: flex; align-items: center; gap: 12px;
      border-radius: 34px; background: #e85d00; color: #ffffff; font-family: Poppins, sans-serif; font-weight: 700;
      font-size: 36px; line-height: 1; letter-spacing: 0.01em; white-space: nowrap; box-shadow: 0 6px 24px rgba(0, 0, 30, 0.3); }
    .chip svg { width: 28px; height: 37px; display: block; flex: none; }
@CSS@  </style>
  <div id="root" data-composition-id="@ID@" data-width="1080" data-height="1920">
"""
TAIL = """  </div>
  <script>
    (function () {
      const F = (f) => f / 30;
      const tl = gsap.timeline({ paused: true });
@JS@      window.__timelines = window.__timelines || {};
      window.__timelines["@ID@"] = tl;
    })();
  </script>
</template>
"""
def head(css, i): return HEAD.replace("@CSS@", css).replace("@ID@", i)
def tail(js, i): return TAIL.replace("@JS@", js).replace("@ID@", i)
def videos(a, b, t0):
    out = []; ids = ORDER[ORDER.index(a):ORDER.index(b) + 1]
    for k in ids:
        st = cut[k] - t0; en = nxt[k] - t0
        out.append(f'    <!-- {k}: {NOTE[k]} -->\n    <video id="{k}" class="clip shot" src="assets/footage/{FILE[k]}.mp4" data-start="{s(st)}" '
                   f'data-duration="{d(st, en)}" data-media-start="0" data-track-index="0" muted playsinline></video>')
    return "\n".join(out) + "\n"
L = lambda t, t0: s(t - t0)                                   # a film cue as a composition-local time

PIN = ('<svg viewBox="0 0 34 44" aria-hidden="true"><path d="M17 1C8.2 1 1 8 1 16.8 1 28.5 17 43 17 43s16-14.5 16-26.2C33 8 25.8 1 17 1z" '
       'fill="#ffffff" /><circle cx="17" cy="16.5" r="6" fill="#ff6600" /></svg>')
files = {}

# ---- 1. HOOK (frame 0 = thumbnail: chip + offer already up; "50% OFF" punches on "half off")
t0, t1 = 0.0, cut["p1"]; Ln = t1 - t0
files["hook"] = head("""    #hk-chip { left: 72px; top: 196px; }
    #hk-scrim { background: linear-gradient(180deg, rgba(0, 0, 40, 0.74) 0%, rgba(0, 0, 40, 0.56) 40%, rgba(0, 0, 40, 0) 100%); }
    #hk-big { left: 64px; top: 262px; color: var(--accent, #ff6600); font-weight: 700; font-size: 196px; line-height: 1; letter-spacing: -0.035em;
      text-shadow: 0 6px 30px rgba(0, 0, 20, 0.5), 0 1px 2px rgba(0, 0, 20, 0.4); }
    #hk-sub { left: 74px; top: 478px; font-weight: 600; font-size: 58px; line-height: 1.12; letter-spacing: -0.01em; }
""", "hook") + videos("h1", "h1", t0) + f"""    <div id="hk-scrim" class="tscrim" data-layout-ignore></div>
    <div id="hk-chip" class="clip chip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1">{PIN}<span>New Jersey</span></div>
    <div id="hk-big" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>50% OFF</span></div>
    <div id="hk-sub" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3"><span>every package · new users</span></div>
""" + tail(f"""      // "Your first one's half off": the headline punches on "half" (film {q['half']:.3f})
      tl.fromTo("#hk-big", {{ scale: 1, transformOrigin: "0% 60%" }}, {{ scale: 1.1, duration: F(3), ease: "power2.out", immediateRender: false }}, {s(q['half'])});
      tl.to("#hk-big", {{ scale: 1, duration: F(9), ease: "back.out(2)" }}, {s(q['half'] + 3 / 30)});
""", "hook")

# ---- 2. PACKAGES (three shots; a price row lands on each package's spoken name and stays)
t0, t1 = cut["p1"], cut["v1"]; Ln = t1 - t0
ROWS = [("Quick", "QuickWash", "$99", "$49.50"), ("Detail", "Detail", "$249", "$124.50"), ("Full", "Full Detail", "$399", "$199.50")]
rows = "\n".join(
    f'    <div id="pk-r{i + 1}" class="clip pk-row" data-start="0" data-duration="{d(0, Ln)}" data-track-index="{2 + i}" style="top: {956 + 124 * i}px">'
    f'<span class="pk-name">{n}</span><span class="pk-old">{o}<i class="pk-strike"></i></span><span class="pk-new">{nw}</span></div>'
    for i, (_, n, o, nw) in enumerate(ROWS))
files["packages"] = head("""    #pk-chip { left: 72px; top: 196px; }
    /* three fixed rows, x 72-930, pitch 124 px, block y 956-1314, on the bottom scrim */
    .pk-row { position: absolute; left: 72px; width: 858px; height: 112px; z-index: 3; display: flex; align-items: center; gap: 20px; opacity: 0;
      font-family: Poppins, sans-serif; color: #ffffff; white-space: nowrap; text-shadow: 0 3px 18px rgba(0, 0, 20, 0.6), 0 1px 2px rgba(0, 0, 20, 0.5); }
    .pk-name { flex: 1 1 auto; font-weight: 600; font-size: 52px; line-height: 1; letter-spacing: -0.01em; }
    .pk-old { position: relative; flex: none; font-weight: 600; font-size: 46px; line-height: 1; color: rgba(255, 255, 255, 0.82); }
    .pk-strike { position: absolute; left: -6px; right: -6px; top: 50%; height: 6px; margin-top: -3px; border-radius: 3px; background: var(--accent, #ff6600);
      transform-origin: 0 50%; transform: rotate(-12deg) scaleX(0); box-shadow: 0 1px 4px rgba(0, 0, 20, 0.4); }
    .pk-new { flex: none; display: inline-block; font-weight: 700; font-size: 96px; line-height: 1; letter-spacing: -0.03em; color: var(--accent, #ff6600);
      text-shadow: 0 4px 22px rgba(0, 0, 20, 0.6), 0 1px 2px rgba(0, 0, 20, 0.5); }
""", "packages") + videos("p1", "p3", t0) + f"""    <div id="pk-tscrim" class="tscrim" data-layout-ignore style="height: 620px"></div>
    <div id="pk-bscrim" class="bscrim" data-layout-ignore></div>
    <div id="pk-chip" class="clip chip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1"><span>New users · 50% off</span></div>
{rows}
""" + tail(f"""      // row N lands on the frame of its package's spoken name (local = film - {t0:.3f}); all three parts are up on that frame
      const ROW = [{", ".join(L(q[w], t0) for w, _, _, _ in ROWS)}];
      ROW.forEach((t, i) => {{
        const r = `#pk-r${{i + 1}}`;
        tl.set(r, {{ opacity: 1 }}, t);
        tl.fromTo(`${{r}} .pk-name`, {{ x: -36 }}, {{ x: 0, duration: F(6), ease: "power4.out" }}, t);
        tl.fromTo(`${{r}} .pk-new`, {{ scale: 1.4, transformOrigin: "100% 70%" }}, {{ scale: 1, duration: F(9), ease: "back.out(1.9)" }}, t);
        tl.fromTo(`${{r}} .pk-strike`, {{ scaleX: 0, rotation: -12 }}, {{ scaleX: 1, rotation: -12, duration: F(6), ease: "power2.out" }}, t + F(2));
        if (i > 0) tl.fromTo(`#pk-r${{i}}`, {{ opacity: 1 }}, {{ opacity: 0.86, duration: F(4), ease: "power1.out", immediateRender: false }}, t);
      }});
""", "packages")

# ---- 3. EVERY PACKAGE + WE COME TO YOU (the van dolly)
t0, t1 = cut["v1"], cut["c1"]; Ln = t1 - t0
files["every"] = head("""    #ev-scrim { background: linear-gradient(180deg, rgba(0, 0, 40, 0.74) 0%, rgba(0, 0, 40, 0.6) 45%, rgba(0, 0, 40, 0) 100%); }
    #ev-h { left: 72px; top: 196px; font-weight: 700; font-size: 84px; line-height: 1; letter-spacing: -0.02em; }
    #ev-big { left: 64px; top: 288px; color: var(--accent, #ff6600); font-weight: 700; font-size: 176px; line-height: 1; letter-spacing: -0.035em; opacity: 0;
      text-shadow: 0 6px 30px rgba(0, 0, 20, 0.5), 0 1px 2px rgba(0, 0, 20, 0.4); }
    #ev-come { left: 72px; top: 492px; height: 76px; font-size: 44px; border-radius: 38px; background: #ffffff; color: var(--navy, #000099); opacity: 0; }
    #ev-come svg path { fill: var(--navy, #000099); }
""", "every") + videos("v1", "v1", t0) + f"""    <div id="ev-scrim" class="tscrim" data-layout-ignore></div>
    <div id="ev-h" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1"><span>Every package</span></div>
    <div id="ev-big" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>50% OFF</span></div>
    <div id="ev-come" class="clip chip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3">{PIN}<span>We come to you.</span></div>
""" + tail(f"""      // "Every package" on the cut (film {t0:.3f}); "50% OFF" on "fifty" ({q['fifty']:.3f}); the "We come to you." pill on "we" ({q['come']:.3f})
      tl.fromTo("#ev-h", {{ y: 26 }}, {{ y: 0, duration: F(6), ease: "power4.out" }}, 0);
      tl.set("#ev-big", {{ opacity: 1 }}, {L(q['fifty'], t0)});
      tl.fromTo("#ev-big", {{ scale: 1.3, transformOrigin: "0% 60%" }}, {{ scale: 1, duration: F(9), ease: "back.out(1.9)" }}, {L(q['fifty'], t0)});
      tl.set("#ev-come", {{ opacity: 1 }}, {L(q['come'], t0)});
      tl.fromTo("#ev-come", {{ x: -40 }}, {{ x: 0, duration: F(7), ease: "power4.out" }}, {L(q['come'], t0)});
""", "every")

# ---- 4. CODE (the rinse; the NEWUSER50 ticket lands on "code")
t0, t1 = cut["c1"], cut["e1"]; Ln = t1 - t0
TICKET_CSS = """    /* coupon: white ticket, half-circle notches cut left and right, dashed inner rule */
    .tk { position: absolute; z-index: 3; background: #ffffff; border-radius: 28px; font-family: Poppins, sans-serif; text-align: center;
      -webkit-mask: radial-gradient(circle at 0 50%, transparent 26px, #000 27px) left / 51% 100% no-repeat,
                    radial-gradient(circle at 100% 50%, transparent 26px, #000 27px) right / 51% 100% no-repeat;
      mask: radial-gradient(circle at 0 50%, transparent 26px, #000 27px) left / 51% 100% no-repeat,
            radial-gradient(circle at 100% 50%, transparent 26px, #000 27px) right / 51% 100% no-repeat; }
    .tk-wrap { position: absolute; z-index: 3; filter: drop-shadow(0 10px 28px rgba(0, 0, 30, 0.45)); }
    .tk-in { position: absolute; inset: 14px 40px; border: 3px dashed rgba(0, 0, 153, 0.28); border-radius: 18px; }
"""
files["code"] = head(TICKET_CSS + """    #cd-wrap { left: 75px; top: 214px; width: 840px; height: 336px; opacity: 0; }
    #cd-tk { left: 0; top: 0; width: 840px; height: 336px; }
    #cd-lab { position: absolute; left: 0; right: 0; top: 46px; color: #e85d00; font-weight: 700; font-size: 38px; line-height: 1; letter-spacing: 0.14em; }
    #cd-code { position: absolute; left: 0; right: 0; top: 112px; color: var(--navy, #000099); font-weight: 700; font-size: 110px; line-height: 1; letter-spacing: 0.03em; }
    #cd-foot { position: absolute; left: 0; right: 0; top: 248px; color: var(--navy, #000099); font-weight: 600; font-size: 38px; line-height: 1; letter-spacing: 0.01em; }
""", "code") + videos("c1", "c1", t0) + f"""    <div id="cd-scrim" class="tscrim" data-layout-ignore style="height: 760px"></div>
    <div id="cd-wrap" class="clip tk-wrap" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1">
      <div id="cd-tk" class="tk"><div class="tk-in"></div><div id="cd-lab">SIGN UP · USE CODE</div><div id="cd-code">NEWUSER50</div><div id="cd-foot">50% off every package</div></div>
    </div>
""" + tail(f"""      // the ticket lands on "code" (film {q['code']:.3f}), fully readable on that frame, settles in 8 frames
      tl.set("#cd-wrap", {{ opacity: 1 }}, {L(q['code'], t0)});
      tl.fromTo("#cd-wrap", {{ scale: 0.86, rotation: -3, transformOrigin: "50% 50%" }}, {{ scale: 1, rotation: 0, duration: F(9), ease: "back.out(1.8)" }}, {L(q['code'], t0)});
""", "code")

# ---- 5. END CARD (hero car + van under a soft navy scrim; everything up within 8 frames of "Download", then holds)
t0 = cut["e1"]; Ln = END - t0
files["end"] = head(TICKET_CSS + """    #en-scrim { position: absolute; inset: 0; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 112, 0.9) 0%, rgba(0, 0, 100, 0.82) 45%, rgba(0, 4, 90, 0.62) 68%, rgba(0, 4, 70, 0.32) 100%); }
    #en-logo { position: absolute; left: 357px; top: 190px; width: 276px; height: 276px; z-index: 3; border-radius: 52px; background: #ffffff; overflow: hidden;
      box-shadow: 0 10px 34px rgba(0, 0, 30, 0.4); }
    #en-logo img { width: 276px; height: 276px; display: block; }
    #en-h { left: 60px; width: 870px; top: 506px; text-align: center; font-weight: 700; line-height: 1.04; letter-spacing: -0.02em; }
    #en-h .a { font-size: 70px; }
    #en-h .b { font-size: 104px; color: var(--accent, #ff6600); letter-spacing: -0.03em; }
    #en-badges { position: absolute; left: 60px; width: 870px; top: 808px; z-index: 3; display: flex; justify-content: center; align-items: center; gap: 26px; }
    #en-badges img { height: 96px; width: auto; display: block; }
    #en-wrap { left: 105px; top: 950px; width: 780px; height: 130px; }
    #en-tk { left: 0; top: 0; width: 780px; height: 130px; display: flex; align-items: center; justify-content: center; gap: 26px;
      -webkit-mask: radial-gradient(circle at 0 50%, transparent 18px, #000 19px) left / 51% 100% no-repeat,
                    radial-gradient(circle at 100% 50%, transparent 18px, #000 19px) right / 51% 100% no-repeat;
      mask: radial-gradient(circle at 0 50%, transparent 18px, #000 19px) left / 51% 100% no-repeat,
            radial-gradient(circle at 100% 50%, transparent 18px, #000 19px) right / 51% 100% no-repeat; }
    #en-tk .tk-in { inset: 10px 28px; border-radius: 14px; }
    #en-code { color: var(--navy, #000099); font-weight: 700; font-size: 60px; line-height: 1; letter-spacing: 0.04em; }
    #en-off { color: #e85d00; font-weight: 700; font-size: 30px; line-height: 1.08; text-align: left; }
    #en-off span { display: block; white-space: nowrap; }
    #en-fine { left: 60px; width: 870px; top: 1112px; text-align: center; font-weight: 600; font-size: 34px; line-height: 1; color: rgba(255, 255, 255, 0.9); }
""", "end") + videos("e1", "e1", t0) + f"""    <div id="en-scrimclip" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1" style="position: absolute; inset: 0" data-layout-ignore><div id="en-scrim"></div></div>
    <div id="en-logoclip" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2" style="position: absolute; inset: 0" data-layout-ignore>
      <div id="en-logo"><img src="assets/app/logo.png" alt="QuickWash" /></div>
    </div>
    <div id="en-h" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3"><span class="a">Download the</span><span class="b">QuickWash app</span><span class="a">today.</span></div>
    <div id="en-badges" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="4">
      <img id="en-ios" src="assets/app/app-store-badge.svg" alt="Download on the App Store" />
      <img id="en-and" src="assets/app/google-play-badge.svg" alt="Get it on Google Play" />
    </div>
    <div id="en-wrap" class="clip tk-wrap" data-start="0" data-duration="{d(0, Ln)}" data-track-index="5">
      <div id="en-tk" class="tk"><div class="tk-in"></div><div id="en-code">NEWUSER50</div><div id="en-off"><span>50% off</span><span>every package</span></div></div>
    </div>
    <div id="en-fine" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="6"><span>New users only.</span></div>
""" + tail(f"""      // the card starts on "Download" (film {t0:.3f}): scrim + headline on frame 0, logo, badges, code and fine print by frame 8
      tl.fromTo("#en-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: F(5), ease: "power2.out" }}, 0);
      tl.fromTo("#en-h > span", {{ y: 30 }}, {{ y: 0, duration: F(7), ease: "power4.out", stagger: F(1) }}, 0);
      tl.fromTo("#en-logo", {{ scale: 0.6, opacity: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, opacity: 1, duration: F(10), ease: "back.out(1.7)" }}, F(1));
      tl.fromTo(["#en-ios", "#en-and"], {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: F(7), ease: "power4.out", stagger: F(2) }}, F(4));
      tl.fromTo("#en-wrap", {{ opacity: 0, scale: 0.88, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: F(9), ease: "back.out(1.8)" }}, F(6));
      tl.fromTo("#en-fine", {{ opacity: 0 }}, {{ opacity: 1, duration: F(5), ease: "power1.out" }}, F(8));
""", "end")

for k, v in files.items(): open(f"compositions/{k}.html", "w").write(v)

host = lambda i, a, b, z, tr=1: (f'      <div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-start="{s(a)}" '
                                 f'data-duration="{d(a, b)}"\n        data-track-index="{tr}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: {z}"></div>')
index = f"""<!doctype html>
<html
  lang="en"
  data-composition-variables='[
    {{"id":"navy","type":"color","label":"Brand navy","default":"#000099"}},
    {{"id":"accent","type":"color","label":"Brand orange","default":"#ff6600"}}
  ]'
>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf") format("truetype"); }}
      @font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf") format("truetype"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; font-family: Poppins, sans-serif; }}
      #stage {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <!-- QuickWash, New Jersey: new users get 50% off every package with code NEWUSER50. 1080x1920, 30 fps, {fr(END)} frames.
         Every cut and graphic lands on its spoken word (tools/vo_plan.py -> tools/cues.json -> tools/build.py). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{s(END)}" data-width="1080" data-height="1920">
      <div id="stage" data-layout-ignore></div>
      <!-- 1. HOOK: detailer at the grille, QuickWash van behind; "New Jersey" chip + "50% OFF" from frame 0 -->
{host("hook", 0, cut["p1"], 1)}
      <!-- 2. PACKAGES: QuickWash / Detail / Full Detail, a price row on each spoken name -->
{host("packages", cut["p1"], cut["v1"], 2)}
      <!-- 3. EVERY PACKAGE, 50% OFF + WE COME TO YOU: the van dolly -->
{host("every", cut["v1"], cut["c1"], 3)}
      <!-- 4. CODE: the rinse; the NEWUSER50 ticket on "code" -->
{host("code", cut["c1"], cut["e1"], 4)}
      <!-- 5. END CARD on "Download" -->
{host("end", cut["e1"], END, 5)}
      <!-- premix: ElevenLabs bed (reel-race bed2) + Liam (eleven_v3) + nat sound, ducked, -14 LUFS (tools/mix.py) -->
      <audio id="mix" class="clip" data-start="0" data-duration="{s(END)}" data-track-index="4" data-volume="1" src="assets/audio/mix.m4a"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)
print("wrote index.html +", ", ".join(files), "| end", END, fr(END), "frames")
