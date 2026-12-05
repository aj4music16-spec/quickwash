# QuickWash — "Get your car ready for winter" (reel-winter)

25.000 s · 1080x1920 · 30 fps (750 frames) · Instagram Reel.
Output: `../dist/quickwash-winter-prep.mp4` + cover `../dist/quickwash-winter-prep-cover.jpg`.

Story: Detail before winter ($249) → monthly QuickWash during winter ($99) → book in the app.

## Sections and shots

All cuts are hard cuts on a spoken word (`tools/vo_plan.py` → `tools/cues.json`). Footage is full-frame 9:16 in its
original framing, with no scaling or zoom. HLG sources are tone-mapped to BT.709 (zscale + hable). The grade is
`eq=contrast=1.05:saturation=1.08` (`tools/trim.py`).

| shot | film in–out (s) | frames | file (assets/footage) | source, in point | shows | cue word |
|---|---|---|---|---|---|---|
| h1 | 0.000–1.800 | 0–53 | h1-dirty-door | IMG_2013 0.20 s | grit/dust film caked on the Durango's lower doors | (open) |
| h2 | 1.800–3.367 | 54–100 | h2-blast-door | IMG_2040 292.12 s | first pressure-wash blast across the dirty lower doors | "grit" |
| d1 | 3.367–4.933 | 101–147 | d1-foam-door | IMG_2041 6.12 s | foam cannon on the door | "Before" |
| d2 | 4.933–6.467 | 148–193 | d2-rim-brush | IMG_2040 63.0 s | detail brush inside the rim | "we (deep-clean the rims)" |
| d3 | 6.467–7.833 | 194–234 | d3-carpet-scrub | IMG_2035 45.9 s | drill brush scrubbing the rear floor carpet | "scrub (the mats)" |
| d4 | 7.833–9.300 | 235–278 | d4-hand-wash | IMG_3725 5.00 s | wide: detailer hand-washing the Durango | "and (hand-wash)" |
| p1 | 9.300–11.500 | 279–344 | p1-roof-wipe | IMG_3734 1.20 s | towel wipe on the roof, wet hood (plate H45-VLA tracked + blurred) | "Then" |
| p2 | 11.500–13.700 | 345–410 | p2-gloss-quarter | IMG_2057 0.30 s | clean glossy rear quarter | "spray (wax)" |
| w1 | 13.700–15.500 | 411–464 | w1-door-rinse | IMG_6381 2.40 s | different car (Volvo S60), city lot: lower-door rinse | "Once" |
| w2 | 15.500–17.967 | 465–538 | w2-hand-wash | IMG_6405 3.00 s | Volvo mitt wash | "monthly" |
| w3 | 17.967–20.100 | 539–602 | w3-door-jamb | IMG_6402 11.60 s | Volvo door-jamb rinse | "and (refreshes)" |
| y1 | 20.100–22.500 | 603–674 | y1-clean-reveal | IMG_2063 3.00 s | clean Durango on the rooftop deck, owner at the door (plate blurred) | "Book" |
| y2 | 22.500–25.000 | 675–749 | y2-house | IMG_0012_1_12 1.60 s | Nissan rinsed curbside in front of a customer's house (plate X39-RVK blurred) | "We'll" |

Sections: hook 0–3.367 · detail 3.367–9.3 · protection 9.3–13.7 · winter 13.7–20.1 · payoff 20.1–25.0.
The hook is 0.367 s longer than the brief's 3 s so that "Before" lands on a cut; the winter section takes up the difference.

### Stand-ins

These shots do not literally show what the script says:

- **h1/h2:** dust and grit film, not a white salt streak. The hook uses the "Salt season is coming." variant.
- **d3:** the floor carpet is scrubbed in the car; mats are not pulled out or extracted.
- **p1/p2:** no wax is visible. They show a finishing wipe and a glossy clean panel.
- **w1–w3:** a genuinely different car and location, but summer footage of a full wash, not a winter visit.
- **y2:** a street curb in front of a house, not a driveway, and a third car.

## Graphics

Poppins (bundled) · navy #000099 / #000470 · orange #FF6600.

- **Top labels** sit at y 196–520 over a soft top scrim:
  - hook title;
  - BEFORE WINTER / Detail · $249 chip, with "Standard-size vehicle";
  - "Up to 1 month of paint protection";
  - DURING WINTER / Monthly QuickWash · $99 chip, with "Standard-size vehicle";
  - logo tile and "Book your winter Detail".
- **Captions:**
  - Text: 16 groups of verbatim script words, Poppins SemiBold 50 px, at most 2 lines, bottom edge at y 1290.
  - Placement: centred within x 72–918, over a soft band from y 1020 to 1440.
  - Timing: each group appears on the frame of its first word's onset (`tools/captions.json`).

## Audio (`tools/mix.py` → `assets/audio/mix.m4a`, one `<audio id="mix">`; all videos muted)

- **VO:** ElevenLabs eleven_v3, voice Liam, stability 0.5. The takes used are hook_t2, detail_t1, wax_t1, winter_t1 and cta_t1.
  - Each take is split into phrases at its natural pauses; nothing is time-stretched.
  - Chain: high-pass at 80 Hz, then a gentle compressor.
- **Nat sound:** taken from each shot and levelled per shot.
  - Levels: -16 LUFS from 0:00 to the first word, -27 under the VO, -20.5 in VO pauses.
  - h1 carries the washer blast from IMG_2040 290.32–292.12 s. This J-cut makes the blast the first sound at 0:00.
  - y1 is dipped over 1.30–1.90 s to remove a bystander's remark.
  - y2 uses the rinse sound from IMG_0012_1_13 1.0–3.5 s (the same car and the same rinse), which fades out.
- **Music:** reel-orlando's bed1 (ElevenLabs, 110 BPM), extended by `tools/extend_bed.py` to `bed1_ext.wav`.
  - Ducked to -31 LUFS under the VO and -27 in pauses.
  - The downbeat at 24.19 s rings down to silence at exactly 25.000 s.
- **Master:** gained to -14 LUFS, then a 4x-oversampled alimiter at -2.2 dB.
  - Measured on the render: **-14.2 LUFS integrated, -1.8 dBTP, LRA 3.1.**

## Rebuild

```bash
cd reel-winter
S=<scratchpad with the proxies / tone-mapped windows>   # raw footage is not in the repo
tools/gen-audio.sh vo <1-5> <take>            # only if a VO take must be regenerated (credit budget: 2 per line)
tools/gen-audio.sh stt assets/audio/vo/<take> # Scribe word timings
python3 -I tools/vo_plan.py                   # -> tools/cues.json (cuts from word onsets)
python3 -I tools/trim.py "$S"                 # -> assets/footage/*.mp4 (grade, tone-map, plate blur)
python3 -I tools/mix.py "$S"                  # -> assets/audio/mix.m4a
python3 -I tools/build.py                     # -> index.html, compositions/*.html, tools/captions.json
HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.9.27 check
HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.9.27 render -o ../dist/quickwash-winter-prep.mp4 --quality delivery --max-bitrate 12M
tools/gen-audio.sh stt <render-audio> mp3     # Scribe on the render's audio, then:
python3 -I tools/verify_cues.py ../dist/quickwash-winter-prep.mp4 <render>.words.json
NODE_PATH=$(npm root -g) node tools/cover.cjs # cover: h2 frame @0.5 s + title/logo via Playwright Chromium
```

The `check` command reports 8 `nested_media_start_basis_ambiguous` warnings. These are intended: each `data-start` is
local to its composition.
