# DetailerOS — "Don't pay for detailing software."

`dist/detaileros-free-month.mp4` · 20.8 s · 1080×1920 · −14 LUFS

The offer is the subject: sign up now and the first month is free.

## The hook

Written with the `video-hooks` skill (branch `claude/video-hook-writing-skill-ff5kqz`): ten hooks across the
angles, then one picked. The top three:

**Payoff:** sign up for DetailerOS now and the first month costs nothing.
**For:** a mobile detailer who books by text and DM and won't pay for software before trying it.
**Assumed:** voiceover on footage and app screens, about 20 s; nothing is said about the price after the
first month, a card at sign-up or cancelling, because none of that was given.

1. **Contrarian (posted):** "Don't pay for detailing software."
   Frame: a detailer in his van, mid-laugh, close on his face; he looks down at his lap.
2. **Callout:** "Detailers: your first month is on us."
   Frame: the same face to the lens; a "$0" sticker slams on.
3. **Mid-action:** "Booked. Quoted. Paid. First month free."
   Frame: three app screens, one per word, each stamped.

**Post this one: #1**
- SAY: "Don't pay for detailing software."
- TEXT: Don't pay for / detailing software.
- SHOW: a face mid-laugh from frame 0, framed tight; the head drops as he looks down.
- Why: the first three words are an instruction nobody expects from a software company, so the viewer stays
  for the reason. One idea, no number, and it is true once the offer is stated.
- Pay it off: keep the loop open through the body by listing what they would not be paying for (storefront,
  online booking, quotes, invoices), each stamped $0. Close it at 10 s with "Not this month.", then state the
  offer in full on the drop. The brand is not named until 12 s.

**Test against it:** #2 (callout) and #3 (mid-action).
**Fill in:** what the plan costs after the first month; whether a card is needed to sign up; how long the
offer runs; whether it stacks with the first-100 half-off price.

## Beats

**0–2 s · Hook**
- SAY: "Don't pay for detailing software."
- TEXT: Don't pay for / detailing software.
- SHOW: the detailer in his van, laughing, then glancing down.

**2–4 s · Storefront**
- SAY: "Not for your storefront."
- TEXT: Not for / your storefront. · $0
- SHOW: the real storefront in a phone; a package is tapped and opens. The $0 sticker stamps on after the line.

**4–6 s · Online booking**
- SAY: "Not for online booking."
- TEXT: Not for / online booking. · $0
- SHOW: a date and time are picked, then Apple Pay is tapped at checkout.

**6–8 s · Quotes**
- SAY: "Not for quotes."
- TEXT: Not for / quotes. · $0
- SHOW: the proposal screen; Send is tapped.

**8–10 s · Invoices**
- SAY: "Not for invoices."
- TEXT: Not for / invoices. · $0
- SHOW: the invoice-link checkout in the app, then the payment card: Alex's Full Detail, $250.00, PAID.

**10–12 s · The turn**
- SAY: "Not this month."
- TEXT: MONTH 1 (calendar page) · Not / this month.
- SHOW: brand plate; the music drops to a murmur, then silence.

**12–16 s · The offer**
- SAY: "Sign up for DetailerOS now, and your first month is free."
- TEXT: DetailerOS · Sign up now. · First month · FREE · $0
- SHOW: the music comes back in on "DetailerOS"; FREE slams on the word with a burst of confetti.

**16–20.8 s · End card**
- SAY: "Search DetailerOS in the App Store, and start your free month."
- TEXT: DetailerOS · First month free. · Search Detailer-OS in the App Store · Start your free month (button)
- SHOW: brand plate; the button pulses and the track's final hit lands at 20 s.

## How it is built

`python3 make.py <footage_dir> <work_dir> ../dist/detaileros-free-month.mp4`

- The bed (`audio/music.mp3`, 120 BPM) is stretched 0.25 % so its bars are exactly 2 s; every section change
  is on a downbeat. It is used in two pieces: the opening up to 12 s, and the track's own re-entry (25 s into
  the track) as the drop, which runs to the final hit at 20 s. Inside the "Not this month." bar the bed
  crossfades to a low-passed, quiet copy of itself and then cuts to silence. The narrator's "Sign up for" is
  the pickup into the drop, and the voice does not duck the bed for that half second, so the drop lands at
  full level.
- The four "Not for …" lines and "Not this month." are one take, cut apart, so they read as one list.
- The $0 stamps land 1.25 s into each bar, in the gap after the line.
- Only the two-second hook is footage; the rest is the app and the brand plate. No push-ins.
- Graphics and segment helpers come from `../reel-detaileros-first-100/make.py`; the proposal screen and the
  payment card are the DetailerOS stills in `../reel-detaileros/assets/layers`.
- The checkout screen blurs the customer address, and the invoice screen starts after the app's "Tap to Pay
  is not available yet" note has scrolled out of view. No names appear in any app shot. The hook is cropped
  tight, which also takes the QuickWash logo on the hoodie almost out of frame.

## Sources

- Footage: Tim's 5/1 Content Day (`tim/`, in the van).
- App: `storefront.mp4` and `booking.mp4` from the Drive "DetailerOS Ads" folder.
- Voice: ElevenLabs, Chris (`audio/vo/`). Music: ElevenLabs Music. The stamp (`audio/sfx/stamp.wav`) is an
  ElevenLabs sound effect; the other effects are shared with the earlier DetailerOS reels.
