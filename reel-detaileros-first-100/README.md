# DetailerOS — "You're mid-detail. Your next job just booked itself."

`dist/detaileros-first-100.mp4` · 21.5 s · 1080×1920 · −14 LUFS

A reel about the software, closed with the launch offer: DetailerOS is $100 a month, and the first 100
detailers get half off ($50 a month, grandfathered).

## The hook

Written with the `video-hooks` skill (branch `claude/video-hook-writing-skill-ff5kqz`): ten hooks across the
angles, then one picked. The top three:

**Payoff:** DetailerOS takes the booking, the quote, the invoice and the payment off the detailer's hands; it
costs $100/mo, and the first 100 detailers get it for half.
**For:** a mobile detailer who books jobs through DMs and texts between (and during) jobs.
**Assumed:** voiceover on footage and app screens, about 20 s; no figure for how many of the 100 spots are
taken, so none is shown.

1. **Mid-action (posted):** "You're mid-detail. Your next job just booked itself."
   Frame: the detailer washing a hood, facing the lens; a DetailerOS notification drops in.
2. **Contrarian:** "Your DMs are not a booking system."
   Frame: a thumb scrolling a wall of "how much for a detail?" messages.
3. **Plus number:** "$100 a month. Half off for the first 100 detailers."
   Frame: a $100 price tag, stamped HALF OFF.

**Post this one: #1**
- SAY: "You're mid-detail. Your next job just booked itself."
- TEXT: You're mid-detail. → Your next job / just booked itself. (two cards, each matching the words)
- SHOW: hands in suds on a hood from the first frame; the phone buzzes and a "Booked and paid" notification
  drops in on the pause between the two sentences.
- Why: the first three words put the viewer in their own working day, and the second sentence is the result
  they want with the cause missing. It is a claim about what the software does, with no invented numbers.
- Pay it off: name the product at 3 s, then show the how (storefront, quotes and invoices, paid notification).
  The price is held until 12 s and the half-off until 15 s, so the offer is the last new thing they learn.

**Test against it:** #2 (contrarian) and #3 (the offer first).
**Fill in:** how many of the 100 spots are left (a real "N left" would be stronger than no count); how a
detailer claims a spot; whether a free plan still exists (earlier reels end on "Get started free").

## Beats

**0–3 s · Hook**
- SAY: "You're mid-detail. Your next job just booked itself."
- TEXT: You're mid-detail. · Your next job / just booked itself. · notification: Alex's Full Detail, Booked and paid · $250.00
- SHOW: the detailer hand-washing a hood; the notification drops in with a buzz at 1 s.

**3–4 s · The name**
- SAY: "That's DetailerOS."
- TEXT: That's · DetailerOS (logo)

**4–8 s · The storefront**
- SAY: "Customers pick a package, pick a time, and pay. On your own storefront."
- TEXT: Your customers / pick a package. → pick a time. → and pay. · On your own storefront
- SHOW: the real storefront in a phone: a package opens, a date is picked, Apple Pay is tapped at checkout.

**8–10 s · Quotes and invoices**
- SAY: "Send quotes and invoices in a tap."
- TEXT: Send quotes and invoices / in a tap. · Quotes · Invoices
- SHOW: the proposal screen with Send tapped, then the invoice-link checkout in the app.

**10–12 s · Paid**
- SAY: "Get notified when you're paid."
- TEXT: Get notified / when you're paid. · Payment, Alex's Full Detail, $250.00, PAID
- SHOW: the payment card buzzes in, the tick lands, PAID lands on the word.

**12–16 s · The price and the offer**
- SAY: "It's a hundred dollars a month. The first hundred detailers get half off."
- TEXT: $100/mo · First 100 detailers · HALF OFF
- SHOW: the price alone, then a hundred dots count in; on "half" the price is struck through and stamped.

**16–18 s · The new price**
- SAY: "Fifty a month. Grandfathered."
- TEXT: $50/mo · Grandfathered
- SHOW: $100 steps back, $50 lands, the hundred dots turn orange, the lock pill lands on the word.

**18–21.5 s · End card**
- SAY: "DetailerOS. Claim your spot."
- TEXT: DetailerOS · First 100 detailers · $100/mo struck, HALF OFF · $50/mo · Grandfathered · Claim your spot · Search Detailer-OS in the App Store

## How it is built

`python3 make.py <footage_dir> <work_dir> ../dist/detaileros-first-100.mp4`

- The bed (`audio/music.mp3`, 120 BPM) has a hit after a short gap every 4 s and one final hit. It starts
  2.02 s in and runs 0.25 % fast, which puts those hits on 0, 4, 8, 12 and 16 s (the section changes) and the
  final one on 18 s (the end card).
- Graphics land on the narrator's words: the Apple Pay tap on "pay", the Send tap on "quotes", PAID on "paid",
  the dots on "first", the strike and stamp on "half", $50 on "fifty", the lock on "grandfathered", the button
  on "claim". The two buzzes and the till sit in the narrator's pauses.
- Only the three-second hook is detailing footage; the rest is the app and the brand plate. No push-ins.
- All type and graphics are one overlay timeline (`overlay_at`) drawn over the whole cut; drawing and segment
  helpers come from `../reel-detaileros-packages/make.py`.
- The notification, the proposal screen and the payment card are built from the DetailerOS stills in
  `../reel-detaileros/assets/layers` ("Alex's Full Detail, $250.00" is the demo job in those stills).
- The checkout screen blurs the customer address, the hook crop loses the car's plate, and the invoice screen
  starts after the app's "Tap to Pay is not available yet" note has scrolled out of view. No names appear in
  any app shot.
- The end card is drawn here, because the shared end card says "Get started free".

## Sources

- Footage: Tim's 5/1 Content Day (`tim/`, the hood wash).
- App: `storefront.mp4` and `booking.mp4` from the Drive "DetailerOS Ads" folder.
- Voice: ElevenLabs, Chris (`audio/vo/`). Music: ElevenLabs Music. Effects are shared with the other DetailerOS reels.
