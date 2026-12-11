"""Clean derivatives of the client's five app screenshots (1320x2868 PNG) -> assets/app/. The originals stay in the scratchpad
(they show the account holder's name, home address and other private details) and are never copied into the repo.
Usage: python3 -I tools/screens.py <dir with 1-home.png 2-slot.png 3-checkout.png 4-promo.png 5-appstore.png>

Only crops (plus one black cover over a cut-off column on the App Store header); no UI is altered.
- svc-list.png        home screen, the "Select a service" block only (y 1635-2595): no name, QuickBucks, address chips or wash history
- screen-slot.png     Book an Appointment sheet, from y 160 (status bar, time and dynamic island cut off)
- screen-checkout.png checkout before the promo code, from y 160
- screen-promo.png    checkout with NEWUSER50 applied, from y 160
- discount-lines.png  the promo checkout's Discount (-$49.50) + Subtotal $49.50 lines (x 20-1300, y 1990-2150) for the magnified callout
- appstore-header.png App Store listing header (x 30-1075, y 360-1060: icon, title, publisher, Open, ratings, age, category); the partial
                      "Developer" column at the right of the ratings row (x >= 1000, y >= 790) is covered with the page's own black; the status bar, back/share
                      buttons and the preview thumbnails below (one shows a name and an address) are cut off"""
import os, sys
from PIL import Image
src = sys.argv[1]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "app")
CROPS = [("1-home.png", "svc-list.png", (0, 1635, 1320, 2595)),
         ("2-slot.png", "screen-slot.png", (0, 160, 1320, 2868)),
         ("3-checkout.png", "screen-checkout.png", (0, 160, 1320, 2868)),
         ("4-promo.png", "screen-promo.png", (0, 160, 1320, 2868)),
         ("4-promo.png", "discount-lines.png", (20, 1990, 1300, 2150)),
         ("5-appstore.png", "appstore-header.png", (30, 360, 1075, 1060))]
for a, b, box in CROPS:
    im = Image.open(os.path.join(src, a)).convert("RGB")
    assert im.size == (1320, 2868), (a, im.size)
    im = im.crop(box)
    if b == "appstore-header.png":
        im.paste((0, 0, 0), (1000 - box[0], 790 - box[1], im.width, im.height))
    im.save(os.path.join(out, b), optimize=True)
    print(b, box)
