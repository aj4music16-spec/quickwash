# QuickWash "New users: 50% off every package" — Florida (reel-fl-newuser50)

Output: `../dist/quickwash-fl-newuser50.mp4`. Specs: 1080x1920, 30 fps, 28.200 s (846 frames), H.264 + AAC, ~10.2 Mb/s.
Loudness: -14.3 LUFS integrated, true peak -2.0 dBTP, LRA 2.9.

**City variant of the NEWUSER50 ad** (New Jersey, Florida, Orlando, Los Angeles and Las Vegas share every tool and composition; only the
hook's pin chip ("Florida") and the hook VO take (spoken "Florida!") differ, plus the pauses `tools/vo_plan.py` solves for that take).
The footage is the NJ client footage (Jersey City lot and rooftop; v1/p3 show the Manhattan skyline). No on-screen text names another city.

**Revision 3 (client's note: say early that we come to you).** New hook line: "Florida! New to QuickWash? We're the car wash that
comes to you! And guess what, the first one is half off!" New packages line: "You can choose any of these packages below! The QuickWash.
The Detail. The Full Detail. Every package, fifty percent off." (the old trailing "And we come to you." is dropped). App and CTA takes are
reused. The hook is now two shots (h1, then the van dolly v1 from "We're", with the "We come to you." headline on "comes"); the van shot
left the "Every package" beat, which now plays on c2 (a clean, glossy Volvo); c1 (rinse to gloss, restored from git e816d08) carries
"You can choose any of these packages below!" under a "Choose your package" header. The bed is extended by three bars so the music
plays to its own final downbeat at the end.

Why c1 and c2: the three package clips are 2.13-2.17 s, so p1 cannot also carry the new 2.5 s "You can choose…" line before row 1;
h1's unused tail would repeat a shot. c1 takes that line, and one extra clip from the same NJ shoot (reel-qw01's `c2-clean-front`,
IMG_6432, no plate in frame, its bystander speech muted) takes "Every package, fifty percent off.".

Pipeline (each step is in `tools/`):
0. `screens.py <raw dir>`: crop-only clean derivatives of the screenshots into `assets/app/` (see Privacy).
1. `gen-audio.sh`: ElevenLabs VO and Scribe.
2. `vo_plan.py`: writes `cues.json` (pauses solved so every shot fits its trimmed clip).
3. `trim.py`: footage (not re-run in revision 3: the proxies are gone; the committed clips are used as trimmed).
4. `mix.py`: audio.
5. `build.py`: writes index.html and compositions.
6. `check`, then render.
7. `verify_cues.py`.

Edit copy and layout in `tools/build.py`, not in the generated HTML.

## Offer (client-supplied, used as stated)
- New users who sign up get 50% off every package with promo code NEWUSER50.
- QuickWash $99 → $49.50, Detail $249 → $124.50, Full Detail $399 → $199.50.
- CTA: "Download the QuickWash app today." End-card fine print: "New users only."
- The hook VO ("the first one is half off") is the client's line. The graphics say 50% off every package.

## Structure (every cut and graphic is placed on its spoken word; frames are film frames)

| # | section | frames | s | shot | on screen | VO |
|---|---|---|---|---|---|---|
| 1a | Hook | 0-65 | 0.00-2.17 | h1 | "Florida" pin chip, "50% OFF" (orange, 196 px), "every package · new users", all up from frame 0 | "Florida! New to QuickWash?" |
| 1b | Hook | 65-204 | 2.17-6.80 | v1 (cut on "We're" f65) | chip + offer stay. "We come to you." (white Poppins Bold 92 px, orange-dot pin drops in) lands on "comes" (f96). "50% OFF" punches (scale 1.12) on "half" (f184) | "We're the car wash that comes to you! And guess what, the first one is half off!" |
| 2a | Packages | 204-285 | 6.80-9.50 | c1 (cut 6 f before 'You', in the pause after 'off!' (v1 used to its end)) | "New users · 50% off" chip; "Choose your package" + orange chevron (y 862) on "You" (f210) | "You can choose any of these packages below!" |
| 2b | Packages | 285-451 | 9.50-15.03 | p1, p2, p3 | a price row lands on each name and stays (rows y 968-1316): QuickWash ~~$99~~ $49.50 (f285), Detail ~~$249~~ $124.50 (f340), Full Detail ~~$399~~ $199.50 (f396) | "The QuickWash. The Detail. The Full Detail." |
| 3 | Every package | 451-528 | 15.03-17.60 | c2 | "Every package" on the cut (f451), "50% OFF" on "fifty" (f480) | "Every package, fifty percent off." |
| 4 | App proof | 528-738 | 17.60-24.60 | a1 (blurred, navy tint) | unchanged from revision 2: "Sign up." + service list (f528), "Pick your package." (f567), tap QuickWash $99 (f577), phone with Book an Appointment, tap Book This Slot (f606), checkout (f615), tap Have a Promo Code? (f624), NEWUSER50 applied + "Use code NEWUSER50" (f632), ~~$99~~ $49.50 + ticket (f651), magnified Discount/Subtotal (f700) | "Just sign up, pick your package, and use code New User Fifty at checkout." |
| 5 | End card | 738-846 | 24.60-28.20 | e1 | unchanged: on "Download" (f738) navy scrim, "Download the / QuickWash app / today.", the real App Store header card, store badges, "NEWUSER50 · 50% off every package" ticket, "New users only."; all up by ~f747, readable for 3.3 s | "Download the QuickWash app today." |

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

Placement and layout:
- All text sits within y 190-1316 and x 60-930 (the "We come to you." line ends near x 885).
- White Poppins (bundled, 600/700) with a soft shadow over gentle navy gradient scrims.
- Chips use #E85D00 (white on #FF6600 fails 3:1). Orange #FF6600 is used for the big prices and headlines.
- There are no slabs over the work. Only the end card carries a heavier scrim. There are no VO captions.
- No live footage is scaled, zoomed or CSS-filtered; all cuts are hard cuts. Scale tweens are only on text, tickets, the service card and the phone.
- a1 is blurred in the trim (gblur sigma 42) so it reads as a background plate behind the phone. It is the only footage that shares a
  source with another shot (c1, IMG_6398); no shot repeats.

## Shots (`tools/trim.py`; clips as committed)

| shot | film s | source, in | len (clip) | shows | plate |
|---|---|---|---|---|---|
| h1 | 0.000-2.167 | IMG_6406 7.60 | 2.17 (4.07) | detailer mitt-washing the foamed grille, QuickWash van behind (livery phone number legible, as before) | 485 7752 tracked blur |
| v1 | 2.167-6.800 | IMG_3730 0.40 | 4.63 (4.70) | dolly past the QuickWash van logo to the detailer at the Durango | H45-VLA tracked blur |
| c1 | 6.800-9.500 | IMG_6398 16.20 | 2.70 (3.60) | rinse strips the foam to gloss, van behind (restored from git e816d08) | 485 7752 tracked blur (checked) |
| p1 | 9.500-11.333 | IMG_6405 1.00 | 1.83 (2.13) | QuickWash: wide hand wash of the foamed Volvo | none |
| p2 | 11.333-13.200 | IMG_2032 0.00 | 1.87 (2.17) | Detail: detailer (QuickWash hoodie) working the interior through the open door | none |
| p3 | 13.200-15.033 | IMG_3734 1.20 | 1.83 (2.13) | Full Detail: finishing the roof, wet glossy hood, Manhattan skyline | H45-VLA tracked blur |
| c2 | 15.033-17.600 | IMG_6432 2.40 | 2.57 (2.90) | the clean, glossy Volvo, front three-quarter (reel-qw01's trim) | none in frame |
| a1 | 17.600-24.600 | IMG_6398 14.00 | 7.00 (7.30) | rinse, fully blurred (sigma 42) as the app background | unreadable |
| e1 | 24.600-28.200 | IMG_6399 15.30 | 3.60 (3.60) | the clean wet Volvo front, QuickWash van (logo) behind | 485 7752 tracked blur |

P81-RZT (the van's plate) and X39-RVK are not in any window.

## VO (Liam TX3LPaxmHKxFdv7VOQHJ, eleven_v3, stability 0.5, mp3_44100_128)

| line | as sent | take |
|---|---|---|
| hook | `[excited] Florida! New to QuickWash? We're the car wash that comes to you! And guess what, the first one is half off!` | hook_t2 (revision 3, this city) |
| packages | `[cheerful] You can choose any of these packages below! The QuickWash. The Detail. The Full Detail. Every package, fifty percent off.` | packages_t2 (revision 3, one take shared by all five cities) |
| app | `Just sign up, pick your package, and use code New User Fifty at checkout.` | app_t1 (revision 2) |
| cta | `[cheerful] Download the QuickWash app today.` | cta_t1 |

hook_t1 / packages_t1 are the revision-2 lines, kept for reference and no longer used.
Lines are split at their natural pauses; pause lengths are changed only inside silence (`tools/vo_plan.py`). Nothing is time-stretched.
- Pauses as placed (seconds added to the natural pause, or the fixed pause): city +0.30, we +0.00, and -0.22, the -0.14, you +0.20, quick -0.12, detail +0.67, full +0.60, every +0.53.
  "city" and "you" are fixed pauses (after the city word, after "off!"); the package gaps are lengthened so each package shot holds ~1.85 s.
- The van dolly (v1, 4.70 s) must hold from "We're" to the packages cut: the solver shortens "you. / And" (>= 0.18 s), "off! / You"
  (>= 0.20 s) and "what? / The" (>= 0.20 s) in that order; this take still needs more, so the c1 cut lands 6 f before 'You', in the pause after 'off!', and the header lands on 'You'.

## Cue check (Scribe on the rendered MP4's audio; hard cuts and graphic onsets detected in the MP4; `tools/verify_cues.py`)

```
frames: 846 | hard cuts found in the render: [65, 204, 285, 340, 396, 451, 528, 529, 530, 596, 597, 598, 738, 739, 740, 741]
near-black frames: none

event                        planned  found  | spoken   diff(f)
cut v1 (van) on 'We're'      f  65  f  65 | f  66.6   -1.6
'We come to you.' headline   f  96  f  98 | f  97.2   +0.8
'50% OFF' punch              f 184  f 185 | f 185.4   -0.4
cut c1 (on/just before 'You') f 204  f 204 | f 211.2   -7.2
'Choose your package' header f 210  f 210 | f 211.2   -1.2
cut p1 + row QuickWash       f 285  f 285 | f 285.6   -0.6
cut p2 + row Detail          f 340  f 340 | f 341.4   -1.4
cut p3 + row Full Detail     f 396  f 396 | f 396.0   +0.0
cut c2 + 'Every package'     f 451  f 451 | f 452.4   -1.4
'50% OFF'                    f 480  f 480 | f 480.6   -0.6
cut a1 + 'Sign up.' + list   f 528  f 528 | f 528.6   -0.6
'Pick your package.'         f 567  f 567 | f 568.2   -1.2
tap QuickWash row            f 577  f 578 | f 578.4   -0.4
chip ring + 'Use code'       f 632  f 632 | f 633.6   -1.6
'$49.50' callout             f 651  f 654 | f 653.4   +0.6
magnified discount card      f 700  f 701 | f 700.2   +0.8
cut e1 + end card            f 738  f 738 | f 739.8   -1.8
worst |diff| 1.8 f

scribe : Florida. New to Kwik Wash? We're the car wash that comes to you. And guess what? The first one is half off. You can choose any of these packages below. The Kwik Wash, the Detail, the Full Detail. Every package 50% off. Just sign up, pick your package, and use code NEWUSER50 at checkout. Download the Kwik Wash app today.
```
Scribe spells the brand "Quick Wash"/"Kwik Wash"; the audio says QuickWash. The c1 cut is excluded from the worst-offset figure when it
leads "You" on purpose. Hard cuts listed in the 520s-590s and 730s are the app section's card/phone hand-off and the end card's fade, not shot cuts.

## Audio (`tools/mix.py` → `assets/audio/mix.m4a`; all videos muted)
- **Music:** reel-race `bed2.mp3` (ElevenLabs, "driving playful upbeat electronic pop", 127.7 BPM). No new generation.
  - bed2's groove stops on its own final downbeat at 22.53 s and then decays. The film is longer, so three bars (5.626 s) are repeated
    from the steady middle (cut 11.53 s → back to 5.904 s; envelope r 0.913, waveform-matched, 40 ms equal-power crossfade). The 8th-note
    grid is steady across the seam (film 11.17 s).
  - The bed starts at source 0.356 s so its final downbeat lands at 27.800 s: full groove to the end, then its
    own decay (to about -60 dB) faded to silence on the last sample. No early ring-out, no loop seam.
  - Ducked to -28.5 LUFS under the voice and -24 in pauses.
- **Nat sound:** each shot's own audio, levelled per shot: -21 LUFS before the first word, -29 under the voice, -23 in pauses; it fades
  with the last beat. c2's clip sound carries bystander speech ("sometimes. Um, they play") and is muted (`DIPS`).
- **UI sounds** (from reel-apptech): tap at -22 dB on the three taps, success chime at -20 dB on "code".
- **VO:** high-pass at 80 Hz, then a gentle compressor.
- **Master:** -14 LUFS, then a 4x-oversampled limiter at -2.2 dB.

## Rebuild
```bash
cd reel-fl-newuser50
tools/gen-audio.sh vo <1-4> <take>                 # only if a line must be regenerated (hook = line 1, take 2 is current)
tools/gen-audio.sh stt assets/audio/vo/<take>
python3 -I tools/vo_plan.py && python3 -I tools/mix.py - && python3 -I tools/build.py   # (mix.py's first argument is unused)
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 check
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 render -o ../dist/quickwash-fl-newuser50.mp4 --quality delivery --max-bitrate 12M
tools/gen-audio.sh stt <render-audio> mp3 && python3 -I tools/verify_cues.py ../dist/quickwash-fl-newuser50.mp4 <render>.words.json
```
`check` passes: 0 errors, all contrast and layout checks pass. Four `nested_media_start_basis_ambiguous` warnings are expected (video
starts are composition-local on purpose).
