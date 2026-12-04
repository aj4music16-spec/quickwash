# DetailerOS — "Detailer #101 pays double."

`dist/detaileros-first-100.mp4` · 19.5 s · 1080×1920 · −14 LUFS

The founding-price announcement: the first 100 detailers onboarded are grandfathered at $50 a month;
everyone after pays $100.

## The hook

Written with the `video-hooks` skill (branch `claude/video-hook-writing-skill-ff5kqz`): ten hooks across ten
angles, then one picked. The top three:

**Payoff:** the first 100 detailers onboarded keep $50/mo while the price goes to $100/mo for everyone else.
**For:** a mobile detailer running the business from DMs, notes and payment apps, weighing up software.
**Assumed:** voiceover on footage, about 20 s; no figure for how many of the 100 spots are taken, so none is shown.

1. **Missing out (posted):** "Detailer number 101 pays double."
   Frame: the detailer turns to the lens mid-job; number tags tick #99, #100, #101.
2. **Promise:** "Lock in $50 a month before it's $100."
   Frame: a padlock snaps shut on a $50 tag.
3. **Peak moment first:** "DetailerOS is going to $100 a month."
   Frame: a $100 price tag slams down, then "unless…".

**Post this one: #1**
- SAY: "Detailer number one-oh-one pays double."
- TEXT: Detailer #101 / pays double.
- SHOW: a face turning to the lens while a car door swings open; #99, #100, #101 land one per third of a second, and a "2X" sticker hits on "double".
- Why: the first three words name the viewer and plant the tension ("why 101?"). One idea, one exact uneven number, true by arithmetic ($100 is double $50), and it leaves two questions open: double what, and how do I avoid it.
- Pay it off: say what the money is for (the app, 2–6 s), give the $50 only at 9 s and the $100 at 11 s, where the loop closes. No intro and no logo before the end card.

**Test against it:** #2 (promise) and #3 (peak moment first).
**Fill in:** how many of the 100 spots are left (a real "N left" would be stronger than no count); what "onboarded"
means and how a detailer claims a spot; whether a free plan still exists (earlier reels end on "Get started free").

## Beats

**0–2 s · Hook**
- SAY: "Detailer number one-oh-one pays double."
- TEXT: Detailer #101 / pays double. · tags #99 #100 #101 · 2X
- SHOW: the detailer opening a car door, turning to camera.

**2–6 s · What it's for**
- SAY: "For the app that runs your whole detailing business."
- TEXT: The app that runs your / whole detailing business. · Packages, Scheduling, Quotes, Payments
- SHOW: four real app screens, one a second, on the brand plate.

**6–10 s · The offer**
- SAY: "The first hundred detailers onboarded get grandfathered at fifty dollars a month."
- TEXT: First 100 detailers / onboarded · Grandfathered · $50/mo
- SHOW: foam cannon across the car; a hundred dots pop in, then turn orange as the price locks.

**10–12 s · The turn**
- SAY: "Everyone after pays a hundred."
- TEXT: Everyone after · #101 #102 #103 … · $50/mo rolls over to $100/mo
- SHOW: foam running down the doors.

**12–14 s · The comparison**
- SAY: "Same app. Half the price."
- TEXT: Same app. / Half the price. · two cards: First 100 $50/mo (picked), Everyone after $100/mo
- SHOW: the finished paint.

**14–16 s · The push**
- SAY: "Be one of the hundred."
- TEXT: Be one of / the 100.
- SHOW: the detailer stands up laughing; the frame freezes on the smile.

**16–19.5 s · End card**
- SAY: "DetailerOS. Claim your spot."
- TEXT: DetailerOS · First 100 detailers · $50/mo · Grandfathered · After that, $100/mo. · Claim your spot · Search Detailer-OS in the App Store

## How it is built

`python3 make.py <footage_dir> <work_dir> ../dist/detaileros-first-100.mp4`

- The bed (`audio/music.mp3`, 120 BPM) has a hit after a short gap every 4 s and one final hit. It starts
  4.03 s in and runs 0.25 % fast, which puts those hits on 2, 6, 10 and 14 s and the final one on 16 s:
  the section changes and the end card.
- Graphics land on the narrator's words: #101 on "one-oh-one", 2X on "double", the lock on "grandfathered",
  $50 on "fifty", the roll to $100 on "hundred", the pick on "half", the button on "claim".
- All type and graphics are one overlay timeline (`overlay_at`) drawn over the whole cut; drawing and segment
  helpers come from `../reel-detaileros-packages/make.py`.
- Footage has no push-ins. The last shot plays at normal speed, then holds its final frame.
- The checkout screen blurs the customer address. The quote screen starts after the app's "Tap to Pay is not
  available yet" note has scrolled out of view. No names appear in any app shot.
- The end card is drawn here (brand plate, logo and the App Store line from `../reel-detaileros/assets/layers`),
  because the shared end card says "Get started free".

## Sources

- Footage: Tim's 5/1 Content Day (`tim/`: door open, foam cannon, foam on the doors, finished side, the laugh).
- App: `storefront.mp4` and `booking.mp4` from the Drive "DetailerOS Ads" folder.
- Voice: ElevenLabs, Chris (`audio/vo/`). Music: ElevenLabs Music. Effects are shared with the other DetailerOS reels.
