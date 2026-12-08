# QuickWash QW01: "Keep your Sunday" (reel-qw01)

- **Format:** 18.000 s, 1080x1920, 30 fps (540 frames), Instagram Reel, two exports.
- **Hook variants:** the exports differ only in the hook text, frames 0–59.
  - A: "Jersey, keep your Sunday."
  - B: "Your driveway can be the car wash."
- **Outputs:** in `../dist/drafts/2026-12-08/quickwash/`
  - `QW01-keep-your-sunday-hookA.mp4`
  - `QW01-keep-your-sunday-hookB.mp4`
  - `QW01-keep-your-sunday-cover.jpg`
  - `QW01.md` (hooks, timeline, manifest, caption, HOLD list)
- **Story:** one continuous job on one car, the July city-lot shoot (black Volvo S60 and the parked QuickWash van):
  1. foamed wheel blasted clean (hook);
  2. van on site;
  3. the real app home screen ("Open QuickWash, pick your service");
  4. mitt wash, then the rinse to gloss;
  5. the clean car under the CTA.

## Shots (tools/vo_plan.py -> tools/cues.json, tools/trim.py)

Every shot is the full 9:16 frame in its original framing. There is no zoom, and every cut is a hard cut.
The proxies were already HLG -> BT.709 tone-mapped (zscale + hable). The only grade is `eq=contrast=1.05:saturation=1.08`.

| shot | film in–out (s) | frames | file (assets/footage) | source, in point | shows | plates |
|---|---|---|---|---|---|---|
| h1 | 0.000–2.000 | 0–59 | h1-wheel-foam | IMG_6386 4.60 s | wand blasts the foam off the front wheel | – |
| v1 | 2.000–4.100 | 60–122 | v1-van-onsite | IMG_6379 2.40 s | Volvo beside the parked QuickWash van | Volvo 485 7752 and van P81-RZT tracked and blurred |
| v2 | 4.100–6.200 | 123–185 | v2-foam-van | IMG_6395 0.30 s | the Volvo in foam, van behind | tracked and blurred |
| app | 6.200–9.000 | 186–269 | (compositions/app.html) | screen-home-clean.png | real home screen in reel-apptech's CSS phone; wakes on "Open"; tap on the QuickWash row on "pick" | – |
| p1 | 9.000–11.100 | 270–332 | p1-mitt-grille | IMG_6406 7.60 s | mitt wash on the grille, van behind | tracked and blurred |
| p2 | 11.100–13.200 | 333–395 | p2-rinse-gloss | IMG_6398 15.20 s | rinse strips the foam to gloss, van behind | tracked and blurred |
| c1 | 13.200–15.400 | 396–461 | c1-clean-side | IMG_6438 1.50 s | tracking along the clean dry side | – |
| c2 | 15.400–18.000 | 462–539 | c2-clean-front | IMG_6432 2.40 s | slow arc on the clean front corner | – |

The hook is exactly 2.000 s in both variants.
Stand-ins (see QW01.md HOLD):
- The 2–6 s beat shows the van parked on site, with no at-home downtime footage and no arriving van.
- The app beat is a still screenshot with an illustrative tap; it is not a screen recording.

## Graphics (tools/build.py)

Poppins, navy #000099 / #000470, orange #FF6600, and #E85D00 behind white text for contrast. Everything stays inside x 60–930, y 168–1330.

- **Hook:** Poppins Bold, 104 px for A and 96 px for B (three lines), at y 226. An orange bar sits above it, over a soft top scrim.
- **Captions:** the VO word for word in 4 groups, Poppins SemiBold 52 px, at most 2 lines, bottom edge at y 1290, over a soft band. The band is off during the app beat.
  - Each group appears on the frame of its first word's onset.
  - Line breaks are forced with `|` in the script table.
- **App beat:** reel-apptech's device (632x1336, screenshot at 0.4545) shown at 0.7 scale on a navy radial ground with a 60 px grid. Only screen-home-clean.png is used, never screen-home.png.
- **CTA (13.2–18.0 s):**
  - logo tile;
  - "Download QuickWash" (74 px);
  - "Check your ZIP." pill;
  - App Store and Google Play badges at y 592–676.

## Audio (tools/mix.py -> assets/audio/mix.m4a; the videos are muted)

- **VO:** ElevenLabs eleven_v3, voice Liam (`TX3LPaxmHKxFdv7VOQHJ`), stability 0.5, with a `[relaxed]` tag.
  - Take vo_t1 was used; it is the only take generated, out of a budget of 2.
  - The take is split into three phrases at its pauses, placed with onsets at 2.133, 6.467 and 9.033 s. Nothing is time-stretched.
  - Chain: high-pass at 80 Hz, then a gentle compressor.
- **Nat sound:** each clip's own sound, levelled per shot.
  - Levels: −17 LUFS before the first word, −27 under the VO, −20.5 in pauses.
  - Under the app beat, IMG_6395's ambience continues at −4 dB, with one tap (reel-apptech `tap.mp3`) on "pick".
  - c2's own sound is faded out within 0.3 s, because a bystander says "uh, okay" at about 16.6 s. Scribe found it on the first render.
- **Music:** bed1 (ElevenLabs, 110 BPM), the same file reel-winter and reel-orlando use. Nothing new was generated.
  - Started 0.80 s into the file, so its downbeat at 17.64 s lands at film 16.84 s.
  - That bar rings down to silence at exactly 18.000 s.
- **Master:** −14 LUFS, then a 4x-oversampled limiter at −2.2 dB.
  - Measured on the renders: **−14.2 LUFS, −2.0 dBTP, LRA 5.0** for both A and B.

## Verification (tools/verify.py)

- **check:** passes. The 3 `nested_media_start_basis_ambiguous` warnings are intended, because `data-start` is local to each composition.
- **A vs B:** frames 0–59 PSNR about 22 dB (different text); frames 60–539 PSNR at least 46 dB (encoder noise). The decoded audio is bit-identical.
- **Hard cuts found in the render:** 60, 123, 186, 270, 333, 396 and 462. Frame 195 is the screen waking, not a cut. There are no black frames; frames 188–194 are the navy ground with the phone screen still off.
- **Scribe on the render** returns the script word for word.
- **Cue offsets:** captions −1.4 / −1.0 / +0.2 / −0.8 frames; screen wake −1.0; tap +0.2; cut to the mitt wash −1.8. All are within ±2 frames.

## Rebuild

```bash
cd reel-qw01
S=<scratchpad with hp/proxy>                         # raw footage is not in the repo
tools/gen-audio.sh vo 2                               # only if a new take is needed (budget: 1 take left)
tools/gen-audio.sh stt assets/audio/vo/vo_t1          # Scribe word timings
python3 -I tools/vo_plan.py                           # -> tools/cues.json
python3 -I tools/trim.py "$S"                         # -> assets/footage/*.mp4 (grade, plate blur)
python3 -I tools/mix.py "$S"                          # -> assets/audio/mix.m4a
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
for v in b a; do                                      # end on A so index.html is the primary
  python3 -I tools/build.py --hook $v
  npx --yes hyperframes@0.9.27 check
  npx --yes hyperframes@0.9.27 render -o ../dist/drafts/2026-12-08/quickwash/QW01-keep-your-sunday-hook${v^^}.mp4 --quality delivery --max-bitrate 12M
done
ffmpeg -i <hookA.mp4> -vn -c:a libmp3lame renders/render_audio.mp3 && tools/gen-audio.sh stt renders/render_audio
python3 -I tools/verify.py <hookA.mp4> <hookB.mp4> renders/render_audio.words.json
NODE_PATH=$(npm root -g) node tools/cover.cjs        # cover: p2 @0.6 s + "Keep your Sunday." via Playwright
```

Do not pipe `render` into `head`: closing the pipe kills the render part-way and leaves a stale `.hf-transaction-*` directory.
