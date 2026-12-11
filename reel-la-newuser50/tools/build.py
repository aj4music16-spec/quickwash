"""Write index.html and compositions/*.html from tools/cues.json (made by tools/vo_plan.py), so every cut and every graphic sits
on the frame of its spoken word.  Usage: python3 -I tools/build.py   (then: npx hyperframes@0.9.27 check)
Edit copy and styling here, not in the generated HTML. (Pattern: reel-orlando/tools/build.py.) City variant (Los Angeles) of reel-nj-newuser50:
only the hook chip text and the hook VO differ. Revision 3: the client's new opening (hook: h1 -> v1 with "We come to you." on "comes";
packages: c1 under "You can choose any of these packages below!"; "Every package" on c2)."""
import json, math, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); cut = C["cuts"]; q = C["cues"]; END = C["film_end"]
fr = lambda t: round(t * 30)
s = lambda t: f"{math.floor(fr(t) / 30 * 1e4 + 1e-9) / 1e4:.4f}".rstrip("0").rstrip(".")     # a start never rounds late
d = lambda a, b: f"{(fr(b) - fr(a)) / 30 + 0.002:.4f}".rstrip("0").rstrip(".")              # back-to-back pieces overlap 2 ms
CITY = "Los Angeles"                                            # the hook's pin chip (the only on-screen city text)
ORDER = ["h1", "v1", "c1", "p1", "p2", "p3", "c2", "a1", "e1", "end"]
FILE = {"h1": "h1-grille-van", "v1": "v1-van-reveal", "c1": "c1-rinse-gloss", "p1": "p1-foam-handwash", "p2": "p2-interior-door",
        "p3": "p3-roof-finish", "c2": "c2-clean-front", "a1": "a1-rinse-blur", "e1": "e1-hero-van"}
NOTE = {"h1": "detailer mitt-washing the foamed grille, QuickWash van behind (IMG_6406 7.60 s, plate blurred)",
        "p1": "QuickWash: detailer hand-washing the foamed Volvo, wide (IMG_6405 1.00 s)",
        "p2": "Detail: detailer (QuickWash hoodie) working the interior through the open driver door (IMG_2032 0.00 s)",
        "p3": "Full Detail: detailer finishing the roof, wet glossy hood, Manhattan skyline (IMG_3734 1.20 s, plate blurred)",
        "v1": "dolly past the QuickWash van logo to the detailer at the Durango (IMG_3730 0.40 s, plate blurred)",
        "c1": "rinse strips the foam to gloss, van behind (IMG_6398 16.20 s, plate 485 7752 blurred; restored from e816d08)",
        "c2": "the clean, glossy Volvo front three-quarter, no plate in frame (IMG_6432 2.40 s; reel-qw01's trim)",
        "a1": "app-section background: the rinse (IMG_6398 14.00 s), heavily blurred in ffmpeg, under a navy tint",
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

# ---- 1. HOOK (frame 0 = thumbnail: chip + offer already up). h1 under "<City>! New to QuickWash?", the van dolly (v1) from "We're";
# "We come to you." lands on "comes"; "50% OFF" punches on "half off". The chip stays up through the hook.
t0, t1 = 0.0, cut["c1"]; Ln = t1 - t0
files["hook"] = head("""    #hk-chip { left: 72px; top: 196px; }
    #hk-scrim { background: linear-gradient(180deg, rgba(0, 0, 40, 0.74) 0%, rgba(0, 0, 40, 0.56) 40%, rgba(0, 0, 40, 0) 100%); }
    #hk-big { left: 64px; top: 262px; color: var(--accent, #ff6600); font-weight: 700; font-size: 196px; line-height: 1; letter-spacing: -0.035em;
      text-shadow: 0 6px 30px rgba(0, 0, 20, 0.5), 0 1px 2px rgba(0, 0, 20, 0.4); }
    #hk-sub { left: 74px; top: 478px; font-weight: 600; font-size: 58px; line-height: 1.12; letter-spacing: -0.01em; }
    /* "We come to you." headline: white Poppins Bold with the orange-dot pin, under the offer block */
    #hk-come { left: 66px; top: 596px; display: flex; align-items: center; gap: 22px; opacity: 0; }
    #hk-come svg { width: 62px; height: 81px; display: block; flex: none; filter: drop-shadow(0 4px 14px rgba(0, 0, 20, 0.5)); }
    #hk-come span { font-weight: 700; font-size: 92px; line-height: 1; letter-spacing: -0.025em; }
""", "hook") + videos("h1", "v1", t0) + f"""    <div id="hk-scrim" class="tscrim" data-layout-ignore style="height: 1080px"></div>
    <div id="hk-chip" class="clip chip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1">{PIN}<span>{CITY}</span></div>
    <div id="hk-big" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>50% OFF</span></div>
    <div id="hk-sub" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3"><span>every package · new users</span></div>
    <div id="hk-come" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="4">{PIN}<span>We come to you.</span></div>
""" + tail(f"""      // cut to the van on "We're" (film {cut['v1']:.3f}); "We come to you." lands on "comes" ({q['comes']:.3f}): pin drops, words rise
      tl.set("#hk-come", {{ opacity: 1 }}, {s(q['comes'])});
      tl.fromTo("#hk-come span", {{ y: 46, opacity: 0 }}, {{ y: 0, opacity: 1, duration: F(7), ease: "power4.out" }}, {s(q['comes'])});
      tl.fromTo("#hk-come svg", {{ y: -60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: F(9), ease: "back.out(2.2)" }}, {s(q['comes'])});
      // "the first one is half off": the headline punches on "half" ({q['half']:.3f})
      tl.fromTo("#hk-big", {{ scale: 1, transformOrigin: "0% 60%" }}, {{ scale: 1.12, duration: F(3), ease: "power2.out", immediateRender: false }}, {s(q['half'])});
      tl.to("#hk-big", {{ scale: 1, duration: F(9), ease: "back.out(2)" }}, {s(q['half'] + 3 / 30)});
""", "hook")

# ---- 2. PACKAGES (c1 under "You can choose any of these packages below!" with the "Choose your package" header; then three shots,
# a price row landing on each package's spoken name and staying)
t0, t1 = cut["c1"], cut["c2"]; Ln = t1 - t0
ROWS = [("Quick", "QuickWash", "$99", "$49.50"), ("Detail", "Detail", "$249", "$124.50"), ("Full", "Full Detail", "$399", "$199.50")]
rows = "\n".join(
    f'    <div id="pk-r{i + 1}" class="clip pk-row" data-start="0" data-duration="{d(0, Ln)}" data-track-index="{3 + i}" style="top: {968 + 120 * i}px">'
    f'<span class="pk-name">{n}</span><span class="pk-old">{o}<i class="pk-strike"></i></span><span class="pk-new">{nw}</span></div>'
    for i, (_, n, o, nw) in enumerate(ROWS))
CHEV = '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M8 14l12 12 12-12" fill="none" stroke="#ff6600" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" /></svg>'
files["packages"] = head("""    #pk-chip { left: 72px; top: 196px; }
    /* header over the rows: "Choose your package" + a down chevron ("below") */
    #pk-head { left: 72px; top: 862px; display: flex; align-items: center; gap: 14px; opacity: 0; }
    #pk-head span { font-weight: 700; font-size: 60px; line-height: 1; letter-spacing: -0.015em; }
    #pk-head svg { width: 52px; height: 52px; display: block; flex: none; }
    /* three fixed rows, x 72-930, pitch 120 px, block y 968-1316, on the bottom scrim */
    .pk-row { position: absolute; left: 72px; width: 858px; height: 112px; z-index: 3; display: flex; align-items: center; gap: 20px; opacity: 0;
      font-family: Poppins, sans-serif; color: #ffffff; white-space: nowrap; text-shadow: 0 3px 18px rgba(0, 0, 20, 0.6), 0 1px 2px rgba(0, 0, 20, 0.5); }
    .pk-name { flex: 1 1 auto; font-weight: 700; font-size: 62px; line-height: 1; letter-spacing: -0.01em; }
    .pk-old { position: relative; flex: none; font-weight: 600; font-size: 46px; line-height: 1; color: rgba(255, 255, 255, 0.82); }
    .pk-strike { position: absolute; left: -6px; right: -6px; top: 50%; height: 6px; margin-top: -3px; border-radius: 3px; background: var(--accent, #ff6600);
      transform-origin: 0 50%; transform: rotate(-12deg) scaleX(0); box-shadow: 0 1px 4px rgba(0, 0, 20, 0.4); }
    .pk-new { flex: none; display: inline-block; font-weight: 700; font-size: 96px; line-height: 1; letter-spacing: -0.03em; color: var(--accent, #ff6600);
      text-shadow: 0 4px 22px rgba(0, 0, 20, 0.6), 0 1px 2px rgba(0, 0, 20, 0.5); }
""", "packages") + videos("c1", "p3", t0) + f"""    <div id="pk-tscrim" class="tscrim" data-layout-ignore style="height: 620px"></div>
    <div id="pk-bscrim" class="bscrim" data-layout-ignore style="top: 680px; height: 1240px"></div>
    <div id="pk-chip" class="clip chip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1"><span>New users · 50% off</span></div>
    <div id="pk-head" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>Choose your package</span>{CHEV}</div>
{rows}
""" + tail(f"""      // the header on "You" (film {q['You']:.3f}; the cut is on "You", or just before it in the pause after "off!" when the van dolly
      // ran out); the chevron nods down for "below". Row N lands on the frame of its package's spoken name (local = film - {t0:.3f})
      const HD = {L(q['You'], t0)};
      tl.set("#pk-head", {{ opacity: 1 }}, HD);
      tl.fromTo("#pk-head span", {{ x: -36 }}, {{ x: 0, duration: F(7), ease: "power4.out" }}, HD);
      tl.fromTo("#pk-head svg", {{ y: -18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: F(8), ease: "back.out(2.4)" }}, HD + F(3));
      tl.fromTo("#pk-head svg", {{ y: 0 }}, {{ y: 12, duration: F(5), ease: "power1.inOut", yoyo: true, repeat: 3, immediateRender: false }}, HD + F(14));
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

# ---- 3. EVERY PACKAGE, 50% OFF (the clean, glossy Volvo)
t0, t1 = cut["c2"], cut["a1"]; Ln = t1 - t0
files["every"] = head("""    #ev-scrim { background: linear-gradient(180deg, rgba(0, 0, 40, 0.74) 0%, rgba(0, 0, 40, 0.6) 45%, rgba(0, 0, 40, 0) 100%); }
    #ev-h { left: 72px; top: 196px; font-weight: 700; font-size: 84px; line-height: 1; letter-spacing: -0.02em; }
    #ev-big { left: 64px; top: 288px; color: var(--accent, #ff6600); font-weight: 700; font-size: 176px; line-height: 1; letter-spacing: -0.035em; opacity: 0;
      text-shadow: 0 6px 30px rgba(0, 0, 20, 0.5), 0 1px 2px rgba(0, 0, 20, 0.4); }
""", "every") + videos("c2", "c2", t0) + f"""    <div id="ev-scrim" class="tscrim" data-layout-ignore></div>
    <div id="ev-h" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1"><span>Every package</span></div>
    <div id="ev-big" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>50% OFF</span></div>
""" + tail(f"""      // "Every package" on the cut (film {t0:.3f}); "50% OFF" on "fifty" ({q['fifty']:.3f})
      tl.fromTo("#ev-h", {{ y: 26 }}, {{ y: 0, duration: F(6), ease: "power4.out" }}, 0);
      tl.set("#ev-big", {{ opacity: 1 }}, {L(q['fifty'], t0)});
      tl.fromTo("#ev-big", {{ scale: 1.3, transformOrigin: "0% 60%" }}, {{ scale: 1, duration: F(9), ease: "back.out(1.9)" }}, {L(q['fifty'], t0)});
""", "every")

# ---- 4. APP PROOF (real screenshots; blurred rinse behind a navy tint)
t0, t1 = cut["a1"], cut["e1"]; Ln = t1 - t0
TICKET_CSS = """    /* coupon: white ticket, half-circle notches cut left and right, dashed inner rule */
    .tk { position: absolute; z-index: 3; background: #ffffff; border-radius: 28px; font-family: Poppins, sans-serif; text-align: center;
      -webkit-mask: radial-gradient(circle at 0 50%, transparent 26px, #000 27px) left / 51% 100% no-repeat,
                    radial-gradient(circle at 100% 50%, transparent 26px, #000 27px) right / 51% 100% no-repeat;
      mask: radial-gradient(circle at 0 50%, transparent 26px, #000 27px) left / 51% 100% no-repeat,
            radial-gradient(circle at 100% 50%, transparent 26px, #000 27px) right / 51% 100% no-repeat; }
    .tk-wrap { position: absolute; z-index: 3; filter: drop-shadow(0 10px 28px rgba(0, 0, 30, 0.45)); }
    .tk-in { position: absolute; inset: 14px 40px; border: 3px dashed rgba(0, 0, 153, 0.28); border-radius: 18px; }
"""
SC = 420 / 1320                       # phone screen 420x862 shows the 1320x2708 crops (status bar cut off) at 0.3182
TAP = lambda i: f'<div id="{i}" class="tap"><s></s><b></b></div>'
files["app"] = head(TICKET_CSS + f"""    #ap-tint {{ position: absolute; inset: 0; z-index: 2;
      background: radial-gradient(circle at 80% 30%, rgba(255, 102, 0, 0.22) 0%, rgba(255, 102, 0, 0) 40%),
                  linear-gradient(180deg, rgba(0, 0, 70, 0.78) 0%, rgba(0, 0, 90, 0.66) 50%, rgba(0, 0, 60, 0.8) 100%); }}
    .aph {{ left: 72px; top: 178px; font-weight: 700; font-size: 66px; line-height: 1; letter-spacing: -0.02em; opacity: 0; }}
    .aph b {{ color: var(--accent, #ff6600); font-weight: 700; }}
    /* step 1: the real "Select a service" block of the home screen (cropped: no name, QuickBucks or address) */
    #ap-card {{ position: absolute; left: 105px; top: 300px; width: 800px; height: 582px; z-index: 4; border-radius: 34px; overflow: hidden; background: #ffffff;
      box-shadow: 0 40px 80px rgba(0, 0, 40, 0.45); }}
    #ap-card img {{ width: 800px; height: 582px; display: block; }}
    #ap-card-hl {{ position: absolute; left: 31px; top: 62px; width: 738px; height: 157px; border-radius: 28px; border: 6px solid var(--accent, #ff6600);
      box-shadow: 0 0 26px rgba(255, 102, 0, 0.55); opacity: 0; }}
    /* steps 2-4: the phone. Clean drawn bezel; screen 420x862 */
    #ap-phone {{ position: absolute; left: 64px; top: 290px; width: 448px; height: 890px; z-index: 3; padding: 14px; border-radius: 70px;
      background: linear-gradient(160deg, #2a2d35 0%, #0c0d10 60%); opacity: 0;
      box-shadow: 0 0 0 3px #d4d1ca, 0 0 0 5px #eceae5, 0 60px 110px -30px rgba(0, 0, 30, 0.6), 0 20px 44px rgba(0, 0, 30, 0.35); }}
    #ap-screen {{ position: relative; width: 420px; height: 862px; border-radius: 56px; overflow: hidden; background: #ffffff; }}
    #ap-ui {{ position: absolute; left: 0; top: 0; width: 1320px; height: 2708px; transform: scale({SC:.6f}); transform-origin: 0 0; }}
    #ap-ui > img {{ position: absolute; left: 0; top: 0; width: 1320px; height: 2708px; display: block; }}
    #ap-s-check, #ap-s-promo {{ opacity: 0; }}
    #ap-island {{ position: absolute; left: 150px; top: 12px; width: 120px; height: 34px; border-radius: 17px; background: #050507; }}
    .hl {{ position: absolute; opacity: 0; }}
    #ap-hl-chip {{ left: 44px; top: 1458px; width: 508px; height: 116px; border-radius: 58px; box-shadow: 0 0 0 14px rgba(255, 102, 0, 0.55), 0 0 70px 24px rgba(255, 102, 0, 0.45); }}
    #ap-hl-lines {{ left: 14px; top: 1828px; width: 1292px; height: 176px; border-radius: 30px; border: 12px solid var(--accent, #ff6600); background: rgba(255, 102, 0, 0.1); }}
    .tap {{ position: absolute; width: 230px; height: 230px; margin: -115px 0 0 -115px; opacity: 0; }}
    .tap b {{ position: absolute; inset: 40px; border-radius: 50%; background: rgba(255, 255, 255, 0.6); border: 9px solid rgba(0, 0, 153, 0.75); box-shadow: 0 10px 30px rgba(0, 0, 60, 0.3); }}
    .tap s {{ position: absolute; inset: 0; border-radius: 50%; border: 9px solid var(--accent, #ff6600); }}
    #ap-tap1 {{ width: 110px; height: 110px; margin: -55px 0 0 -55px; }}
    #ap-tap1 b {{ inset: 18px; border-width: 5px; }}
    #ap-tap1 s {{ border-width: 5px; }}
    /* right column: the price callout */
    #ap-old {{ left: 544px; top: 404px; font-weight: 600; font-size: 66px; line-height: 1; color: rgba(255, 255, 255, 0.85); opacity: 0; }}
    #ap-old span {{ position: relative; display: inline-block; }}
    #ap-strike {{ position: absolute; left: -8px; right: -8px; top: 50%; height: 8px; margin-top: -4px; border-radius: 4px; background: var(--accent, #ff6600);
      transform-origin: 0 50%; transform: rotate(-12deg) scaleX(0); }}
    #ap-new {{ left: 538px; top: 490px; color: var(--accent, #ff6600); font-weight: 700; font-size: 104px; line-height: 1; letter-spacing: -0.03em; opacity: 0;
      text-shadow: 0 6px 30px rgba(0, 0, 20, 0.5); }}
    #ap-with {{ left: 546px; top: 622px; font-weight: 600; font-size: 38px; line-height: 1; opacity: 0; }}
    #ap-tkw {{ left: 540px; top: 676px; width: 390px; height: 96px; opacity: 0; }}
    #ap-tk {{ left: 0; top: 0; width: 390px; height: 96px; display: flex; align-items: center; justify-content: center;
      -webkit-mask: radial-gradient(circle at 0 50%, transparent 15px, #000 16px) left / 51% 100% no-repeat, radial-gradient(circle at 100% 50%, transparent 15px, #000 16px) right / 51% 100% no-repeat;
      mask: radial-gradient(circle at 0 50%, transparent 15px, #000 16px) left / 51% 100% no-repeat, radial-gradient(circle at 100% 50%, transparent 15px, #000 16px) right / 51% 100% no-repeat; }}
    #ap-tk .tk-in {{ inset: 9px 24px; border-radius: 12px; }}
    #ap-tk b {{ position: relative; color: var(--navy, #000099); font-weight: 700; font-size: 50px; line-height: 1; letter-spacing: 0.04em; }}
    #ap-tax {{ left: 546px; top: 796px; font-weight: 600; font-size: 34px; line-height: 1; color: rgba(255, 255, 255, 0.88); opacity: 0; }}
    /* magnified real lines from the promo checkout */
    #ap-mag {{ position: absolute; left: 64px; top: 1196px; width: 866px; height: 128px; z-index: 4; border-radius: 24px; background: #ffffff; overflow: hidden;
      box-shadow: 0 0 0 5px var(--accent, #ff6600), 0 24px 50px rgba(0, 0, 30, 0.45); opacity: 0; }}
    #ap-mag img {{ position: absolute; left: 12px; top: 11px; width: 842px; height: 105px; display: block; }}
""", "app") + videos("a1", "a1", t0) + f"""    <div id="ap-tintclip" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1" style="position: absolute; inset: 0" data-layout-ignore><div id="ap-tint"></div></div>
    <div id="ap-h1" class="clip txt aph" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span>Sign up.</span></div>
    <div id="ap-h2" class="clip txt aph" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3"><span>Pick your package.</span></div>
    <div id="ap-h3" class="clip txt aph" data-start="0" data-duration="{d(0, Ln)}" data-track-index="4"><span>Use code <b>NEWUSER50</b></span></div>
    <div id="ap-dev" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="5" style="position: absolute; inset: 0" data-layout-allow-overflow data-layout-allow-overlap data-layout-ignore>
      <div id="ap-phone">
        <div id="ap-screen">
          <div id="ap-ui">
            <img id="ap-s-slot" src="assets/app/screen-slot.png" alt="QuickWash: Book an Appointment, Wednesday Dec 9th, 10:00 AM, Book This Slot" />
            <img id="ap-s-check" src="assets/app/screen-checkout.png" alt="QuickWash checkout: Have a Promo Code?, QuickWash $99.00, Total Due $105.56" />
            <img id="ap-s-promo" src="assets/app/screen-promo.png" alt="QuickWash checkout with NEWUSER50: Discount (-$49.50), Subtotal $49.50, Tax $3.28, Total Due $52.78" />
            <div id="ap-hl-chip" class="hl"></div>
            <div id="ap-hl-lines" class="hl"></div>
            {TAP("ap-tap2")}
            {TAP("ap-tap3")}
          </div>
          <div id="ap-island"></div>
        </div>
      </div>
      <div id="ap-card"><img src="assets/app/svc-list.png" alt="QuickWash: Select a service. QuickWash $99.00, Detail $249.00, Full Detail $399.00" /><div id="ap-card-hl"></div>{TAP("ap-tap1")}</div>
      <div id="ap-mag"><img src="assets/app/discount-lines.png" alt="Discount (-$49.50), Subtotal $49.50" /></div>
    </div>
    <div id="ap-old" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="6"><span>$99<i id="ap-strike"></i></span></div>
    <div id="ap-new" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="7"><span>$49.50</span></div>
    <div id="ap-with" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="8"><span>with code</span></div>
    <div id="ap-tkw" class="clip tk-wrap" data-start="0" data-duration="{d(0, Ln)}" data-track-index="9"><div id="ap-tk" class="tk"><div class="tk-in"></div><b>NEWUSER50</b></div></div>
    <div id="ap-tax" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="10"><span>QuickWash · + tax</span></div>
""" + tail(f"""      // local = film - {t0:.3f}. Cues from Liam's line: pick {q['pick']:.3f}, package {q['package']:.3f}, and {q['and']:.3f}, use {q['tappromo']:.3f},
      // code {q['code']:.3f} (the NEWUSER50 checkout + headline), New {q['New']:.3f} (price callout), at {q['at']:.3f} (magnified lines)
      const C = {{ pick: {L(q['pick'], t0)}, pkg: {L(q['package'], t0)}, slot: {L(q['slot'], t0)}, tslot: {L(q['tapslot'], t0)}, and: {L(q['and'], t0)},
        tpromo: {L(q['tappromo'], t0)}, code: {L(q['code'], t0)}, nw: {L(q['New'], t0)}, at: {L(q['at'], t0)} }};
      const tap = (sel, x, y, t) => {{
        tl.set(sel, {{ left: x, top: y, opacity: 1 }}, t);
        tl.fromTo(`${{sel}} b`, {{ scale: 0.6 }}, {{ scale: 1, duration: F(4), ease: "power2.out" }}, t);
        tl.fromTo(`${{sel}} s`, {{ scale: 0.5, opacity: 1 }}, {{ scale: 1.5, opacity: 0, duration: F(12), ease: "power2.out" }}, t);
        tl.to(sel, {{ opacity: 0, duration: F(4) }}, t + F(9));
      }};
      // step 1: "Just sign up," -> the service list rises in
      tl.set("#ap-h1", {{ opacity: 1 }}, 0);
      tl.fromTo("#ap-h1", {{ y: 24 }}, {{ y: 0, duration: F(6), ease: "power4.out" }}, 0);
      tl.fromTo("#ap-card", {{ y: 120, opacity: 0 }}, {{ y: 0, opacity: 1, duration: F(9), ease: "expo.out" }}, 0);
      // "pick your package," -> headline; tap + outline on QuickWash $99
      tl.set("#ap-h1", {{ opacity: 0 }}, C.pick); tl.set("#ap-h2", {{ opacity: 1 }}, C.pick);
      tl.fromTo("#ap-h2", {{ y: 24 }}, {{ y: 0, duration: F(6), ease: "power4.out" }}, C.pick);
      tap("#ap-tap1", 400, 140, C.pkg);
      tl.to("#ap-card-hl", {{ opacity: 1, duration: F(3) }}, C.pkg);
      // the card hands over to the phone (time-slot sheet): card shrinks onto the phone screen, phone settles
      tl.to("#ap-card", {{ x: -27, y: 4, scale: 0.525, transformOrigin: "0% 0%", duration: F(8), ease: "power3.inOut" }}, C.slot);
      tl.to("#ap-card", {{ opacity: 0, duration: F(4) }}, C.slot + F(5));
      tl.fromTo("#ap-phone", {{ opacity: 0, scale: 0.94, transformOrigin: "50% 40%" }}, {{ opacity: 1, scale: 1, duration: F(8), ease: "power3.out" }}, C.slot + F(2));
      tap("#ap-tap2", 660, 1976, C.tslot);
      // checkout (before the promo); tap "Have a Promo Code?"
      tl.to("#ap-s-check", {{ opacity: 1, duration: F(4), ease: "power1.inOut" }}, C.and);
      tap("#ap-tap3", 265, 1622, C.tpromo);
      // "code": the NEWUSER50 checkout is up on this frame; chip ring; headline
      tl.set("#ap-s-promo", {{ opacity: 1 }}, C.code);
      tl.set("#ap-hl-chip", {{ opacity: 1 }}, C.code);
      tl.set("#ap-h2", {{ opacity: 0 }}, C.code); tl.set("#ap-h3", {{ opacity: 1 }}, C.code);
      tl.fromTo("#ap-h3", {{ y: 24 }}, {{ y: 0, duration: F(6), ease: "power4.out" }}, C.code);
      tl.fromTo("#ap-phone", {{ scale: 1 }}, {{ scale: 1.03, duration: F(10), ease: "power2.out", immediateRender: false }}, C.code);
      // "New User Fifty": $99 struck -> $49.50, with code NEWUSER50, + tax
      tl.set("#ap-old", {{ opacity: 1 }}, C.nw);
      tl.fromTo("#ap-strike", {{ scaleX: 0, rotation: -12 }}, {{ scaleX: 1, rotation: -12, duration: F(6), ease: "power2.out" }}, C.nw + F(2));
      tl.set("#ap-new", {{ opacity: 1 }}, C.nw + F(3));
      tl.fromTo("#ap-new", {{ scale: 1.35, transformOrigin: "0% 70%" }}, {{ scale: 1, duration: F(9), ease: "back.out(1.9)" }}, C.nw + F(3));
      tl.set(["#ap-with", "#ap-tkw"], {{ opacity: 1 }}, C.nw + F(6));
      tl.fromTo("#ap-tkw", {{ scale: 0.85, transformOrigin: "0% 50%" }}, {{ scale: 1, duration: F(8), ease: "back.out(1.8)" }}, C.nw + F(6));
      tl.set("#ap-tax", {{ opacity: 1 }}, C.nw + F(9));
      // "at checkout": the Discount / Subtotal lines outlined in the phone and magnified below it
      tl.to("#ap-hl-chip", {{ opacity: 0, duration: F(4) }}, C.at);
      tl.set("#ap-hl-lines", {{ opacity: 1 }}, C.at);
      tl.fromTo("#ap-mag", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: F(8), ease: "expo.out" }}, C.at);
""", "app")

# ---- 5. END CARD (hero car + van under a navy scrim; the real App Store header as a card; everything up by frame 9, then holds)
t0 = cut["e1"]; Ln = END - t0
files["end"] = head(TICKET_CSS + """    #en-scrim { position: absolute; inset: 0; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 112, 0.9) 0%, rgba(0, 0, 100, 0.84) 50%, rgba(0, 4, 90, 0.66) 72%, rgba(0, 4, 70, 0.4) 100%); }
    #en-h { left: 60px; width: 870px; top: 186px; text-align: center; font-weight: 700; line-height: 1.04; letter-spacing: -0.02em; }
    #en-h .a { font-size: 64px; }
    #en-h .b { font-size: 98px; color: var(--accent, #ff6600); letter-spacing: -0.03em; }
    /* the real App Store listing header (crop: icon, title, publisher, Open, 13 ratings 5.0, age, category) */
    #en-store { position: absolute; left: 165px; top: 452px; width: 660px; height: 442px; z-index: 3; border-radius: 32px; overflow: hidden; background: #000;
      box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.16), 0 30px 60px rgba(0, 0, 30, 0.5); }
    #en-store img { width: 660px; height: 442px; display: block; }
    #en-badges { position: absolute; left: 60px; width: 870px; top: 924px; z-index: 3; display: flex; justify-content: center; align-items: center; gap: 26px; }
    #en-badges img { height: 88px; width: auto; display: block; }
    #en-wrap { left: 105px; top: 1042px; width: 780px; height: 120px; }
    #en-tk { left: 0; top: 0; width: 780px; height: 120px; display: flex; align-items: center; justify-content: center; gap: 26px;
      -webkit-mask: radial-gradient(circle at 0 50%, transparent 18px, #000 19px) left / 51% 100% no-repeat,
                    radial-gradient(circle at 100% 50%, transparent 18px, #000 19px) right / 51% 100% no-repeat;
      mask: radial-gradient(circle at 0 50%, transparent 18px, #000 19px) left / 51% 100% no-repeat,
            radial-gradient(circle at 100% 50%, transparent 18px, #000 19px) right / 51% 100% no-repeat; }
    #en-tk .tk-in { inset: 10px 28px; border-radius: 14px; }
    #en-code { position: relative; color: var(--navy, #000099); font-weight: 700; font-size: 58px; line-height: 1; letter-spacing: 0.04em; }
    #en-off { position: relative; color: #e85d00; font-weight: 700; font-size: 30px; line-height: 1.08; text-align: left; }
    #en-off span { display: block; white-space: nowrap; }
    #en-fine { left: 60px; width: 870px; top: 1190px; text-align: center; font-weight: 600; font-size: 34px; line-height: 1; color: rgba(255, 255, 255, 0.9); }
""", "end") + videos("e1", "e1", t0) + f"""    <div id="en-scrimclip" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="1" style="position: absolute; inset: 0" data-layout-ignore><div id="en-scrim"></div></div>
    <div id="en-h" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="2"><span class="a">Download the</span><span class="b">QuickWash app</span><span class="a">today.</span></div>
    <div id="en-storeclip" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="3" style="position: absolute; inset: 0" data-layout-ignore>
      <div id="en-store"><img src="assets/app/appstore-header.png" alt="App Store: QuickWash: On-Demand CarWash, Quickwash Technologies, Inc. 13 ratings, 5.0 stars, 4+, Lifestyle" /></div>
    </div>
    <div id="en-badges" class="clip" data-start="0" data-duration="{d(0, Ln)}" data-track-index="4">
      <img id="en-ios" src="assets/app/app-store-badge.svg" alt="Download on the App Store" />
      <img id="en-and" src="assets/app/google-play-badge.svg" alt="Get it on Google Play" />
    </div>
    <div id="en-wrap" class="clip tk-wrap" data-start="0" data-duration="{d(0, Ln)}" data-track-index="5">
      <div id="en-tk" class="tk"><div class="tk-in"></div><div id="en-code">NEWUSER50</div><div id="en-off"><span>50% off</span><span>every package</span></div></div>
    </div>
    <div id="en-fine" class="clip txt" data-start="0" data-duration="{d(0, Ln)}" data-track-index="6"><span>New users only.</span></div>
""" + tail(f"""      // the card starts on "Download" (film {t0:.3f}): scrim + headline on frame 0, store card, badges, code and fine print by frame 9
      tl.fromTo("#en-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: F(5), ease: "power2.out" }}, 0);
      tl.fromTo("#en-h > span", {{ y: 30 }}, {{ y: 0, duration: F(7), ease: "power4.out", stagger: F(1) }}, 0);
      tl.fromTo("#en-store", {{ scale: 0.88, opacity: 0, transformOrigin: "50% 50%" }}, {{ scale: 1, opacity: 1, duration: F(10), ease: "back.out(1.6)" }}, F(2));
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
    <!-- QuickWash, {CITY}: new users get 50% off every package with code NEWUSER50. 1080x1920, 30 fps, {fr(END)} frames.
         Every cut and graphic lands on its spoken word (tools/vo_plan.py -> tools/cues.json -> tools/build.py). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{s(END)}" data-width="1080" data-height="1920">
      <div id="stage" data-layout-ignore></div>
      <!-- 1. HOOK: detailer at the grille, then the van dolly on "We're"; "{CITY}" chip + "50% OFF" from frame 0, "We come to you." on "comes" -->
{host("hook", 0, cut["c1"], 1)}
      <!-- 2. PACKAGES: "Pick your package" on "You can choose..." (rinse to gloss), then QuickWash / Detail / Full Detail, a price row on each spoken name -->
{host("packages", cut["c1"], cut["c2"], 2)}
      <!-- 3. EVERY PACKAGE, 50% OFF: the clean Volvo -->
{host("every", cut["c2"], cut["a1"], 3)}
      <!-- 4. APP PROOF: real screenshots: service list -> time slot -> checkout -> NEWUSER50 applied ("code") -> $99 -> $49.50 -->
{host("app", cut["a1"], cut["e1"], 4)}
      <!-- 5. END CARD on "Download": App Store header card, badges, NEWUSER50 ticket -->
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
