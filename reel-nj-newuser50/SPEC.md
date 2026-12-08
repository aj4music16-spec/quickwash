# QuickWash "New users: 50% off every package" — New Jersey (reel-nj-newuser50)

Output: `../dist/quickwash-nj-newuser50.mp4`. Specs: 1080x1920, 30 fps, 20.600 s (618 frames), H.264 + AAC, ~12.3 Mb/s.
Loudness: -14.2 LUFS integrated, true peak -1.9 dBTP, LRA 2.1.
A confident promo for the new-user offer: wide shots of QuickWash detailers working in New Jersey, a price row on each package,
the NEWUSER50 code on a coupon, and an app end card.

Pipeline (each step is in `tools/`):
1. `gen-audio.sh`: ElevenLabs VO and Scribe.
2. `vo_plan.py`: writes `cues.json`.
3. `trim.py`: footage.
4. `mix.py`: audio.
5. `build.py`: writes index.html and compositions.
6. `check`, then render.
7. `verify_cues.py`.

Edit copy and layout in `tools/build.py`, not in the generated HTML.

## Offer (client-supplied, used as stated)
- New users who sign up get 50% off every package with promo code NEWUSER50.
- QuickWash $99 → $49.50, Detail $249 → $124.50, Full Detail $399 → $199.50.
- CTA: "Download the QuickWash app today." End-card fine print: "New users only."
- The hook VO ("Your first one's half off") is the client's line. The graphics say 50% off every package.

## Structure (every cut and graphic is placed on its spoken word; frames are film frames)

| # | section | frames | s | shot | on screen |
|---|---|---|---|---|---|
| 1 | Hook | 0-113 | 0.00-3.77 | h1 | "New Jersey" pin chip, "50% OFF" (orange, 196 px), "every package · new users", all up from frame 0. "50% OFF" punches on "half" (f86). |
| 2 | Packages | 113-279 | 3.77-9.30 | p1, p2, p3 | "New users · 50% off" chip. A price row lands on each package name and the rows stay: QuickWash ~~$99~~ $49.50 (f113), Detail ~~$249~~ $124.50 (f168), Full Detail ~~$399~~ $199.50 (f224). |
| 3 | Every package / we come to you | 279-411 | 9.30-13.70 | v1 | "Every package" on the cut, "50% OFF" on "fifty" (f308), white pill "We come to you." on "we" (f357). |
| 4 | Code | 411-510 | 13.70-17.00 | c1 | The rinse plays clean until "code". On "code" (f445), the coupon lands: "SIGN UP · USE CODE", "NEWUSER50" (navy, 110 px), "50% off every package". |
| 5 | End card | 510-618 | 17.00-20.60 | e1 | On "Download" (f510): navy scrim, logo tile, "Download the / QuickWash app / today.", App Store and Google Play badges, "NEWUSER50 · 50% off every package" coupon, "New users only." Everything is up by f518 and fully readable for 3.3 s. |

Placement and layout:
- All text sits within y 190-1318 and x 60-930.
- White Poppins (bundled, 600/700) with a soft shadow over gentle navy gradient scrims.
- Chips use #E85D00 (white on #FF6600 fails 3:1). Orange #FF6600 is used for the big prices and headlines.
- There are no slabs over the work. The coupons are small white tickets with notches. Only the end card carries a heavier scrim.
- There are no VO captions.
- No footage is scaled, zoomed or filtered. The only scale tweens are on text and tickets.

## Shots (`tools/trim.py`)

Source proxies are in the scratchpad: `hp/proxy` (July lot, Jersey City) and `dirty/proxy` (Jersey City rooftop).
- The HLG originals were tone-mapped to SDR in the proxies (zscale + hable). The IMG_37xx clips are SDR.
- Grade: `eq=contrast=1.05:saturation=1.08`.
- Clip sound is kept for nat sound.

| shot | film s | source, in | len | shows | plate |
|---|---|---|---|---|---|
| h1 | 0.000-3.767 | IMG_6406 7.60 | 3.77 | detailer mitt-washing the foamed grille, QuickWash van behind | 485 7752 tracked blur |
| p1 | 3.767-5.600 | IMG_6405 1.00 | 1.83 | QuickWash: wide hand wash of the foamed Volvo | none |
| p2 | 5.600-7.467 | IMG_2032 0.00 | 1.87 | Detail: detailer (QuickWash hoodie) working the interior through the open door | none |
| p3 | 7.467-9.300 | IMG_3734 1.20 | 1.83 | Full Detail: finishing the roof, wet glossy hood, Manhattan skyline | H45-VLA tracked blur |
| v1 | 9.300-13.700 | IMG_3730 0.40 | 4.40 | dolly past the QuickWash van logo to the detailer at the Durango | H45-VLA tracked blur |
| c1 | 13.700-17.000 | IMG_6398 16.20 | 3.30 | rinse strips the foam to gloss, van behind | 485 7752 tracked blur |
| e1 | 17.000-20.600 | IMG_6399 15.30 | 3.60 | the clean wet Volvo front, QuickWash van (logo) behind | 485 7752 tracked blur |

Plates:
- Every readable plate is covered by a tracked box blur, checked on contact sheets.
- P81-RZT (the van's plate) and X39-RVK are not in any window.

Stand-ins and notes:
- p3 shows a roof finishing wipe rather than a specific "Full Detail" step.
- p2 shows interior work seen from outside rather than a vacuum (no vacuum footage exists).
- Faces: the July detailer is visible in profile and frontal in h1/c1, and the rooftop detailer at a distance in p3/v1. Releases as for the earlier ads.

## VO (Liam TX3LPaxmHKxFdv7VOQHJ, eleven_v3, stability 0.5; one take per line, 4 TTS requests)

| line | as sent | take | F0 spread |
|---|---|---|---|
| hook | `[excited] New Jersey! New to QuickWash? Your first one's half off.` | hook_t1 | 20.4 st |
| packages | `[cheerful] The QuickWash. The Detail. The Full Detail. Every package, fifty percent off. And we come to you.` | packages_t1 | 13.7 st |
| code | `Just sign up and use code New User Fifty.` | code_t1 | 10.9 st |
| cta | `[cheerful] Download the QuickWash app today.` | cta_t1 | 10.3 st |

Lines are split at their natural pauses, and pause lengths were changed only inside silence. Nothing is time-stretched.
- Shortened: "Jersey" → "New" by 0.25 s; "off," → "and" and "we" → "come" by 0.12 s each.
- Lengthened: 0.52 s added before "the Detail" and before "the Full Detail", and 0.22 s before "Every", so each package shot holds at least 1.83 s.

## Cue check (Scribe on the rendered MP4's audio; hard cuts and graphic onsets detected in the MP4)

| event | picture | spoken | diff (f) |
|---|---|---|---|
| cut p1 + QuickWash row | f113 | f113.4 "Quick" | -0.4 |
| cut p2 + Detail row | f168 | f168.6 "Detail" | -0.6 |
| cut p3 + Full Detail row | f224 | f225.0 "Full" | -1.0 |
| cut v1 + "Every package" | f279 | f280.8 "Every" | -1.8 |
| "50% OFF" | f309 | f308.4 "50%" | +0.6 |
| "We come to you." | f357 | f357.6 "we" | -0.6 |
| cut c1 | f411 | f412.2 "Just" | -1.2 |
| NEWUSER50 coupon | f445 | f446.4 "code" | -1.4 |
| cut e1 + end card | f510 | f511.2 "Download" | -1.2 |

Scribe on the render: "New Jersey, new to Quick Wash? Your first one's half off. The Quick Wash, the Detail, the Full Detail. Every
package 50% off, and we come to you. Just sign up and use code NEWUSER50. Download the Quick Wash app today."
All 7 hard cuts are on their planned frames. There are no black frames.

## Audio (`tools/mix.py` → `assets/audio/mix.m4a`; all videos muted)
- **Music:** reel-race `bed2.mp3` (ElevenLabs, "driving playful upbeat electronic pop", measured 127.7 BPM). No new generation.
  - It starts at source 0.029 s, so a beat lands at 20.20 s.
  - It plays at full groove to that beat, which rings down to silence exactly at 20.600 s.
  - Ducked to -28.5 LUFS under the voice and -24 in pauses.
- **Nat sound:** each shot's own audio, levelled per shot.
  - Levels: -21 LUFS before the first word, -29 under the voice, -23 in pauses.
  - It fades with the last beat.
  - Scribe found no speech in the clip audio, so no dips were needed.
- **VO:** high-pass at 80 Hz, then a gentle compressor.
- **Master:** -14 LUFS, then a 4x-oversampled limiter at -2.2 dB.

## Rebuild
```bash
cd reel-nj-newuser50
S=<scratchpad with hp/proxy and dirty/proxy>       # raw footage is not in the repo
tools/gen-audio.sh vo <1-4> <take>                 # only if a line must be regenerated (budget: <= 2 takes per line)
tools/gen-audio.sh stt assets/audio/vo/<take>
python3 -I tools/vo_plan.py && python3 -I tools/trim.py "$S" && python3 -I tools/mix.py "$S" && python3 -I tools/build.py
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 check
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 render -o ../dist/quickwash-nj-newuser50.mp4 --quality delivery --max-bitrate 12M
tools/gen-audio.sh stt <render-audio> mp3 && python3 -I tools/verify_cues.py ../dist/quickwash-nj-newuser50.mp4 <render>.words.json
```
`check` passes: 0 errors, all 22 contrast checks pass. Two `nested_media_start_basis_ambiguous` warnings are expected (video starts
are composition-local on purpose).
