"""Write index.html and compositions/*.html from tools/cues.json, so every cut, label and caption sits on its frame.
Usage: python3 -I tools/build.py [--hook a|b]   (default a; then: npx --yes hyperframes@0.9.27 check)
Edit copy, layout and styling here, not in the generated HTML.

The two variants differ ONLY in the hook composition (0-2.000 s, frames 0-59): --hook a makes index.html host
compositions/hook-a.html ("Jersey, keep your Sunday."), --hook b hosts compositions/hook-b.html ("Your driveway can be the car wash."). Same opening shot, same audio; every other host is byte-identical.

Text layers that never meet:
  1. hook text / CTA (upper safe area, y 196-700, x 72-930) over a gentle top gradient;
  2. VO captions (compositions/captions.html): current phrase only, centred in x 72-918, bottom-anchored at y 1290.
App beat (6.2-9.0): the real home screen (screen-home-clean.png) in reel-apptech's CSS phone on a navy ground; the screen
wakes on "Open" and one tap lands on the QuickWash service row on "pick". Nothing is added to the screenshot."""
import html, json, math, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); CUT = C["cuts"]; END = C["film_end"]; WORDS = C["words"]; SEC = C["sections"]; CUE = C["cue"]
ORDER = list(CUT)
fr = lambda t: round(t * 30)
s = lambda t: f"{math.floor(fr(t) / 30 * 1e4 + 1e-9) / 1e4:.4f}".rstrip("0").rstrip(".") or "0"
d = lambda a, b: f"{(fr(b) - fr(a)) / 30 + 0.002:.4f}".rstrip("0").rstrip(".")
nxt = {k: CUT[ORDER[i + 1]] for i, k in enumerate(ORDER[:-1])}
FILE = {"h1": "h1-wheel-foam", "v1": "v1-van-onsite", "v2": "v2-foam-van", "p1": "p1-mitt-grille", "p2": "p2-rinse-gloss",
        "c1": "c1-clean-side", "c2": "c2-clean-front"}
NOTE = {"h1": "pressure wand blasts the foam off the Volvo's front wheel (IMG_6386 4.60 s)",
        "v1": "the parked QuickWash van next to the customer's Volvo, city lot (IMG_6379 2.40 s, plates blurred)",
        "v2": "the Volvo blanketed in foam, QuickWash van behind (IMG_6395 0.30 s, plate blurred)",
        "p1": "detailer mitt-washes the grille, van behind (IMG_6406 7.60 s, plate blurred)",
        "p2": "pressure rinse strips the foam off the hood to black gloss, van behind (IMG_6398 15.20 s, plate blurred)",
        "c1": "tracking along the clean, dry side; van at the edge (IMG_6438 1.50 s)",
        "c2": "slow arc on the clean front corner (IMG_6432 2.40 s)"}
HOOKS = {"a": ["Jersey, keep", "your Sunday."], "b": ["Your driveway", "can be the", "car wash."]}

BASE = """    #root { position: absolute; inset: 0; overflow: hidden; background: #000; }
    .shot { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; }
    .tscrim { position: absolute; left: 0; top: 0; width: 1080px; height: 860px; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 40, 0.52) 0%, rgba(0, 0, 40, 0.36) 45%, rgba(0, 0, 40, 0) 100%); }
    .txt { position: absolute; z-index: 3; font-family: Poppins, sans-serif; color: #ffffff;
      text-shadow: 0 3px 18px rgba(0, 0, 12, 0.55), 0 1px 3px rgba(0, 0, 12, 0.55); }
    .txt span { display: block; white-space: nowrap; }
"""
HEAD = """<template>
  <style>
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
def videos(ids, t0):
    return "".join(f'    <!-- {k}: {NOTE[k]} -->\n    <video id="{k}" class="clip shot" src="assets/footage/{FILE[k]}.mp4" data-start="{s(CUT[k] - t0)}" '
                   f'data-duration="{d(CUT[k] - t0, nxt[k] - t0)}" data-media-start="0" data-track-index="0" muted playsinline></video>\n' for k in ids)
def enter(sel, t, dy=18, dur=8): return f'      tl.fromTo("{sel}", {{ opacity: 0, y: {dy} }}, {{ opacity: 1, y: 0, duration: F({dur}), ease: "power3.out" }}, {s(t)});\n'
def scene(cid, ids, t0, t1, css="", markup="", js="", scrim=True):
    return (HEAD.replace("@CSS@", BASE + css).replace("@ID@", cid) + videos(ids, t0) +
            (f'    <div id="{cid}-scrim" class="tscrim" data-layout-ignore></div>\n' if scrim else "") + markup + TAIL.replace("@JS@", js).replace("@ID@", cid))

files = {}
# ---- hook (A / B): same shot, only the text differs; on screen from frame 2 to the cut at 2.000 s
for v, lines in HOOKS.items():
    t0, t1 = SEC["hook"]; size = 104 if len(lines) == 2 else 96
    css = f"    #hk-h {{ left: 72px; top: 226px; font-weight: 700; font-size: {size}px; line-height: 1.04; letter-spacing: -0.025em; opacity: 0; }}\n"
    css += "    #hk-bar { position: absolute; left: 76px; top: 204px; width: 86px; height: 8px; border-radius: 4px; background: #ff6600; z-index: 3; opacity: 0; }\n"
    mk = (f'    <div id="hk-bar" class="clip" data-start="0" data-duration="{d(t0, t1)}" data-track-index="1"></div>\n'
          f'    <div id="hk-h" class="clip txt" data-start="0" data-duration="{d(t0, t1)}" data-track-index="2">' + "".join(f"<span>{html.escape(l)}</span>" for l in lines) + "</div>\n")
    js = enter("#hk-bar", 1 / 30, 0, 6) + enter("#hk-h", 2 / 30)
    files[f"hook-{v}"] = scene(f"hook-{v}", ["h1"], t0, t1, css, mk, js)
# ---- van on site, process: footage only (captions ride on top)
files["van"] = scene("van", ["v1", "v2"], *SEC["van"], scrim=False)
files["process"] = scene("process", ["p1", "p2"], *SEC["process"], scrim=False)
# ---- CTA over the clean car: logo tile, Download QuickWash, Check your ZIP, store badges
t0, t1 = SEC["cta"]; L = t1 - t0
css = """    #ct-logo { position: absolute; left: 72px; top: 200px; width: 150px; height: 150px; z-index: 3; border-radius: 32px; background: #ffffff;
      box-shadow: 0 8px 28px rgba(0, 0, 20, 0.35); opacity: 0; }
    #ct-logo img { position: absolute; left: 9px; top: 9px; width: 132px; height: 132px; display: block; }
    #ct-h { left: 72px; top: 378px; font-weight: 700; font-size: 74px; line-height: 1.06; letter-spacing: -0.02em; opacity: 0; }
    #ct-zip { position: absolute; left: 72px; top: 476px; z-index: 3; padding: 10px 30px 14px; border-radius: 40px; background: #e85d00;
      font-family: Poppins, sans-serif; font-weight: 700; font-size: 48px; line-height: 1.1; color: #ffffff; white-space: nowrap;
      box-shadow: 0 8px 26px rgba(0, 0, 20, 0.3); opacity: 0; }
    #ct-badges { position: absolute; left: 72px; top: 592px; z-index: 3; display: flex; gap: 20px; opacity: 0; }
    #ct-badges img { height: 84px; display: block; }
"""
mk = (f'    <div id="ct-logo" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="1"><img src="assets/app/logo.png" alt="QuickWash" /></div>\n'
      f'    <div id="ct-h" class="clip txt" data-start="0" data-duration="{d(0, L)}" data-track-index="2"><span>Download QuickWash</span></div>\n'
      f'    <div id="ct-zip" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="3">Check your ZIP.</div>\n'
      f'    <div id="ct-badges" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="4"><img src="assets/app/app-store-badge.svg" alt="Download on the App Store" />'
      f'<img src="assets/app/google-play-badge.svg" alt="Get it on Google Play" /></div>\n')
js = enter("#ct-logo", 3 / 30) + enter("#ct-h", 7 / 30) + enter("#ct-zip", 11 / 30) + enter("#ct-badges", 15 / 30)
files["cta"] = scene("cta", ["c1", "c2"], t0, t1, css, mk, js)

# ---- app beat (reel-apptech's CSS phone, real clean home screen)
t0, t1 = SEC["app"]; L = t1 - t0; OPEN = CUE["open"] - t0; TAP = CUE["tap"] - t0
files["app"] = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #000470; font-family: Inter, sans-serif; }}
    #ap-bg {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 32%, #0a0aa8 0%, #000099 38%, #000470 100%); }}
    #ap-grid {{ position: absolute; inset: 0;
      background-image: linear-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
      background-size: 60px 60px; background-position: 30px 30px; }}
    /* the device (reel-apptech): 632x1336, screen 600x1304 (screenshot 1320x2868 at 0.4545), shown at 0.7 */
    #ap-phone {{ position: absolute; left: 319px; top: 196px; width: 632px; height: 1336px; padding: 16px; border-radius: 96px; transform-origin: 0 0;
      background: linear-gradient(160deg, #2a2d35 0%, #0c0d10 60%);
      box-shadow: 0 0 0 3px #d4d1ca, 0 0 0 6px #eceae5, 0 70px 120px -30px rgba(0, 0, 0, 0.5), 0 24px 48px rgba(0, 0, 30, 0.3); }}
    #ap-screen {{ position: relative; width: 600px; height: 1304px; border-radius: 80px; overflow: hidden; background: #ffffff; }}
    #ap-ui {{ position: absolute; left: 0; top: 0; width: 1320px; height: 2868px; transform: scale(0.4545454); transform-origin: 0 0; }}
    #ap-ui > img {{ position: absolute; left: 0; top: 0; width: 1320px; height: 2868px; display: block; }}
    #ap-island {{ position: absolute; left: 240px; top: 16px; width: 120px; height: 36px; border-radius: 18px; background: #050507; }}
    #ap-off {{ position: absolute; inset: 0; background: #050507; }}
    #ap-hl-row {{ position: absolute; left: 54px; top: 1738px; width: 1211px; height: 254px; border-radius: 34px; border: 9px solid #000099;
      background: rgba(0, 0, 153, 0.08); opacity: 0; }}
    #ap-tap {{ position: absolute; left: 0; top: 0; width: 160px; height: 160px; margin: -80px 0 0 -80px; opacity: 0; }}
    #ap-tap b {{ position: absolute; inset: 0; border-radius: 50%; background: rgba(255, 255, 255, 0.55); border: 7px solid rgba(0, 0, 153, 0.7);
      box-shadow: 0 10px 30px rgba(0, 0, 60, 0.3); }}
    #ap-tap s {{ position: absolute; inset: 0; border-radius: 50%; border: 7px solid #000099; }}
  </style>
  <div id="root" data-composition-id="app" data-width="1080" data-height="1920">
    <div id="ap-bgclip" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="0" style="position: absolute; inset: 0" data-layout-ignore>
      <div id="ap-bg"></div><div id="ap-grid"></div>
    </div>
    <div id="ap-dev" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="1" style="position: absolute; inset: 0" data-layout-allow-overflow data-layout-allow-overlap>
      <div id="ap-phone">
        <div id="ap-screen">
          <div id="ap-ui">
            <img id="ap-s-home" src="assets/app/screen-home-clean.png" alt="QuickWash home screen (real screenshot)" />
            <div id="ap-hl-row"></div>
            <div id="ap-tap"><s></s><b></b></div>
          </div>
          <div id="ap-off"></div>
          <div id="ap-island"></div>
        </div>
      </div>
    </div>
  </div>
  <script>
    (function () {{
      // local times: "Open" {OPEN:.3f} (screen wakes), "pick" {TAP:.3f} (tap lands on the QuickWash service row)
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#ap-phone", {{ y: 90, scale: 0.66, opacity: 0.35 }}, {{ y: 0, scale: 0.7, opacity: 1, duration: 0.45, ease: "expo.out" }}, 0);
      tl.fromTo("#ap-off", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, ease: "power2.out" }}, {OPEN:.3f});
      const T = {TAP:.3f}, x = 700, y = 1863;
      tl.set("#ap-tap", {{ x, y, opacity: 1 }}, T - 0.14);
      tl.fromTo("#ap-tap b", {{ scale: 1.35, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.12, ease: "power2.out" }}, T - 0.14);
      tl.to("#ap-tap b", {{ scale: 0.82, duration: 0.07, ease: "power2.in" }}, T - 0.02);
      tl.to("#ap-tap b", {{ scale: 1, duration: 0.16, ease: "power2.out" }}, T + 0.06);
      tl.fromTo("#ap-tap s", {{ scale: 1, opacity: 0.8 }}, {{ scale: 2.5, opacity: 0, duration: 0.55, ease: "expo.out" }}, T + 0.02);
      tl.to("#ap-tap b", {{ opacity: 0, duration: 0.18, ease: "power2.out" }}, T + 0.3);
      tl.fromTo("#ap-hl-row", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1, ease: "power2.out" }}, T);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["app"] = tl;
    }})();
  </script>
</template>
"""

# ---- captions: verbatim VO, one group per phrase part, timed to the Scribe words
SCRIPT = [[("Sunday's for whatever|you had planned.", 6)], [("Open QuickWash,", 3), ("pick your service,", 3)],
          [("and we'll come to you|where available.", 7)]]
groups = []
for ph, chunks in enumerate(SCRIPT):
    ws = [w for w in WORDS if w["phrase"] == ph]; i = 0
    for text, n in chunks:
        part = ws[i:i + n]; i += n; groups.append({"text": text, "start": part[0]["start"], "end": part[-1]["end"]})
    assert i == len(ws), (ph, i, len(ws))
for g, h in zip(groups, groups[1:] + [None]):
    g["on"] = fr(g["start"]) / 30
    g["off"] = min(fr(h["start"]) / 30, fr(g["end"] + 0.5) / 30) if h else min(END, fr(g["end"] + 0.6) / 30)
rows, cj = [], ""
for n, g in enumerate(groups):
    rows.append(f'      <div id="cap{n}" class="cap"><span>{"<br />".join(html.escape(x) for x in g["text"].split("|"))}</span></div>')
    cj += (f'      tl.set("#cap{n}", {{ visibility: "visible" }}, {s(g["on"])});\n'
           f'      tl.fromTo("#cap{n} span", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: F(4), ease: "power2.out" }}, {s(g["on"])});\n'
           f'      tl.set("#cap{n}", {{ visibility: "hidden" }}, {s(g["off"])});\n')
a0, a1 = SEC["app"]
cj += f'      tl.set("#cap-band", {{ opacity: 0 }}, {s(a0)});\n      tl.set("#cap-band", {{ opacity: 1 }}, {s(a1)});\n'
files["captions"] = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #cap-clip {{ position: absolute; inset: 0; }}
    #cap-band {{ position: absolute; left: 0; top: 1020px; width: 1080px; height: 420px;
      background: linear-gradient(180deg, rgba(0, 0, 28, 0) 0%, rgba(0, 0, 28, 0.34) 40%, rgba(0, 0, 28, 0.34) 70%, rgba(0, 0, 28, 0) 100%); }}
    .cap {{ position: absolute; left: 72px; width: 846px; bottom: 630px; text-align: center; visibility: hidden; }}
    .cap span {{ display: inline-block; font-family: Poppins, sans-serif; font-weight: 600; font-size: 52px; line-height: 64px; color: #ffffff;
      letter-spacing: -0.005em; text-shadow: 0 2px 14px rgba(0, 0, 12, 0.75), 0 1px 3px rgba(0, 0, 12, 0.7); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    <div id="cap-clip" class="clip" data-start="0" data-duration="{s(END)}" data-layout-allow-overflow>
      <div id="cap-band" data-layout-ignore></div>
{chr(10).join(rows)}
    </div>
  </div>
  <script>
    (function () {{
      // each group shows from the frame of its first word's Scribe onset to the next group's onset (or 0.5 s after its last word)
      const F = (f) => f / 30;
      const tl = gsap.timeline({{ paused: true }});
{cj}      window.__timelines = window.__timelines || {{}};
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
for k, v in files.items(): open(f"compositions/{k}.html", "w").write(v)
json.dump(groups, open("tools/captions.json", "w"), indent=1)

def host(i, a, b, z, kind="graphics", tr=1, src=None):
    return (f'      <div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{src or i}.html" data-start="{s(a)}" '
            f'data-duration="{d(a, b)}"\n        data-track-index="{tr}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')
LABEL = {"van": "VAN ON SITE: the parked QuickWash van by the Volvo, then the car in foam with the van behind",
         "app": "APP: the real QuickWash home screen in a CSS phone; wakes on 'Open', tap on the QuickWash row on 'pick'",
         "process": "PROCESS -> PAYOFF: mitt wash on the grille, rinse strips the foam to gloss (van behind)",
         "cta": "CTA: clean car + logo, 'Download QuickWash', 'Check your ZIP.', store badges"}
def index(v):
    hk = f"      <!-- 0. HOOK {v.upper()}: '{' '.join(HOOKS[v])}' over the foamed wheel being blasted clean -->\n" + host(f"hook-{v}", *SEC["hook"], 1)
    rest = "\n".join(f"      <!-- {n + 1}. {LABEL[k]} -->\n" + host(k, *SEC[k], n + 2) for n, k in enumerate(["van", "app", "process", "cta"]))
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; font-family: Poppins, sans-serif; }}
      #stage {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <!-- QW01 "Keep your Sunday" (QuickWash Instagram Reel), hook {v.upper()}. 1080x1920, 30 fps, {fr(END)} frames. Generated by tools/build.py.
         Hook A and hook B differ only in the first host (0-2.000 s). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{s(END)}" data-width="1080" data-height="1920">
      <div id="stage" data-layout-ignore></div>
{hk}
{rest}
      <!-- VO captions over the whole film (current phrase only) -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{s(END)}"
        data-track-index="7" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index: 8"></div>
      <!-- premix: nat sound + Liam (eleven_v3) + reused bed1, -14 LUFS (tools/mix.py); identical in both variants -->
      <audio id="mix" class="clip" data-start="0" data-duration="{s(END)}" data-track-index="8" data-volume="1" src="assets/audio/mix.m4a"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
V = sys.argv[sys.argv.index("--hook") + 1] if "--hook" in sys.argv else "a"
open("index.html", "w").write(index(V))
print(f"wrote index.html (hook {V.upper()}) +", ", ".join(files), f"| end {END} ({fr(END)} frames)")
for g in groups: print(f"  f{fr(g['on']):3d}-f{fr(g['off']):3d}  {g['text']}")
