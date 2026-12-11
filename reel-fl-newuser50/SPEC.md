# QuickWash "New users: 50% off every package" — Florida (reel-fl-newuser50)

Output: `../dist/quickwash-fl-newuser50.mp4`. Specs: 1080x1920, 30 fps, 24.367 s (731 frames), H.264 + AAC, ~9.9 Mb/s.
Loudness: -14.3 LUFS integrated, true peak -1.2 dBTP, LRA 2.8.
A confident promo for the new-user offer: wide shots of QuickWash detailers at work, for the Florida market, a price row on each package,
an app-proof section built from the client's real screenshots (pick QuickWash → book a slot → apply NEWUSER50 at checkout),
and an end card with the real App Store listing header.

Florida variant (copied from reel-nj-newuser50): the only creative change is the hook. The chip says "Florida" and the hook VO is a
new take, `[excited] Florida! New to QuickWash? Your first one's half off.` (hook_t1, 1 TTS request). Packages, app and CTA takes,
footage, screens, music and the timing approach are the NJ cut's. The Florida hook runs 0.08 s longer, so everything from
"The QuickWash" on moves by exactly 2 frames (all later cuts and cues keep the NJ spacing), the film is 2 frames longer and the music
was refit to the new length. The footage itself is unchanged NJ footage (Jersey City lot and rooftop; the Manhattan skyline is
visible in p3/v1).

Revision 2 (client sent five app screenshots): the coupon-over-rinse beat (c1 + `code.html`) was replaced by the app section.
VO line 3 was regenerated, music was refit and package names were enlarged. Lines 1, 2 and 4 are reused.

Pipeline (each step is in `tools/`):
0. `screens.py <raw dir>`: crop-only clean derivatives of the screenshots into `assets/app/` (see Privacy).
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
| 1 | Hook | 0-115 | 0.00-3.83 | h1 | "Florida" pin chip, "50% OFF" (orange, 196 px), "every package · new users", all up from frame 0. "50% OFF" punches on "half" (f84). |
| 2 | Packages | 115-281 | 3.83-9.37 | p1, p2, p3 | "New users · 50% off" chip. A price row lands on each package name and the rows stay: QuickWash ~~$99~~ $49.50 (f115), Detail ~~$249~~ $124.50 (f170), Full Detail ~~$399~~ $199.50 (f226). |
| 3 | Every package / we come to you | 281-413 | 9.37-13.77 | v1 | "Every package" on the cut, "50% OFF" on "fifty" (f310), white pill "We come to you." on "we" (f359). |
| 4 | App proof | 413-623 | 13.77-20.77 | a1 (blurred, navy tint) | Real app screens only. "Sign up." + the home screen's "Select a service" card (f413). "Pick your package." on "pick" (f452). Tap ring + orange outline on the QuickWash $99 row on "package" (f462). The card hands off to a drawn phone (448x890, own bezel and island) showing Book an Appointment (f478), tap on "Book This Slot" (f491). Checkout slides in on "and" (f500), tap on "Have a Promo Code?" (f509). On "code" (f517): the NEWUSER50-applied checkout, ring on the code chip, headline "Use code NEWUSER50", success sound. On "New" (f536): ~~$99~~ → $49.50 (104 px orange), "with code" NEWUSER50 ticket, "QuickWash · + tax". On "at" (f585): outline on Discount/Subtotal in the phone plus a magnified white card of the real Discount (-$49.50) / Subtotal $49.50 lines. |
| 5 | End card | 623-731 | 20.77-24.37 | e1 | On "Download" (f623): navy scrim, "Download the / QuickWash app / today.", the real App Store header card (icon, "QuickWash: On-Demand CarWash", Quickwash Technologies, Inc, Open, 13 ratings 5.0 ★, 4+, Lifestyle), App Store and Google Play badges, "NEWUSER50 · 50% off every package" ticket, "New users only." All up by ~f632 and fully readable for 3.3 s. The separate logo tile was dropped: the App Store icon is the logo. |

Package rows (section 2): names are now Poppins 700 at 62 px (were 600 / smaller), new price 96 px orange.

## App screenshots and privacy (`tools/screens.py`)
- The client's five originals show the account holder's name, home address and wash history. They were copied only into the
  scratchpad (`…/scratchpad/nj50/screens-raw/`) and are **not** in the repo. `assets/app/` holds only crops:
  - `svc-list.png`: home screen, the "Select a service" block only (rows + prices).
  - `screen-slot.png`, `screen-checkout.png`, `screen-promo.png`: full screens from y 160 down (status bar, time and dynamic island cut off).
  - `discount-lines.png`: the promo checkout's Discount / Subtotal lines, for the magnified callout.
  - `appstore-header.png`: icon, title, publisher, Open, ratings row only. The preview thumbnails (one shows a name and an address)
    are cut off, and the cut-off "Developer" column at the right of the ratings row is covered in the page's own black.
- No UI was invented or altered ("Open" stays "Open"). Additions are only tap rings, outlines, cross-fades/slides, a drawn phone
  bezel and subtle phone scale. The only personal detail left on screen is the car nickname "Ringo" (cleared by the client).
- Checked: every crop at full resolution, the app section and end card of the render at 6 fps, and a hash check that none of the
  five originals is anywhere in the repo.

Placement and layout:
- All text sits within y 190-1318 and x 60-930.
- White Poppins (bundled, 600/700) with a soft shadow over gentle navy gradient scrims.
- Chips use #E85D00 (white on #FF6600 fails 3:1). Orange #FF6600 is used for the big prices and headlines.
- There are no slabs over the work. The coupons are small white tickets with notches. Only the end card carries a heavier scrim.
- There are no VO captions.
- No live footage is scaled, zoomed or CSS-filtered. Scale tweens are only on text, tickets, the service card and the phone.
- a1 is blurred in the trim (gblur sigma 42) so it reads as a background plate behind the phone.

## Shots (`tools/trim.py`)

The trimmed clips in `assets/footage/` are the NJ project's, reused unchanged (trim.py was not re-run: the raw proxies, from the July lot and
the rooftop of the NJ shoot, are no longer in the scratchpad; h1 has 4.07 s, enough for the 3.83 s hook).
- The HLG originals were tone-mapped to SDR in the proxies (zscale + hable). The IMG_37xx clips are SDR.
- Grade: `eq=contrast=1.05:saturation=1.08`.
- Clip sound is kept for nat sound.

| shot | film s | source, in | len | shows | plate |
|---|---|---|---|---|---|
| h1 | 0.000-3.833 | IMG_6406 7.60 | 3.83 | detailer mitt-washing the foamed grille, QuickWash van behind | 485 7752 tracked blur |
| p1 | 3.833-5.667 | IMG_6405 1.00 | 1.83 | QuickWash: wide hand wash of the foamed Volvo | none |
| p2 | 5.667-7.533 | IMG_2032 0.00 | 1.87 | Detail: detailer (QuickWash hoodie) working the interior through the open door | none |
| p3 | 7.533-9.367 | IMG_3734 1.20 | 1.83 | Full Detail: finishing the roof, wet glossy hood, Manhattan skyline | H45-VLA tracked blur |
| v1 | 9.367-13.767 | IMG_3730 0.40 | 4.40 | dolly past the QuickWash van logo to the detailer at the Durango | H45-VLA tracked blur |
| a1 | 13.767-20.767 | IMG_6398 14.00 | 7.00 | rinse, fully blurred (sigma 42) as the app background | unreadable (whole frame blurred) |
| e1 | 20.767-24.367 | IMG_6399 15.30 | 3.60 | the clean wet Volvo front, QuickWash van (logo) behind | 485 7752 tracked blur |

Plates:
- Every readable plate is covered by a tracked box blur, checked on contact sheets.
- P81-RZT (the van's plate) and X39-RVK are not in any window.

Stand-ins and notes:
- p3 shows a roof finishing wipe rather than a specific "Full Detail" step.
- p2 shows interior work seen from outside rather than a vacuum (no vacuum footage exists).
- Faces: the July detailer is visible in profile and frontal in h1 (blurred out in a1), and the rooftop detailer at a distance in p3/v1. Releases as for the earlier ads.

## VO (Liam TX3LPaxmHKxFdv7VOQHJ, eleven_v3, stability 0.5; one take per line; 5 TTS requests for the NJ cut + 1 for the Florida hook)

| line | as sent | take | F0 spread |
|---|---|---|---|
| hook | `[excited] Florida! New to QuickWash? Your first one's half off.` | hook_t1 (Florida take, 3.79 s file vs 3.63 s NJ) | not measured |
| packages | `[cheerful] The QuickWash. The Detail. The Full Detail. Every package, fifty percent off. And we come to you.` | packages_t1 | 13.7 st |
| app | `Just sign up, pick your package, and use code New User Fifty at checkout.` | app_t1 (revision 2; replaces code_t1) | 11.5 st |
| cta | `[cheerful] Download the QuickWash app today.` | cta_t1 | 10.3 st |

Lines are split at their natural pauses, and pause lengths were changed only inside silence. Nothing is time-stretched.
- Shortened: "Florida" → "New" by 0.25 s (0.54 → 0.29 s); "off," → "and" and "we" → "come" by 0.12 s each.
- "off" → "The" is 0.24 s (NJ 0.25 s): "The QuickWash" is anchored 2 frames after the NJ cut's 3.62 s.
- Lengthened: 0.52 s added before "the Detail" and before "the Full Detail", and 0.22 s before "Every", so each package shot holds at least 1.83 s.
- app_t1 is split into "Just sign up," / "pick your package," / "and use code" / "NEWUSER50 at checkout." with pauses of 0.45/0.30/0.50 s before them so each screen has time to land.

## Cue check (Scribe on the rendered MP4's audio; hard cuts and graphic onsets detected in the MP4)

| event | picture | spoken | diff (f) |
|---|---|---|---|
| "50% OFF" punch (hook) | f84 (visible f85) | f85.2 "half" | -1.2 |
| cut p1 + QuickWash row | f115 | f115.2 "Quick" | -0.2 |
| cut p2 + Detail row | f170 | f171.0 "Detail" | -1.0 |
| cut p3 + Full Detail row | f226 | f227.4 "Full" | -1.4 |
| cut v1 + "Every package" | f281 | f282.6 "Every" | -1.6 |
| "50% OFF" | f311 | f310.2 "50%" | +0.8 |
| "We come to you." | f359 | f359.4 "we" | -0.4 |
| cut a1 + "Sign up." + list | f413 | f413.4 "Just" | -0.4 |
| "Pick your package." | f452 | f453.0 "pick" | -1.0 |
| tap QuickWash row | f463 | f462.6 "package" | +0.4 |
| chip ring + "Use code NEWUSER50" | f517 | f517.8 "code" | -0.8 |
| $49.50 callout | f539 | f538.2 "NEWUSER50" | +0.8 |
| magnified discount card | f586 | f585.0 "at" | +1.0 |
| cut e1 + end card | f623 | f624.0 "Download" | -1.0 |

Scribe on the render: "Florida, new to Kwik Wash? Your first one's half off. The Kwik Wash, the detail, the full detail. Every
package 50% off, and we come to you. Just sign up, pick your package, and use code NEWUSER50 at checkout. Download the Kwik Wash app
today." (Scribe spells the brand "Kwik Wash"; the audio says QuickWash.)
All 7 hard cuts are on their planned frames (the other picture-change spikes are the card→phone fade and end-card build). There are no black frames.

## Audio (`tools/mix.py` → `assets/audio/mix.m4a`; all videos muted)
- **Music:** reel-race `bed2.mp3` (ElevenLabs, "driving playful upbeat electronic pop", measured 127.7 BPM). No new generation.
  - Refit to 24.367 s: started so that a beat lands at 23.967 s.
  - It plays at full groove to that beat, which rings down to silence exactly at 24.367 s.
  - Ducked to -28.5 LUFS under the voice and -24 in pauses.
- **Nat sound:** each shot's own audio, levelled per shot.
  - Levels: -21 LUFS before the first word, -29 under the voice, -23 in pauses.
  - It fades with the last beat.
  - Scribe found no speech in the clip audio, so no dips were needed.
- **UI sounds** (from reel-apptech): tap at -22 dB on the three taps, success chime at -20 dB on "code".
- **VO:** high-pass at 80 Hz, then a gentle compressor.
- **Master:** -14 LUFS, then a 4x-oversampled limiter at -2.2 dB.

## Rebuild
```bash
cd reel-fl-newuser50
python3 -I tools/screens.py <scratchpad>/nj50/screens-raw   # raw screenshots never enter the repo
S=<scratchpad with hp/proxy and dirty/proxy>       # raw footage is not in the repo
tools/gen-audio.sh vo <1-4> <take>                 # only if a line must be regenerated (budget: <= 2 takes per line)
tools/gen-audio.sh stt assets/audio/vo/<take>
python3 -I tools/vo_plan.py && python3 -I tools/mix.py "$S" && python3 -I tools/build.py   # trim.py only with the raw proxies (Florida: not re-run)
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 check
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 render -o ../dist/quickwash-fl-newuser50.mp4 --quality delivery --max-bitrate 12M
tools/gen-audio.sh stt <render-audio> mp3 && python3 -I tools/verify_cues.py ../dist/quickwash-fl-newuser50.mp4 <render>.words.json
```
`check` passes: 0 errors, all contrast and layout checks pass. Two `nested_media_start_basis_ambiguous` warnings are expected (video starts
are composition-local on purpose).
