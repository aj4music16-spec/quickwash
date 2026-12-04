# DetailerOS — "How many packages should you offer?"

`dist/detaileros-three-packages.mp4` · 24.8 s · 1080×1920 · −14 LUFS

An advice reel for new detailers that ends on the product: three packages (small, medium, large),
tons of add-ons, and DetailerOS to run packages, add-ons, scheduling, quotes and payment.

| Time | Narrator | On screen |
|---|---|---|
| 0–2.7 s | "New detailer? How many packages should you offer?" | Foam, hand wash, wheels, rinse — four shots on the beat |
| 2.7–4 s | "Not ten." | A ten-row menu (Bronze … Ultimate Plus) scrolls by, stamped **Not 10.** |
| 4–5.3 s | "Three." | **3 packages.** |
| 5.3–7.3 s | "Small. Medium. Large." | One shot each: express wash, wash + interior, full detail |
| 7.3–9 s | "Easy to pick. Easy to price." | The three cards; Medium gets picked |
| 9–12.7 s | "Then give them tons of options, with add-ons." | A ticket grows over the work: $199 → $479 |
| 12.7–14 s | "Same driveway. Bigger ticket." | The detailer, smiling |
| 14–15.3 s | "DetailerOS runs all of it." | Logo |
| 15.3–21.3 s | "Packages. Add-ons. Scheduling. Quotes. Payment." | The real app, one screen per word |
| 21.3–24.8 s | "DetailerOS. Get started free." | End card |

## How it is built

`python3 make.py <footage_dir> <work_dir> ../dist/detaileros-three-packages.mp4`

- Every cut sits on the music's half-beat grid (90 BPM = 10 frames per half beat). The track's last hit is the end card.
- All type over footage is one overlay timeline (`overlay_at`), so the ticket persists across cuts.
- The narrator's list lines ("Small. Medium. Large." and "Packages. Add-ons. …") are single takes cut into
  words (`audio/vo/`), so each word lands on its own cut.
- The ticket's add-on names and prices are the ones in the storefront recording (Engine Bay +$50, and so on).
  The $199 "Medium" is that storefront's Mini Detail price. The ten-row menu is invented for the gag.
- The checkout shot blurs the customer address (`ADDR_BLUR`). No names appear in any app shot.

## Sources

- Footage: Tim's 5/1 Content Day (wash, interior, finished car, detailer in the van) and the Jersey City
  Durango shoot (carpet and leather close-ups).
- App: `storefront.mp4` and `booking.mp4` from the Drive "DetailerOS Ads" folder (the JP Auto Detailing demo storefront).
- Voice: ElevenLabs, Chris. Music: ElevenLabs Music (`audio/music.mp3`). Effects, plate, logo and end card
  are shared with the other DetailerOS reels.
