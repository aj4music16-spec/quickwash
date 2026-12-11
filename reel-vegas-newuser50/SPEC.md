# QuickWash "New users: 50% off every package" — Las Vegas (reel-vegas-newuser50)

Output: `../dist/quickwash-vegas-newuser50.mp4`. Specs: 1080x1920, 30 fps, 24.100 s (723 frames), H.264 + AAC, ~9.9 Mb/s.
Loudness: -14.3 LUFS integrated, true peak -1.8 dBTP, LRA 2.5.

**City variant of `reel-nj-newuser50`.** The only creative changes are the hook: the pin chip reads "Las Vegas" and the hook VO is a new
take ("Vegas! New to QuickWash? Your first one's half off."). Footage, package rows, van shot, app section, end card, music
and lines 2-4 are the NJ cut's, re-timed by the same pipeline. The new hook shifts every later cue, and the film is 0.200 s
shorter than the NJ cut (-6 frames); the music is refit to the new end. Note: the footage is the NJ client footage
(Jersey City lot and rooftop; p2/p3/v1 show the Jersey City / Manhattan skyline). No on-screen text names New Jersey.

A confident promo for the new-user offer: wide shots of QuickWash detailers at work, a price row on each package,
an app-proof section built from the client's real screenshots (pick QuickWash → book a slot → apply NEWUSER50 at checkout),
and an end card with the real App Store listing header.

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

Rows 2-5 give the NJ cut's frames. In this variant every cue after the hook moves with the new take; its frames are in the Cue check
below (cuts: p1 f107, p2 f162, p3 f219, v1 f274, a1 f405, e1 f615, end f723).

| # | section | frames | s | shot | on screen |
|---|---|---|---|---|---|
| 1 | Hook | 0-107 | 0.00-3.57 | h1 | "Las Vegas" pin chip, "50% OFF" (orange, 196 px), "every package · new users", all up from frame 0. "50% OFF" punches on "half" (f78). |
| 2 | Packages | 113-279 | 3.77-9.30 | p1, p2, p3 | "New users · 50% off" chip. A price row lands on each package name and the rows stay: QuickWash ~~$99~~ $49.50 (f113), Detail ~~$249~~ $124.50 (f168), Full Detail ~~$399~~ $199.50 (f224). |
| 3 | Every package / we come to you | 279-411 | 9.30-13.70 | v1 | "Every package" on the cut, "50% OFF" on "fifty" (f308), white pill "We come to you." on "we" (f357). |
| 4 | App proof | 411-621 | 13.70-20.70 | a1 (blurred, navy tint) | Real app screens only. "Sign up." + the home screen's "Select a service" card (f411). "Pick your package." on "pick" (f450). Tap ring + orange outline on the QuickWash $99 row on "package" (f460). The card hands off to a drawn phone (448x890, own bezel and island) showing Book an Appointment (f476), tap on "Book This Slot" (f489). Checkout slides in on "and" (f498), tap on "Have a Promo Code?" (f507). On "code" (f515): the NEWUSER50-applied checkout, ring on the code chip, headline "Use code NEWUSER50", success sound. On "New" (f534): ~~$99~~ → $49.50 (104 px orange), "with code" NEWUSER50 ticket, "QuickWash · + tax". On "at" (f583): outline on Discount/Subtotal in the phone plus a magnified white card of the real Discount (-$49.50) / Subtotal $49.50 lines. |
| 5 | End card | 621-729 | 20.70-24.30 | e1 | On "Download" (f621): navy scrim, "Download the / QuickWash app / today.", the real App Store header card (icon, "QuickWash: On-Demand CarWash", Quickwash Technologies, Inc, Open, 13 ratings 5.0 ★, 4+, Lifestyle), App Store and Google Play badges, "NEWUSER50 · 50% off every package" ticket, "New users only." All up by ~f630 and fully readable for 3.3 s. The separate logo tile was dropped: the App Store icon is the logo. |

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
| a1 | 13.700-20.700 | IMG_6398 14.00 | 7.00 | rinse, fully blurred (sigma 42) as the app background | unreadable (whole frame blurred) |
| e1 | 20.700-24.300 | IMG_6399 15.30 | 3.60 | the clean wet Volvo front, QuickWash van (logo) behind | 485 7752 tracked blur |

Plates:
- Every readable plate is covered by a tracked box blur, checked on contact sheets.
- P81-RZT (the van's plate) and X39-RVK are not in any window.

Stand-ins and notes:
- p3 shows a roof finishing wipe rather than a specific "Full Detail" step.
- p2 shows interior work seen from outside rather than a vacuum (no vacuum footage exists).
- Faces: the July detailer is visible in profile and frontal in h1 (blurred out in a1), and the rooftop detailer at a distance in p3/v1. Releases as for the earlier ads.

## VO (Liam TX3LPaxmHKxFdv7VOQHJ, eleven_v3, stability 0.5; one take per line; 5 TTS requests in total)

| line | as sent | take | F0 spread |
|---|---|---|---|
| hook | `[excited] Vegas! New to QuickWash? Your first one's half off.` | hook_t1 (Las Vegas variant; NJ take replaced) | - |
| packages | `[cheerful] The QuickWash. The Detail. The Full Detail. Every package, fifty percent off. And we come to you.` | packages_t1 | 13.7 st |
| app | `Just sign up, pick your package, and use code New User Fifty at checkout.` | app_t1 (revision 2; replaces code_t1) | 11.5 st |
| cta | `[cheerful] Download the QuickWash app today.` | cta_t1 | 10.3 st |

Lines are split at their natural pauses, and pause lengths were changed only inside silence. Nothing is time-stretched.
- Hook: "Vegas" at 0.13 s; the pause after it is held at the NJ cut's 0.337 s, and "The QuickWash" starts 0.25 s after "off"
  (as in the NJ cut; `("pause", s)` anchors in `tools/vo_plan.py`).
- Vegas: the v1 cut ("Every") is on the frame nearest the acoustic onset, not the frame containing it. The floor rule put it 0.8 f
  before the onset and 2.4 f before Scribe's "Every" on the first render (outside the +-2 f check). Re-rendered.
- Shortened: "off," → "and" and "we" → "come" by 0.12 s each.
- Lengthened: 0.52 s added before "the Detail" and before "the Full Detail", and 0.22 s before "Every", so each package shot holds at least 1.83 s.
- app_t1 is split into "Just sign up," / "pick your package," / "and use code" / "NEWUSER50 at checkout." with pauses of 0.45/0.30/0.50 s before them so each screen has time to land.

## Cue check (Scribe on the rendered MP4's audio; hard cuts and graphic onsets detected in the MP4)

```
hook punch planned f78 found f79 | 'half' spoken f79.2 diff -0.2
hook words: Vegas,@0.16 new@1.04 to@1.16 Kwik@1.26 Wash?@1.48 Your@2.02 first@2.14 one's@2.42 half@2.64 off.@2.94 The@3.44 Kwik@3.58 Wash.@3.84
ok /tmp/claude-0/s/290965817527/scratchpad/cities50/vegas_render
frames: 723 | hard cuts found in the render: [107, 162, 219, 274, 405, 406, 407, 474, 475, 476, 615, 616, 617, 618]
near-black frames: none

event                        planned  found  | spoken   diff(f)
cut p1 + row QuickWash       f 107  f 107 | f 107.4   -0.4
cut p2 + row Detail          f 162  f 162 | f 163.2   -1.2
cut p3 + row Full Detail     f 219  f 219 | f 219.0   +0.0
cut v1 + 'Every package'     f 274  f 274 | f 275.4   -1.4
'50% OFF'                    f 302  f 303 | f 303.0   +0.0
'We come to you.' pill       f 351  f 351 | f 351.6   -0.6
cut a1 + 'Sign up.' + list   f 405  f 405 | f 406.2   -1.2
'Pick your package.'         f 444  f 444 | f 445.8   -1.8
tap QuickWash row            f 454  f 455 | f 455.4   -0.4
chip ring + 'Use code'       f 509  f 509 | f 510.6   -1.6
'$49.50' callout             f 528  f 531 | f 530.4   +0.6
magnified discount card      f 577  f 578 | f 577.2   +0.8
cut e1 + end card            f 615  f 615 | f 616.2   -1.2

scribe : Vegas, new to Kwik Wash? Your first one's half off. The Kwik Wash. The Detail. The Full Detail. Every package 50% off, and we come to you. Just sign up, pick your package, and use code NEWUSER50 at checkout. Download the Kwik Wash app today.
```
Scribe spells the brand "Quick Wash"/"Kwik Wash"; the audio says QuickWash.

## Audio (`tools/mix.py` → `assets/audio/mix.m4a`; all videos muted)
- **Music:** reel-race `bed2.mp3` (ElevenLabs, "driving playful upbeat electronic pop", measured 127.7 BPM). No new generation.
  - Refit to 24.100 s: started so that a beat lands at 23.700 s.
  - It plays at full groove to that beat, which rings down to silence exactly at 24.100 s.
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
cd reel-vegas-newuser50
python3 -I tools/screens.py <scratchpad>/nj50/screens-raw   # raw screenshots never enter the repo
S=<scratchpad with hp/proxy and dirty/proxy>       # raw footage is not in the repo; this variant reuses the NJ trims (trim.py not re-run;
                                                   # mix.py does not read S)
tools/gen-audio.sh vo <1-4> <take>                 # only if a line must be regenerated (budget: <= 2 takes per line)
tools/gen-audio.sh stt assets/audio/vo/<take>
python3 -I tools/vo_plan.py && python3 -I tools/trim.py "$S" && python3 -I tools/mix.py "$S" && python3 -I tools/build.py
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 check
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 render -o ../dist/quickwash-vegas-newuser50.mp4 --quality delivery --max-bitrate 12M
tools/gen-audio.sh stt <render-audio> mp3 && python3 -I tools/verify_cues.py ../dist/quickwash-vegas-newuser50.mp4 <render>.words.json
```
`check` passes: 0 errors, all contrast and layout checks pass. Two `nested_media_start_basis_ambiguous` warnings are expected (video starts
are composition-local on purpose).
