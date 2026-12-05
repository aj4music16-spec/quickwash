"""Write index.html and compositions/*.html from tools/cues.json, so every cut, label and caption sits on its frame.
Usage: python3 -I tools/build.py   (then: npx --yes hyperframes@0.9.27 check)
Edit copy, layout and styling here, not in the generated HTML.

Two text layers that never meet:
  1. headline / package labels (one per section, inside its scene): upper safe area, y 190-540, x 72-930;
  2. VO captions (compositions/captions.html): the current phrase only, centred in x 72-918, bottom-anchored at y 1290
     (two lines max: y ~1166-1290).
Legibility without slabs: gentle gradient scrims (top for labels, a soft band behind the captions) + soft text shadow."""
import html, json, math, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = json.load(open("tools/cues.json")); CUT = C["cuts"]; END = C["film_end"]; WORDS = C["words"]; SEC = C["sections"]
ORDER = list(CUT)
fr = lambda t: round(t * 30)
s = lambda t: f"{math.floor(fr(t) / 30 * 1e4 + 1e-9) / 1e4:.4f}".rstrip("0").rstrip(".") or "0"   # a start never rounds late
d = lambda a, b: f"{(fr(b) - fr(a)) / 30 + 0.002:.4f}".rstrip("0").rstrip(".")                     # back-to-back pieces overlap 2 ms
nxt = {k: CUT[ORDER[i + 1]] for i, k in enumerate(ORDER[:-1])}
FILE = {"h1": "h1-dirty-door", "h2": "h2-blast-door", "d1": "d1-foam-door", "d2": "d2-rim-brush", "d3": "d3-carpet-scrub",
        "d4": "d4-hand-wash", "p1": "p1-roof-wipe", "p2": "p2-gloss-quarter", "w1": "w1-door-rinse", "w2": "w2-hand-wash",
        "w3": "w3-door-jamb", "y1": "y1-clean-reveal", "y2": "y2-house"}
NOTE = {"h1": "tight on the dust- and grit-caked lower doors of the Durango (IMG_2013)",
        "h2": "first blast of the pressure wand across the dirty lower doors (IMG_2040 292.1 s)",
        "d1": "foam cannon sheets foam onto the door (IMG_2041)", "d2": "detail brush working inside the rim (IMG_2040 63.0 s)",
        "d3": "drill brush scrubbing the rear floor carpet (IMG_2035 45.9 s) - stand-in for the mats",
        "d4": "detailer hand-washing the side, skyline (IMG_3725)", "p1": "detailer wiping down the roof, wet hood in front (IMG_3734, plate blurred)",
        "p2": "the clean, glossy rear quarter (IMG_2057)", "w1": "later visit, another car: rinsing the lower door and wheel (IMG_6381)",
        "w2": "mitt hand wash on the foamed door (IMG_6405)", "w3": "rear door open, working the door jamb (IMG_6402)",
        "y1": "the clean Durango, owner at the open door (IMG_2063, plate blurred)",
        "y2": "detailer rinsing a Nissan in front of the customer's house, walks off (IMG_0012_1_12, plate blurred)"}
SCENES = [("hook", ["h1", "h2"]), ("detail", ["d1", "d2", "d3", "d4"]), ("protect", ["p1", "p2"]),
          ("winter", ["w1", "w2", "w3"]), ("payoff", ["y1", "y2"])]

BASE = """    #root { position: absolute; inset: 0; overflow: hidden; background: #000; }
    .shot { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; }
    /* labels sit on a gentle top gradient, never a slab */
    .tscrim { position: absolute; left: 0; top: 0; width: 1080px; height: 820px; z-index: 2;
      background: linear-gradient(180deg, rgba(0, 0, 28, 0.50) 0%, rgba(0, 0, 28, 0.34) 45%, rgba(0, 0, 28, 0) 100%); }
    .txt { position: absolute; z-index: 3; font-family: Poppins, sans-serif; color: #ffffff;
      text-shadow: 0 3px 18px rgba(0, 0, 12, 0.55), 0 1px 3px rgba(0, 0, 12, 0.55); }
    .txt span { display: block; white-space: nowrap; }
    /* package chip: compact navy pill, orange accent */
    .chip { position: absolute; left: 72px; top: 214px; z-index: 3; padding: 18px 34px 22px 30px; border-radius: 30px;
      background: rgba(0, 4, 112, 0.92); border-left: 8px solid #ff6600; box-shadow: 0 8px 30px rgba(0, 0, 20, 0.35);
      font-family: Poppins, sans-serif; color: #ffffff; white-space: nowrap; }
    .chip .k { display: block; font-weight: 700; font-size: 28px; line-height: 1; letter-spacing: 0.14em; color: #ff6600; }
    .chip .v { display: block; font-weight: 700; font-size: 54px; line-height: 1.12; letter-spacing: -0.01em; margin-top: 10px; }
    .chip .v b { font-weight: 700; color: #ffffff; }
    .note { position: absolute; left: 80px; top: 388px; z-index: 3; font-family: Poppins, sans-serif; font-weight: 600; font-size: 31px;
      line-height: 1.2; color: #ffffff; white-space: nowrap; text-shadow: 0 2px 12px rgba(0, 0, 12, 0.7), 0 1px 2px rgba(0, 0, 12, 0.6); }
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
    out = []
    for k in ids:
        st, en = CUT[k] - t0, nxt[k] - t0
        out.append(f'    <!-- {k}: {NOTE[k]} -->\n    <video id="{k}" class="clip shot" src="assets/footage/{FILE[k]}.mp4" data-start="{s(st)}" '
                   f'data-duration="{d(st, en)}" data-media-start="0" data-track-index="0" muted playsinline></video>')
    return "\n".join(out) + "\n"
ENTER = """      tl.fromTo("@SEL@", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: F(8), ease: "power3.out" }, @T@);
"""
def enter(sel, t): return ENTER.replace("@SEL@", sel).replace("@T@", s(t))

files = {}
for sid, ids in SCENES:
    t0, t1 = SEC[sid]; L = t1 - t0
    css, markup, js = BASE, "", ""
    if sid == "hook":
        css += """    #hk-h { left: 72px; top: 226px; font-weight: 700; font-size: 100px; line-height: 1.04; letter-spacing: -0.025em; opacity: 0; }
"""
        markup = f'    <div id="hk-h" class="clip txt" data-start="0" data-duration="{d(0, L)}" data-track-index="1"><span>Salt season</span><span>is coming.</span></div>\n'
        js = enter("#hk-h", 3 / 30)
    elif sid in ("detail", "winter"):
        k, v = ("BEFORE WINTER", "Detail &middot; $249") if sid == "detail" else ("DURING WINTER", "Monthly QuickWash &middot; $99")
        markup = (f'    <div id="{sid[:2]}-chip" class="clip chip" data-start="0" data-duration="{d(0, L)}" data-track-index="1"><span class="k">{k}</span><span class="v">{v}</span></div>\n'
                  f'    <div id="{sid[:2]}-note" class="clip note" data-start="0" data-duration="{d(0, L)}" data-track-index="2">Standard-size vehicle</div>\n')
        js = enter(f"#{sid[:2]}-chip", 1 / 30) + enter(f"#{sid[:2]}-note", 5 / 30)
    elif sid == "protect":
        css += """    #pr-bar { position: absolute; left: 76px; top: 226px; width: 86px; height: 8px; border-radius: 4px; background: #ff6600; z-index: 3; opacity: 0; }
    #pr-h { left: 72px; top: 252px; font-weight: 700; font-size: 70px; line-height: 1.1; letter-spacing: -0.02em; opacity: 0; }
"""
        markup = (f'    <div id="pr-bar" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="1"></div>\n'
                  f'    <div id="pr-h" class="clip txt" data-start="0" data-duration="{d(0, L)}" data-track-index="2"><span>Up to 1 month of</span><span>paint protection</span></div>\n')
        js = enter("#pr-bar", 1 / 30) + enter("#pr-h", 3 / 30)
    elif sid == "payoff":
        css += """    #py-logo { position: absolute; left: 72px; top: 196px; width: 168px; height: 168px; z-index: 3; border-radius: 34px; background: #ffffff;
      box-shadow: 0 8px 28px rgba(0, 0, 20, 0.35); opacity: 0; }
    #py-logo img { position: absolute; left: 10px; top: 10px; width: 148px; height: 148px; display: block; }
    #py-h { left: 72px; top: 386px; font-weight: 700; font-size: 72px; line-height: 1.08; letter-spacing: -0.02em; opacity: 0; }
"""
        markup = (f'    <div id="py-logo" class="clip" data-start="0" data-duration="{d(0, L)}" data-track-index="1"><img src="assets/brand/logo.png" alt="QuickWash" /></div>\n'
                  f'    <div id="py-h" class="clip txt" data-start="0" data-duration="{d(0, L)}" data-track-index="2"><span>Book your</span><span>winter Detail</span></div>\n')
        js = enter("#py-logo", 1 / 30) + enter("#py-h", 4 / 30)
    files[sid] = (HEAD.replace("@CSS@", css).replace("@ID@", sid) + videos(ids, t0) +
                  f'    <div id="{sid}-scrim" class="tscrim" data-layout-ignore></div>\n' + markup + TAIL.replace("@JS@", js).replace("@ID@", sid))

# ---- captions: verbatim script, phrase chunks timed to the Scribe words of each take
SCRIPT = [  # (phrase idx in cues.json, caption text, number of Scribe words it covers)
    [("Winter roads leave salt", 4), ("and grit all over your car.", 6)],
    [("Before the first storm,", 4)], [("we deep-clean the rims,", 5)], [("scrub the mats,", 3)], [("and hand-wash the paint.", 5)],
    [("Then we finish with", 4), ("ceramic-infused spray wax", 3), ("to help protect the paint.", 5)],
    [("Once the roads get salty,", 5)], [("a monthly QuickWash", 4), ("clears away the buildup", 4)], [("and refreshes that wax.", 4)],
    [("Book your winter Detail", 4), ("in the QuickWash app.", 5)], [("We'll meet you in your driveway.", 6)],
]
groups = []
for ph, chunks in enumerate(SCRIPT):
    ws = [w for w in WORDS if w["phrase"] == ph]; i = 0
    for text, n in chunks:
        part = ws[i:i + n]; i += n
        groups.append({"text": text, "start": part[0]["start"], "end": part[-1]["end"]})
    assert i == len(ws), (ph, i, len(ws))
for g, h in zip(groups, groups[1:] + [None]):
    g["on"] = fr(g["start"]) / 30                                       # on the frame that contains the first word's onset
    g["off"] = min(fr(h["start"]) / 30, fr(g["end"] + 0.45) / 30) if h else min(END, fr(g["end"] + 0.9) / 30)
cap_rows = []; cap_js = ""
for n, g in enumerate(groups):
    cap_rows.append(f'      <div id="cap{n}" class="cap"><span>{html.escape(g["text"])}</span></div>')
    cap_js += (f'      tl.set("#cap{n}", {{ visibility: "visible" }}, {s(g["on"])});\n'
               f'      tl.fromTo("#cap{n} span", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: F(4), ease: "power2.out" }}, {s(g["on"])});\n'
               f'      tl.set("#cap{n}", {{ visibility: "hidden" }}, {s(g["off"])});\n')
files["captions"] = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #cap-clip {{ position: absolute; inset: 0; }}
    /* a soft band behind the caption zone (no slab), fades to nothing above and below */
    #cap-band {{ position: absolute; left: 0; top: 1020px; width: 1080px; height: 420px;
      background: linear-gradient(180deg, rgba(0, 0, 28, 0) 0%, rgba(0, 0, 28, 0.36) 40%, rgba(0, 0, 28, 0.36) 70%, rgba(0, 0, 28, 0) 100%); }}
    /* current phrase only: centred in x 72-918, bottom edge at y 1290 */
    .cap {{ position: absolute; left: 72px; width: 846px; bottom: 630px; text-align: center; visibility: hidden; }}
    .cap span {{ display: inline-block; font-family: Poppins, sans-serif; font-weight: 600; font-size: 50px; line-height: 62px; color: #ffffff;
      letter-spacing: -0.005em; text-shadow: 0 2px 14px rgba(0, 0, 12, 0.75), 0 1px 3px rgba(0, 0, 12, 0.7); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    <div id="cap-clip" class="clip" data-start="0" data-duration="{s(END)}" data-layout-allow-overflow>
      <div id="cap-band" data-layout-ignore></div>
{chr(10).join(cap_rows)}
    </div>
  </div>
  <script>
    (function () {{
      // each group shows from the frame of its first word's Scribe onset to the next group's onset (or 0.45 s after its last word)
      const F = (f) => f / 30;
      const tl = gsap.timeline({{ paused: true }});
{cap_js}      window.__timelines = window.__timelines || {{}};
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
for k, v in files.items(): open(f"compositions/{k}.html", "w").write(v)
json.dump(groups, open("tools/captions.json", "w"), indent=1)

host = lambda i, a, b, z, kind="graphics", tr=1: (f'      <div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-start="{s(a)}" '
                                                 f'data-duration="{d(a, b)}"\n        data-track-index="{tr}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')
LABEL = {"hook": "HOOK: dirty lower doors, cut on the first blast of water", "detail": "PRE-WINTER DETAIL: foam, rims, mats, hand wash + Detail $249 chip",
         "protect": "PROTECTION: finishing wipe, glossy panel + 'Up to 1 month of paint protection'",
         "winter": "WINTER ROUTINE: another car, rinse, hand wash, door jamb + Monthly QuickWash $99 chip",
         "payoff": "PAYOFF: the clean car, then the customer's house + logo and 'Book your winter Detail'"}
hosts = "\n".join(f"      <!-- {n + 1}. {LABEL[sid]} -->\n" + host(sid, *SEC[sid], n + 1) for n, (sid, _) in enumerate(SCENES))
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
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; font-family: Poppins, sans-serif; }}
      #stage {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <!-- "Get your car ready for winter" (QuickWash Instagram Reel). 1080x1920, 30 fps, {fr(END)} frames. Every cut sits on a spoken
         word (tools/vo_plan.py -> tools/cues.json -> tools/build.py). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{s(END)}" data-width="1080" data-height="1920">
      <div id="stage" data-layout-ignore></div>
{hosts}
      <!-- VO captions over the whole film (current phrase only) -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{s(END)}"
        data-track-index="6" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index: 8"></div>
      <!-- premix: nat sound + Liam (eleven_v3) + ElevenLabs bed, -14 LUFS (tools/mix.py) -->
      <audio id="mix" class="clip" data-start="0" data-duration="{s(END)}" data-track-index="7" data-volume="1" src="assets/audio/mix.m4a"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)
print("wrote index.html +", ", ".join(files), f"| {len(groups)} caption groups | end {END} ({fr(END)} frames)")
for g in groups: print(f"  f{fr(g['on']):3d}-f{fr(g['off']):3d}  {g['text']}")
