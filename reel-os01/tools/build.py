#!/usr/bin/env python3
"""Writes index.html for OS01 with the chosen hook. Usage: python3 -I tools/build.py A|B
A = rim-brush clip + illustrative message bubble.  B = pressure-wand blast + "Stop answering 'how much?' in five texts." + the
same bubble. Only the hook block (0 - cuts.t1) differs; everything after it is generated from the same code and data.
All timing comes from tools/cues.json (tools/plan.py)."""
import json, os, sys, html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOK = sys.argv[1].upper(); assert HOOK in ("A", "B")
C = json.load(open("tools/cues.json")); c = C["cuts"]; P = C["points"]; END = C["film_end"]; F = 1 / 30
r = lambda x: f"{x:.4f}".rstrip("0").rstrip(".")
d = lambda a, b: r(c[b] - c[a]) if b in c else r(END - c[a])
ORANGE, NAVY, INK = "#FF6F01", "#0F1C35", "#121212"   # icon orange, app nav-bar navy (sampled from the recordings)
UI = [  # id, clip, step label
    ("u1", "u1-storefront-package", "What&#x27;s included"),
    ("u2", "u2-booking-package",    "Pick the package"),
    ("u3", "u3-booking-scroll",     "Next step: a payment link"),
    ("u4", "u4-booking-total-sms",  "The total, sent by text"),
]
RINGS = [  # shot, local in, local out, x, y, w, h (in the 850x850 screen)  -- subtle highlight on the tapped / key control
    ("u1", 1.45, 3.1, 22, 128, 806, 612),
    ("u2", 0.35, 1.55, 14, 600, 826, 100),
    ("u4", 0.25, 1.95, 4, 636, 842, 86),
]
hookfile = {"A": "hA-rim-brush", "B": "hB-blast-door"}[HOOK]
hooknote = {"A": "IMG_2040 63.5 s: detail brush inside the wheel", "B": "IMG_2040 291.8 s: pressure-wand blast across the dusty doors"}[HOOK]
hook_text = ('<div id="hk-h" class="clip" data-start="0" data-duration="%s" data-track-index="3"><span>Stop answering</span>'
             '<span>&#x201C;how much?&#x201D;</span><span>in five texts.</span></div>' % d("hook", "t1")) if HOOK == "B" else ""
bub_top = 560 if HOOK == "B" else 250
bub_t = 0.75 if HOOK == "B" else 0.2

ui_html = []
for i, (sid, clip, label) in enumerate(UI):
    nxt = UI[i + 1][0] if i + 1 < len(UI) else "end"
    ui_html.append(f'      <video id="v-{sid}" class="clip scr" src="assets/screens/{clip}.mp4" data-start="{r(c[sid])}" data-duration="{d(sid, nxt)}" data-media-start="0" data-track-index="11" muted playsinline></video>')
    ui_html.append(f'      <div id="lb-{sid}" class="clip step" data-start="{r(c[sid])}" data-duration="{d(sid, nxt)}" data-track-index="13">{label}</div>')
for k, (sid, a, b, x, y, w, h) in enumerate(RINGS):
    ui_html.append(f'      <div id="ring{k}" class="clip ring" data-start="{r(c[sid] + a)}" data-duration="{r(b - a)}" data-track-index="14" '
                   f'style="left:{70 + x}px; top:{286 + y}px; width:{w}px; height:{h}px"></div>')

caps = "\n".join(f'      <div id="cap{i}" class="clip cap" data-start="{r(g["from"])}" data-duration="{r(g["to"] - g["from"])}" data-track-index="20"><span>{html.escape(g["text"])}</span></div>'
                 for i, g in enumerate(C["captions"]))
cap_js = "\n".join(f'      tl.fromTo("#cap{i} span", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: F(4), ease: "power2.out" }}, {r(g["from"])});'
                   for i, g in enumerate(C["captions"]))
ring_js = "\n".join(f'      tl.fromTo("#ring{k}", {{ opacity: 0, scale: 1.04 }}, {{ opacity: 1, scale: 1, duration: F(6), ease: "power2.out" }}, {r(c[s] + a)});'
                    for k, (s, a, *_ ) in enumerate(RINGS))

doc = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Inter"; font-weight: 500; src: url("assets/fonts/Inter-Medium.otf") format("opentype"); }}
      @font-face {{ font-family: "Inter"; font-weight: 600; src: url("assets/fonts/Inter-SemiBold.otf") format("opentype"); }}
      @font-face {{ font-family: "Inter"; font-weight: 700; src: url("assets/fonts/Inter-Bold.otf") format("opentype"); }}
      @font-face {{ font-family: "Inter Display"; font-weight: 700; src: url("assets/fonts/InterDisplay-Bold.otf") format("opentype"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; font-family: Inter, sans-serif; }}
      #stage {{ position: absolute; inset: 0; background: #000; }}
      .shot {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      .tscrim {{ position: absolute; left: 0; top: 0; width: 1080px; height: 900px;
        background: linear-gradient(180deg, rgba(8, 14, 28, 0.55) 0%, rgba(8, 14, 28, 0.32) 50%, rgba(8, 14, 28, 0) 100%); }}
      .bscrim {{ position: absolute; left: 0; top: 1040px; width: 1080px; height: 400px;
        background: linear-gradient(180deg, rgba(8, 14, 28, 0) 0%, rgba(8, 14, 28, 0.40) 40%, rgba(8, 14, 28, 0.40) 72%, rgba(8, 14, 28, 0) 100%); }}
      /* hook: a designed chat-bubble illustration (not a phone notification: no contact, no number, no app chrome) */
      #hk-h {{ position: absolute; left: 72px; top: 196px; color: #fff; font-family: "Inter Display", Inter, sans-serif; font-weight: 700;
        font-size: 84px; line-height: 1.04; letter-spacing: -0.025em; text-shadow: 0 3px 18px rgba(0, 0, 0, 0.5); }}
      #hk-h span {{ display: block; white-space: nowrap; }}
      #bub {{ position: absolute; left: 72px; top: {bub_top}px; width: 846px; }}
      #bub .lab {{ display: inline-block; padding: 8px 18px; border-radius: 22px; background: rgba(10, 16, 30, 0.72); color: rgba(255, 255, 255, 0.92);
        font-weight: 600; font-size: 28px; letter-spacing: 0.06em; text-transform: uppercase; }}
      #bub .b {{ position: relative; margin-top: 18px; display: inline-block; max-width: 760px; padding: 30px 40px 34px; border-radius: 48px 48px 48px 14px;
        background: #ffffff; color: {INK}; font-weight: 600; font-size: 54px; line-height: 1.16; letter-spacing: -0.01em;
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.35); }}
      #bub .b i {{ position: absolute; left: -2px; bottom: -14px; width: 34px; height: 30px; background: #fff;
        clip-path: polygon(0 0, 100% 0, 0 100%); }}
      /* teach card */
      #tc {{ position: absolute; left: 60px; top: 190px; width: 870px; padding: 40px 48px 44px; border-radius: 40px; background: rgba(15, 28, 53, 0.86);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35); }}
      #tc h2 {{ font-family: "Inter Display", Inter, sans-serif; font-weight: 700; font-size: 70px; line-height: 1.05; letter-spacing: -0.02em; color: #fff; }}
      #tc ol {{ list-style: none; margin-top: 26px; }}
      #tc li {{ display: flex; align-items: center; gap: 26px; margin-top: 22px; color: #fff; font-weight: 700; font-size: 58px; line-height: 1.1;
        letter-spacing: -0.015em; }}
      #tc li b {{ flex: 0 0 76px; height: 76px; border-radius: 50%; background: {ORANGE}; display: grid; place-items: center; font-size: 42px; }}
      /* UI section */
      #uibg {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 38%, #1b2d52 0%, {NAVY} 62%); }}
      #dev {{ position: absolute; left: 60px; top: 276px; width: 870px; height: 870px; border-radius: 42px; background: #070d1a;
        box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.14), 0 30px 80px rgba(0, 0, 0, 0.45); }}
      .scr {{ position: absolute; left: 70px; top: 286px; width: 850px; height: 850px; border-radius: 32px; overflow: hidden; background: #fff; }}
      .step {{ position: absolute; left: 60px; top: 192px; height: 62px; padding: 0 28px 0 22px; border-radius: 31px; background: #ffffff; color: {NAVY};
        border-left: 10px solid {ORANGE};
        font-weight: 700; font-size: 32px; line-height: 62px; white-space: nowrap; }}
      #tag {{ position: absolute; right: 150px; top: 206px; color: rgba(255, 255, 255, 0.72); font-weight: 500; font-size: 28px; line-height: 34px; white-space: nowrap; }}
      .ring {{ position: absolute; border-radius: 26px; border: 5px solid {ORANGE}; box-shadow: 0 0 0 4px rgba(255, 111, 1, 0.22); opacity: 0; }}
      /* end card: as the real DetailerOS end card (light ground, app icon, black headline, one orange word) */
      #endbg {{ position: absolute; inset: 0; background: #f4f4f2; }}
      #icon {{ position: absolute; left: 350px; top: 400px; width: 290px; height: 290px; border-radius: 64px; box-shadow: 0 18px 46px rgba(0, 0, 0, 0.16); }}
      #wm {{ position: absolute; left: 60px; width: 870px; top: 718px; text-align: center; color: #55585f; font-weight: 600; font-size: 40px; letter-spacing: -0.005em; }}
      #cta {{ position: absolute; left: 60px; width: 870px; top: 860px; text-align: center; color: {INK}; font-family: "Inter Display", Inter, sans-serif;
        font-weight: 700; font-size: 78px; line-height: 1.06; letter-spacing: -0.03em; }}
      #cta span {{ display: block; white-space: nowrap; }}
      #cta em {{ font-style: normal; color: #DB5E00; }}
      /* captions: current phrase only, centred in x 72-918, bottom edge at y 1300 */
      .cap {{ position: absolute; left: 72px; width: 846px; bottom: 620px; text-align: center; }}
      .cap span {{ display: inline-block; font-weight: 600; font-size: 50px; line-height: 62px; color: #fff; letter-spacing: -0.005em;
        text-shadow: 0 2px 14px rgba(0, 0, 0, 0.75), 0 1px 3px rgba(0, 0, 0, 0.7); }}
    </style>
  </head>
  <body>
    <!-- OS01 "How much for a full detail?" (DetailerOS Instagram Reel), hook {HOOK}. 1080x1920, 30 fps, {round(END*30)} frames.
         Built by tools/build.py from tools/cues.json; do not edit by hand. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r(END)}" data-width="1080" data-height="1920">
      <div id="stage" data-layout-ignore></div>
      <!-- HOOK {HOOK} (0 - {r(c['t1'])} s): {hooknote} -->
      <video id="v-hook" class="clip shot" src="assets/footage/{hookfile}.mp4" data-start="0" data-duration="{d('hook', 't1')}" data-media-start="0" data-track-index="0" muted playsinline></video>
      <div id="hk-scrim" class="clip tscrim" data-start="0" data-duration="{d('hook', 't1')}" data-track-index="2" data-layout-ignore></div>
      {hook_text}
      <div id="bub" class="clip" data-start="0" data-duration="{d('hook', 't1')}" data-track-index="4"><span class="lab">Illustrative message</span><br /><span class="b">Hey, how much for a full detail?<i></i></span></div>
      <!-- TEACH ({r(c['t1'])} - {r(c['u1'])} s): IMG_2035 carpet scrub, IMG_2041 foam cannon -->
      <video id="v-t1" class="clip shot" src="assets/footage/t1-carpet-scrub.mp4" data-start="{r(c['t1'])}" data-duration="{d('t1', 't2')}" data-media-start="0" data-track-index="0" muted playsinline></video>
      <video id="v-t2" class="clip shot" src="assets/footage/t2-foam-cannon.mp4" data-start="{r(c['t2'])}" data-duration="{d('t2', 'u1')}" data-media-start="0" data-track-index="0" muted playsinline></video>
      <div id="tc" class="clip" data-start="{r(c['t1'])}" data-duration="{d('t1', 'u1')}" data-track-index="3">
        <h2>Send one quote:</h2>
        <ol><li id="p1"><b>1</b>What&#x27;s included</li><li id="p2"><b>2</b>The total</li><li id="p3"><b>3</b>One next step</li></ol>
      </div>
      <div id="bscrim" class="clip bscrim" data-start="0" data-duration="{r(c['u1'])}" data-track-index="2" data-layout-ignore></div>
      <!-- UI ({r(c['u1'])} - {r(c['end'])} s): real DetailerOS screen recordings, muted, in a plain device frame -->
      <div id="uibg" class="clip" data-start="{r(c['u1'])}" data-duration="{d('u1', 'end')}" data-track-index="10" data-layout-ignore></div>
      <div id="dev" class="clip" data-start="{r(c['u1'])}" data-duration="{d('u1', 'end')}" data-track-index="10"></div>
{chr(10).join(ui_html)}
      <div id="tag" class="clip" data-start="{r(c['u1'])}" data-duration="{d('u1', 'end')}" data-track-index="13">Example pricing</div>
      <!-- END ({r(c['end'])} - {r(END)} s) -->
      <div id="endbg" class="clip" data-start="{r(c['end'])}" data-duration="{r(END - c['end'])}" data-track-index="30" data-layout-ignore></div>
      <img id="icon" class="clip" src="assets/brand/detaileros-icon.png" alt="DetailerOS app icon" data-start="{r(c['end'])}" data-duration="{r(END - c['end'])}" data-track-index="31" />
      <div id="wm" class="clip" data-start="{r(c['end'])}" data-duration="{r(END - c['end'])}" data-track-index="31">DetailerOS</div>
      <div id="cta" class="clip" data-start="{r(c['end'])}" data-duration="{r(END - c['end'])}" data-track-index="32"><span>Build your <em>storefront</em></span><span>in DetailerOS.</span></div>
      <!-- VO captions (Scribe word onsets) -->
{caps}
      <audio id="mix" class="clip" data-start="0" data-duration="{r(END)}" data-track-index="40" data-volume="1" src="assets/audio/mix_{HOOK}.m4a"></audio>
    </div>
    <script>
      const F = (f) => f / 30;
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#bub .lab", {{ opacity: 0 }}, {{ opacity: 1, duration: F(5) }}, {bub_t});
      tl.fromTo("#bub .b", {{ opacity: 0, y: 26, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: F(9), ease: "back.out(1.6)", transformOrigin: "0% 100%" }}, {bub_t + 0.1});
      {'tl.fromTo("#hk-h", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: F(8), ease: "power3.out" }, 0.08);' if HOOK == "B" else ""}
      tl.fromTo("#tc", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: F(7), ease: "power3.out" }}, {r(c['t1'])});
      tl.fromTo("#p1", {{ opacity: 0.28, x: 0 }}, {{ opacity: 1, x: 0, duration: F(5), ease: "power2.out" }}, {r(P['included'])});
      tl.fromTo("#p2", {{ opacity: 0.28, x: 0 }}, {{ opacity: 1, x: 0, duration: F(5), ease: "power2.out" }}, {r(P['total'])});
      tl.fromTo("#p3", {{ opacity: 0.28, x: 0 }}, {{ opacity: 1, x: 0, duration: F(5), ease: "power2.out" }}, {r(P['next'])});
{ring_js}
      tl.fromTo("#icon", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: F(9), ease: "back.out(1.5)" }}, {r(c['end'])});
      tl.fromTo("#wm", {{ opacity: 0 }}, {{ opacity: 1, duration: F(8) }}, {r(c['end'] + 0.15)});
      tl.fromTo("#cta", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: F(9), ease: "power3.out" }}, {r(c['end'] + 0.25)});
{cap_js}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(doc); print("index.html hook", HOOK)
