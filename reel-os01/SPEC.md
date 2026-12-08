# DetailerOS OS01 — "How much for a full detail?" (reel-os01)

23.500 s · 1080x1920 · 30 fps (705 frames) · h264 + AAC · Instagram Reel, DRAFT (not for publishing; see HOLD in the
drafts sheet).
Outputs: `../dist/drafts/2026-12-08/detaileros/OS01-how-much-hookA.mp4`, `…-hookB.mp4`, cover `OS01-how-much-cover.jpg`,
review sheets in `…/detaileros/review/`. Notes, VO, caption, manifest and HOLD list: `…/detaileros/OS01.md`.

The two exports differ only in the hook (frames 0–101, 0–3.400 s). `tools/build.py A|B` writes `index.html` for one hook;
everything after `cuts.t1` comes from the same code and data (checked: pre-encode frames at 3.4 / 6.5 / 9 / 12 / 20 s are
pixel-identical; post-encode mean difference ≤ 1.4/255, encoder noise only).

## Timeline (tools/cues.json; footage cuts on spoken word onsets)

| shot | film in–out (s) | frames | file | source, in point | shows | cue |
|---|---|---|---|---|---|---|
| hook A | 0.000–3.400 | 0–101 | footage/hA-rim-brush | IMG_2040 63.50 s | detail brush inside the wheel + "Illustrative message" bubble | (open) |
| hook B | 0.000–3.400 | 0–101 | footage/hB-blast-door | IMG_2040 291.80 s | pressure-wand blast on the dusty doors + "Stop answering 'how much?' in five texts." + same bubble | (open) |
| t1 | 3.400–5.867 | 102–175 | footage/t1-carpet-scrub | IMG_2035 45.50 s | drill brush on the rear carpet; "Send one quote:" card | "piece" |
| t2 | 5.867–9.400 | 176–281 | footage/t2-foam-cannon | IMG_2041 4.00 s | foam lance + foam on the side; points 1/2/3 light up on "included" 6.200, "total" 7.067, "next" 8.267 | "Show" |
| u1 | 9.400–12.600 | 282–377 | screens/u1-storefront-package | storefront.mp4 11.30 s, window y 950–2116 | package list → Express Detail 3 Row tapped, inclusions open ($89) | "Here's" |
| u2 | 12.600–14.200 | 378–425 | screens/u2-booking-package | schedule_invoice.mp4 4.85 s, y 1250–2416 | Create Booking: Address (empty), Service Package "Full Detail" | — |
| u3 | 14.200–16.400 | 426–491 | screens/u3-booking-scroll | schedule_invoice.mp4 11.70 s, y 330–1496 | scroll: Discount/Upsell, Date & Time, Customer Payment → Invoice Link, into Checkout | — |
| u4 | 16.400–18.400 | 492–551 | screens/u4-booking-total-sms | schedule_invoice.mp4 23.40 s, y 1100–2266 | Checkout Full Detail, Total $399.00, Payment Invoice Link, Notify via SMS / Email on | — |
| end | 18.400–23.500 | 552–704 | brand/detaileros-icon.png | good_ad.mov 21.6 s (real end card) | icon, "DetailerOS", "Build your storefront in DetailerOS." | — |

Screen clips: 1166x1166 window (x 20–1186) of the 1206x2622 recording, lanczos to 850x850, 30 fps, natural speed, no audio,
shown in a plain rounded device frame (x 60–930, y 276–1146) on app navy. Highlight rings (5 px orange, fade in) only on the
tapped package card (u1 10.85–12.50), the Service Package field (u2 12.95–14.15) and the Notify via SMS row (u4 16.65–18.35).
Step label pill above the frame per shot; "Example pricing" tag across the UI section. No invented UI, results or messages.

Redactions: none needed in the chosen windows – they contain no customer, business-contact or account data (checked at 6 fps,
`review/ui_6fps.jpg`). The excluded parts of the recordings (calendar with customers, addresses, owner photo, signed-in name)
are never shown. Footage windows: no plates, faces or QuickWash van/hoodie branding (no blur needed).

## Graphics
Inter / Inter Display (bundled OTF; nearest match to the DetailerOS end card – unconfirmed). Colours sampled from DetailerOS
assets: icon orange #FF6F01, app navy #0F1C35, ink #121212, end-card ground #F4F4F2, CTA accent #DB5E00 (darkened #FA5E00 for
3:1 contrast). All text in x 60–930, y 168–1330. Captions: 6 verbatim groups, Inter SemiBold 50 px, ≤2 lines, bottom edge
y 1300, each from its first word's onset (≤1 frame). The bubble is a flat chat-bubble illustration with an "ILLUSTRATIVE
MESSAGE" label – no contact name, number, app chrome or notification styling.

## Audio (tools/mix.py → assets/audio/mix_A.m4a / mix_B.m4a)
- VO: ElevenLabs eleven_v3, voice Chris (iP95p4xoKVk53GoZ742B), stability 0.5, `[casual]`, one take (vo_t1; 1 of 2 allowed
  used, 90 credits). Placed at 0.35 s, not stretched; HPF 80 Hz + light compression. "DetailerOS" was sent as "Detailer OS" so
  the letters are read; captions spell DetailerOS.
- Nat sound: hook/t1/t2 clip sound, levelled, −27 LUFS under VO; none under the screens (recordings are silent and never read).
- Music: reel-orlando bed1_ext.wav (existing ElevenLabs instrumental, 110 BPM) from 6.8 s so its written ending rings out on
  the last frame; −30 LUFS under VO, −21 after.
- Master: one gain for both hooks to −14 LUFS, alimiter 4x oversampled. Measured on the renders: **A −14.3 LUFS, TP −1.3 dBTP,
  LRA 2.0; B −14.3 LUFS, TP −1.2 dBTP, LRA 1.9.**
- Scribe on the render's audio: transcript matches the script; all 35 word onsets within 0.9 frame of the plan; cuts t1/t2/u1
  land 0.0 / 0.4 / 0.0 frames from their words.

## Rebuild
```bash
cd reel-os01
S=<scratchpad>   # holds winter/src, dirty/proxy (QuickWash footage) and detaileros/raw (Drive recordings); not in the repo
tools/gen-audio.sh vo <take>            # only to regenerate the VO (budget: 2 takes total, 1 used)
tools/gen-audio.sh stt assets/audio/vo/vo_t1
python3 -I tools/plan.py                # -> tools/cues.json
python3 -I tools/trim.py "$S"           # -> assets/footage/*.mp4, assets/screens/*.mp4
python3 -I tools/mix.py                 # -> assets/audio/mix_A.m4a, mix_B.m4a
for h in A B; do python3 -I tools/build.py $h
  HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 check
  HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.9.27 render -o ../dist/drafts/2026-12-08/detaileros/OS01-how-much-hook$h.mp4 --quality delivery --max-bitrate 12M
done
NODE_PATH=$(npm root -g) node tools/cover.cjs
```
`check` passes with craft warnings only: two dense tracks / nested `#tc` (single-file build by design) and two "line_unread"
notes (the caption "don't make them piece it together" is on 1.37 s; point 3 is lit 1.13 s before the UI cut but stays
visible dimmed from 3.4 s).
