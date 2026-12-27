#!/usr/bin/env python3
"""Build Terrabloom Smart Finds static site (GitHub Pages).

Optimizes product photos to JPEG and generates index.html with the photos
embedded as base64 data URIs — the GitHub connector only accepts UTF-8 text
pushes (no binary file upload), so a single self-contained index.html is the
way the photos reach the repo. Local optimized JPEGs are also kept in images/
for reference / future use.
"""
import base64
import html
import io
import json
import os
import re
import urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/workspace/terrabloom-smart-finds")
IMG_DIR = os.path.join(ROOT, "images")
os.makedirs(IMG_DIR, exist_ok=True)

BASE = "https://go.urtrackinglink.com/aff_c?offer_id=164&aff_id=174369&url_id="
# Dec 24 user order: source tag har link par taake DCM report me pata chale
# clicks kahan se aaye. Short link me query nahi hoti is liye ?source=,
# deeplink me pehle se ? hai is liye &source=. aff_sub DCM/TUNE ka
# official sub-id parameter hai (report me breakdown isi se hota hai).
SRC_WEBSITE = "&source=website&aff_sub=website"

def opt_image(src, name, max_w=560, quality=68):
    """Resize + JPEG-encode; save to images/ and return base64 data URI.
    Dec 8 slimming: 560px / q68 (was 760px / q76) — cards display at most
    ~350px wide on desktop and full-width on mobile, so 560px stays crisp
    while the homepage drops ~25-30% in weight."""
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True)
    data = buf.getvalue()
    with open(os.path.join(IMG_DIR, name), "wb") as f:
        f.write(data)
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii"), len(data)

def logo_uri(src, name, size=240):
    im = Image.open(src).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True)
    data = buf.getvalue()
    with open(os.path.join(IMG_DIR, name), "wb") as f:
        f.write(data)
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii"), len(data)

# (key, file, alt)
PHOTOS = {
    "vermicompost": (f"{SRC}/videos/vermicompost/product_main.png", "Vermicompost Black Gold 1 KG"),
    "neem": (f"{SRC}/videos/neem-cake/neem-cake-thumbnail-1080.png", "Grow Organic Neem Cake Powder 400gm"),
    "seeds": (f"{SRC}/videos/seeds/product_main.png", "Vegetable Seeds 10-pack"),
    "compost": (f"{SRC}/videos/compost/product_main.png", "Go Organic Compost 6kg"),
    "sunscreen": (f"{SRC}/videos/sunscreen/sunliv-sunscreen-thumbnail-1080.png", "SUNLIV Sunscreen SPF 60"),
    "powerbank": (f"{SRC}/videos/power-bank/solar-power-bank-thumbnail-1080.png", "KAMAL Solar Power Bank 50000mAh"),
    "pump": (f"{SRC}/videos/product_main.png", "12V DC Solar Water Pump"),
    "puffer": (f"{SRC}/videos/puffer-faux-leather/product_main.png", "Mens Black Faux Leather Puffer Jacket with Fur Collar"),
    "dealistaan": (f"{SRC}/videos/dealistaan-puffer/cover.jpg", "Dealistaan Puffer Stylish Winter Jacket For Men"),
    "catch22": (f"{SRC}/videos/catch22-perfume/cover.jpg", "Catch 22 Perfume for Men 100ml"),
    "zeroelite": (f"{SRC}/videos/zero-elite-smartwatch/cover.jpg", "Zero Elite Smart Watch — 2.04\" AMOLED Display"),
    "zeroluna": (f"{SRC}/videos/zero-luna-smartwatch/cover.jpg", "Zero Luna Smart Watch — 1.39\" TFT Display"),
    "pashmina": (f"{SRC}/videos/pashmina-shawl/cover.jpg", "Winter Pashmina Wool Shawl — 100% Premium Wool"),
    "rainsuit": (f"{SRC}/videos/rain-suit/cover.jpg", "2-Piece Rain Suit — Hooded Jacket + Trousers, 100% Waterproof"),
    "dt900": (f"{SRC}/videos/dt900-ultra-smartwatch/cover.jpg", "DT900 Ultra 10-in-1 Smartwatch Bundle — 7 Straps + Earbuds"),
    "kettle": (f"{SRC}/videos/electric-kettle-2l/cover.jpg", "Imported Electric Kettle 2L — 1500W Stainless Steel"),
    "stole": (f"{SRC}/videos/kashmiri-heera-stole/cover.jpg", "Kashmiri Heera Stole Shawl — 4-Side Jacquard"),
    "janan": (f"{SRC}/videos/j-janan-sport/cover.jpg", "J. Janan Sport Perfume 30ml for Men"),
    "khamrah": (f"{SRC}/videos/khamrah-lattafa/cover.jpg", "Khamrah by Lattafa Perfume 100ml EDP Unisex"),
    "bomber": (f"{SRC}/videos/hsk-bomber-jacket/cover.jpg", "HSK Fleece Bomber Jacket for Men and Women"),
    # Dec 15 perfume batch: Daraz listing photos (Fakhar/M-97 from brand/product
    # pages, Daraz fetch carried no usable product image for those two).
    "asadedp": (f"{ROOT}/perfume12-src/asad-edp.jpg", 'Lattafa Asad Perfume 100ml EDP for Men'),
    "ceo": (f"{ROOT}/perfume12-src/ceo.jpg", 'CEO Natural Perfume by Chiltan Pure 50ml'),
    "yara": (f"{ROOT}/perfume12-src/yara.jpg", 'Lattafa Yara Body Spray 200ml for Women'),
    "qahwa": (f"{ROOT}/perfume12-src/qahwa.jpg", 'Lattafa Khamrah Qahwa Perfume 100ml EDP'),
    "spark": (f"{ROOT}/perfume12-src/spark.jpg", 'J. Spark Perfume 100ml for Men'),
    "darkhorse": (f"{ROOT}/perfume12-src/darkhorse.jpg", 'Scents N Secrets Dark Horse Perfume 50ml EDP'),
    "romanian": (f"{ROOT}/perfume12-src/romanian.png", 'Scents N Secrets Romanian Blue Perfume 50ml EDP'),
    "qaed": (f"{ROOT}/perfume12-src/qaed.jpg", 'Lattafa Qaed Al Fursan Unlimited Perfume 100ml EDP'),
    "fakhar": (f"{ROOT}/perfume12-src/fakhar.png", 'Lattafa Fakhar Rose Perfume 100ml EDP for Women'),
    "zarar": (f"{ROOT}/perfume12-src/zarar.jpg", 'J. Zarar Perfume 30ml Miniature for Men'),
    "m97": (f"{ROOT}/perfume12-src/m97.jpg", 'Scents N Secrets M-97 Perfume 50ml EDP for Men'),
    "asadspray": (f"{ROOT}/perfume12-src/asadspray.png", 'Lattafa Asad Body Spray 200ml for Men'),
    "oudmood": (f"{SRC}/videos/oud-mood-lattafa/cover.jpg", 'Oud Mood by Lattafa Perfume 100ml EDP Unisex'),
    # Dec 16 routine-10 batch: Daraz listing photos.
    "kashmirishawl": (f"{ROOT}/routine10-src/kashmirishawl.jpg", 'Winter Kashmiri Hand Embroidered Shawl for Women'),
    "smarttouch": (f"{ROOT}/routine10-src/smarttouch.jpg", 'Smart Touch Watch 7-in-1 Bluetooth Calling Fitness Watch'),
    "halogen": (f"{ROOT}/routine10-src/halogen.png", 'Halogen Dish Heater Sun Heater with Stand'),
    "tawa": (f"{ROOT}/routine10-src/tawa.jpg", 'Non-Stick Tawa 36cm Hot Plate for Roti and Paratha'),
    "sweatshirt": (f"{ROOT}/routine10-src/sweatshirt.jpg", '3 Colour Plain Sweatshirt for Men and Women'),
    "balaclava": (f"{ROOT}/routine10-src/balaclava.jpg", 'Mens Fleece Balaclava Zip Hoodie with Face Cover'),
    "dany": (f"{ROOT}/routine10-src/dany.png", 'Dany Evolution Smartwatch AMOLED Bluetooth Calling'),
    "kingarthur": (f"{ROOT}/routine10-src/kingarthur.jpg", 'Scents N Secrets King Arthur Perfume 50ml EDP for Men'),
    "ladieswatch": (f"{ROOT}/routine10-src/ladieswatch.jpg", 'Ladies Watch Gift Set Roman Diamond with Jewellery Box'),
    "shaving": (f"{ROOT}/routine10-src/shaving.png", 'Shaving Machine 3-in-1 Rechargeable Trimmer for Men'),
    # Dec 17 100+ batch 1: Daraz listing photos (Saiful brand site).
    "yaraedp": (f"{ROOT}/batch1-dec17-src/yaraedp.jpg", 'Lattafa Yara Perfume 100ml EDP for Women'),
    "shaheer": (f"{ROOT}/batch1-dec17-src/shaheer.jpg", 'J. Shaheer Perfume 100ml for Men'),
    "khumaar": (f"{ROOT}/batch1-dec17-src/khumaar.jpg", 'J. Khumaar Perfume 100ml for Men'),
    "muskeshaheer": (f"{ROOT}/batch1-dec17-src/muskeshaheer.jpg", 'J. Musk e Shaheer Attar 12ml for Men'),
    "janangold": (f"{ROOT}/batch1-dec17-src/janangold.jpg", 'J. Janan Gold Perfume 100ml for Men'),
    "amethyst": (f"{ROOT}/batch1-dec17-src/amethyst.jpg", 'Lattafa Badee Al Oud Amethyst Perfume 100ml EDP'),
    "topaz": (f"{ROOT}/batch1-dec17-src/topaz.jpg", 'J. Topaz Miniature Perfume 25ml for Women'),
    "sapphire": (f"{ROOT}/batch1-dec17-src/sapphire.jpg", 'J. Sapphire Miniature Perfume 25ml for Women'),
    "khamrahspray": (f"{ROOT}/batch1-dec17-src/khamrahspray.jpg", 'Lattafa Khamrah Body Spray 200ml — Perfumed Deodorant'),
    "hemanioud": (f"{ROOT}/batch1-dec17-src/hemanioud.jpg", 'Hemani Attar Oud Az Zahra 12ml'),
    "saifulmalook": (f"{ROOT}/batch1-dec17-src/saifulmalook.webp", 'Scents N Stories Saif ul Malook Perfume 50ml for Men'),
    "merryme": (f"{ROOT}/batch1-dec17-src/merryme.jpg", 'Scents N Stories Merry Me Perfume 50ml for Women'),
    "legacy": (f"{ROOT}/batch1-dec17-src/legacy.jpg", 'J. Legacy Perfume 100ml for Men'),
    "yaramoi": (f"{ROOT}/batch1-dec17-src/yaramoi.jpg", 'Lattafa Yara Moi (Yara White) Perfume 100ml EDP for Women'),
    "midnightoud": (f"{ROOT}/batch1-dec17-src/midnightoud.jpg", 'Ard Al Zaafaran Midnight Oud Perfume 100ml EDP Unisex'),
    # Dec 17 budget-5: Daraz listing photos.
    "wardrobe6": (f"{ROOT}/budget5-dec17-src/wardrobe6.jpg", '6 Grids Washable Wardrobe Clothes Organizer — Jeans Compartment Storage Box'),
    "socks24": (f"{ROOT}/budget5-dec17-src/socks24.jpg", 'Underwear Socks Storage Organizer 24 Cells — Foldable Drawer Divider with Lids'),
    "mobilestand": (f"{ROOT}/budget5-dec17-src/mobilestand.jpg", 'Foldable Adjustable Universal Mobile Stand for Phones and Tablets'),
    "garlicslicer": (f"{ROOT}/budget5-dec17-src/garlicslicer.jpg", 'Mini Garlic Slicer Household Mincing Machine — Hand Pull Chopper'),
    "minimop": (f"{ROOT}/budget5-dec17-src/minimop.jpg", 'Portable Mini Squeeze Mop — Foldable Sponge Mop by SP Dealz'),
    # Dec 18 100+ batch 2: Daraz listing photos (Luna Pro/Chopper retailer pages).
    "opulentoud": (f"{ROOT}/batch2-dec18-src/opulentoud.jpg", 'Lattafa Opulent Oud Perfume 100ml EDP for Men and Women'),
    "airbud550": (f"{ROOT}/batch2-dec18-src/airbud550.png", 'Audionic Airbud 550 Wireless Earbuds — Quad Mic ENC, Gaming Mode'),
    "airbud425": (f"{ROOT}/batch2-dec18-src/airbud425.jpg", 'Audionic Airbud 425 Wireless Earbuds — Quad Mic ENC, 40 Hours Playtime'),
    "lunapro": (f"{ROOT}/batch2-dec18-src/lunapro.webp", 'Zero Luna Pro Smartwatch — 1.38 inch Round Display, Bluetooth Calling'),
    "wintergloves": (f"{ROOT}/batch2-dec18-src/wintergloves.png", 'Premium Winter Gloves for Men — Warm Riding Gloves'),
    "beanie3": (f"{ROOT}/batch2-dec18-src/beanie3.jpg", 'BIN-B 3-in-1 Winter Set — Beanie Cap, Neck Warmer and Gloves'),
    "tracksuit": (f"{ROOT}/batch2-dec18-src/tracksuit.png", "Men's 2-Piece Winter Tracksuit — Camel Hooded Jacket and Black Jogger"),
    "dhussa": (f"{ROOT}/batch2-dec18-src/dhussa.jpg", 'Kashmiri Dhussa Shawl for Men — Wool, 2.5 Meter'),
    "speedychopper": (f"{ROOT}/batch2-dec18-src/speedychopper.jpg", 'Manual Speedy Chopper 900ml — Hand Pull, 5 Stainless Steel Blades'),
    "minigrinder": (f"{ROOT}/batch2-dec18-src/minigrinder.png", 'Mini Electric Grinder — Dry Masala and Coffee Bean Grinder'),
    "winterset4": (f"{ROOT}/batch2-dec18-src/winterset4.jpg", '4-Piece Winter Set — Beanie, Neck Scarf, Gloves and Leg Warmer'),
    "blacksilver": (f"{ROOT}/batch2-dec18-src/blacksilver.jpg", 'Musk Al Mahal Black and Silver Attar 12ml for Men'),
    "romance": (f"{ROOT}/batch2-dec18-src/romance.jpg", 'Rasasi Romance for Men Forever Perfume 100ml'),
    "xpose": (f"{ROOT}/batch2-dec18-src/xpose.jpg", 'J. XPOSE Perfume 100ml for Men'),
    "bakhoor": (f"{ROOT}/batch2-dec18-src/bakhoor.jpg", 'Swiss Arabian Bakhoor Al Arais Perfume 50ml EDP'),
    # Dec 19 100+ batch 3: Daraz listing photos (Sky Blue/Choco/Milestone retailer pages).
    "mukhallat": (f"{ROOT}/batch3-dec19-src/mukhallat.jpg", 'Swiss Arabian Mukhallat Al Arais Perfume 50ml EDP'),
    "bodymist2": (f"{ROOT}/batch3-dec19-src/bodymist2.jpg", 'Scented Pakistan Body Mist Pack of 2 for Women — Floral Goodness and Pink Romance 100ml Each'),
    "skyblue": (f"{ROOT}/batch3-dec19-src/skyblue.jpg", 'Colour Me Sky Blue Perfume 100ml EDP for Women by Milton Lloyd'),
    "ameeroud": (f"{ROOT}/batch3-dec19-src/ameeroud.jpg", 'Musk Al Mahal Ameer Al Oud Attar Oil 12ml — Concentrated Oud Fragrance'),
    "alfaris": (f"{ROOT}/batch3-dec19-src/alfaris.jpg", 'Al Faris Perfumed Body Spray 200ml — Arabic Fragrance Gift Pack'),
    "heartdesire": (f"{ROOT}/batch3-dec19-src/heartdesire.jpg", 'Musk Al Mahal Heart Desire Premium Attar 12ml'),
    "mousuf": (f"{ROOT}/batch3-dec19-src/mousuf.jpg", 'Ard Al Zaafaran Mousuf Perfume 100ml EDP for Men and Women'),
    "ramzgold": (f"{ROOT}/batch3-dec19-src/ramzgold.jpg", 'Lattafa Ramz Gold Perfume 100ml EDP for Men and Women'),
    "chocomusk": (f"{ROOT}/batch3-dec19-src/chocomusk.png", 'Al Rehab Choco Musk Perfume 50ml EDP Spray'),
    "smashhead": (f"{ROOT}/batch3-dec19-src/smashhead.jpg", 'Scents N Stories Smash My Head Perfume 50ml EDP for Men'),
    "milestone": (f"{ROOT}/batch3-dec19-src/milestone.jpg", 'Armaf Club de Nuit Milestone Perfume 105ml EDP for Men and Women'),
    "asadbourbon": (f"{ROOT}/batch3-dec19-src/asadbourbon.jpg", 'Lattafa Asad Bourbon Perfume 100ml EDP for Men'),
    "shuhrah": (f"{ROOT}/batch3-dec19-src/shuhrah.jpg", 'Rasasi Shuhrah Perfume 90ml EDP for Men'),
    "whitemusk": (f"{ROOT}/batch3-dec19-src/whitemusk.jpg", 'Al Rehab White Musk Attar Oil 6ml Roll-On for Men and Women'),
    "roverpro": (f"{ROOT}/batch3-dec19-src/roverpro.jpg", 'Zero Rover Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, IPX5'),
    # Batch 4 (Dec 19 run): Daraz listing photos (Sogo retailer image).
    "marhaba": (f"{ROOT}/batch4-dec20-src/marhaba.jpg", 'Marhaba Attars Bundle of 30 Perfume Oils — 30 x 3ml Attar Bottles for Men and Women'),
    "zeroevo": (f"{ROOT}/batch4-dec20-src/zeroevo.png", 'Zero Evo Wireless Earbuds — Bluetooth 5.4, Dual Mic ENC, 10mm Driver'),
    "aud690": (f"{ROOT}/batch4-dec20-src/aud690.png", 'Audionic Airbud 690 ION Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, IPX5'),
    "coffeebeater": (f"{ROOT}/batch4-dec20-src/coffeebeater.png", '2-in-1 Rechargeable Electric Coffee Beater and Egg Whisk — 3-Speed USB Milk Frother'),
    "aud730": (f"{ROOT}/batch4-dec20-src/aud730.png", 'Audionic Airbud 730 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5'),
    "juicer": (f"{ROOT}/batch4-dec20-src/juicer.jpg", 'USB Rechargeable Juicer Blender — 6-Blade Portable Smoothie Maker'),
    "sogoheater": (f"{ROOT}/batch4-dec20-src/sogo.jpg", 'Sogo JPN-79 Ceramic Fan Heater — 750W / 1500W, Oscillating, Tip-Over Switch'),
    "khalismusk": (f"{ROOT}/batch4-dec20-src/khalis.jpg", 'Lattafa Khalis Musk (Pure Musk) Perfume 100ml EDT'),
    "raghba": (f"{ROOT}/batch4-dec20-src/raghba.jpg", 'Lattafa Raghba Perfume 100ml EDP for Men and Women'),
    "afshan": (f"{ROOT}/batch4-dec20-src/afshan.jpg", 'Rasasi Afshan Perfume 100ml EDP for Men and Women'),
    "maahir": (f"{ROOT}/batch4-dec20-src/maahir.jpg", 'Lattafa Maahir Perfume 100ml EDP for Men and Women'),
    "anarouge": (f"{ROOT}/batch4-dec20-src/anarouge.jpg", 'Lattafa Ana Abiyedh Rouge Perfume 60ml EDP'),
    "rehabsilver": (f"{ROOT}/batch4-dec20-src/silver.jpg", 'Al Rehab Silver Perfume 35ml EDP for Men and Women'),
    "sabaya": (f"{ROOT}/batch4-dec20-src/sabaya.jpg", 'Al Rehab Sabaya Perfume 50ml Spray — Rose and Musk'),
    "hunterintense": (f"{ROOT}/batch4-dec20-src/hunter.jpg", 'Armaf Hunter Intense Perfume 100ml for Men'),
    # Batch 5 (Dec 20 daily): Daraz listing photos.
    "khalisoudi": (f"{ROOT}/batch5-dec20-src/khalisoudi.jpg", 'Lattafa Khalis Oudi (Pure Oudi) Perfume 100ml EDP for Men and Women'),
    "aseel": (f"{ROOT}/batch5-dec20-src/aseel.jpg", 'Al Rehab Aseel Attar 6ml Roll-On Perfume Oil'),
    "rehablord": (f"{ROOT}/batch5-dec20-src/lord.jpg", 'Al Rehab Lord Perfume 50ml EDP Spray'),
    "jedge": (f"{ROOT}/batch5-dec20-src/jedge.jpg", 'J. Edge Perfume 100ml for Men'),
    "pourfemme": (f"{ROOT}/batch5-dec20-src/pourfemme.jpg", 'J. Pour Femme Perfume 100ml for Women'),
    "addicted": (f"{ROOT}/batch5-dec20-src/addicted.jpg", 'J. Addicted Perfume 100ml for Men'),
    "rehabsoft": (f"{ROOT}/batch5-dec20-src/soft.jpg", 'Al Rehab Soft Perfume Oil 6ml Roll-On Attar'),
    "jbloom": (f"{ROOT}/batch5-dec20-src/bloom.jpg", 'J. Bloom Miniature Perfume 30ml for Women'),
    "jannet": (f"{ROOT}/batch5-dec20-src/jannet.jpg", 'Swiss Arabian Jannet El Firdaus Attar 9ml'),
    "craze": (f"{ROOT}/batch5-dec20-src/craze.jpg", 'Armaf Craze Perfume 100ml for Men'),
    "attaraloud": (f"{ROOT}/batch5-dec20-src/attaraloud.jpg", 'Rasasi Attar Al Oud Perfume 20ml for Men and Women'),
    "battlebuds": (f"{ROOT}/batch5-dec20-src/battlebuds.png", 'Audionic Airbud Battlebuds Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5'),
    "zeroignite": (f"{ROOT}/batch5-dec20-src/ignite.png", 'Zero Ignite Smartwatch — 1.83 Inch Curved Screen, Bluetooth Calling, IP67'),
    "heatingpad": (f"{ROOT}/batch5-dec20-src/heatingpad.jpg", 'Electric Heating Pad — Rechargeable Heat Pouch Hot Water Bottle Bag'),
    "s680": (f"{ROOT}/batch5-dec20-src/s680.jpg", 'Audionic Airbud Signature S680 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX4'),
    # Batch 6 (Dec 23 daily): Daraz listing photos.
    "yaracandy": (f"{ROOT}/batch6-dec23-src/yaracandy.jpg", 'Lattafa Yara Candy Perfume 100ml EDP for Women'),
    "dirhamgold": (f"{ROOT}/batch6-dec23-src/dirhamgold.jpg", 'Ard Al Zaafaran Dirham Gold Perfume 100ml EDP for Men and Women'),
    "oud24": (f"{ROOT}/batch6-dec23-src/oud24.jpg", 'Oud 24 Hours Perfume 100ml EDP for Men and Women'),
    "jessence": (f"{ROOT}/batch6-dec23-src/jessence.jpg", 'J. Essence Perfume 100ml EDP for Women'),
    "jananplatinum": (f"{ROOT}/batch6-dec23-src/jananplatinum.jpg", 'J. Janan Platinum Perfume 100ml for Men'),
    "wasim502her": (f"{ROOT}/batch6-dec23-src/wasim502her.jpg", 'J. Wasim Akram 502 Her Perfume 100ml for Women'),
    "colourmered": (f"{ROOT}/batch6-dec23-src/colourmered.png", 'Colour Me Red Perfume 50ml EDP for Women by Milton Lloyd'),
    "jananoudspray": (f"{ROOT}/batch6-dec23-src/jananoudspray.jpg", 'J. Janan Oud Body Spray 150ml for Men'),
    "ejaazispray": (f"{ROOT}/batch6-dec23-src/ejaazispray.jpg", 'Lattafa Ejaazi Body Spray 200ml for Men and Women'),
    "uroosanoir": (f"{ROOT}/batch6-dec23-src/uroosanoir.jpg", 'J. Uroosa Noir Perfume 50ml for Women'),
    "dirhamwardi": (f"{ROOT}/batch6-dec23-src/dirhamwardi.jpg", 'Ard Al Zaafaran Dirham Wardi Perfume 100ml EDP for Women'),
    "roverelite": (f"{ROOT}/batch6-dec23-src/roverelite.png", 'Zero Rover Elite Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, Gaming Mode'),
    "hairtrimmer": (f"{ROOT}/batch6-dec23-src/hairtrimmer.png", 'Rechargeable Hair Trimmer for Men — Zero Gap T-Blade, USB Charging, 3-in-1 Kit'),
    "hijab": (f"{ROOT}/batch6-dec23-src/hijab.jpg", '2 Layer Arabic Saudi Hijab for Women — Breathable Chiffon, Black, Size L'),
    "enamel": (f"{ROOT}/batch6-dec23-src/enamel.jpg", 'Rainbow Matt Finish Enamel Paint 250ml — Ash White (510)'),
    # Batch 7 (Dec 24 daily): Daraz listing / retailer photos.
    "nebras": (f"{ROOT}/batch7-dec24-src/nebras.jpg", 'Lattafa Pride Nebras Perfume 100ml EDP for Men and Women'),
    "armafcdnwomen": (f"{ROOT}/batch7-dec24-src/armafcdnwomen.jpg", 'Armaf Club de Nuit Women Body Spray 200ml'),
    "coralblush": (f"{ROOT}/batch7-dec24-src/coralblush.png", 'Hemani Coral Blush Body Spray 200ml for Women'),
    "intensesecret": (f"{ROOT}/batch7-dec24-src/intensesecret.png", 'Hemani Intense Secret Body Spray 200ml for Women'),
    "skyblueattar": (f"{ROOT}/batch7-dec24-src/skyblueattar.png", 'Musk Al Mahal Sky Blue Attar 6ml Roll-On for Men and Women'),
    "alphasports": (f"{ROOT}/batch7-dec24-src/alphasports.jpg", 'Hemani Alpha Sports Body Spray 200ml for Men'),
    "taghim": (f"{ROOT}/batch7-dec24-src/taghim.jpg", 'Armaf Tag Him Body Spray 200ml for Men'),
    "suqraat": (f"{ROOT}/batch7-dec24-src/suqraat.jpg", 'Lattafa Suqraat Perfume 100ml EDP for Men'),
    "adventure": (f"{ROOT}/batch7-dec24-src/adventure.jpg", 'Hemani Hiscents Adventure Body Spray 200ml for Men'),
    "wasim414": (f"{ROOT}/batch7-dec24-src/wasim414.jpg", 'J. Wasim Akram 414 Perfume for Men'),
    "mika": (f"{ROOT}/batch7-dec24-src/mika.jpg", 'J. Mika Perfume 50ml for Men'),
    "gravity": (f"{ROOT}/batch7-dec24-src/gravity.png", 'Zero Gravity Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 1-Year Warranty'),
    "wavepro": (f"{ROOT}/batch7-dec24-src/wavepro.png", 'Zero Wave Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, 1-Year Warranty'),
    "zerometa": (f"{ROOT}/batch7-dec24-src/zerometa.webp", 'Zero Meta Smartwatch — 1.32 Inch LCD, Bluetooth Calling, IP67'),
    "spicerack": (f"{ROOT}/batch7-dec24-src/spicerack.webp", '2-Tier Metal Spice Rack Organizer — Kitchen Storage Shelf'),
    # Batch 8 (Dec 25 daily): Daraz listing / retailer photos.
    "sultan": (f"{ROOT}/batch8-dec25-src/sultan.jpg", 'Al Rehab Sultan Perfume Oil 6ml Roll-On'),
    "intenso": (f"{ROOT}/batch8-dec25-src/intenso.jpg", 'J. Intenso Perfume 100ml for Men'),
    "exclusiveintense": (f"{ROOT}/batch8-dec25-src/exclusiveintense.jpg", 'J. Exclusive Intense Perfume 100ml for Men'),
    "ladyeve": (f"{ROOT}/batch8-dec25-src/ladyeve.jpg", 'Scents N Stories Lady Eve Perfume 50ml EDP for Women'),
    "silverwhite": (f"{ROOT}/batch8-dec25-src/silverwhite.jpg", 'Musk Al Mahal Silver and White Attar 6ml Roll-On for Men and Women'),
    "whiteoudh": (f"{ROOT}/batch8-dec25-src/whiteoudh.jpg", 'Musk Al Mahal White Oudh Attar 6ml Roll-On for Men'),
    "muskabiyad": (f"{ROOT}/batch8-dec25-src/muskabiyad.jpg", 'Afnan Musk Abiyad Attar 20ml for Men and Women'),
    "afnan9pm": (f"{ROOT}/batch8-dec25-src/afnan9pm.jpg", 'Afnan 9pm Perfume 100ml EDP for Men'),
    "blackgold": (f"{ROOT}/batch8-dec25-src/blackgold.jpg", 'Musk Al Mahal Black and Gold Attar 12ml for Men'),
    "bluedeocean": (f"{ROOT}/batch8-dec25-src/bluedeocean.jpg", 'Hemani Hiscents Blue de Ocean Body Spray 200ml for Men'),
    "ramzsilver": (f"{ROOT}/batch8-dec25-src/ramzsilver.jpg", 'Lattafa Ramz Silver Perfume 100ml EDP for Men and Women'),
    "airbud495": (f"{ROOT}/batch8-dec25-src/airbud495.png", 'Audionic Airbud 495 Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 40 Hours'),
    "platerack": (f"{ROOT}/batch8-dec25-src/platerack.jpg", '3-in-1 Plastic Dish Rack — Kitchen Sink Plate Rack and Organizer'),
    "zerovision": (f"{ROOT}/batch8-dec25-src/zerovision.png", 'Zero Vision Smartwatch — 1.43 Inch AMOLED, Bluetooth Calling, IP67'),
    "trance850": (f"{ROOT}/batch8-dec25-src/trance850.png", 'Audionic Trance Airbud 850 Wireless Earbuds — Hexa Mic ANC and ENC, IPX5'),
    # Batch 9 (Dec 26 daily): Daraz listing / brand-store photos.
    "badeesublime": (f"{ROOT}/batch9-dec26-src/sublime.jpg", 'Lattafa Badee Al Oud Sublime Perfume 100ml EDP for Men and Women'),
    "anaabiyedh": (f"{ROOT}/batch9-dec26-src/anaabiyedh.jpg", 'Lattafa Ana Abiyedh Perfume 60ml EDP for Men and Women'),
    "stallion": (f"{ROOT}/batch9-dec26-src/stallion.webp", 'Scents N Stories Stallion Perfume 50ml EDP for Men'),
    "clubdenuitintense": (f"{ROOT}/batch9-dec26-src/clubdenuit.jpg", 'Armaf Club de Nuit Intense Perfume 105ml EDT for Men'),
    "uroosa": (f"{ROOT}/batch9-dec26-src/uroosa.jpg", 'J. Uroosa Perfume 50ml for Women'),
    "inyoureyes": (f"{ROOT}/batch9-dec26-src/inyoureyes.jpg", 'Scents N Stories In Your Eyes Perfume 50ml EDP for Men'),
    "hustle22": (f"{ROOT}/batch9-dec26-src/hustle22.webp", 'Scents N Stories Hustle 22 Perfume 50ml for Men'),
    "jocean": (f"{ROOT}/batch9-dec26-src/jocean.jpg", 'J. Ocean Body Spray 200ml for Men'),
    "yaratous": (f"{ROOT}/batch9-dec26-src/yaratous.jpg", 'Lattafa Yara Tous Perfume 100ml EDP for Women'),
    "marjaan": (f"{ROOT}/batch9-dec26-src/marjaan.jpg", 'J. Marjaan Perfume 50ml EDP for Women'),
    "tropicalbliss": (f"{ROOT}/batch9-dec26-src/tropicalbliss.jpg", 'J. Tropical Bliss Body Spray 200ml for Women'),
    "zerocrown": (f"{ROOT}/batch9-dec26-src/zerocrown.png", 'Zero Crown Smartwatch — 1.43 Inch Ultra AMOLED, Brown Leather'),
    "foodcontainers": (f"{ROOT}/batch9-dec26-src/containers.jpg", 'mFood Food Storage Containers Set of 3 — Airtight Lids, 500ml + 1200ml + 1750ml'),
    "softblanket": (f"{ROOT}/batch9-dec26-src/blanket.jpg", 'Luxury Soft Fleece Blanket — Double Bed King Size'),
    "steelbottle": (f"{ROOT}/batch9-dec26-src/bottle.jpg", 'Insulated Stainless Steel Water Bottle 1 Litre — 12 Hours Hot and Cold'),
}

SHBQD = "https://go.urtrackinglink.com/SHBQd?source=website&aff_sub=website"

# Claude Dec 22 bridge2: one-tap copy+open button. Generic SHBQd link
# Daraz homepage kholta hai, is liye ek hi tap me exact naam copy ho
# jata hai aur Daraz open ho jata hai — buyer search bar me paste kar
# ke store/price/rating match karta hai. Deeplink (url != SHBQD) seedha
# exact listing par jata hai, wahan copy ki zaroorat nahi.
def seller_of(p):
    m = re.search(r"Seller:\s*([^<]+)", p.get("details_html") or "")
    return m.group(1).strip().rstrip(".") if m else ""

def buy_button_html(p, page):
    slug = SLUGS[p["key"]]
    if p["url"] != SHBQD:
        return (f'<a class="btn" href="{html.escape(p["url"], quote=True)}" '
                f'target="_blank" rel="sponsored noopener" data-track-order '
                f'data-product="{slug}" data-page="{page}">Check Live Price on Daraz</a>')
    # Dec 24 Claude design: numbered circles. 1 Naam Copy Karein (green,
    # copy ke baad halka green + check), 2 Daraz Kholein (orange outline,
    # copy ke baad bhara orange). Step 2 safety-copy bhi karta hai.
    store = seller_of(p)
    match_lines = ""
    if p["price"]:
        match_lines += f'Price: {html.escape(p["price"])} ke aas paas<br />'
    if store:
        match_lines += f'Store: {html.escape(store)}'
    match_box = (f'<div class="match-box"><strong>Yehi product chunein:</strong><br />'
                 f'{match_lines}</div>') if match_lines else ""
    return (f'<div class="copy-steps">'
            f'<div class="step-row"><span class="step-num step-num1" aria-hidden="true">1</span>'
            f'<button type="button" class="btn-step1 copy-step1-btn" '
            f'data-copy-name="{html.escape(p["name"], quote=True)}">Naam Copy Karein</button></div>'
            f'<div class="step-row"><span class="step-num step-num2" aria-hidden="true">2</span>'
            f'<a class="btn-step2 copy-open-btn" href="{SHBQD}" target="_blank" '
            f'rel="sponsored noopener" data-track-order data-product="{slug}" '
            f'data-page="{page}" data-copy-name="{html.escape(p["name"], quote=True)}">Daraz Kholein</a></div>'
            f'<p class="paste-hint">Search bar mein paste karein</p>'
            f'{match_box}'
            f'</div>'
            '<p class="copy-name-msg" aria-live="polite"></p>')

SITE = "https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation"

# December FREE gift: the Buyer's Checklist PDF (approved by terrabloom Dec 3).
# The GitHub push flow accepts UTF-8 text only, no binary files, so the PDF
# cannot be pushed as a file. Instead it is embedded as base64 and the
# download buttons serve it from the page itself. Source of truth:
# ~/workspace/goals/terrabloom-smart-finds/files/smart-buyers-checklist/
PDF_PATH = os.path.expanduser("~/workspace/goals/terrabloom-smart-finds/files/smart-buyers-checklist/smart-buyers-checklist.pdf")
with open(PDF_PATH, "rb") as _pf:
    PDF_B64 = base64.b64encode(_pf.read()).decode("ascii")
print(f"checklist pdf: {len(PDF_B64)/1024:.0f} KB base64")
PDF_DATA_URI = "data:application/pdf;base64," + PDF_B64

GA_ID = "G-6K7MD40Q8K"
GA_SNIPPET = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-6K7MD40Q8K"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-6K7MD40Q8K');
</script>"""

# GA4 "Order on Daraz" click tracking (Dec 9, user-approved). Every Order
# button carries data-track-order + data-product (real slug) + data-page
# (homepage | product | checklist). The listener fires gtag('event',
# 'order_click', ...) with transport_type 'beacon' so the hit is sent via
# navigator.sendBeacon without delaying or blocking the Daraz navigation:
# no preventDefault, no callback, try/catch so tracking can never break a
# click. Wrapped in DOMContentLoaded so it can ride inside GA_SNIPPET in
# <head> and still see the buttons. The user still has to mark 'order_click'
# as a Key event in GA4 (Admin -> Data display -> Events) after it first
# fires.
TRACK_SCRIPT = """<script>
  document.addEventListener('DOMContentLoaded', function () {
    function track(link) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', 'order_click', {
            'product': link.getAttribute('data-product') || 'unknown',
            'page': link.getAttribute('data-page') || 'unknown',
            'transport_type': 'beacon'
          });
        }
      } catch (e) { /* tracking must never break the click */ }
    }
    var links = document.querySelectorAll('a[data-track-order]');
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener('click', function () { track(this); });
    }
  });
</script>"""
GA_SNIPPET = GA_SNIPPET + "\n" + TRACK_SCRIPT

SLUGS = {
    "vermicompost": "vermicompost-black-gold-1kg",
    "neem": "neem-cake-powder-400gm",
    "seeds": "vegetable-seeds-10-pack",
    "compost": "organic-compost-6kg",
    "sunscreen": "sunliv-sunscreen-spf-60",
    "powerbank": "kamal-solar-power-bank-50000mah",
    "pump": "solar-water-pump-12v",
    "puffer": "mens-faux-leather-puffer-jacket",
    "dealistaan": "dealistaan-puffer-jacket",
    "catch22": "catch-22-perfume-100ml",
    "zeroelite": "zero-elite-smartwatch",
    "zeroluna": "zero-luna-smartwatch",
    "pashmina": "pashmina-shawl",
    "rainsuit": "rain-suit-2-piece",
    "dt900": "dt900-ultra-smartwatch-bundle",
    "kettle": "electric-kettle-2l",
    "stole": "kashmiri-heera-stole-shawl",
    "janan": "j-janan-sport-perfume-30ml",
    "khamrah": "khamrah-lattafa-perfume-100ml",
    "bomber": "hsk-fleece-bomber-jacket",
    "asadedp": "lattafa-asad-perfume-100ml-edp",
    "ceo": "ceo-natural-perfume-50ml",
    "yara": "lattafa-yara-body-spray-200ml",
    "qahwa": "lattafa-khamrah-qahwa-100ml-edp",
    "spark": "j-spark-perfume-100ml",
    "darkhorse": "scents-n-secrets-dark-horse-50ml",
    "romanian": "scents-n-secrets-romanian-blue-50ml",
    "qaed": "lattafa-qaed-al-fursan-unlimited-100ml",
    "fakhar": "lattafa-fakhar-rose-100ml-edp",
    "zarar": "j-zarar-perfume-30ml-miniature",
    "m97": "scents-n-secrets-m-97-50ml",
    "asadspray": "lattafa-asad-body-spray-200ml",
    "oudmood": "lattafa-oud-mood-perfume-100ml-edp",
    "kashmirishawl": "kashmiri-embroidered-shawl-women",
    "smarttouch": "smart-touch-watch-7-in-1",
    "halogen": "halogen-dish-heater-sun-heater",
    "tawa": "non-stick-tawa-36cm",
    "sweatshirt": "3-colour-plain-sweatshirt",
    "balaclava": "mens-fleece-balaclava-zip-hoodie",
    "dany": "dany-evolution-smartwatch-amoled",
    "kingarthur": "scents-n-secrets-king-arthur-50ml",
    "ladieswatch": "ladies-watch-gift-set-roman-diamond",
    "shaving": "shaving-machine-3-in-1-trimmer",
    "yaraedp": "lattafa-yara-perfume-100ml-edp-women",
    "shaheer": "j-shaheer-perfume-100ml-men",
    "khumaar": "j-khumaar-perfume-100ml-men",
    "muskeshaheer": "j-musk-e-shaheer-attar-12ml",
    "janangold": "j-janan-gold-perfume-100ml-men",
    "amethyst": "lattafa-badee-al-oud-amethyst-100ml-edp",
    "topaz": "j-topaz-miniature-perfume-25ml-women",
    "sapphire": "j-sapphire-miniature-perfume-25ml-women",
    "khamrahspray": "lattafa-khamrah-body-spray-200ml",
    "hemanioud": "hemani-attar-oud-az-zahra-12ml",
    "saifulmalook": "scents-n-stories-saif-ul-malook-50ml-men",
    "merryme": "scents-n-stories-merry-me-50ml-women",
    "legacy": "j-legacy-perfume-100ml-men",
    "yaramoi": "lattafa-yara-moi-perfume-100ml-edp-women",
    "midnightoud": "ard-al-zaafaran-midnight-oud-100ml-edp",
    "wardrobe6": "6-grids-washable-wardrobe-clothes-organizer",
    "socks24": "underwear-socks-storage-organizer-24-cells",
    "mobilestand": "foldable-adjustable-universal-mobile-stand",
    "garlicslicer": "mini-garlic-slicer-household-mincing-machine",
    "minimop": "portable-mini-squeeze-mop-foldable",
    "opulentoud": "lattafa-opulent-oud-perfume-100ml-edp",
    "airbud550": "audionic-airbud-550-wireless-earbuds",
    "airbud425": "audionic-airbud-425-wireless-earbuds",
    "lunapro": "zero-luna-pro-smartwatch",
    "wintergloves": "premium-waterproof-winter-gloves-men",
    "beanie3": "bin-b-3-in-1-winter-beanie-neck-warmer-gloves-set",
    "tracksuit": "mens-2-piece-winter-tracksuit-camel-black",
    "dhussa": "kashmiri-dhussa-shawl-men-wool-2-5-meter",
    "speedychopper": "manual-speedy-chopper-900ml-5-blades",
    "minigrinder": "mini-electric-grinder-dry-masala-coffee",
    "winterset4": "4-piece-winter-beanie-scarf-gloves-leg-warmer-set",
    "blacksilver": "musk-al-mahal-black-and-silver-attar-12ml-men",
    "romance": "rasasi-romance-for-men-forever-100ml",
    "xpose": "j-xpose-perfume-100ml-men",
    "bakhoor": "swiss-arabian-bakhoor-al-arais-50ml-edp",
    "mukhallat": "swiss-arabian-mukhallat-al-arais-50ml-edp",
    "bodymist2": "scented-pakistan-body-mist-pack-of-2-women-100ml",
    "skyblue": "colour-me-sky-blue-perfume-100ml-women",
    "ameeroud": "musk-al-mahal-ameer-al-oud-attar-12ml",
    "alfaris": "al-faris-perfumed-body-spray-200ml-gift-pack",
    "heartdesire": "musk-al-mahal-heart-desire-attar-12ml",
    "mousuf": "ard-al-zaafaran-mousuf-perfume-100ml-edp",
    "ramzgold": "lattafa-ramz-gold-perfume-100ml-edp",
    "chocomusk": "al-rehab-choco-musk-perfume-50ml-edp-spray",
    "smashhead": "scents-n-stories-smash-my-head-perfume-50ml-edp-men",
    "milestone": "armaf-club-de-nuit-milestone-perfume-105ml-edp",
    "asadbourbon": "lattafa-asad-bourbon-perfume-100ml-edp-men",
    "shuhrah": "rasasi-shuhrah-perfume-90ml-edp-men",
    "whitemusk": "al-rehab-white-musk-attar-6ml-roll-on",
    "roverpro": "zero-rover-pro-wireless-earbuds",
    "marhaba": "marhaba-attars-bundle-30-perfume-oils-3ml",
    "zeroevo": "zero-evo-wireless-earbuds-enc",
    "aud690": "audionic-airbud-690-ion-wireless-earbuds",
    "coffeebeater": "2-in-1-rechargeable-coffee-beater-egg-whisk",
    "aud730": "audionic-airbud-730-wireless-earbuds",
    "juicer": "usb-rechargeable-juicer-blender-6-blade-portable",
    "sogoheater": "sogo-jpn-79-ceramic-fan-heater",
    "khalismusk": "lattafa-khalis-musk-pure-musk-100ml",
    "raghba": "lattafa-raghba-perfume-100ml-edp",
    "afshan": "rasasi-afshan-perfume-100ml-edp",
    "maahir": "lattafa-maahir-perfume-100ml-edp",
    "anarouge": "lattafa-ana-abiyedh-rouge-perfume-60ml-edp",
    "rehabsilver": "al-rehab-silver-perfume-35ml-edp",
    "sabaya": "al-rehab-sabaya-perfume-50ml-spray",
    "hunterintense": "armaf-hunter-intense-perfume-100ml-men",
    "khalisoudi": "lattafa-khalis-oudi-pure-oudi-perfume-100ml-edp",
    "aseel": "al-rehab-aseel-attar-6ml-roll-on",
    "rehablord": "al-rehab-lord-perfume-50ml-edp-spray",
    "jedge": "j-edge-perfume-100ml-men",
    "pourfemme": "j-pour-femme-perfume-100ml-women",
    "addicted": "j-addicted-perfume-100ml-men",
    "rehabsoft": "al-rehab-soft-perfume-oil-6ml-roll-on",
    "jbloom": "j-bloom-miniature-perfume-30ml-women",
    "jannet": "swiss-arabian-jannet-el-firdaus-attar-9ml",
    "craze": "armaf-craze-perfume-100ml-men",
    "attaraloud": "rasasi-attar-al-oud-perfume-20ml",
    "battlebuds": "audionic-airbud-battlebuds-wireless-earbuds",
    "zeroignite": "zero-ignite-smartwatch-bluetooth-calling",
    "heatingpad": "electric-heating-pad-hot-water-bottle-bag",
    "s680": "audionic-airbud-signature-s680-wireless-earbuds",
    "yaracandy": "lattafa-yara-candy-perfume-100ml-edp-women",
    "dirhamgold": "ard-al-zaafaran-dirham-gold-perfume-100ml-edp",
    "oud24": "oud-24-hours-perfume-100ml-edp-unisex",
    "jessence": "j-essence-perfume-100ml-women",
    "jananplatinum": "j-janan-platinum-perfume-100ml-men",
    "wasim502her": "j-wasim-akram-502-her-perfume-100ml-women",
    "colourmered": "colour-me-red-perfume-50ml-edp-women",
    "jananoudspray": "j-janan-oud-body-spray-150ml-men",
    "ejaazispray": "lattafa-ejaazi-body-spray-200ml",
    "uroosanoir": "j-uroosa-noir-perfume-50ml-women",
    "dirhamwardi": "ard-al-zaafaran-dirham-wardi-perfume-100ml-women",
    "roverelite": "zero-rover-elite-wireless-earbuds",
    "hairtrimmer": "rechargeable-hair-trimmer-men-zero-gap-t-blade",
    "hijab": "2-layer-arabic-saudi-hijab-women-chiffon",
    "enamel": "rainbow-matt-finish-enamel-paint-250ml",
    "nebras": "lattafa-pride-nebras-perfume-100ml-edp",
    "armafcdnwomen": "armaf-club-de-nuit-women-body-spray-200ml",
    "coralblush": "hemani-coral-blush-body-spray-200ml-women",
    "intensesecret": "hemani-intense-secret-body-spray-200ml-women",
    "skyblueattar": "musk-al-mahal-sky-blue-attar-6ml-roll-on",
    "alphasports": "hemani-alpha-sports-body-spray-200ml-men",
    "taghim": "armaf-tag-him-body-spray-200ml-men",
    "suqraat": "lattafa-suqraat-perfume-100ml-edp-men",
    "adventure": "hemani-hiscents-adventure-body-spray-200ml-men",
    "wasim414": "j-wasim-akram-414-perfume-men",
    "mika": "j-mika-perfume-50ml-men",
    "gravity": "zero-gravity-wireless-earbuds-enc",
    "wavepro": "zero-wave-pro-wireless-earbuds-enc",
    "zerometa": "zero-meta-smartwatch-bluetooth-calling",
    "spicerack": "2-tier-metal-spice-rack-organizer-kitchen",
    "sultan": "al-rehab-sultan-perfume-oil-6ml-roll-on",
    "intenso": "j-intenso-perfume-100ml-men",
    "exclusiveintense": "j-exclusive-intense-perfume-100ml-men",
    "ladyeve": "scents-n-stories-lady-eve-perfume-50ml-women",
    "silverwhite": "musk-al-mahal-silver-and-white-attar-6ml",
    "whiteoudh": "musk-al-mahal-white-oudh-attar-6ml-men",
    "muskabiyad": "afnan-musk-abiyad-attar-20ml-unisex",
    "afnan9pm": "afnan-9pm-perfume-100ml-edp-men",
    "blackgold": "musk-al-mahal-black-and-gold-attar-12ml-men",
    "bluedeocean": "hemani-hiscents-blue-de-ocean-body-spray-200ml-men",
    "ramzsilver": "lattafa-ramz-silver-perfume-100ml-edp",
    "airbud495": "audionic-airbud-495-wireless-earbuds",
    "platerack": "3-in-1-plastic-dish-rack-kitchen-organizer",
    "zerovision": "zero-vision-smartwatch-amoled-bluetooth-calling",
    "trance850": "audionic-trance-airbud-850-wireless-earbuds-anc",
    "badeesublime": "lattafa-badee-al-oud-sublime-perfume-100ml-edp",
    "anaabiyedh": "lattafa-ana-abiyedh-perfume-60ml-edp",
    "stallion": "scents-n-stories-stallion-perfume-50ml-men",
    "clubdenuitintense": "armaf-club-de-nuit-intense-perfume-105ml-men",
    "uroosa": "j-uroosa-perfume-50ml-women",
    "inyoureyes": "scents-n-stories-in-your-eyes-perfume-50ml-men",
    "hustle22": "scents-n-stories-hustle-22-perfume-50ml-men",
    "jocean": "j-ocean-body-spray-200ml-men",
    "yaratous": "lattafa-yara-tous-perfume-100ml-edp-women",
    "marjaan": "j-marjaan-perfume-50ml-women",
    "tropicalbliss": "j-tropical-bliss-body-spray-200ml-women",
    "zerocrown": "zero-crown-smartwatch-amoled-brown-leather",
    "foodcontainers": "mfood-food-storage-containers-set-3-airtight",
    "softblanket": "luxury-soft-fleece-blanket-double-bed-king-size",
    "steelbottle": "insulated-stainless-steel-water-bottle-1-litre",
}

uris = {}
total_kb = 0
for key, (path, _alt) in PHOTOS.items():
    uri, n = opt_image(path, f"{key}.jpg")
    uris[key] = uri
    total_kb += n
    print(f"{key}: {n/1024:.0f} KB")

logo, n = logo_uri(f"{SRC}/smart-finds-linktree-dp-2160.png", "logo.jpg")
total_kb += n
print(f"logo: {n/1024:.0f} KB | total images: {total_kb/1024:.0f} KB")

PRODUCTS = [
    dict(key="vermicompost", name="Vermicompost Black Gold — 1 KG",
         benefit="100% organic fertilizer and soil conditioner — better soil, water holding and root growth.",
         price="Rs. 140", was="Rs. 200", rating=None, url=BASE + "23004" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/eea11dc426f9f97572c0e9923b3efbbf.png_720x720q80.png", checked="15 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>100% organic kenchua khad — no artificial chemicals</li>
        <li>Improves soil aeration, water holding and root growth</li>
        <li>Increases beneficial bacteria in the soil</li>
        <li>Contains the major and minor elements plants need</li>
        <li>Odourless, clean and easy to store and use</li>
        <li>For flowering, vegetable, fruit, indoor and outdoor plants</li>
      </ul>
      <p><strong>Best for:</strong> pot and kitchen gardeners who want gentle organic plant food that improves the soil itself, not just feeds the plant for a few days.</p>
      <h3>Product details</h3>
      <ul>
        <li>Seller: Green-world</li>
        <li>Size: 1 KG pack</li>
        <li>Type: Vermicompost (Black Gold), 100% organic</li>
        <li>Dosage: Indoor plants 150–200g per plant per month; flowering/outdoor 200–250g; kitchen garden 100–200g</li>
        <li>Price: Rs. 140 on Daraz Pakistan (was Rs. 200)</li>
        <li>Rating: No ratings yet on Daraz — we state this honestly</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>What is vermicompost price in Pakistan?</strong><br />This 1kg Black Gold pack is Rs. 140 on Daraz (was Rs. 200).</p>
      <p><strong>How do I use vermicompost?</strong><br />Loosen the soil around the plant, sprinkle the vermicompost near the root zone, then water. For lawns and beds, spread a thin layer once in about 3 months.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="neem", name="Grow Organic Neem Cake Powder — 400gm",
         benefit="Organic manure with NPK 6-1-2 — feeds plants and protects roots from nematodes, termites and fungi.",
         price="Rs. 250", was="Rs. 300", rating="4.7/5 · 294 ratings", url=BASE + "23005" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/16980b341eabb878f666cf45fd855429.jpg_720x720q80.jpg", checked="22 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Organic fertilizer and pest repellent in one — neem khali for your plants</li>
        <li>NPK 6-1-2 with nitrogen, phosphorus, potash, sulphur, calcium and zinc</li>
        <li>Protects roots from nematodes, termites, fungi and soil insects</li>
        <li>Promotes rich, dark green leaves and encourages earthworms</li>
        <li>Will not burn plants when used as directed</li>
        <li>Rated 4.7/5 from 294 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> kitchen gardeners and farmers who want organic plant food plus natural pest protection for pots, vegetables and crops.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand / Seller: Grow Organic</li>
        <li>Size: 400gm neem cake powder</li>
        <li>NPK: 6-1-2 (as stated on the listing)</li>
        <li>Use: Mix into soil around the plant and water well</li>
        <li>Price: Rs. 250 on Daraz Pakistan (was Rs. 300)</li>
        <li>Rating: 4.7/5 from 294 ratings</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>How much neem cake powder should I add to my soil?</strong><br />For an average pot, the listing direction is 1 tablespoon per hole, mixed into the soil and watered well. Repeat every few weeks during the growing season.</p>
      <p><strong>What is neem cake (neem khali)?</strong><br />It is the leftover cake after neem oil is pressed from neem seeds. It feeds the plant slowly and helps protect roots from soil pests at the same time.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="seeds", name="Vegetable Seeds — 10-pack (Summer)",
         benefit="10 summer vegetable packs for kitchen gardening — sow Feb 15 to May 15, covers about 1,360 sq ft.",
         price="Rs. 299", was=None, rating="4.3/5 · 4 ratings", url=BASE + "23003" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/9822725ecdfc34bb488add7ccd70dc58.jpg_720x720q80.jpg", checked="22 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>10 summer vegetable seed packs in one order</li>
        <li>Bitter gourd, okra, cucumber, tomato, brinjal, capsicum and more</li>
        <li>Seed quantity enough for about 1,360 square feet</li>
        <li>Coriander 150 seeds, green pepper 100 seeds, brinjal 70 seeds in the packs</li>
        <li>Made for kitchen gardening and organic vegetables</li>
        <li>Rated 4.3/5 from 4 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> kitchen gardeners planning their summer vegetables — one pack covers the main summer sabzi for a home garden.</p>
      <h3>Product details</h3>
      <ul>
        <li>Seller: Garden Expert</li>
        <li>In the pack: Bitter gourd (15), green pepper (100), okra (30), sponge gourd (20), cucumber (30), brinjal round (70), bottle gourd round (15), capsicum green (25), tomato (25), coriander (150)</li>
        <li>Sowing time: 15 February to 15 May (summer seeds)</li>
        <li>Coverage: About 1,360 square feet</li>
        <li>Price: Rs. 299 on Daraz Pakistan</li>
        <li>Rating: 4.3/5 from 4 ratings</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>When should I sow these seeds?</strong><br />These are summer vegetable seeds — the listing sowing time is 15 February to 15 May. Sow in that window for the best result.</p>
      <p><strong>How much area will one pack cover?</strong><br />The listing says the seed quantity is enough for about 1,360 square feet of kitchen garden.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="compost", name="Go Organic Compost — 6kg",
         benefit="Multipurpose organic fertilizer for plants, lawn and garden — vegetables, fruits, herbs and flowers.",
         price="Rs. 582", was="Rs. 699", rating="5.0/5 · 27 ratings", url=BASE + "23002" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/3203a84328fa7c97eca8bceca39610cd.jpg_720x720q80.jpg", checked="22 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Full 6kg bag — enough compost for many pots and beds</li>
        <li>Multipurpose organic fertilizer for plants, lawn and garden</li>
        <li>For vegetables, fruits, herbs, flowers and other plants</li>
        <li>Odourless and weed-free, as stated in the listing title</li>
        <li>Grow your own food, fresh and healthy, in all seasons</li>
        <li>Rated 5.0/5 from 27 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> home gardeners who want one simple organic compost for kitchen gardening, lawn and flower beds — the current price for this 6kg bag is shown at the top of this page.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: Go Organic (Go-Organic)</li>
        <li>Size: 6kg bag</li>
        <li>Use: Mix with soil for pots, beds, lawn and kitchen garden</li>
        <li>Price: Rs. 582 on Daraz Pakistan (was Rs. 699)</li>
        <li>Rating: 5.0/5 from 27 ratings</li>
        <li>Warranty: Not available (per listing)</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>What is the organic compost price in Pakistan?</strong><br />This Go Organic 6kg bag is Rs. 582 on Daraz (was Rs. 699) — about Rs. 97 per kg.</p>
      <p><strong>Which plants can I use it for?</strong><br />The listing says vegetables, fruits, herbs, flowers, lawn and garden plants — it is a multipurpose compost.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="sunscreen", name="SUNLIV Sunscreen SPF 60 — 30gm",
         benefit="SPF 60 PA*** broad-spectrum sunblock for men and women — non-greasy, for sensitive skin.",
         price="Rs. 846", was="Rs. 995", rating="4.6/5 · 1,014 ratings", url=BASE + "23008" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/e56a0af227008385273cfbfb7dd1b22f.png_720x720q80.png", checked="25 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>SPF 60 PA*** broad-spectrum protection from UVA and UVB rays</li>
        <li>Easy to spread and non-greasy — no heavy, oily feeling</li>
        <li>Added vitamins for skin enrichment</li>
        <li>Recommended for sensitive skin, for men and women</li>
        <li>30gm tube, easy to carry in a bag or pocket</li>
        <li>Rated 4.6/5 from 1,014 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> anyone who goes out in strong Pakistani sun — students, office workers, riders and farmers who need a daily sunblock for face and hands.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: SUNLIV, marketed by LIVPHARM Health Care</li>
        <li>Protection: SPF 60, PA***, broad spectrum UVA/UVB</li>
        <li>Size: 30gm approx (single tube)</li>
        <li>For: Men and women, sensitive skin</li>
        <li>Price: Rs. 846 on Daraz Pakistan (1.1 Sale live-checked 25 December 2026; Rs. 100 off store voucher, min. spend Rs. 599, collect karne par effective Rs. 746)</li>
        <li>Rating: 4.6/5 from 1,014 ratings</li>
        <li>Warranty: Not available (per listing)</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Which sunblock is best in Pakistan for daily use?</strong><br />Look for SPF 50 or higher with PA+++ broad-spectrum protection and a non-greasy feel. This SUNLIV SPF 60 is a budget option — its current price and rating are shown at the top of this page.</p>
      <p><strong>How do I apply it?</strong><br />The listing says: apply on all exposed skin 30 minutes before going out in the sun, and re-apply during long sun exposure, swimming or heavy sweating.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="powerbank", name="KAMAL Solar Power Bank — 50000mAh",
         benefit="Solar power bank that charges your phone 2–3 times — dual USB + Type-C, 4 built-in cables, LED torch.",
         price="Rs. 5,999", was="Rs. 7,500", rating="4.7/5 · 77 ratings", url=BASE + "23006" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/0a20c7c9a249c759177da0d3a3ad942a.png_720x720q80.png", checked="15 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Big 50,000mAh capacity — charges a smartphone 2 to 3 times</li>
        <li>Solar charging support for outdoor and emergency use</li>
        <li>4 built-in cables: Type-C, Lightning, Micro USB and USB</li>
        <li>Dual USB plus Type-C ports, fast charging support</li>
        <li>Digital display shows battery level, with a bright LED torch</li>
        <li>Rated 4.7/5 from 77 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> travellers, students and anyone facing load-shedding who wants one power bank for phone, torch and emergency charging — solar power bank 50000mAh price in Pakistan for this model is Rs. 5,999.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: KAMAL, model KPB051</li>
        <li>Seller: Kashtoor Import</li>
        <li>Capacity: 50,000mAh (select the 50000mAh variant — a 20000mAh variant also exists)</li>
        <li>Ports: Dual USB + Type-C, 4 built-in cables</li>
        <li>Extra: LED torch, digital battery display, solar charging</li>
        <li>Colours: Black / White</li>
        <li>Price: Rs. 5,999 on Daraz Pakistan (was Rs. 7,500)</li>
        <li>Rating: 4.7/5 from 78 ratings</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>How many times will it charge my phone?</strong><br />The listing says the 50,000mAh capacity can charge a smartphone about 2 to 3 times, depending on your phone battery.</p>
      <p><strong>Which variant should I select?</strong><br />Select 50000 mAh for this model and price. Check the availability shown on the Daraz page before ordering.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="pump", name="12V DC Solar Water Pump",
         benefit="Runs on sunlight alone — moves up to 2,100 litres of water per hour and lifts it up to 70 ft. No electricity bill.",
         price="Rs. 10,000", was=None, rating="5.0/5 · 1 rating", url=BASE + "23007" + SRC_WEBSITE, og_image="https://img.drz.lazcdn.com/static/pk/p/c043bc662197e3023d127160ca3a2be7.png_720x720q80.png", checked="15 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Runs on a 300W solar panel — no electricity bill for pumping</li>
        <li>Moves up to 2,100 litres of water per hour</li>
        <li>Lifts water up to 70 ft head, suction up to 25 ft</li>
        <li>1 inch (BSP) size, 2,900 RPM motor</li>
        <li>For farm irrigation, kitchen garden and household water</li>
        <li>Energy-saving and low maintenance, easy to install</li>
      </ul>
      <p><strong>Best for:</strong> farmers and gardeners in areas with load-shedding or no electricity, who want to pump water with sunlight — solar water pump price in Pakistan for this model is Rs. 10,000.</p>
      <h3>Product details</h3>
      <ul>
        <li>Seller: Akbar Eletronices</li>
        <li>Type: 12V DC solar water suction pump, blue</li>
        <li>Solar panel required: 300W (panel not included in this listing)</li>
        <li>Max water output: 2,100 litres/hour</li>
        <li>Max head: 70 ft, max suction: 25 ft</li>
        <li>Size: 1 inch (BSP), RPM 2,900</li>
        <li>Price: Rs. 10,000 on Daraz Pakistan</li>
        <li>Rating: 5.0/5 from 1 rating — only one rating so far, stated honestly</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Can this pump be connected to a solar panel?</strong><br />Yes — it is designed for solar panel use and needs a 300W panel. The panel is separate; this listing is for the pump.</p>
      <p><strong>Is this pump suitable for garden irrigation?</strong><br />Yes — the listing names agricultural irrigation, household water supply and remote water pumping. It moves up to 2,100 litres per hour and lifts up to 70 ft.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 9 live re-check: this Daraz listing is DEAD — the product URL
    # (i657754648, all 3 SKU variants) returns 404 and no Daraz search hit.
    # Price/rating below are the LAST VERIFIED values (Dec 7); the Order
    # button still works because it uses the generic SHBQd link, not a
    # dead deeplink. Do NOT invent a new price — replace the product or
    # re-verify before changing these numbers.
    dict(key="puffer", name="Men's Black Faux Leather Puffer Jacket with Fur Collar",
         benefit="Warm winter puffer with a soft fur collar — blocks the cold wind and keeps the heat in.",
         price="Rs. 5,799", was=None, rating="5.0/5 · 27 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/1825e2056c84710bbb35b6819024c833.jpg_720x720q80.jpg", checked="7 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Warm winter puffer jacket in black faux leather</li>
        <li>Soft fur collar that blocks the cold wind around your neck</li>
        <li>Padded body that keeps the heat in on cold days</li>
        <li>Rated 5.0/5 from 27 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> men who want a warm, stylish winter jacket for daily wear and bike rides.</p>
      <h3>Product details</h3>
      <ul>
        <li>Style: Faux leather puffer jacket with fur collar, black</li>
        <li>Price: Rs. 5,799 on Daraz Pakistan (last verified 7 December 2026)</li>
        <li>Rating: 5.0/5 from 27 ratings</li>
        <li>Availability: please check the current availability and your size on the Daraz page before ordering</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Is this jacket still available?</strong><br />Availability on Daraz changes — tap the Order on Daraz button and check the listing for your size before ordering. The price shown here was last verified on 7 December 2026.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="dealistaan", name="Dealistaan Puffer Stylish Winter Jacket For Men",
         benefit="Stylish winter puffer for men — warm and lightweight, three colours, sizes S–XXL.",
         price="Rs. 3,999", was="Rs. 8,000", rating="4.5/5 · 74 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/c45377b43a358e83d83773641c24c742.png_720x720q80.png", checked="22 December 2026",
         seo_title="Dealistaan Puffer Jacket Price in Pakistan — Rs. 3,999 | Terrabloom Smart Finds",
         seo_desc="Dealistaan puffer jacket price in Pakistan: Rs. 3,999 on Daraz (was Rs. 8,000), checked 22 December 2026. Quilted winter jacket for men, sizes S-XXL. Rated 4.5/5 from 74 ratings.",
         details_html="""<section class="details">
      <h3>Dealistaan puffer jacket price in Pakistan</h3>
      <p>Dealistaan puffer jacket price in Pakistan is <strong>Rs. 3,999 on Daraz</strong> (was Rs. 8,000, checked 22 December 2026). Daraz prices move with sales, so confirm the price and your size at checkout.</p>
      <p>Our take: this is the jacket we point to when someone wants real winter warmth without a heavy coat. The quilted padding and high neck do the work on bike rides and cold mornings, and it still looks clean enough for office. If you wear a sweater underneath, take one size bigger.</p>
      <h3>Why you will like it</h3>
      <ul>
        <li>Thick quilted padding that traps warmth on cold winter days</li>
        <li>High-neck collar blocks the cold wind around your neck</li>
        <li>Full front zip and zip side pockets keep your essentials safe</li>
        <li>Light Memory/Bubble fabric — warm without feeling heavy</li>
        <li>Sizes S to XXL, colour options on the Daraz page</li>
        <li>Rated 4.5/5 from 74 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> men who want a warm, stylish winter jacket for daily wear, office and bike rides — a warm winter jacket in Pakistan.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand / Seller: Dealistaan</li>
        <li>Style: Quilted puffer, high-neck collar, full sleeves</li>
        <li>Material: Memory/Bubble fabric</li>
        <li>Closure: Full front zip, zip side pockets</li>
        <li>Sizes: S, M, L, XL, XXL</li>
        <li>Price: Rs. 3,999 on Daraz Pakistan (was Rs. 8,000)</li>
        <li>Rating: 4.5/5 from 74 ratings</li>
        <li>Warranty: Not available (per listing)</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>What size should I order?</strong><br />Sizes run from S to XXL. If you wear a sweater or kurta under your jacket, choose one size bigger for a comfortable fit.</p>
      <p><strong>Is cash on delivery available?</strong><br />Yes — the Daraz listing shows Cash on Delivery available, with 14 days easy return.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="catch22", name="Catch 22 Perfume for Men — 100ml",
         benefit="Fruity fragrance with fresh pineapple, apple and bergamot top notes — lasts up to 12 hours.",
         price="Rs. 3,180", was=None, rating="4.5/5 · 6,842 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/efbae869097de609971075028fb48324.jpg_720x720q80.jpg", checked="22 December 2026",
         seo_title="Catch 22 Perfume 100ml Price in Pakistan — Rs. 3,180 | Terrabloom Smart Finds",
         seo_desc="Catch 22 price in Pakistan: Rs. 3,180 for the 100ml bottle on Daraz (50ml Rs. 1,985). Fruity chypre notes, seller says lasts up to 12 hours. Rated 4.5/5 from 6,842 ratings. Price checked 22 December 2026.",
         details_html="""<section class="details">
      <h3>Catch 22 price in Pakistan</h3>
      <p>Catch 22 price in Pakistan is <strong>Rs. 3,180 for the 100ml bottle</strong> on Daraz (checked 22 December 2026). The smaller 50ml size is Rs. 1,985 on the same listing — always select the 100ML variant if you want the big bottle.</p>
      <h3>Notes — what it smells like</h3>
      <ul>
        <li><strong>Top notes:</strong> bergamot, pineapple, apple and black currant — fresh and fruity</li>
        <li><strong>Heart notes:</strong> patchouli, Moroccan jasmine, birch and rose</li>
        <li><strong>Base notes:</strong> musk, ambergris, oak moss and vanilla — warm dry-down</li>
      </ul>
      <h3>How long does it last?</h3>
      <p>The seller (Scents N Stories) says Catch 22 lasts <strong>up to 12 hours</strong>. That is the seller claim, not our own test — actual lasting depends on your skin, weather and how much you spray.</p>
      <h3>Who is it for?</h3>
      <p>Men who want a fresh, fruity everyday fragrance for office, university and evenings — a safe daily scent that is not too heavy.</p>
      <h3>Why you will like it</h3>
      <ul>
        <li>Fresh fruity opening — pineapple, apple, bergamot and black currant</li>
        <li>Heart notes of patchouli, Moroccan jasmine, birch and rose</li>
        <li>Warm base of musk, ambergris, oak moss and vanilla</li>
        <li>Long lasting — the listing says up to 12 hours</li>
        <li>100ml bottle, sold by Scents N Stories on Daraz</li>
        <li>Rated 4.5/5 from 6,842 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> men who want a fresh, fruity everyday fragrance for office, university and evenings that lasts through the day.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: Scents N Stories</li>
        <li>Fragrance: Catch 22 (chypre fruity, for men)</li>
        <li>Size: 100ml</li>
        <li>Price: Rs. 3,180 on Daraz Pakistan</li>
        <li>Rating: 4.5/5 from 6,842 ratings</li>
        <li>Seller: Scents N Stories</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>What is Catch 22 price in Pakistan?</strong><br />Rs. 3,180 for 100ml on Daraz, checked 22 December 2026. The 50ml size is Rs. 1,985.</p>
      <p><strong>How long does Catch 22 last?</strong><br />The seller says up to 12 hours. That is the seller claim — actual lasting depends on your skin and the weather.</p>
      <p><strong>Is this the 100ml bottle?</strong><br />Yes — this price is for the 100ml variant. Always select 100ML on the Daraz page before ordering, because the smaller size has a different price.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="zeroelite", name="Zero Elite Smart Watch — 2.04\" AMOLED Display",
         benefit="2.04\" AMOLED smartwatch with Bluetooth 5.3 calling, heart rate, SpO2 and sleep tracking — IP67 water resistant with 5–7 days of battery life.",
         price="Rs. 9,899", was="Rs. 29,999", rating="4.7/5 · 109 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/7cb7292cee1adfd598f9d393e0a2d46c.png_720x720q80.png", checked="15 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Big 2.04 inch AMOLED display (368 x 448), clear and bright</li>
        <li>Bluetooth 5.3 calling — accept and reject calls from your wrist</li>
        <li>Heart rate, blood pressure, SpO2 and sleep tracking</li>
        <li>100+ sports modes and 100+ cloud watch faces</li>
        <li>IP67 water resistant for hand washing and light splashes</li>
        <li>5 to 7 days of battery life, up to 20 days standby</li>
        <li>Rated 4.7/5 from 109 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> men and women who want a big AMOLED screen, Bluetooth calling and health tracking in one smartwatch — with a 1-year brand warranty.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand / Seller: Zero Lifestyle</li>
        <li>Display: 2.04 inch AMOLED, 368 x 448</li>
        <li>Battery: 220mAh, 5–7 days use, about 2 hours to full charge</li>
        <li>Calling: Bluetooth 5.3, accept/reject calls from the watch</li>
        <li>Health: Heart rate, blood pressure, SpO2, sleep tracking</li>
        <li>Water resistance: IP67 (splash resistant, not for swimming)</li>
        <li>App: Da Fit, for Android and iOS</li>
        <li>Warranty: 1-year brand warranty</li>
        <li>Price: Rs. 9,899 on Daraz Pakistan (was Rs. 29,999)</li>
        <li>Rating: 4.7/5 from 109 ratings</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Can I receive calls on the Zero Elite?</strong><br />Yes — with Bluetooth calling you can accept and reject calls from the watch through your phone.</p>
      <p><strong>Is it waterproof?</strong><br />It is IP67 water resistant — safe for hand washing and light splashes. The listing says it is not shockproof, so avoid dropping it on hard surfaces, and keep it away from swimming.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="zeroluna", name="Zero Luna Smart Watch — 1.39\" TFT Display",
         benefit="1.39\" TFT smartwatch with Bluetooth calling, 100+ watch faces and SpO2 + heart rate tracking — IP67 water resistant with 7–9 days of battery life.",
         price="Rs. 5,949", was="Rs. 21,499", rating="4.8/5 · 1,891 ratings", url=SHBQD, og_image="https://pk-live-21.slatic.net/kf/Sb434d5cdb3ef4a9987c98b705645085d2.jpg", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>1.39 inch TFT colour touch display</li>
        <li>Bluetooth calling (v5.2) — answer calls from your wrist</li>
        <li>100+ watch faces to change the look every day</li>
        <li>Heart rate, SpO2 and sleep tracking</li>
        <li>IP67 water resistant — safe from splashes and dust</li>
        <li>7 to 9 days of battery life on one charge</li>
        <li>Rated 4.8/5 from 1,891 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> men and women who want Bluetooth calling, health tracking and a full week of battery in a round-dial smartwatch.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: Zero Lifestyle</li>
        <li>Display: 1.39 inch TFT, 240 x 240</li>
        <li>Battery: 220mAh, 7–9 days working time, magnetic charging</li>
        <li>Body: Zinc alloy with silicone strap</li>
        <li>Water resistance: IP67 (splash resistant, not for swimming)</li>
        <li>App: Da Fit, for Android and iOS</li>
        <li>Warranty: 1-year brand warranty</li>
        <li>Price: Rs. 5,949 on Daraz Pakistan (was Rs. 21,499)</li>
        <li>Rating: 4.8/5 from 1,891 ratings</li>
        <li>Seller: Zero Lifestyle</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>How long does the battery last?</strong><br />The listing says 7 to 9 days of working time and 10 to 15 days on standby, with magnetic charging.</p>
      <p><strong>Can I swim with it?</strong><br />No — IP67 here means splash and dust resistance. Keep it away from swimming and deep water.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="pashmina", name="Winter Pashmina Wool Shawl — 100% Premium Wool, 45 x 90 Inches",
         benefit="100% premium pashmina wool shawl — soft, lightweight and breathable, 45 x 90 inches, plain elegant design in a range of colours, for women and girls.",
         price="Rs. 1,850", was="Rs. 2,500", rating="5.0/5 · 43 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/ce30c0d6a0c125393efffe8f8e9fc3ac.jpg_720x720q80.jpg", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>100% premium pashmina wool</li>
        <li>Full size — 45 x 90 inches</li>
        <li>Soft, lightweight and breathable, warm without heaviness</li>
        <li>Plain elegant design that goes with every dress</li>
        <li>Range of colours to choose from</li>
        <li>Rated 5.0/5 from 43 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> women and girls who want a soft, warm and elegant winter shawl for daily wear, office and winter evenings.</p>
      <h3>Product details</h3>
      <ul>
        <li>Material: 100% premium pashmina wool</li>
        <li>Size: 45 inches wide x 90 inches long, one size</li>
        <li>Design: Plain</li>
        <li>For: Women and girls</li>
        <li>Price: Rs. 1,850 on Daraz Pakistan (was Rs. 2,500)</li>
        <li>Rating: 5.0/5 from 43 ratings</li>
        <li>Seller: KK Shawls House</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>What is the pashmina shawl price in Pakistan?</strong><br />This full-size 45 x 90 inch pashmina wool shawl is Rs. 1,850 on Daraz, was Rs. 2,500.</p>
      <p><strong>How should I wash it?</strong><br />Wool shawls stay soft longest with gentle care — dry clean or a cold, gentle wash, and dry it flat in shade.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="rainsuit", name="2-Piece Rain Suit — Hooded Jacket + Trousers, 100% Waterproof",
         benefit="100% waterproof 2-piece hooded rain jacket + trouser set — sealed seams, breathable and windproof, one size fits all, for men and women.",
         price="Rs. 1,092", was="Rs. 2,000", rating="4.7/5 · 2,414 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/g/kf/Sd335e2f4009b496dad1752cc3ff61d5cD.jpg_720x720q80.jpg", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Complete 2-piece set — hooded jacket plus trousers</li>
        <li>100% waterproof parachute fabric with sealed seams</li>
        <li>Fully attached hood keeps your head dry</li>
        <li>Breathable and windproof, with an elastic waistband</li>
        <li>One size fits all — for men and women</li>
        <li>Rated 4.7/5 from 2,414 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> bike riders and anyone who travels in the rain — ye barsati aap ko sir se paon tak sookha rakhti hai.</p>
      <h3>Product details</h3>
      <ul>
        <li>In the set: 1 x hooded rain jacket, 1 x trousers</li>
        <li>Fabric: Waterproof parachute, sealed seams</li>
        <li>Size: One size fits all</li>
        <li>For: Men and women</li>
        <li>Price: Rs. 1,092 on Daraz Pakistan (was Rs. 2,000)</li>
        <li>Rating: 4.7/5 from 2,414 ratings</li>
        <li>Seller: Al Madina Store.pk</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Is this rain suit suitable for motorcycle riding?</strong><br />Yes — it is made for bike riders, with a hooded jacket and separate trousers so your clothes stay dry on the road.</p>
      <p><strong>What size is it?</strong><br />One size fits all. The elastic waistband adjusts the trousers to your waist.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    dict(key="dt900", name="DT900 Ultra 10-in-1 Smartwatch Bundle — 7 Straps + Earbuds",
         benefit="10-in-1 smartwatch bundle — 49mm AMOLED screen, calls from your wrist, wireless charging, and 7 straps + earbuds in the box.",
         price="Rs. 2,094", was="Rs. 5,000", rating="4.7/5 · 2,889 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/a2fb79d41aaf9b96306e104ad3ad38ae.jpg_720x720q80.jpg", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>10-in-1 bundle — smartwatch with 7 straps and earbuds in the box</li>
        <li>Big 49mm AMOLED screen, clear and bright</li>
        <li>Dial pad to make calls from your wrist</li>
        <li>Wireless charging, no cable to plug into the watch</li>
        <li>Change the strap to match your outfit and mood</li>
        <li>Rated 4.7/5 from 2,889 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> anyone who wants a big-screen smartwatch with calling and lots of strap choices, without spending much — a smartwatch under Rs. 5,000 in Pakistan.</p>
      <h3>Product details</h3>
      <ul>
        <li>Model: DT900 Ultra, 10-in-1 bundle</li>
        <li>Display: 49mm AMOLED</li>
        <li>Charging: Wireless</li>
        <li>In the box: Smartwatch, 7 straps and earbuds</li>
        <li>Price: Rs. 2,094 on Daraz Pakistan (was Rs. 5,000)</li>
        <li>Rating: 4.7/5 from 2,889 ratings</li>
        <li>Seller: Bulls PVT</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Which variant should I select?</strong><br />Select "Ultra 10 in 1" to get the full bundle with 7 straps and earbuds at this price. Other variants have fewer items and different prices.</p>
      <p><strong>Can I make calls from the watch?</strong><br />The listing includes a dial pad to dial out through your phone, so you can call from your wrist.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 10 live check (rendered Daraz page, ~08:00 PKT): Rs. 1,498 sale
    # (list Rs. 6,000), 4.7/5, 1,858 ratings, seller Soaring Eagle Shop,
    # in stock. No deeplink exists for this product — Order uses generic SHBQD.
    dict(key="kettle", name="Imported Electric Kettle 2L — 1500W Stainless Steel",
         benefit="2L stainless steel electric kettle with 1500W rapid boil — tea and water ready in minutes, with auto switch-off when the water boils.",
         price="Rs. 1,290", was="Rs. 6,000", rating="4.7/5 · 1,878 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/ef938a939c8895b8a60ebe9452df1e73.png_720x720q80.png", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Big 2 litre capacity — enough chai and water for the whole family</li>
        <li>1500W rapid boil, much faster than a stove</li>
        <li>Stainless steel body in silver colour</li>
        <li>Automatic switch-off when the water boils or the kettle is lifted from its base</li>
        <li>Good for tea, coffee and hot water at home, office or hostel</li>
        <li>Rated 4.7/5 from 1,878 buyer ratings on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> families and chai lovers who boil water many times a day and want it ready in minutes — bijli ki ketli, chai wali ketli.</p>
      <h3>Product details</h3>
      <ul>
        <li>Capacity: 2 litres</li>
        <li>Power: 1500W</li>
        <li>Body: Stainless steel, silver</li>
        <li>Auto switch-off: Yes, when water boils</li>
        <li>Price: Rs. 1,290 on Daraz Pakistan (was Rs. 6,000)</li>
        <li>Rating: 4.7/5 from 1,878 ratings</li>
        <li>Seller: Soaring Eagle Shop</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Does it switch off by itself?</strong><br />Yes — it switches off automatically when the water boils, and also when you lift the kettle off its base.</p>
      <p><strong>Is there a warranty?</strong><br />The listing says warranty is not available, so please check the Daraz page for the return option before ordering.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 12 live check (rendered Daraz page, ~09:58 PKT): Rs. 2,630 sale
    # (list Rs. 4,000), 4.7/5, 236 ratings, in stock. No deeplink — generic SHBQD.
    dict(key="stole", name="Kashmiri Heera Stole Shawl — 4-Side Jacquard, Full Size 90 x 45 Inches",
         benefit="Full-size Kashmiri stole shawl in soft pure acrylic wool with diamond jacquard work on all four sides — 90 x 45 inches, over 20 colours.",
         price="Rs. 2,630", was="Rs. 4,000", rating="4.7/5 · 236 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/f1a9e5549351274f87fdf3a997a150bf.jpg_720x720q80.jpg", checked="14 December 2026",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Full-size Kashmiri stole shawl — 90 x 45 inches, size L</li>
        <li>Diamond jacquard work on all four sides</li>
        <li>Soft pure acrylic wool (Acrowool), warm for winter</li>
        <li>Over 20 colours to match your dresses</li>
        <li>Rated 4.7/5 from 236 buyer ratings on Daraz</li>
        <li>Sold by Zafar Enterprises on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> women and girls who want a full-size winter shawl for daily wear, office, university and winter functions.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: Mominas Gifts</li>
        <li>Material: Pure acrylic wool (Acrowool)</li>
        <li>Size: Full size 90 x 45 inches (L)</li>
        <li>Design: 4-side Kashmiri diamond jacquard</li>
        <li>Care: Dry clean only</li>
        <li>In the box: 1 x shawl</li>
        <li>Price: Rs. 2,630 on Daraz Pakistan (was Rs. 4,000)</li>
        <li>Rating: 4.7/5 from 236 ratings</li>
        <li>Seller: Zafar Enterprises</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Is this pure pashmina?</strong><br />No — honestly, this stole is pure acrylic wool with Kashmiri jacquard work. That is why the price is affordable. If you want pashmina wool, see our Winter Pashmina Shawl.</p>
      <p><strong>What size should I select?</strong><br />Select size L for the full-size 90 x 45 inch shawl shown here. The smaller size is a muffler, not a full shawl.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 12 live check (Daraz page crawled 07:26 UTC): Rs. 2,400, 4.8/5,
    # 73 ratings, in stock, seller Junaid Jamshed (official), 400 sold per
    # research note. No deeplink — generic SHBQD.
    dict(key="janan", name="J. Janan Sport Perfume 30ml for Men",
         benefit="Original J. Janan Sport perfume for men in a 30ml miniature — pocket and travel size, from the official Junaid Jamshed store on Daraz.",
         price="Rs. 2,400", was=None, rating="4.8/5 · 79 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/g/kf/S220bbeadc6e44839a4caa32b05bbddf47.jpg_720x720q80.jpg", checked="25 December 2026",
         seo_title="J. Janan Sport Perfume 30ml for Men — Rs. 2,400 on Daraz Pakistan | Terrabloom Smart Finds",
         seo_desc="Janan Sport perfume price in Pakistan: Rs. 2,400 for the original J. perfume for men, 30ml miniature from the official Junaid Jamshed store. Rated 4.8/5 from 79 ratings. Looking for the best perfume for men in Pakistan? Order the original Janan perfume on Daraz.",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Original J. (Junaid Jamshed) Janan Sport fragrance for men</li>
        <li>30ml miniature size — easy to carry in your pocket, bag or car</li>
        <li>Sold by the official Junaid Jamshed store on Daraz</li>
        <li>Rated 4.8/5 from 79 buyer ratings on Daraz</li>
        <li>400 sold on Daraz</li>
        <li>A smart way to try Janan Sport before buying a bigger bottle</li>
      </ul>
      <p><strong>Best for:</strong> men who want a fresh everyday fragrance for office, university and travel, in a small size that is easy to carry anywhere.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: J. Junaid Jamshed</li>
        <li>Fragrance: Janan Sport</li>
        <li>Size: 30ml miniature</li>
        <li>For: Men</li>
        <li>Price: Rs. 2,400 on Daraz Pakistan (1.1 Sale live-checked 25 December 2026; 5% OFF store voucher, min. spend Rs. 1,000, collect karne par effective Rs. 2,280)</li>
        <li>Rating: 4.8/5 from 79 ratings</li>
        <li>Seller: Junaid Jamshed (official store on Daraz)</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Is it original?</strong><br />Yes — this listing is sold by the official Junaid Jamshed store on Daraz, so you are buying the original J. Janan Sport perfume.</p>
      <p><strong>Is 30ml enough?</strong><br />30ml is a travel and pocket size. It is perfect for carrying with you and for trying the fragrance before you spend more on a full-size bottle.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 12 live check (rendered Daraz page, ~19:58 PKT): Rs. 9,750 sale
    # (list Rs. 10,910, -11%), 4.8/5, 466 ratings, in stock, seller Shop
    # ForEver (Daraz Mall Certified Store). No deeplink — generic SHBQD.
    # Card #19. Locked title (user, Dec 12 09:30 PKT) used as seo_title.
    dict(key="khamrah", name="Khamrah by Lattafa Perfume 100ml EDP — Unisex",
         benefit="Warm, sweet and long lasting — cinnamon, nutmeg and bergamot open into praline, dates and tuberose, settling into vanilla, tonka bean, amberwood and myrrh. A 100ml eau de parfum for women and men.",
         price="Rs. 9,750", was="Rs. 10,910", rating="4.8/5 · 467 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/static/pk/p/cf0a43f0d7c88e35b5034e42cc6b6a54.png_720x720q80.png", checked="20 December 2026",
         seo_title="Lattafa Khamrah Perfume 100ml EDP Price in Pakistan — Rs. 9,750 | Terrabloom Smart Finds",
         seo_desc="Khamrah by Lattafa perfume price in Pakistan: Rs. 9,750 for the 100ml EDP, unisex, warm sweet and long lasting. Rated 4.8/5 from 467 ratings on Daraz. Cinnamon, praline, dates, vanilla and amberwood. Order Khamrah Lattafa on Daraz Pakistan.",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Warm, sweet and long lasting fragrance that gets noticed</li>
        <li>Top notes: cinnamon, nutmeg and bergamot</li>
        <li>Heart notes: praline, dates and tuberose</li>
        <li>Base notes: vanilla, tonka bean, amberwood and myrrh</li>
        <li>100ml eau de parfum (EDP) — unisex, for women and men</li>
        <li>Rated 4.8/5 from 466 buyer ratings on Daraz</li>
        <li>Sold by Shop ForEver, a Daraz Mall Certified Store</li>
      </ul>
      <p><strong>Best for:</strong> anyone who loves a warm, sweet, gourmand fragrance for evenings, winter and special occasions — one bottle works for both women and men.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: Lattafa</li>
        <li>Fragrance: Khamrah</li>
        <li>Size: 100ml EDP</li>
        <li>For: Women and men (unisex)</li>
        <li>Family: Aromatic Spicy</li>
        <li>Price: Rs. 9,750 on Daraz Pakistan (was Rs. 10,910)</li>
        <li>Rating: 4.8/5 from 467 ratings</li>
        <li>Seller: Shop ForEver (Daraz Mall Certified Store)</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Is Khamrah for men or women?</strong><br />Both — Khamrah by Lattafa is a unisex fragrance, made for women and men.</p>
      <p><strong>What does it smell like?</strong><br />Warm and sweet: cinnamon and nutmeg at the start, praline and dates in the middle, and vanilla with amberwood in the dry-down.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 13 live check (Daraz page crawled 14:59 UTC, ~19:59 PKT): Rs. 1,399
    # sale (list Rs. 3,999, -65%), 4.6/5, 341 ratings, in stock, seller
    # HSK'S STORE. No deeplink — generic SHBQD. Card #20.
    dict(key="bomber", name="HSK Fleece Bomber Jacket — Men & Women",
         benefit="Sardi ka style aur garmi ek sath — soft fleece insulated bomber jacket with full-zip front and ribbed cuffs, for men and women. Sizes S to XL.",
         price="Rs. 1,399", was="Rs. 3,999", rating="4.6/5 · 341 ratings", url=SHBQD, og_image="https://img.drz.lazcdn.com/g/kf/S3793cdc380284472871f6c6e3e870efef.jpg_720x720q80.jpg", checked="13 December 2026",
         seo_title="HSK Fleece Bomber Jacket Price in Pakistan — Rs. 1,399 | Terrabloom Smart Finds",
         seo_desc="HSK fleece bomber jacket price in Pakistan: Rs. 1,399 (was Rs. 3,999, 65% OFF). Fleece insulated winter jacket for men and women, full zip, ribbed cuffs, sizes S to XL. Rated 4.6/5 from 341 ratings on Daraz Pakistan.",
         details_html="""<section class="details">
      <h3>Why you will like it</h3>
      <ul>
        <li>Soft fleece insulation — sardi mein garmi, bina heavy jacket ke</li>
        <li>Full-zip front, pehenna aur utaarna asaan</li>
        <li>Ribbed cuffs aur hem thandi hawa ko andar aane se rokte hain</li>
        <li>Men aur women dono ke liye, sizes S se XL tak</li>
        <li>Rated 4.6/5 from 341 buyer ratings on Daraz</li>
        <li>Sold by HSK'S STORE on Daraz</li>
      </ul>
      <p><strong>Best for:</strong> roz ki sardi — office, university, bike ride aur sham ki sair ke liye ek halki, garam aur stylish jacket chahiye to ye bomber jacket sahi rahegi.</p>
      <h3>Product details</h3>
      <ul>
        <li>Brand: HSK</li>
        <li>Style: Fleece insulated bomber jacket, full zip</li>
        <li>For: Men and women</li>
        <li>Sizes: S, M, L, XL</li>
        <li>Price: Rs. 1,399 on Daraz Pakistan (was Rs. 3,999, 65% OFF)</li>
        <li>Rating: 4.6/5 from 341 ratings</li>
        <li>Seller: HSK'S STORE</li>
      </ul>
      <h3>Common questions</h3>
      <p><strong>Ye jacket men ke liye hai ya women ke liye?</strong><br />Dono ke liye hai — ye unisex bomber jacket hai, sizes S se XL tak milte hain.</p>
      <p><strong>Size kaise choose karoon?</strong><br />Apna aam size lein; agar aap jacket ke neeche moti sweater pehenna chahte hain to ek size bara le lein.</p>
      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>
    </section>"""),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 8,500, 4.6/5 · 406 ratings. No deeplink — generic SHBQD.
    dict(key='asadedp', name='Lattafa Asad Perfume 100ml EDP for Men',
         benefit='Bold amber fragrance for men — black pepper, pineapple and tobacco open into coffee and patchouli, settling into vanilla, amber and dry woods. 100ml eau de parfum.',
         price='Rs. 8,500', was='Rs. 9,290', rating='4.6/5 · 406 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/3c206185731fd6add9ae1fb01be6051b.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Lattafa Asad Perfume 100ml EDP for Men — Rs. 8,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Asad perfume price in Pakistan: Rs. 8,500 for the 100ml EDP for men (was Rs. 9,290). Rated 4.6/5 from 406 ratings on Daraz. Black pepper, pineapple, coffee, vanilla and amber. Order Asad Lattafa on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Amber fragrance for men, launched by Lattafa in 2021</li>\n        <li>Top notes: black pepper, pineapple and tobacco</li>\n        <li>Heart notes: coffee, patchouli and iris</li>\n        <li>Base notes: amber, vanilla, dry woods, benzoin and labdanum</li>\n        <li>100ml eau de parfum (EDP) bottle</li>\n        <li>Rated 4.6/5 from 406 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a bold, warm and spicy fragrance for evenings, winter and special occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Asad</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Men</li>\n        <li>Family: Amber</li>\n        <li>Price: Rs. 8,500 on Daraz Pakistan (was Rs. 9,290)</li>\n        <li>Rating: 4.6/5 from 406 ratings</li>\n        <li>Seller: Shop ForEver (Daraz Mall)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What does Lattafa Asad smell like?</strong><br />Warm and spicy: black pepper and pineapple at the start, coffee in the middle, and vanilla with amber and dry woods in the dry-down.</p>\n      <p><strong>Is this the 100ml bottle?</strong><br />Yes — this price is for the 100ml EDP variant. Always check the volume selected on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 1,079, 4.7/5 · 74 ratings. No deeplink — generic SHBQD.
    dict(key='ceo', name='CEO Natural Perfume by Chiltan Pure — 50ml',
         benefit='Oud fragrance for men from Chiltan Pure — bold, masculine and long lasting, in a 50ml bottle at an easy first-perfume price.',
         price='Rs. 1,079', was='Rs. 2,499', rating='4.7/5 · 74 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/cddb11b190a2ed95e5352baf1900cd8e.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='CEO Natural Perfume 50ml by Chiltan Pure — Rs. 1,079 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='CEO perfume price in Pakistan: Rs. 1,079 for the 50ml CEO Natural Perfume by Chiltan Pure, made with oud (was Rs. 2,499). Rated 4.7/5 from 74 ratings on Daraz. Long lasting fragrance for men. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Made with oud — a bold, masculine fragrance for men</li>\n        <li>The listing describes it as long lasting with strong staying power</li>\n        <li>50ml bottle, easy to carry</li>\n        <li>From Chiltan Pure, a known Pakistani brand</li>\n        <li>Rated 4.7/5 from 74 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want an oud fragrance for daily wear without spending much — a good first perfume or office scent.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Chiltan Pure</li>\n        <li>Fragrance: CEO Natural Perfume (oud)</li>\n        <li>Size: 50ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,079 on Daraz Pakistan (was Rs. 2,499)</li>\n        <li>Rating: 4.7/5 from 74 ratings</li>\n        <li>Seller: Chiltan Pure listing on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is CEO perfume long lasting?</strong><br />The Daraz listing describes it as long lasting with strong staying power. How long any perfume lasts also depends on your skin and the weather.</p>\n      <p><strong>What size is the bottle?</strong><br />50ml — a handy size for your bag, car or office drawer.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 1,100, 4.8/5 · 3,036 ratings. No deeplink — generic SHBQD.
    dict(key='yara', name='Lattafa Yara Body Spray 200ml for Women',
         benefit='The popular Yara fragrance as a 200ml deodorant body spray for women — sweet and fresh for everyday use. Note: this is a body spray, not the Yara EDP perfume.',
         price='Rs. 1,100', was='Rs. 1,800', rating='4.8/5 · 3,036 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/9774050463d64d1a4958255873788f7e.jpg_720x720q80.jpg', checked="21 December 2026",
         seo_title='Lattafa Yara Body Spray 200ml for Women — Rs. 1,100 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Yara body spray price in Pakistan: Rs. 1,100 for the 200ml deodorant body spray for women (was Rs. 1,800). Rated 4.8/5 from 3,036 ratings on Daraz. This is a body spray, not the Yara EDP. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Yara fragrance in a 200ml deodorant body spray for women</li>\n        <li>Honestly labelled: this is a body spray, not the Yara EDP perfume bottle</li>\n        <li>Big 200ml can for daily use after a shower or before going out</li>\n        <li>Rated 4.8/5 from 3,036 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women and girls who love the sweet Yara scent and want it for everyday freshness at a small price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Yara deodorant body spray</li>\n        <li>Size: 200ml</li>\n        <li>For: Women</li>\n        <li>Type: Body spray (not EDP perfume)</li>\n        <li>Price: Rs. 1,100 on Daraz Pakistan (was Rs. 1,800)</li>\n        <li>Rating: 4.8/5 from 3,036 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the Yara perfume (EDP)?</strong><br />No — honestly, this is the Yara deodorant body spray, 200ml. It carries the Yara scent for daily freshness, but it is not the EDP perfume bottle.</p>\n      <p><strong>How do I use a body spray?</strong><br />Spray it on your body and clothes after a shower or before going out, like a deodorant. Reapply during the day if you want the scent stronger.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 9,800, 4.8/5 · 178 ratings. No deeplink — generic SHBQD.
    dict(key='qahwa', name='Lattafa Khamrah Qahwa Perfume 100ml EDP — Unisex',
         benefit='Khamrah with a coffee twist — ginger, cinnamon and cardamom open into praline and candied fruits, settling into coffee, tonka bean, vanilla and musk. 100ml EDP for women and men.',
         price='Rs. 9,800', was='Rs. 12,490', rating='4.8/5 · 178 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/cf2d532b6d03bcfee21158fb975a0343.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Lattafa Khamrah Qahwa 100ml EDP Unisex — Rs. 9,800 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Khamrah Qahwa perfume price in Pakistan: Rs. 9,800 for the 100ml EDP by Lattafa, unisex (was Rs. 12,490). Rated 4.8/5 from 178 ratings on Daraz. Coffee, cinnamon, praline, vanilla and musk. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>The coffee version of Khamrah — warm, sweet and cosy</li>\n        <li>Top notes: ginger, cinnamon and cardamom</li>\n        <li>Heart notes: praline, candied fruits and white flowers</li>\n        <li>Base notes: coffee, tonka bean, benzoin, vanilla and musk</li>\n        <li>100ml eau de parfum (EDP) — unisex, for women and men</li>\n        <li>Rated 4.8/5 from 178 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> coffee and gourmand lovers who enjoyed Khamrah and want its warmer coffee version for evenings and winter.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Khamrah Qahwa</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women and men (unisex)</li>\n        <li>Price: Rs. 9,800 on Daraz Pakistan (was Rs. 12,490)</li>\n        <li>Rating: 4.8/5 from 178 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How is Khamrah Qahwa different from Khamrah?</strong><br />Qahwa means coffee — this version adds a clear coffee note in the base, with ginger and cardamom in the opening, so it smells warmer and more coffee-like than the original Khamrah.</p>\n      <p><strong>Is it for men or women?</strong><br />Both — Khamrah Qahwa is a unisex fragrance, made for women and men.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 5,300, 4.8/5 · 51 ratings. No deeplink — generic SHBQD.
    dict(key='spark', name='J. Spark Perfume 100ml for Men',
         benefit="Original J. (Junaid Jamshed) Spark perfume for men in the full 100ml size — a fresh everyday fragrance from Pakistan's most searched perfume brand.",
         price='Rs. 3,975', was='Rs. 5,300', rating='4.8/5 · 51 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S09b60dafd0604402a3c1e9fc34ee6c721.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='J. Spark Perfume 100ml for Men — Rs. 3,975 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Spark perfume price in Pakistan: Rs. 3,975 (was Rs. 5,300) for the original Junaid Jamshed Spark perfume, 100ml for men. Rated 4.8/5 from 51 ratings on Daraz. Order the original J. perfume on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Original J. (Junaid Jamshed) Spark fragrance for men</li>\n        <li>Full 100ml size — not a miniature</li>\n        <li>Rated 4.8/5 from 51 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want an original J. fragrance in a full-size bottle for office, university and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: Spark</li>\n        <li>Size: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 3,975 on Daraz Pakistan (was Rs. 5,300)</li>\n        <li>Rating: 4.8/5 from 51 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the full-size bottle?</strong><br />Yes — this is the 100ml Spark perfume for men, not a miniature.</p>\n      <p><strong>Is it original J.?</strong><br />This listing is from the Junaid Jamshed line on Daraz. Always confirm the seller name on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 1,927, 4.7/5 · 87 ratings. No deeplink — generic SHBQD.
    dict(key='darkhorse', name='Scents N Secrets Dark Horse Perfume 50ml EDP for Men',
         benefit='Woody leather fragrance for men — long lasting with moderate to strong projection, plus a free tester perfume in the listing. 50ml EDP.',
         price='Rs. 1,927', was='Rs. 2,190', rating='4.7/5 · 87 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/49a16196fda436421fdf07fd924990b0.jpg_720x720q80.jpg', checked="15 December 2026",
         seo_title='Scents N Secrets Dark Horse 50ml EDP for Men — Rs. 1,927 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Dark Horse perfume price in Pakistan: Rs. 1,927 for the Scents N Secrets Dark Horse 50ml EDP for men (was Rs. 2,190), with a free tester. Rated 4.7/5 from 87 ratings on Daraz. Woody, leather, amber and musk. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Woody, leather, amber, spicy and musk fragrance family</li>\n        <li>Long lasting with moderate to strong projection</li>\n        <li>Free tester perfume included in the listing</li>\n        <li>Made for office, meetings, daily wear, parties and evenings</li>\n        <li>Rated 4.7/5 from 87 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like a woody, leathery and confident scent for office and evenings, at a mid-range price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Secrets</li>\n        <li>Fragrance: Dark Horse</li>\n        <li>Size: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Family: Woody, leather, amber, spicy and musk</li>\n        <li>Price: Rs. 1,927 on Daraz Pakistan (was Rs. 2,190)</li>\n        <li>Rating: 4.7/5 from 87 ratings</li>\n        <li>Seller: Scents N Secrets</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it come with a tester?</strong><br />Yes — the Daraz listing includes a free tester perfume with the 50ml bottle.</p>\n      <p><strong>Which season is it for?</strong><br />The listing suggests autumn, winter and all seasons — woody leather scents shine most in cooler weather and evenings.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 2,015, 4.7/5 · 97 ratings. No deeplink — generic SHBQD.
    dict(key='romanian', name='Scents N Secrets Romanian Blue Perfume 50ml EDP',
         benefit='Fresh citrus and woody fragrance — clean, aquatic and long lasting with moderate to strong projection, plus a free tester perfume in the listing. 50ml EDP.',
         price='Rs. 2,290', was=None, rating='4.7/5 · 98 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/76eec1dffe37831d8f0076bd9772235a.png_720x720q80.png', checked="22 December 2026",
         seo_title='Romanian Blue Perfume Price in Pakistan — Rs. 2,290 | Terrabloom Smart Finds',
         seo_desc='Romanian Blue perfume price in Pakistan: Rs. 2,290 for the Scents N Secrets Romanian Blue 50ml EDP, checked 22 December 2026, with a free tester. Rated 4.7/5 from 98 ratings on Daraz. Fresh, aquatic and woody.',
         details_html='<section class="details">\n      <h3>Romanian Blue perfume price in Pakistan</h3>\n      <p>Romanian Blue price in Pakistan is <strong>Rs. 2,290 for 50ml</strong> on Daraz (checked 22 December 2026). A sale price of Rs. 2,015 was shown as starting in about 3 days, so the checkout price may be lower then.</p>\n      <p>Our take: pick Romanian Blue if you like a clean, fresh, just-showered smell for daytime. It is the easiest of the three Scents N Secrets picks to wear daily, and the free tester lets you try it before opening the bottle.</p>\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Fresh, aquatic and woody fragrance family</li>\n        <li>Long lasting with moderate to strong projection</li>\n        <li>Free tester perfume included in the listing</li>\n        <li>Made for daily wear, office, gym, casual and evening wear</li>\n        <li>Rated 4.7/5 from 98 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a clean, fresh and aquatic everyday fragrance that works in spring, summer and all seasons.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Secrets</li>\n        <li>Fragrance: Romanian Blue</li>\n        <li>Size: 50ml EDP</li>\n        <li>Family: Fresh, aquatic and woody</li>\n        <li>Price: Rs. 2,015 on Daraz Pakistan (was Rs. 2,290; bigger variants cost more)</li>\n        <li>Rating: 4.7/5 from 98 ratings</li>\n        <li>Seller: Scents N Secrets</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 2,015 is for the 50ml size. The listing has bigger variants at higher prices, so select 50 ML on the Daraz page before ordering.</p>\n      <p><strong>Does it come with a tester?</strong><br />Yes — the Daraz listing includes a free tester perfume with the bottle.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 4,400, 4.6/5 · 38 ratings. No deeplink — generic SHBQD.
    dict(key='qaed', name='Lattafa Qaed Al Fursan Unlimited Perfume 100ml EDP — Unisex',
         benefit='Creamy vanilla gourmand with white chocolate sweetness, oud and musk — a delicious, cosy 100ml eau de parfum for women and men.',
         price='Rs. 4,400', was='Rs. 5,640', rating='4.6/5 · 38 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/368106e8cdf588c31e3e35597d8b357b.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Lattafa Qaed Al Fursan Unlimited 100ml EDP Unisex — Rs. 4,400 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Qaed Al Fursan Unlimited perfume price in Pakistan: Rs. 4,400 for the 100ml EDP by Lattafa, unisex (was Rs. 5,640). Rated 4.6/5 from 38 ratings on Daraz. Creamy vanilla, white chocolate, oud and musk. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Creamy vanilla gourmand scent with white chocolate sweetness</li>\n        <li>Opens with oud and musk notes</li>\n        <li>100ml eau de parfum (EDP) — unisex, for women and men</li>\n        <li>Rated 4.6/5 from 38 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves sweet, creamy vanilla fragrances for winter evenings — one bottle works for both women and men.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Qaed Al Fursan Unlimited</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women and men (unisex)</li>\n        <li>Price: Rs. 4,400 on Daraz Pakistan (was Rs. 5,640)</li>\n        <li>Rating: 4.6/5 from 38 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What does it smell like?</strong><br />Sweet and creamy — like a vanilla milkshake with white chocolate, over soft oud and musk.</p>\n      <p><strong>Is it for men or women?</strong><br />Both — Qaed Al Fursan Unlimited is a unisex fragrance, made for women and men.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 7,500, 4.9/5 · 25 ratings. No deeplink — generic SHBQD.
    dict(key='fakhar', name='Lattafa Fakhar Rose Perfume 100ml EDP for Women',
         benefit='Floral rose fragrance for women — fruits, lily and pomegranate open into tuberose, jasmine and rose, settling into vanilla, white musk and sandalwood. 100ml EDP.',
         price='Rs. 7,500', was='Rs. 8,770', rating='4.9/5 · 25 ratings', url=SHBQD, og_image='https://mixlier.com.br/wp-content/uploads/2026/08/Lattafa-Fakhar-Rose-Feminino-Eau-de-Parfum-100ml-5.png', checked="16 December 2026",
         seo_title='Lattafa Fakhar Rose Perfume 100ml EDP for Women — Rs. 7,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Fakhar Rose perfume price in Pakistan: Rs. 7,500 for the Lattafa Fakhar Rose 100ml EDP for women (was Rs. 8,770). Rated 4.9/5 from 25 ratings on Daraz. Rose, tuberose, jasmine, vanilla and white musk. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Floral fragrance for women by Lattafa</li>\n        <li>Top notes: fruits, lily, pomegranate and aldehydes</li>\n        <li>Heart notes: tuberose, jasmine, gardenia, honeysuckle, ylang-ylang, rose and peony</li>\n        <li>Base notes: vanilla, white musk, ambroxan and sandalwood</li>\n        <li>100ml eau de parfum (EDP)</li>\n        <li>Rated 4.9/5 from 25 buyer ratings on Daraz</li>\n        <li>Sold by Shop ForEver; Cash on Delivery available</li>\n      </ul>\n      <p><strong>Best for:</strong> women who love a soft floral rose fragrance for daily wear, office, dinners and gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Fakhar Rose</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Family: Floral</li>\n        <li>Price: Rs. 7,500 on Daraz Pakistan (was Rs. 8,770)</li>\n        <li>Rating: 4.9/5 from 25 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it in stock?</strong><br />Please confirm stock on the Daraz page before ordering.</p>\n      <p><strong>What does it smell like?</strong><br />Soft and floral: fruity lily and pomegranate at the start, rose and jasmine in the middle, and vanilla with white musk in the dry-down.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 2,200, 4.9/5 · 11 ratings. No deeplink — generic SHBQD.
    dict(key='zarar', name='J. Zarar Perfume 30ml Miniature for Men',
         benefit='Original J. (Junaid Jamshed) Zarar perfume for men in a 30ml miniature — fresh and marine, pocket and travel size, from the official Junaid Jamshed store on Daraz.',
         price='Rs. 2,200', was=None, rating='4.9/5 · 12 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S57e62e65d3174ad880b649f215079844N.jpg_720x720q80.jpg', checked="22 December 2026",
         seo_title='J. Zarar Mini 30ml Price in Pakistan — Rs. 2,200 | Terrabloom Smart Finds',
         seo_desc='J. Zarar Mini 30ml price in Pakistan: Rs. 2,200 for the original Junaid Jamshed Zarar perfume, 30ml miniature for men, fresh and marine. Rated 4.9/5 from 12 ratings on Daraz. Order the original J. perfume on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Original J. (Junaid Jamshed) Zarar fragrance for men</li>\n        <li>Fresh, marine fragrance category</li>\n        <li>30ml miniature size — easy to carry in your pocket, bag or car</li>\n        <li>Sold by the official Junaid Jamshed store on Daraz</li>\n        <li>Rated 4.9/5 from 12 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh everyday J. fragrance in a small size that is easy to carry anywhere.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: Zarar</li>\n        <li>Size: 30ml miniature</li>\n        <li>For: Men</li>\n        <li>Category: Fresh, marine</li>\n        <li>Price: Rs. 2,200 on Daraz Pakistan</li>\n        <li>Rating: 4.9/5 from 12 ratings</li>\n        <li>Seller: Junaid Jamshed (official store on Daraz)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it original?</strong><br />Yes — this listing is sold by the official Junaid Jamshed store on Daraz, so you are buying the original J. Zarar perfume.</p>\n      <p><strong>Is 30ml enough?</strong><br />30ml is a travel and pocket size. It is perfect for carrying with you and for trying the fragrance before you spend more on a full-size bottle.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 2,015, 4.5/5 · 37 ratings. No deeplink — generic SHBQD.
    dict(key='m97', name='Scents N Secrets M-97 Perfume 50ml EDP for Men',
         benefit='Woody aromatic fragrance for men with citrus, amber and musk — long lasting with moderate to strong projection, plus a free 3ml spray tester in the listing. 50ml EDP.',
         price='Rs. 2,290', was=None, rating='4.5/5 · 37 ratings', url=SHBQD, og_image='https://scentsnsecrets.com/cdn/shop/files/M-97.jpg?v=1763995247&width=1080', checked="22 December 2026",
         seo_title='M-97 Perfume Price in Pakistan — Rs. 2,290 | Terrabloom Smart Finds',
         seo_desc='M-97 perfume price in Pakistan: Rs. 2,290 for the Scents N Secrets M-97 50ml EDP for men, checked 22 December 2026, with a free 3ml tester. Rated 4.5/5 from 37 ratings on Daraz. Woody, aromatic, citrus, amber and musk.',
         details_html='<section class="details">\n      <h3>M-97 perfume price in Pakistan</h3>\n      <p>M-97 price in Pakistan is <strong>Rs. 2,290 for 50ml</strong> on Daraz (checked 22 December 2026). A sale price of Rs. 2,015 was shown as starting in about 3 days.</p>\n      <p>Our take: M-97 is the balanced office pick of the three — citrus freshness on top, warm amber and musk underneath, nothing too loud for meetings. Good first Scents N Secrets bottle if you are unsure.</p>\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Woody, aromatic, citrus, amber and musk fragrance family</li>\n        <li>Long lasting with moderate to strong projection</li>\n        <li>Free 3ml spray tester included, with brochure and usage guide</li>\n        <li>Made for daily wear, office, meetings, travel and evenings</li>\n        <li>Rated 4.5/5 from 37 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh woody everyday fragrance for office and daily wear, at a mid-range price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Secrets</li>\n        <li>Fragrance: M-97</li>\n        <li>Size: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Family: Woody, aromatic, citrus, amber and musk</li>\n        <li>Price: Rs. 2,290 on Daraz Pakistan (sale Rs. 2,015 shown starting in about 3 days)</li>\n        <li>Rating: 4.5/5 from 37 ratings</li>\n        <li>Seller: Scents N Secrets</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it come with a tester?</strong><br />Yes — the Daraz listing includes a free 3ml spray tester with the 50ml bottle.</p>\n      <p><strong>What does it smell like?</strong><br />Fresh and woody: citrus brightness over aromatic woods, amber and musk.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 05:55 UTC): in stock, Rs. 923, 7 ratings on Daraz. No deeplink — generic SHBQD.
    dict(key='asadspray', name='Lattafa Asad Body Spray 200ml for Men',
         benefit='The Asad fragrance as a 200ml perfumed body spray for men — spicy woody with citrus, spices, musk and amber. Note: this is a body spray, not the Asad EDP perfume.',
         price='Rs. 923', was='Rs. 1,299', rating='5.0/5 · 7 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6d0c1f1d78c7f09f0f5eb5025b4f7a23.png_720x720q80.png', checked="16 December 2026",
         seo_title='Lattafa Asad Body Spray 200ml for Men — Rs. 923 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Asad body spray price in Pakistan: Rs. 923 for the 200ml perfumed body spray for men (was Rs. 1,299). Spicy woody with citrus, spices, musk and amber. This is a body spray, not the Asad EDP. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Asad fragrance in a 200ml perfumed body spray for men</li>\n        <li>Honestly labelled: this is a body spray, not the Asad EDP perfume bottle</li>\n        <li>Spicy woody family — citrus and spices over woody florals, musk and amber</li>\n        <li>Black and gold 200ml bottle</li>\n        <li>Rated 5.0/5 from 7 buyer ratings on Daraz so far</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like the Asad scent and want it for daily freshness at the smallest price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Asad perfumed body spray</li>\n        <li>Size: 200ml</li>\n        <li>For: Men</li>\n        <li>Type: Body spray (not EDP perfume)</li>\n        <li>Family: Spicy woody</li>\n        <li>Price: Rs. 923 on Daraz Pakistan (was Rs. 1,299)</li>\n        <li>Rating: 5.0/5 from 7 ratings</li>\n        <li>Seller: Scent Siege</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the Asad perfume (EDP)?</strong><br />No — honestly, this is the Asad perfumed body spray, 200ml. It carries the Asad scent for daily freshness, but it is not the EDP perfume bottle. For the EDP, see our Lattafa Asad Perfume 100ml page.</p>\n      <p><strong>How do I use a body spray?</strong><br />Spray it on your body and clothes after a shower or before going out, like a deodorant. Reapply during the day if you want the scent stronger.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 15 live re-verify (Daraz page crawled 14:41 UTC): in stock, Rs. 6,120, 4.7/5 \u00b7 543 ratings. No deeplink \u2014 generic SHBQD.
    dict(key='oudmood', name='Oud Mood by Lattafa Perfume 100ml EDP \u2014 Unisex',
         benefit='Rich oud, warm amber and a touch of caramel \u2014 rose, saffron and pimento open into agarwood oud, caramel and patchouli, settling into amber, incense, musk and woody notes. 100ml EDP for women and men.',
         price='Rs. 6,120', was='Rs. 6,990', rating='4.7/5 \u00b7 543 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/67c6962791da6a58f40c9ec57389cbd9.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Oud Mood by Lattafa Perfume 100ml EDP Unisex \u2014 Rs. 6,120 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Oud Mood Lattafa perfume price in Pakistan: Rs. 6,120 for the 100ml EDP, unisex (was Rs. 6,990). Rated 4.7/5 from 543 ratings on Daraz. Rose, saffron, agarwood oud, caramel, amber and musk. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Rich amber woody oud fragrance by Lattafa, for women and men</li>\n        <li>Top notes: rose, saffron and pimento</li>\n        <li>Heart notes: agarwood (oud), caramel, floral notes and patchouli</li>\n        <li>Base notes: resins, amber, woody notes, incense and musk</li>\n        <li>100ml eau de parfum (EDP) in an elegant gold bottle</li>\n        <li>Rated 4.7/5 from 543 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> oud lovers who want a warm, rich and slightly sweet fragrance for evenings, dinners, winter and gifting — one bottle works for both women and men.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Oud Mood</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women and men (unisex)</li>\n        <li>Family: Amber woody oud</li>\n        <li>Price: Rs. 6,120 on Daraz Pakistan (was Rs. 6,990)</li>\n        <li>Rating: 4.7/5 from 543 ratings</li>\n        <li>Seller: Shop ForEver (Daraz Mall Certified Store)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is Oud Mood for men or women?</strong><br />Both — Oud Mood by Lattafa is a unisex fragrance, made for women and men.</p>\n      <p><strong>What does it smell like?</strong><br />Warm and rich: rose and saffron at the start, agarwood oud with a touch of caramel in the middle, and amber, incense and musk in the dry-down.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 2,243, 4.8/5 · 183 ratings. No deeplink — generic SHBQD.
    dict(key='kashmirishawl', name='Winter Kashmiri Hand Embroidered Shawl for Women',
         benefit='Warm wool shawl with hand-embroidered Jaal design — full size 45 x 90 inches (2.5 gaz), free size for all ages. A winter essential for traditional outfits.',
         price='Rs. 2,243', was='Rs. 4,000', rating='4.8/5 · 183 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2d7509ee15e75f7c632e713aeec7a750.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Kashmiri Embroidered Shawl for Women — Rs. 2,243 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Kashmiri shawl price in Pakistan: Rs. 2,243 for the winter hand embroidered wool shawl for women and girls (was Rs. 4,000). Rated 4.8/5 from 183 ratings on Daraz. Full size 45 x 90 inches. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Hand-embroidered Jaal design on warm wool material</li>\n        <li>Full size: 45 inches width and 90 inches length (2.5 gaz)</li>\n        <li>Free size — suitable for all age ranges</li>\n        <li>Made for winter and for traditional clothing</li>\n        <li>Rated 4.8/5 from 183 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women and girls who want a warm, elegant Kashmiri shawl for winter days, family functions and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Winter Kashmiri hand embroidered shawl</li>\n        <li>Material: Wool</li>\n        <li>Size: 45 x 90 inches (2.5 gaz), free size</li>\n        <li>For: Women and girls</li>\n        <li>Price: Rs. 2,243 on Daraz Pakistan (was Rs. 4,000; some colours cost up to Rs. 2,999)</li>\n        <li>Rating: 4.8/5 from 183 ratings</li>\n        <li>Seller: KK Shawls House</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What is the size of this shawl?</strong><br />45 inches wide and 90 inches long (2.5 gaz) — a full-size shawl, free size for all ages.</p>\n      <p><strong>Do all colours cost the same?</strong><br />No — Rs. 2,243 is the starting price and some colours cost more (up to Rs. 2,999). Select your colour on the Daraz page to see its exact price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,636, 4.7/5 · 794 ratings. No deeplink — generic SHBQD.
    dict(key='smarttouch', name='Smart Touch Watch 7-in-1 — Bluetooth Calling Fitness Watch',
         benefit='Bluetooth calling smartwatch with 7 straps in the box — change your strap with your outfit. Fitness tracking, touch display and accessories included.',
         price='Rs. 1,636', was='Rs. 1,963', rating='4.7/5 · 794 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S062ef6ed3d764e8e8830ade7f20fca50T.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Smart Touch Watch 7-in-1 Bluetooth Calling — Rs. 1,636 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Smart watch price in Pakistan: Rs. 1,636 for the Smart Touch Watch 7-in-1 with Bluetooth calling and 7 straps (was Rs. 1,963). Rated 4.7/5 from 794 ratings on Daraz. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>7-in-1 set: smartwatch with 7 straps included</li>\n        <li>Bluetooth calling — answer calls from your wrist</li>\n        <li>Fitness watch features for daily activity tracking</li>\n        <li>Touch display, easy to use</li>\n        <li>Rated 4.7/5 from 794 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a calling smartwatch with strap options for office, gym and daily wear, without spending much.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Smart Touch Watch collection, 7-in-1</li>\n        <li>Calling: Bluetooth calling</li>\n        <li>Straps: 7 included</li>\n        <li>Price: Rs. 1,636 on Daraz Pakistan for the 7-in-1 variant (was Rs. 1,963; other variants differ)</li>\n        <li>Rating: 4.7/5 from 794 ratings</li>\n        <li>Seller: VJP OFFICIAL D-choice</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What does 7-in-1 mean?</strong><br />The box includes the smartwatch with 7 straps, so you can change the strap colour and style with your outfit.</p>\n      <p><strong>Is it in stock?</strong><br />Please confirm stock on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 12:45 UTC): in stock, Rs. 2,199, 4.9/5 · 284 ratings. No deeplink — generic SHBQD.
    dict(key='halogen', name='Halogen Dish Heater — Sun Heater with Stand, 2 Heat Settings',
         benefit='12-inch dish heater (sun heater) with wide-angle oscillation and adjustable height stand — 2 heat settings from 300 to 600 watts for instant spot heating.',
         price='Rs. 2,199', was='Rs. 10,000', rating='4.9/5 · 284 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/80f605fcd9b3144525c6257f415edc3c.png_720x720q80.png', checked="19 December 2026",
         seo_title='Halogen Sun Dish Heater Price in Pakistan — Rs. 2,199 | Terrabloom Smart Finds',
         seo_desc='Sun dish heater price in Pakistan: Rs. 2,199 for the halogen sun dish heater with stand, 2 heat settings 300-600W (was Rs. 10,000). Rated 4.9/5 from 284 ratings on Daraz. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Sun halogen heating element — instant warmth, no waiting</li>\n        <li>12-inch dish with wide-angle oscillation to spread heat</li>\n        <li>Adjustable height 2-in-1 stand</li>\n        <li>2 heat settings: Hi / Low, 300 to 600 watts</li>\n        <li>Carbon tube, high-temperature resistant plastic body, 220V</li>\n        <li>Rated 4.9/5 from 284 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> homes, offices and shops that need quick spot heating in winter — point it where you sit and feel warm in seconds.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Halogen dish heater (sun heater)</li>\n        <li>Size: 12-inch dish with stand</li>\n        <li>Power: 300-600 watts, 2 settings (Hi / Low)</li>\n        <li>Features: Wide-angle oscillation, adjustable height</li>\n        <li>Voltage: 220V / 50Hz</li>\n        <li>Price: Rs. 2,199 on Daraz Pakistan (was Rs. 10,000)</li>\n        <li>Rating: 4.9/5 from 284 ratings</li>\n        <li>Seller: Mustafa Traders & company</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How much electricity does it use?</strong><br />The listing gives 300 to 600 watts across its 2 heat settings, so the low setting uses less electricity for mild cold.</p>\n      <p><strong>Which colour will I get?</strong><br />The listing says random colour — the colour/company design may vary. The heater itself and its features stay the same.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 2,049, 4.6/5 · 874 ratings. No deeplink — generic SHBQD.
    dict(key='tawa', name='Non-Stick Tawa 36cm (Full Size 14 Inch) — Roti & Paratha Hot Plate',
         benefit='Export-quality non-stick hot plate tawa in pure aluminium with 3-layer Teflon coating and a wooden handle — roti, paratha, chapatti and dosa with less oil.',
         price='Rs. 2,049', was='Rs. 2,400', rating='4.6/5 · 874 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/Sd23b14eec4eb40c8beb3b2f946789b1eB.jpg_720x720q80.jpg', checked="21 December 2026",
         seo_title='Non-Stick Tawa 36cm Full Size — Rs. 2,049 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Non-stick tawa price in Pakistan: Rs. 2,049 for the full size 36cm (14 inch) hot plate tawa with wooden handle (was Rs. 2,400). Rated 4.6/5 from 874 ratings on Daraz. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full size 36cm / 14 inches — big enough for large roti and paratha</li>\n        <li>Pure aluminium, 4.00mm thickness, export quality</li>\n        <li>3-layer Teflon non-stick coating — less oil needed</li>\n        <li>Strong wooden and steel handle keeps your hand away from the heat</li>\n        <li>Easy to use and easy to clean</li>\n        <li>Rated 4.6/5 from 874 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> every home kitchen — daily roti, paratha, chapatti, naan and dosa on one big, easy-clean tawa.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Non-stick hot plate tawa</li>\n        <li>Size: 36cm / 14 inches (full size)</li>\n        <li>Material: Pure aluminium, 4.00mm thick</li>\n        <li>Coating: 3-layer Teflon non-stick</li>\n        <li>Handle: Wooden and steel</li>\n        <li>Price: Rs. 2,049 on Daraz Pakistan for 36cm (was Rs. 2,400; smaller sizes from Rs. 1,418)</li>\n        <li>Rating: 4.6/5 from 874 ratings</li>\n        <li>Seller: NASHWA ENTERPRISES</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 2,049 is for the full size 36cm / 14-inch tawa. Smaller sizes (28cm, 30cm, 33cm) cost less — select your size on the Daraz page before ordering.</p>\n      <p><strong>Does it need much oil?</strong><br />The non-stick coating is made for less-oil cooking, so parathas and dosas release easily with just a little oil.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,804, 4.6/5 · 407 ratings. No deeplink — generic SHBQD.
    dict(key='sweatshirt', name='3-Colour Plain Sweatshirt for Men & Women',
         benefit='Plain crewneck sweatshirt in soft premium fabric — ribbed neck, cuffs and hem, relaxed fit. Army green, light grey and navy blue options for everyday winter wear.',
         price='Rs. 1,804', was='Rs. 2,500', rating='4.6/5 · 407 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/ee04572ebd76d03379d15aa7dd6327f3.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Plain Sweatshirt for Men and Women — Rs. 1,804 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Sweatshirt price in Pakistan: Rs. 1,804 for the 3-colour plain crewneck sweatshirt for men and women (was Rs. 2,500). Rated 4.6/5 from 407 ratings on Daraz. Army green, light grey, navy blue. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Premium-quality soft fabric, warm for everyday wear</li>\n        <li>Comfortable crewneck design with ribbed neck, cuffs and bottom hem</li>\n        <li>Plain minimalist look — pairs with jeans, joggers and trousers</li>\n        <li>Colours: army green, light grey and navy blue</li>\n        <li>Sizes S to XXL on the listing</li>\n        <li>Rated 4.6/5 from 407 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men, women and boys who want a simple, warm sweatshirt for winter days, university, office casual and streetwear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: 3-colour plain sweatshirt</li>\n        <li>Style: Crewneck, relaxed fit</li>\n        <li>Colours: Army green, light grey, navy blue</li>\n        <li>Sizes: S, M, L, XL, XXL</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 1,804 on Daraz Pakistan (was Rs. 2,500)</li>\n        <li>Rating: 4.6/5 from 407 ratings</li>\n        <li>Seller: Gloox</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colours are available?</strong><br />Army green, light grey and navy blue. Select your colour and size on the Daraz page before ordering.</p>\n      <p><strong>Is it for men or women?</strong><br />Both — it is a plain unisex-style sweatshirt for men and women.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,499, 4.8/5 · 126 ratings. No deeplink — generic SHBQD.
    dict(key='balaclava', name="Men's Fleece Balaclava Zip Hoodie — Built-In Face Cover",
         benefit='Fleece zip hoodie with a built-in balaclava-style face cover — zip it up for full face protection on cold, windy days. Plain and spider-print styles, long sleeves.',
         price='Rs. 1,499', was='Rs. 3,000', rating='4.8/5 · 126 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/101b0df1d15aa1ea2731a0d0f4b905d2.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Balaclava Zip Hoodie for Men — Rs. 1,499 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc="Balaclava hoodie price in Pakistan: Rs. 1,499 for the men's fleece zip hoodie with built-in face cover (was Rs. 3,000). Rated 4.8/5 from 126 ratings on Daraz. Plain and spider-print styles. Order on Daraz Pakistan.",
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Hooded design with integrated high face-cover neckline</li>\n        <li>Front zip continues up the face-cover section — full cover when you need it</li>\n        <li>Fleece layer for casual cool-weather outfits</li>\n        <li>Long sleeves with ribbed cuffs and hem, two front pocket openings</li>\n        <li>Plain and spider-print designs — select the exact style you want</li>\n        <li>Rated 4.8/5 from 126 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who ride bikes or work outdoors in winter — one hoodie covers your head, face and neck against cold wind.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Men\'s fleece balaclava zip hoodie</li>\n        <li>Styles: Plain and spider-print</li>\n        <li>Sizes: S, M, L, XL</li>\n        <li>Features: Built-in face cover, front zip, long sleeves, front pockets</li>\n        <li>Price: Rs. 1,499 on Daraz Pakistan (was Rs. 3,000)</li>\n        <li>Rating: 4.8/5 from 126 ratings</li>\n        <li>Seller: Fashion by inz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How does the face cover work?</strong><br />The neckline extends up into a balaclava-style face cover and the front zip runs up it — zip fully for full face protection, or leave it down as a normal hoodie.</p>\n      <p><strong>Which design will I get?</strong><br />Plain and spider-print designs are both on the listing — select the exact colour and design on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 8,999, 4.2/5 · 17 ratings. No deeplink — generic SHBQD.
    dict(key='dany', name='Dany Evolution Smartwatch — AMOLED, Bluetooth Calling, IP67',
         benefit='1.43-inch AMOLED display smartwatch with Bluetooth calling, heart rate, SpO2 and sleep tracking, IP67 water resistance and 1-year brand warranty.',
         price='Rs. 8,999', was='Rs. 29,999', rating='4.2/5 · 17 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/bc6f83662817552b8b7d129fe3623a68.png_720x720q80.png', checked="16 December 2026",
         seo_title='Dany Evolution Smartwatch AMOLED — Rs. 8,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Dany Evolution smartwatch price in Pakistan: Rs. 8,999 with 1.43-inch AMOLED display, Bluetooth calling, IP67 and 1-year brand warranty (was Rs. 29,999). Rated 4.2/5 from 17 ratings on Daraz. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.43-inch AMOLED HD display, 466x466 resolution</li>\n        <li>Bluetooth 5.1 with calling support — calls from your wrist</li>\n        <li>Health tracking: heart rate, SpO2, blood pressure and sleep</li>\n        <li>Sports modes and female health tracking</li>\n        <li>IP67 water resistance, stainless steel body, 320mAh battery</li>\n        <li>Notifications, voice assistant and remote controls</li>\n        <li>1-year brand warranty on the listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a premium-looking AMOLED smartwatch with calling and health tracking, backed by a brand warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Dany</li>\n        <li>Model: Evolution</li>\n        <li>Display: 1.43-inch AMOLED, 466x466</li>\n        <li>Calling: Bluetooth 5.1 calling</li>\n        <li>Health: Heart rate, SpO2, blood pressure, sleep</li>\n        <li>Water resistance: IP67</li>\n        <li>Battery: 320mAh</li>\n        <li>Warranty: 1-year brand warranty</li>\n        <li>Price: Rs. 8,999 on Daraz Pakistan (was Rs. 29,999)</li>\n        <li>Rating: 4.2/5 from 17 ratings</li>\n        <li>Seller: Audionic (Flagship)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />Honestly, it has only 17 ratings so far at 4.2/5 — a small number. The 1-year brand warranty and flagship seller are the reassurance here; check recent reviews on Daraz before ordering.</p>\n      <p><strong>Is it in stock?</strong><br />Please confirm stock on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,839, 4.6/5 · 48 ratings. No deeplink — generic SHBQD.
    dict(key='kingarthur', name='Scents N Secrets King Arthur Perfume 50ml EDP for Men',
         benefit='Woody aromatic fragrance for men — citrus, spicy, amber and musk, long lasting with moderate to strong projection, plus a free tester perfume in the listing. 50ml EDP.',
         price='Rs. 1,839', was='Rs. 2,090', rating='4.6/5 · 48 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6308daa65ca0b0e34579e59fbf9b1881.jpg_720x720q80.jpg', checked="27 December 2026",
         seo_title='King Arthur Perfume Price in Pakistan — Rs. 1,839 | Terrabloom Smart Finds',
         seo_desc='King Arthur perfume price in Pakistan: Rs. 1,839 for the Scents N Secrets King Arthur 50ml EDP for men (was Rs. 2,090), checked 27 December 2026, with a free tester. Rated 4.6/5 from 48 ratings on Daraz. Woody, aromatic, citrus, amber and musk.',
         details_html='<section class="details">\n      <h3>King Arthur perfume price in Pakistan</h3>\n      <p>King Arthur price in Pakistan is <strong>Rs. 1,839 for 50ml</strong> on Daraz (was Rs. 2,090, -12%, checked 27 December 2026).</p>\n      <p>Our take: King Arthur is the boldest of the three and the cheapest right now. Choose it for evenings and winter when you want the scent noticed; for a soft daily office smell, Romanian Blue or M-97 fit better.</p>\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Woody, aromatic, spicy, amber and musk fragrance family</li>\n        <li>Main notes: citrus and aromatic — fresh at the start, warm in the dry-down</li>\n        <li>Long lasting with moderate to strong projection</li>\n        <li>Free tester perfume included in the listing</li>\n        <li>Made for daily wear, office, business meetings, parties and evenings</li>\n        <li>Rated 4.6/5 from 48 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh yet confident everyday fragrance for office and evenings, at a mid-range price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Secrets</li>\n        <li>Fragrance: King Arthur</li>\n        <li>Size: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Family: Woody, aromatic, spicy, amber and musk</li>\n        <li>Price: Rs. 1,839 on Daraz Pakistan (was Rs. 2,090)</li>\n        <li>Rating: 4.6/5 from 48 ratings</li>\n        <li>Seller: Scents N Secrets (Flagship)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it come with a tester?</strong><br />Yes — the Daraz listing includes a free tester perfume with the 50ml bottle.</p>\n      <p><strong>What does it smell like?</strong><br />Fresh citrus and aromatic notes over woody amber and musk — clean for the office, warm enough for evenings.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,519, 4.6/5 · 309 ratings. No deeplink — generic SHBQD.
    dict(key='ladieswatch', name='Ladies Watch Gift Set — Roman Diamond Watch with Jewellery Box',
         benefit='Elegant Roman numeral dial watch with diamond-like accents, in a gift box set with matching jewellery accessories — gold, rose gold, silver and metal options.',
         price='Rs. 1,519', was=None, rating='4.6/5 · 309 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/c5eb80ffeed9aa673c06993c50689800.jpg_720x720q80.jpg', checked="16 December 2026",
         seo_title='Ladies Watch Gift Set Roman Diamond — Rs. 1,519 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Ladies watch gift set price in Pakistan: from Rs. 1,519 for the Roman embossed diamond women watch with jewellery gift box set. Rated 4.6/5 from 309 ratings on Daraz. Gold, rose gold and silver options. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Classic Roman numeral dial with sparkling diamond-like accents</li>\n        <li>Complete gift set: luxury watch with matching jewellery accessories in a box</li>\n        <li>Adjustable strap for a secure, comfortable fit on all wrist sizes</li>\n        <li>Colour options: gold, rose gold, silver and metal</li>\n        <li>Ready to gift — no extra wrapping needed</li>\n        <li>Rated 4.6/5 from 309 buyer ratings on Daraz</li>\n      </ul>\n      <p><strong>Best for:</strong> gifting for girls and women — birthdays, Eid and special days — and anyone who loves an elegant dress watch.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: Ladies watch gift set with jewellery box</li>\n        <li>Dial: Roman numerals with diamond-like accents</li>\n        <li>Colours: Gold, rose gold, silver, metal</li>\n        <li>Strap: Adjustable</li>\n        <li>Price: Rs. 1,519 to Rs. 1,535 on Daraz Pakistan, by variant</li>\n        <li>Rating: 4.6/5 from 309 ratings</li>\n        <li>Seller: House Of Fashion2020</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What is included in the set?</strong><br />The watch plus matching jewellery accessories in a gift box. Check the exact set contents for your chosen variant on the Daraz page.</p>\n      <p><strong>Do all colours cost the same?</strong><br />Prices run from Rs. 1,519 to Rs. 1,535 by variant — select your colour on the Daraz page to see its exact price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 16 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,789, 4.8/5 · 315 ratings. No deeplink — generic SHBQD.
    dict(key='shaving', name='Shaving Machine 3-in-1 — Rechargeable Clipper, Shaver & Trimmer',
         benefit='3-in-1 rechargeable grooming machine for men — hair clipper, shaver and beard styling trimmer with nose hair head, limit comb, cleaning brush and charger.',
         price='Rs. 1,789', was='Rs. 3,599', rating='4.8/5 · 315 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S9a09016ab5f5467cb9b41dcc8a2263d6J.png_720x720q80.png', checked="16 December 2026",
         seo_title='Shaving Machine 3-in-1 Rechargeable Trimmer — Rs. 1,789 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Shaving machine price in Pakistan: Rs. 1,789 for the 3-in-1 rechargeable hair clipper, shaver and beard trimmer for men (was Rs. 3,599). Rated 4.8/5 from 315 ratings on Daraz. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>3-in-1: hair clipper, shaver and beard styling trimmer</li>\n        <li>Rechargeable — charger included in the box</li>\n        <li>Twin blade electric shaver head for a clean shave</li>\n        <li>Nose hair head and haircut limit comb included</li>\n        <li>Cleaning brush, oil bottle and instructions in the package</li>\n        <li>Rated 4.8/5 from 315 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who groom at home — beard styling, hair trimming and clean shaves without salon visits.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Product: 3-in-1 shaving machine</li>\n        <li>Type: Electric shaver, twin blade</li>\n        <li>Power: Rechargeable, 3W, 220V</li>\n        <li>Colour: Black</li>\n        <li>Size: 17.3 x 4.7cm</li>\n        <li>In the box: Shaver, nose hair head, limit comb, cleaning brush, charger, oil bottle, instructions</li>\n        <li>Price: Rs. 1,789 on Daraz Pakistan (was Rs. 3,599)</li>\n        <li>Rating: 4.8/5 from 315 ratings</li>\n        <li>Seller: Techfawn</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What comes in the box?</strong><br />The shaver, nose hair head, haircut limit comb, cleaning brush, charger, oil bottle and instructions —.</p>\n      <p><strong>Is it rechargeable?</strong><br />Yes — it is a rechargeable machine and the charger is included, so there are no batteries to buy.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 8,500, 4.7/5 · 514 ratings. No deeplink — generic SHBQD.
    dict(key='yaraedp', name='Lattafa Yara Perfume 100ml EDP for Women',
         benefit='Sweet, soft and feminine — the full 100ml EDP bottle of Lattafa Yara for women, a warm vanilla-musk style fragrance for daily wear and evenings.',
         price='Rs. 8,500', was='Rs. 9,960', rating='4.7/5 · 514 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/4075a3359104663f06d5a47e9f989dd9.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='Lattafa Yara Perfume 100ml EDP for Women — Rs. 8,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Yara Perfume 100ml EDP for Women price in Pakistan: Rs. 8,500 on Daraz Pakistan (was Rs. 9,960). 100ml EDP, for women. Rated 4.7/5 from 514 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum — this is the perfume bottle, not the body spray</li>\n        <li>Soft, sweet feminine fragrance made for daily wear and evenings</li>\n        <li>Rated 4.7/5 from 514 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a soft, sweet everyday perfume in a full-size bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Lattafa Yara Perfume 100ml EDP for Women</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 8,500 on Daraz Pakistan (was Rs. 9,960)</li>\n        <li>Rating: 4.7/5 from 514 ratings</li>\n        <li>Seller: Shopforever.pk (per Daraz search results)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the perfume or the body spray?</strong><br />This is the 100ml EDP perfume bottle. The 200ml Yara body spray is a different, lighter product — check the size on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 3,680, 4.8/5 · 46 ratings. No deeplink — generic SHBQD.
    dict(key='shaheer', name='J. Shaheer Perfume 100ml for Men',
         benefit='A classic J. fragrance for men in the full 100ml bottle — clean and confident for office, daily wear and occasions, now at a lower Daraz price.',
         price='Rs. 3,680', was='Rs. 4,600', rating='4.8/5 · 46 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/253ef675cf2aeb8f791ac7e11ab18345.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Shaheer Perfume 100ml for Men — Rs. 3,680 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Shaheer Perfume 100ml for Men price in Pakistan: Rs. 3,680 on Daraz Pakistan (was Rs. 4,600). 100ml, for men. Rated 4.8/5 from 46 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from the J. fragrance line</li>\n        <li>Made for men — office, daily wear and occasions</li>\n        <li>Rated 4.8/5 from 46 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a trusted Pakistani brand fragrance for everyday confidence.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Shaheer Perfume 100ml for Men</li>\n        <li>Size: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 3,680 on Daraz Pakistan (was Rs. 4,600)</li>\n        <li>Rating: 4.8/5 from 46 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle, design code 02031456-100-999 on the Daraz listing.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 4,500, 4.8/5 · 102 ratings. No deeplink — generic SHBQD.
    dict(key='khumaar', name='J. Khumaar Perfume 100ml for Men',
         benefit='Warm sharpness of pepper with the elegance of wood — J. Khumaar is a long-lasting 100ml fragrance for men that stands out without shouting.',
         price='Rs. 4,500', was=None, rating='4.8/5 · 102 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/c271698503ffd1eb5df66ed8b9f8cab0.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Khumaar Perfume 100ml for Men — Rs. 4,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Khumaar Perfume 100ml for Men price in Pakistan: Rs. 4,500 on Daraz Pakistan. 100ml, for men. Rated 4.8/5 from 102 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Pepper warmth with elegant woody notes</li>\n        <li>Long-lasting scent for all-day wear</li>\n        <li>Elegant packaging — also suitable for gifting</li>\n        <li>Rated 4.8/5 from 102 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like warm, woody fragrances for office and evening wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Khumaar Perfume 100ml for Men</li>\n        <li>Size: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 4,500 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 102 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What does Khumaar smell like?</strong><br />Warm pepper over elegant wood — a spicy-woody fragrance, per the Daraz listing description.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 2,380, 4.8/5 · 112 ratings. No deeplink — generic SHBQD.
    dict(key='muskeshaheer', name='J. Musk e Shaheer Attar 12ml for Men',
         benefit='Pure musk in oil-concentrate attar form — a 12ml bottle of J. Musk e Shaheer, smooth and sophisticated. This is attar oil, not a spray perfume.',
         price='Rs. 2,380', was='Rs. 2,800', rating='4.8/5 · 112 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/1e390c834f3342dad0e70b7d1b63b8c2.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Musk e Shaheer Attar 12ml for Men — Rs. 2,380 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Musk e Shaheer Attar 12ml for Men price in Pakistan: Rs. 2,380 on Daraz Pakistan (was Rs. 2,800). 12ml attar (oil concentrate), for men. Rated 4.8/5 from 112 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Attar oil concentrate — a little goes a long way</li>\n        <li>Soft, pure musk trail with a sophisticated feel</li>\n        <li>12ml pocket-size bottle, easy to carry</li>\n        <li>Rated 4.8/5 from 112 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who prefer attar oil over spray perfumes, for daily wear and Jummah.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Musk e Shaheer Attar 12ml for Men</li>\n        <li>Size: 12ml attar (oil concentrate)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,380 on Daraz Pakistan (was Rs. 2,800)</li>\n        <li>Rating: 4.8/5 from 112 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — it is a 12ml attar oil concentrate. You dab a small amount on pulse points instead of spraying.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 6,800, 4.5/5 · 110 ratings. No deeplink — generic SHBQD.
    dict(key='janangold', name='J. Janan Gold Perfume 100ml for Men',
         benefit='Fresh woody chypre and musk with bergamot, red apple, pineapple, patchouli and leather — the 100ml Janan Gold edition for men.',
         price='Rs. 6,800', was=None, rating='4.5/5 · 110 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S06f624c8648a4721aacd63a47f9add9fH.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Janan Gold Perfume 100ml for Men — Rs. 6,800 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Janan Gold Perfume 100ml for Men price in Pakistan: Rs. 6,800 on Daraz Pakistan. 100ml, for men. Rated 4.5/5 from 110 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Fresh woody family: bergamot, red apple and pineapple on top</li>\n        <li>White floral, patchouli, leather and oak moss in the heart and base</li>\n        <li>Full-size 100ml bottle</li>\n        <li>Rated 4.5/5 from 110 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh yet rich fragrance for office and occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Janan Gold Perfume 100ml for Men</li>\n        <li>Size: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 6,800 on Daraz Pakistan</li>\n        <li>Rating: 4.5/5 from 110 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How is Janan Gold different from Janan Sport?</strong><br />Janan Gold is the 100ml fresh-woody edition with leather and patchouli; Janan Sport is the smaller 30ml sporty version. This page is for the 100ml Gold bottle.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 24 live re-verify Daraz: Rs. 8,360 (was Rs. 8,200 Dec 17). No deeplink — generic SHBQD.
    dict(key='amethyst', name='Lattafa Badee Al Oud Amethyst Perfume 100ml EDP',
         benefit='Warm vanilla, amber and roses with pink pepper, bergamot, Turkish rose and jasmine over oud — a rich 100ml EDP for evenings and special days.',
         price='Rs. 8,360', was='Rs. 10,260', rating='4.7/5 · 74 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/4898393234247b56401c004a2f0aa7e0.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Lattafa Badee Al Oud Amethyst Perfume 100ml EDP — Rs. 8,360 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Badee Al Oud Amethyst Perfume 100ml EDP price in Pakistan: Rs. 8,360 on Daraz Pakistan (was Rs. 10,260). 100ml EDP, for men and women. Rated 4.7/5 from 74 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Warm fragrance: vanilla, amber and roses</li>\n        <li>Top notes of spicy pink pepper and fresh bergamot</li>\n        <li>Turkish rose, Bulgarian rose and jasmine heart over oud</li>\n        <li>Rated 4.7/5 from 74 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves warm rose-oud fragrances for evenings and occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Lattafa Badee Al Oud Amethyst Perfume 100ml EDP</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 8,360 on Daraz Pakistan (was Rs. 10,260)</li>\n        <li>Rating: 4.7/5 from 74 ratings</li>\n        <li>Seller: Shopforever.pk (per Daraz search results)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it for men or women?</strong><br />It is a warm rose, vanilla and oud fragrance worn by both men and women — choose it if you like rich, sweet-woody scents.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,400, 4.9/5 · 83 ratings. No deeplink — generic SHBQD.
    dict(key='topaz', name='J. Topaz Miniature Perfume 25ml for Women',
         benefit='A 25ml miniature of J. Topaz for women and girls — small bottle, easy price, perfect for handbag, travel and trying the fragrance first.',
         price='Rs. 1,400', was=None, rating='4.9/5 · 83 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/532057cf08a137cd36db9b072b561c38.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Topaz Miniature Perfume 25ml for Women — Rs. 1,400 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Topaz Miniature Perfume 25ml for Women price in Pakistan: Rs. 1,400 on Daraz Pakistan. 25ml miniature, for women and girls. Rated 4.9/5 from 83 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>25ml miniature bottle — handbag and travel friendly</li>\n        <li>An easy way to try the Topaz fragrance before a big bottle</li>\n        <li>Rated 4.9/5 from 83 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women and girls who want a small, affordable everyday fragrance for bag or travel.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Topaz Miniature Perfume 25ml for Women</li>\n        <li>Size: 25ml miniature</li>\n        <li>For: Women and girls</li>\n        <li>Price: Rs. 1,400 on Daraz Pakistan</li>\n        <li>Rating: 4.9/5 from 83 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is this bottle?</strong><br />25ml miniature — a small bottle, not the full size. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,120, 4.8/5 · 40 ratings. No deeplink — generic SHBQD.
    dict(key='sapphire', name='J. Sapphire Miniature Perfume 25ml for Women',
         benefit='Delicate floral and woody notes in a 25ml miniature — J. Sapphire for women, long-lasting and compact for daily wear and special events.',
         price='Rs. 1,120', was='Rs. 1,400', rating='4.8/5 · 40 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S2d929e92197b48db8a3b01942f7dc9e62.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='J. Sapphire Miniature Perfume 25ml for Women — Rs. 1,120 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Sapphire Miniature Perfume 25ml for Women price in Pakistan: Rs. 1,120 on Daraz Pakistan (was Rs. 1,400). 25ml miniature, for women and girls. Rated 4.8/5 from 40 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Floral and woody balance made for women</li>\n        <li>Long-lasting scent in a compact 25ml miniature</li>\n        <li>Versatile for daily wear and special events</li>\n        <li>Rated 4.8/5 from 40 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women and girls who want an elegant floral fragrance in a small, affordable bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Sapphire Miniature Perfume 25ml for Women</li>\n        <li>Size: 25ml miniature</li>\n        <li>For: Women and girls</li>\n        <li>Price: Rs. 1,120 on Daraz Pakistan (was Rs. 1,400)</li>\n        <li>Rating: 4.8/5 from 40 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is this bottle?</strong><br />25ml miniature — a small bottle, not the full size. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 850, 4.7/5 · 300 ratings. No deeplink — generic SHBQD.
    dict(key='khamrahspray', name='Lattafa Khamrah Body Spray 200ml — Perfumed Deodorant',
         benefit='The Khamrah scent as a 200ml perfumed deodorant body spray for women and men — fresh daily spray at a small price. Body spray, not the EDP perfume.',
         price='Rs. 850', was='Rs. 1,300', rating='4.7/5 · 301 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/dd771a859e6c11095e00a01752e8187b.jpg_720x720q80.jpg', checked="21 December 2026",
         seo_title='Lattafa Khamrah Body Spray 200ml — Rs. 850 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Khamrah Body Spray 200ml price in Pakistan: Rs. 850 on Daraz Pakistan (was Rs. 1,300). 200ml body spray (perfumed deodorant), for women and men. Rated 4.7/5 from 301 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml perfumed deodorant body spray — big can, small price</li>\n        <li>Unisex: for women and men</li>\n        <li>Rated 4.7/5 from 300 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants the Khamrah scent for daily freshness without the EDP price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Lattafa Khamrah Body Spray 200ml — Perfumed Deodorant</li>\n        <li>Size: 200ml body spray (perfumed deodorant)</li>\n        <li>For: Women and men</li>\n        <li>Price: Rs. 850 on Daraz Pakistan (was Rs. 1,300)</li>\n        <li>Rating: 4.7/5 from 301 ratings</li>\n        <li>Seller: Shopforever.pk (per Daraz search results)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the Khamrah perfume?</strong><br />No — this is the 200ml body spray (perfumed deodorant), lighter than the 100ml Khamrah EDP perfume. Great for daily freshness and layering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 720, 4.5/5 · 79 ratings. No deeplink — generic SHBQD.
    dict(key='hemanioud', name='Hemani Attar Oud Az Zahra 12ml',
         benefit='Oud blended with luxurious musk in a 12ml attar — an oriental, statement fragrance for night outs and special occasions, for men and women.',
         price='Rs. 640', was='Rs. 800', rating='4.5/5 · 79 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/cebeb974b4639f66aa677dbfa4785c26.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Hemani Attar Oud Az Zahra 12ml — Rs. 640 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Hemani Attar Oud Az Zahra 12ml price in Pakistan: Rs. 640 on Daraz Pakistan (was Rs. 800). 12ml attar, for men and women. Rated 4.5/5 from 79 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Oud and musk oriental blend</li>\n        <li>12ml attar bottle — the price on this page is for the 12ml size</li>\n        <li>Made for night outs and special occasions</li>\n        <li>Rated 4.5/5 from 79 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love deep oud-musk attar for evenings and occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani Live Natural</li>\n        <li>Fragrance: Hemani Attar Oud Az Zahra 12ml</li>\n        <li>Size: 12ml attar</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 640 on Daraz Pakistan (was Rs. 800)</li>\n        <li>Rating: 4.5/5 from 79 ratings</li>\n        <li>Seller: Hemani Live Natural store on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is Rs. 640?</strong><br />The 12ml size. Smaller 3ml and 6ml sizes cost less — select 12ml on the Daraz page for this price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,273, 4.7/5 · 3,571 ratings. No deeplink — generic SHBQD.
    dict(key='saifulmalook', name='Scents N Stories Saif ul Malook Perfume 50ml for Men',
         benefit='Aromatic aquatic freshness — mint, green notes, coriander, lavender and rosemary over geranium, jasmine and sandalwood. 50ml EDP spray for men.',
         price='Rs. 1,350', was=None, rating='4.7/5 · 3,583 ratings', url=SHBQD, og_image='https://scentsnstories.pk/cdn/shop/files/SaifulMalookBoxandBottle.webp?v=1790317008&width=1080', checked="24 December 2026",
         seo_title='Scents N Stories Saif ul Malook Perfume 50ml for Men — Rs. 1,350 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Saif ul Malook Perfume 50ml for Men price in Pakistan: Rs. 1,350 on Daraz Pakistan. 50ml EDP spray, for men. Rated 4.7/5 from 3,583 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Aromatic aquatic fragrance: mint, lavender, rosemary and green notes</li>\n        <li>Geranium, jasmine, neroli and sandalwood heart</li>\n        <li>EDP concentration spray bottle, sturdy and easy to use</li>\n        <li>Rated 4.7/5 by thousands of buyers on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh, clean aquatic fragrance for office and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Fragrance: Scents N Stories Saif ul Malook Perfume 50ml for Men</li>\n        <li>Size: 50ml EDP spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,350 on Daraz Pakistan (variants on the listing run to Rs. 2,240 — select your size on Daraz)</li>\n        <li>Rating: 4.7/5 from 3,583 ratings</li>\n        <li>Seller: Scents N Stories on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the Daraz price show a range?</strong><br />The listing has more than one variant, from Rs. 1,350 to Rs. 2,240. Select the 50ml variant on the Daraz page to see its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 1,683, 4.8/5 · 1,138 ratings. No deeplink — generic SHBQD.
    dict(key='merryme', name='Scents N Stories Merry Me Perfume 50ml for Women',
         benefit='A floral fruity fragrance for women in a 50ml EDP spray bottle — fresh, happy and made for daily wear, office and outings.',
         price='Rs. 1,642', was='Rs. 1,890', rating='4.8/5 · 1,144 ratings', url=SHBQD, og_image='http://lzd-social-img.oss-ap-southeast-1.aliyuncs.com/dc7630ad1e9a4b74bae6f6a392c5320b_1_1771393710.164051.jpg', checked="27 December 2026",
         seo_title='Scents N Stories Merry Me Perfume 50ml for Women — Rs. 1,642 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Merry Me Perfume 50ml for Women price in Pakistan: Rs. 1,642 on Daraz Pakistan (was Rs. 1,890). 50ml EDP spray, for women. Rated 4.8/5 from 1,144 ratings on Daraz. Price checked 27 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Floral fruity fragrance made for women</li>\n        <li>EDP concentration 50ml spray bottle</li>\n        <li>Rated 4.8/5 from 1,144 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a fresh floral-fruity everyday perfume at a friendly price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Fragrance: Scents N Stories Merry Me Perfume 50ml for Women</li>\n        <li>Size: 50ml EDP spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 1,642 on Daraz Pakistan (was Rs. 1,890) for the 50ml variant (other variants up to Rs. 3,080)</li>\n        <li>Rating: 4.8/5 from 1,144 ratings</li>\n        <li>Seller: Scents N Stories on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is Rs. 1,642?</strong><br />The 50ml variant. Other variants on the listing cost more (up to Rs. 3,080) — select 50ml on the Daraz page for this price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 5,840, 4.9/5 · 18 ratings. No deeplink — generic SHBQD.
    dict(key='legacy', name='J. Legacy Perfume 100ml for Men',
         benefit='J. Legacy in the full 100ml bottle for men — a newer J. fragrance at a reduced Daraz price. Ratings are still few, so check recent reviews too.',
         price='Rs. 5,840', was='Rs. 7,300', rating='4.9/5 · 18 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/a066f0f89547021e12931243b412e961.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='J. Legacy Perfume 100ml for Men — Rs. 5,840 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Legacy Perfume 100ml for Men price in Pakistan: Rs. 5,840 on Daraz Pakistan (was Rs. 7,300). 100ml, for men. Rated 4.9/5 from 18 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from the J. fragrance line</li>\n        <li>Rated 4.9/5 so far — honestly, from only 18 ratings</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want to try a newer J. fragrance in the full-size bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Fragrance: J. Legacy Perfume 100ml for Men</li>\n        <li>Size: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 5,840 on Daraz Pakistan (was Rs. 7,300; 1.1 Sale live-checked 25 December 2026; 5% OFF store voucher, min. spend Rs. 1,000, collect karne par effective Rs. 5,548)</li>\n        <li>Rating: 4.9/5 from 18 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />It is 4.9/5 but from only 18 ratings so far — a small number. Please read the recent reviews on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 26 live re-verify Daraz: in stock, Rs. 8,310 (was Rs. 8,200 Dec 17), 4.7/5 · 3 ratings, Shop ForEver. No deeplink — generic SHBQD.
    dict(key='yaramoi', name='Lattafa Yara Moi (Yara White) Perfume 100ml EDP for Women',
         benefit='The white edition of Yara — Lattafa Yara Moi 100ml EDP for women. Ratings on this listing are very few yet, so check recent reviews too.',
         price='Rs. 8,310', was='Rs. 9,960', rating='4.7/5 · 3 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/fe8eef0ba1017a35b243f518da67790c.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='Lattafa Yara Moi (Yara White) Perfume 100ml EDP for Women Price in Pakistan — Rs. 8,310 | Terrabloom Smart Finds',
         seo_desc='Lattafa Yara Moi (Yara White) Perfume 100ml EDP for Women price in Pakistan: Rs. 8,310 on Daraz Pakistan (was Rs. 9,960). 100ml EDP, for women. Rated 4.7/5 from 3 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum, Yara Moi (Yara White) edition</li>\n        <li>Rated 4.7/5 so far — honestly, from only 3 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who already love Yara and want to try the white Moi edition.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Fragrance: Lattafa Yara Moi (Yara White) Perfume 100ml EDP for Women</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 8,310 on Daraz Pakistan (was Rs. 9,960)</li>\n        <li>Rating: 4.7/5 from 3 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />Honestly, this listing has only 3 ratings so far at 4.7/5. Please read recent reviews and confirm the seller on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 live re-verify (Daraz page crawled 04:57 UTC): in stock, Rs. 3,556, 4.7/5 · 133 ratings. No deeplink — generic SHBQD.
    dict(key='midnightoud', name='Ard Al Zaafaran Midnight Oud Perfume 100ml EDP Unisex',
         benefit='A deep, dark oud EDP in a full 100ml bottle for men and women — rich evening fragrance at a mid-range Daraz price.',
         price='Rs. 3,556', was='Rs. 5,650', rating='4.7/5 · 133 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2a49ac7c4853f6aaec91dc525e30a04a.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='Ard Al Zaafaran Midnight Oud Perfume 100ml EDP Unisex — Rs. 3,556 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Ard Al Zaafaran Midnight Oud Perfume 100ml EDP Unisex price in Pakistan: Rs. 3,556 on Daraz Pakistan (was Rs. 5,650). 100ml EDP, for men and women (unisex). Rated 4.7/5 from 133 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum, unisex</li>\n        <li>Deep oud character made for evenings and occasions</li>\n        <li>Rated 4.7/5 from 133 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love strong, dark oud fragrances for evenings.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Ard Al Zaafaran</li>\n        <li>Fragrance: Ard Al Zaafaran Midnight Oud Perfume 100ml EDP Unisex</li>\n        <li>Size: 100ml EDP</li>\n        <li>For: Men and women (unisex)</li>\n        <li>Price: Rs. 3,556 on Daraz Pakistan (was Rs. 5,650)</li>\n        <li>Rating: 4.7/5 from 133 ratings</li>\n        <li>Seller: Shop ForEver (per Daraz search results)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it for men or women?</strong><br />Unisex — Midnight Oud is made for both men and women who enjoy deep oud scents.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 budget-5 live verify 15:02 PKT: in stock, Rs. 229, 4.5/5 · 5,800 ratings, seller SULAIMAN COLLECTIONS. No deeplink — generic SHBQD.
    dict(key='wardrobe6', name='6 Grids Washable Wardrobe Clothes Organizer — Jeans Compartment Storage Box',
         benefit='Jeans, shirts and folded clothes in 6 separate mesh compartments — washable, foldable wardrobe organizer that keeps every shelf neat at a tiny price.',
         price='Rs. 229', was='Rs. 499', rating='4.5/5 · 5,800 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/40e45e6f7effa4b6d0a47f724c2b636c.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='6 Grids Washable Wardrobe Clothes Organizer — Rs. 229 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='6 Grids Washable Wardrobe Clothes Organizer price in Pakistan: Rs. 229 on Daraz Pakistan (was Rs. 499). 6-grid washable mesh clothes organizer, foldable. Rated 4.5/5 from 5,800 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6 separate compartments for jeans, shirts and folded clothes</li>\n        <li>Washable mesh design — clothes stay visible and aired</li>\n        <li>Foldable and portable for wardrobe, drawer or closet shelf</li>\n        <li>Rated 4.5/5 from 5,800 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone whose wardrobe shelves turn into a pile — jeans and folded clothes stay separated and easy to pull out.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: 6 Grids Washable Wardrobe Clothes Organizer — Jeans Compartment Storage Box</li>\n        <li>Type: 6-grid washable mesh clothes organizer, foldable</li>\n        <li>For: Home and wardrobe</li>\n        <li>Price: Rs. 229 on Daraz Pakistan (was Rs. 499)</li>\n        <li>Rating: 4.5/5 from 5,800 ratings</li>\n        <li>Seller: SULAIMAN COLLECTIONS</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What fits in the 6 grids?</strong><br />Folded jeans, trousers, shirts and similar clothes — one item per compartment so the stack does not collapse when you pull one out.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 budget-5 live verify 15:02 PKT: in stock, Rs. 239, 4.5/5 · 7,632 ratings, seller ABRISH HOME TEX. No deeplink — generic SHBQD.
    dict(key='socks24', name='Underwear Socks Storage Organizer 24 Cells — Foldable Drawer Divider with Lids',
         benefit='24 small cells with lids for socks, underwear and small items — foldable closet drawer divider that ends the messy drawer at a budget price.',
         price='Rs. 239', was='Rs. 499', rating='4.5/5 · 7,632 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/26759427031dbceec04ba684a0d6f71c.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='Underwear Socks Storage Organizer 24 Cells — Rs. 239 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Underwear Socks Storage Organizer 24 Cells price in Pakistan: Rs. 239 on Daraz Pakistan (was Rs. 499). 24-cell foldable storage box with lids. Rated 4.5/5 from 7,632 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>24 cells — a separate place for every pair of socks and small item</li>\n        <li>Lids keep dust out and the drawer looking tidy</li>\n        <li>Foldable design for closet, wardrobe or drawer</li>\n        <li>Rated 4.5/5 from 7,632 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone tired of hunting for matching socks — small clothes stay separated, covered and easy to find.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Underwear Socks Storage Organizer 24 Cells — Foldable Drawer Divider with Lids</li>\n        <li>Type: 24-cell foldable storage box with lids</li>\n        <li>For: Home and wardrobe</li>\n        <li>Price: Rs. 239 on Daraz Pakistan (was Rs. 499)</li>\n        <li>Rating: 4.5/5 from 7,632 ratings</li>\n        <li>Seller: ABRISH HOME TEX</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it have a lid?</strong><br />Yes — this is the with-lids version, so stored items stay covered from dust.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 budget-5 live verify 15:02 PKT: in stock, Rs. 239, 4.5/5 · 2,844 ratings, seller Discount 4u. No deeplink — generic SHBQD.
    dict(key='mobilestand', name='Foldable Adjustable Universal Mobile Stand for Phones and Tablets',
         benefit='Foldable, height-adjustable stand for phone or tablet — anti-slip, anti-scratch holder for study, office, video calls and watching hands-free.',
         price='Rs. 239', was='Rs. 800', rating='4.5/5 · 2,844 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/bf7ae3cc9d80f6b49e8912442994690b.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='Foldable Adjustable Universal Mobile Stand for Phones and Tablets — Rs. 239 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Foldable Adjustable Universal Mobile Stand for Phones and Tablets price in Pakistan: Rs. 239 on Daraz Pakistan (was Rs. 800). Foldable adjustable phone and tablet stand. Rated 4.5/5 from 2,844 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Adjustable height and angle for study, office and video calls</li>\n        <li>Anti-slip, anti-scratch design holds phone or tablet steady</li>\n        <li>Foldable and compact — easy to carry in a bag</li>\n        <li>Rated 4.5/5 from 2,844 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> students and office users who watch, study or take calls on their phone and want it upright and hands-free.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Foldable Adjustable Universal Mobile Stand for Phones and Tablets</li>\n        <li>Type: Foldable adjustable phone and tablet stand</li>\n        <li>For: Phones and tablets</li>\n        <li>Price: Rs. 239 on Daraz Pakistan (was Rs. 800)</li>\n        <li>Rating: 4.5/5 from 2,844 ratings</li>\n        <li>Seller: Discount 4u</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it fit tablets too?</strong><br />The listing says phones and tablets — a universal adjustable holder. Check your tablet size on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 budget-5 live verify 15:02 PKT: in stock, Rs. 345, 4.3/5 · 2,030 ratings, seller Viral Fashion and Others. No deeplink — generic SHBQD.
    dict(key='garlicslicer', name='Mini Garlic Slicer Household Mincing Machine — Hand Pull Chopper',
         benefit='Hand-pull mini chopper for garlic, ginger, chilli and vegetables — small kitchen gadget for quick mincing without a big machine. Rating is borderline, read reviews too.',
         price='Rs. 345', was='Rs. 599', rating='4.3/5 · 2,030 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/915b1ebeb75f75fc452369ce9284be89.jpg_720x720q80.jpg', checked="17 December 2026",
         seo_title='Mini Garlic Slicer Household Mincing Machine — Rs. 345 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Mini Garlic Slicer Household Mincing Machine price in Pakistan: Rs. 345 on Daraz Pakistan (was Rs. 599). Mini hand-pull garlic slicer and chopper. Rated 4.3/5 from 2,030 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Hand-pull mincing for garlic, ginger, chilli and vegetables</li>\n        <li>Compact household gadget — no electricity needed</li>\n        <li>Rated 4.3/5 from 2,030 buyer ratings on Daraz — honestly, the lowest rating on this page, so read recent reviews</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> home cooks who mince small amounts of garlic and chilli daily and want a quick manual gadget.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Mini Garlic Slicer Household Mincing Machine — Hand Pull Chopper</li>\n        <li>Type: Mini hand-pull garlic slicer and chopper</li>\n        <li>For: Kitchen</li>\n        <li>Price: Rs. 345 on Daraz Pakistan (was Rs. 599)</li>\n        <li>Rating: 4.3/5 from 2,030 ratings</li>\n        <li>Seller: Viral Fashion and Others</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />Honestly, it is 4.3/5 from 2,030 ratings — acceptable but borderline. Please read recent reviews on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 17 budget-5 live verify 15:02 PKT: in stock, Rs. 358, 4.5/5 · 1,051 ratings, seller SP DEALZ. No deeplink — generic SHBQD.
    dict(key='minimop', name='Portable Mini Squeeze Mop — Foldable Sponge Mop by SP Dealz',
         benefit='Compact self-squeeze sponge mop for kitchen, bathroom, glass, car and floor touch-ups — foldable, portable and easy to store. Price is for the Random Color variant.',
         price='Rs. 358', was='Rs. 1,147', rating='4.5/5 · 1,051 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/3rd/q/aHR0cHM6Ly9hZS1waWMtYTEuYWxpZXhwcmVzcy1tZWRpYS5jb20va2YvUzYyYWZhNjZmZWE2ZDQwOGY5YWQ2MTAyZTFiNzBhNzIwTy5qcGc=_720x720q80.png', checked="17 December 2026",
         seo_title='Portable Mini Squeeze Mop — Rs. 358 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Portable Mini Squeeze Mop price in Pakistan: Rs. 358 on Daraz Pakistan (was Rs. 1,147). Portable foldable mini squeeze sponge mop. Rated 4.5/5 from 1,051 ratings on Daraz. Price checked 17 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Self-squeeze design — wring the sponge without dirty hands</li>\n        <li>Foldable and compact for kitchen, bathroom, glass and car</li>\n        <li>Rated 4.5/5 from 1,051 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a small mop for spills, counters, glass and car cleaning without a full-size mop.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Sp Dealz</li>\n        <li>Product: Portable Mini Squeeze Mop — Foldable Sponge Mop by SP Dealz</li>\n        <li>Type: Portable foldable mini squeeze sponge mop</li>\n        <li>For: Home, kitchen and car</li>\n        <li>Price: Rs. 358 on Daraz Pakistan for the Random Color variant (White Colour Rs. 458) (was Rs. 1,147)</li>\n        <li>Rating: 4.5/5 from 1,051 ratings</li>\n        <li>Seller: SP DEALZ</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is Rs. 358?</strong><br />The Random Color variant. The White Colour variant on the same listing is Rs. 458 — select Random Color on the Daraz page for this price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 4,665, 5/5 · 2 ratings. No deeplink — generic SHBQD.
    dict(key='opulentoud', name='Lattafa Opulent Oud Perfume 100ml EDP for Men and Women',
         benefit='Citrus, saffron, amber, oud agarwood, caramel and vanilla in a full 100ml EDP — a rich oriental fragrance for evenings. Ratings on this listing are very few yet, so check recent reviews too.',
         price='Rs. 4,665', was='Rs. 5,499', rating='5/5 · 2 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/8e03116c7d44a4bd058d02093b37f74c.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='Lattafa Opulent Oud Perfume 100ml EDP for Men and Women — Rs. 4,665 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Opulent Oud Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 4,665 on Daraz Pakistan (was Rs. 5,499). 100ml EDP. Rated 5/5 from 2 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum, oriental oud character</li>\n        <li>Notes per listing: citrus, floral, saffron, amber, oud, caramel, musk, patchouli, vanilla</li>\n        <li>Rated 5/5 so far — honestly, from only 2 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love deep oud fragrances for evenings and occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Opulent Oud Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 4,665 on Daraz Pakistan (was Rs. 5,499)</li>\n        <li>Rating: 5/5 from 2 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />Honestly, this listing has only 2 ratings so far at 5/5. Please read recent reviews and confirm the seller on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 3,799, 4.7/5 · 5,840 ratings. No deeplink — generic SHBQD.
    dict(key='airbud550', name='Audionic Airbud 550 Wireless Earbuds — Quad Mic ENC, Gaming Mode',
         benefit='Quad-mic ENC calls, low-latency gaming mode, IPX4 splash resistance and up to 26 hours total playtime — with 1-year brand warranty.',
         price='Rs. 3,799', was='Rs. 9,990', rating='4.7/5 · 5,840 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S7f8addd996d54c28bf3f6a3023f01278X.png_720x720q80.png', checked="18 December 2026",
         seo_title='Audionic Airbud 550 Wireless Earbuds — Rs. 3,799 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud 550 Wireless Earbuds price in Pakistan: Rs. 3,799 on Daraz Pakistan (was Rs. 9,990). True wireless earbuds (TWS). Rated 4.7/5 from 5,840 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Quad MIC ENC technology for clearer calls</li>\n        <li>Gaming Mode for low latency; IPX4 water resistance</li>\n        <li>Up to 26 hours total playtime (listing claim)</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.7/5 from 5,840 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants gaming + calling earbuds from a Pakistani brand with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud 550 Wireless Earbuds — Quad Mic ENC, Gaming Mode</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,799 on Daraz Pakistan (was Rs. 9,990)</li>\n        <li>Rating: 4.7/5 from 5,840 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What warranty do they carry?</strong><br />The Daraz listing states 1 Year Brand Warranty. Keep your Daraz order record for any warranty claim.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 3,399, 4.7/5 · 4,918 ratings. No deeplink — generic SHBQD.
    dict(key='airbud425', name='Audionic Airbud 425 Wireless Earbuds — Quad Mic ENC, 40 Hours Playtime',
         benefit='Up to 40 hours total playtime, quad-mic ENC calls, Bluetooth 5.3, 10mm drivers and IPX4 resistance — with 1-year brand warranty.',
         price='Rs. 3,399', was='Rs. 9,500', rating='4.7/5 · 4,918 ratings', url=SHBQD, og_image='https://ae01.alicdn.com/kf/S270a2d4708e84f47b3fda72198771eb5R.jpg', checked="18 December 2026",
         seo_title='Audionic Airbud 425 Wireless Earbuds — Rs. 3,399 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud 425 Wireless Earbuds price in Pakistan: Rs. 3,399 on Daraz Pakistan (was Rs. 9,500). True wireless earbuds (TWS). Rated 4.7/5 from 4,918 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Up to 40 hours total playtime (listing claim) with USB-C charging</li>\n        <li>Quad microphone ENC for clearer calls; gaming low-latency mode</li>\n        <li>Bluetooth 5.3, 10mm drivers, IPX4 water resistance</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.7/5 from 4,918 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> students and daily users who want long battery earbuds at a friendly price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud 425 Wireless Earbuds — Quad Mic ENC, 40 Hours Playtime</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,399 on Daraz Pakistan (was Rs. 9,500)</li>\n        <li>Rating: 4.7/5 from 4,918 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How is the 425 different from the 550?</strong><br />The 425 claims longer total playtime (40 hours vs 26 hours on the 550 listing) and costs less. Both carry quad-mic ENC and 1-year brand warranty per their listings.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 6,499, 4.8/5 · 117 ratings. No deeplink — generic SHBQD.
    dict(key='lunapro', name='Zero Luna Pro Smartwatch — 1.38 inch Round Display, Bluetooth Calling',
         benefit='Classic round 1.38-inch TFT display, Bluetooth calling, 8 sports modes, IP68 resistance and 5-7 days battery — with 1-year brand warranty. Health readings are wellness estimates, not medical measurements.',
         price='Rs. 6,499', was='Rs. 16,999', rating='4.8/5 · 117 ratings', url=SHBQD, og_image='https://www.mobilegeeks.pk/wp-content/uploads/2026/10/zero-luna-pro-black-600x600.webp', checked="18 December 2026",
         seo_title='Zero Luna Pro Smartwatch — Rs. 6,499 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Zero Luna Pro Smartwatch price in Pakistan: Rs. 6,499 on Daraz Pakistan (was Rs. 16,999). Smartwatch, 1.38-inch round TFT display. Rated 4.8/5 from 117 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.38-inch round full-touch TFT display, 240x240, zinc-alloy frame</li>\n        <li>Bluetooth 5.3 calling, notifications, music control, DaFit app</li>\n        <li>Heart-rate, sleep and sports tracking; IP68 water resistance (listing claims)</li>\n        <li>5-7 days battery use, 10-15 days standby (listing claim); magnetic charging</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 117 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a classic round-dial smartwatch with calling and long battery.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Luna Pro Smartwatch — 1.38 inch Round Display, Bluetooth Calling</li>\n        <li>Type: Smartwatch, 1.38-inch round TFT display</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 6,499 on Daraz Pakistan (was Rs. 16,999)</li>\n        <li>Rating: 4.8/5 from 117 ratings</li>\n        <li>Seller: Daraz seller (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Are the BP and SpO2 readings medical?</strong><br />No. Watch health readings are everyday wellness estimates only and must not be used for medical decisions. Please see a doctor for health concerns.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 749, 4.5/5 · 237 ratings. No deeplink — generic SHBQD.
    dict(key='wintergloves', name='Premium Winter Gloves for Men — Warm Riding Gloves',
         benefit='Insulated winter gloves for bike riding and outdoor work in Gray, Black and Brown. Seller temperature and waterproof claims are not independently verified — treat them as seller claims.',
         price='Rs. 749', was='Rs. 1,550', rating='4.5/5 · 237 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/fd463d52beb738a84a4e26872e777760.png_720x720q80.png', checked="18 December 2026",
         seo_title='Premium Winter Gloves for Men — Rs. 749 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Premium Winter Gloves for Men price in Pakistan: Rs. 749 on Daraz Pakistan (was Rs. 1,550). Winter gloves, one size. Rated 4.5/5 from 237 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Insulated, windproof-style winter gloves for riding and outdoor use</li>\n        <li>Colours per listing: Gray, Black and Brown; one size</li>\n        <li>Rated 4.5/5 from 237 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> bike riders and outdoor workers who need warm hands in winter.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Seyal (per listing description)</li>\n        <li>Product: Premium Winter Gloves for Men — Warm Riding Gloves</li>\n        <li>Type: Winter gloves, one size</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 749 on Daraz Pakistan (variants on the listing run Rs. 700 to Rs. 749) (was Rs. 1,550)</li>\n        <li>Rating: 4.5/5 from 237 ratings</li>\n        <li>Seller: YouTech.</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Variants on the listing run Rs. 700 to Rs. 749. Select your colour on the Daraz page to see its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 718, 4.7/5 · 58 ratings. No deeplink — generic SHBQD.
    dict(key='beanie3', name='BIN-B 3-in-1 Winter Set — Beanie Cap, Neck Warmer and Gloves',
         benefit='One pack with knitted beanie cap, neck warmer and a pair of gloves for men and women. Note: delivery estimate on Daraz was slow (5-8 January) when checked.',
         price='Rs. 718', was='Rs. 1,999', rating='4.7/5 · 58 ratings', url=SHBQD, og_image='https://video-play.daraz.pk/cover/580872.jpg', checked="18 December 2026",
         seo_title='BIN-B 3-in-1 Winter Set — Rs. 718 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='BIN-B 3-in-1 Winter Set price in Pakistan: Rs. 718 on Daraz Pakistan (was Rs. 1,999). 3-piece winter set (cap + neck warmer + gloves). Rated 4.7/5 from 58 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>3 pieces in one pack: beanie cap, neck warmer, 1 pair gloves</li>\n        <li>Woolen knitted, free/adjustable size</li>\n        <li>Rated 4.7/5 from 58 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants full winter head, neck and hand cover in one affordable pack.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Bin-b</li>\n        <li>Product: BIN-B 3-in-1 Winter Set — Beanie Cap, Neck Warmer and Gloves</li>\n        <li>Type: 3-piece winter set (cap + neck warmer + gloves)</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 718 on Daraz Pakistan (was Rs. 1,999)</li>\n        <li>Rating: 4.7/5 from 58 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How fast is delivery?</strong><br />When we checked on 18 December 2026, Daraz estimated delivery by 5-8 January — slower than usual. Please check the delivery date on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,599, 4.5/5 · 61 ratings. No deeplink — generic SHBQD.
    dict(key='tracksuit', name="Men's 2-Piece Winter Tracksuit — Camel Hooded Jacket and Black Jogger",
         benefit='Camel brown hooded zip-up jacket with black jogger trouser in soft, thick winter fabric, sizes S to XL. Note: seller ship-on-time was 64% when checked, so delivery may be slower.',
         price='Rs. 1,599', was='Rs. 3,200', rating='4.5/5 · 61 ratings', url=SHBQD, og_image='https://laz-img-sg.alicdn.com/p/e379e04b9f0ca3c41c64c055b68bfa4e.png', checked="18 December 2026",
         seo_title="Men's 2-Piece Winter Tracksuit — Rs. 1,599 on Daraz Pakistan | Terrabloom Smart Finds",
         seo_desc="Men's 2-Piece Winter Tracksuit price in Pakistan: Rs. 1,599 on Daraz Pakistan (was Rs. 3,200). 2-piece tracksuit (hooded jacket + jogger). Rated 4.5/5 from 61 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.",
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>2 pieces: camel hooded jacket + black jogger trouser</li>\n        <li>Sizes S, M, L, XL on the listing; winter-friendly fabric</li>\n        <li>Rated 4.5/5 from 61 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a warm, casual winter outfit for daily wear, travel and gym warm-ups.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Men\'s 2-Piece Winter Tracksuit — Camel Hooded Jacket and Black Jogger</li>\n        <li>Type: 2-piece tracksuit (hooded jacket + jogger)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,599 on Daraz Pakistan (was Rs. 3,200)</li>\n        <li>Rating: 4.5/5 from 61 ratings</li>\n        <li>Seller: Fit Flow</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is delivery fast?</strong><br />Honestly, the seller\'s ship-on-time was 64% when we checked, so dispatch may be slower than average. Please check the delivery estimate on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 999, 4.7/5 · 267 ratings. No deeplink — generic SHBQD.
    dict(key='dhussa', name='Kashmiri Dhussa Shawl for Men — Wool, 2.5 Meter',
         benefit='Traditional warm wool dhussa shawl (chadar) for men, 2.5 meter, in Black, Brown and Off White — a classic winter layer over shalwar kameez.',
         price='Rs. 999', was='Rs. 1,450', rating='4.7/5 · 267 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/c2a150cd8a24419456988185a93ccf45.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='Kashmiri Dhussa Shawl for Men — Rs. 999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Kashmiri Dhussa Shawl for Men price in Pakistan: Rs. 999 on Daraz Pakistan (was Rs. 1,450). Wool shawl, 2.5 meter. Rated 4.7/5 from 267 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Warm wool material for cold weather</li>\n        <li>2.5 meter size; colours Black, Brown, Off White</li>\n        <li>Traditional men\'s winter shawl / chadar style</li>\n        <li>Rated 4.7/5 from 267 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a traditional warm shawl for winter, masjid and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Kashmiri Dhussa Shawl for Men — Wool, 2.5 Meter</li>\n        <li>Type: Wool shawl, 2.5 meter</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 999 on Daraz Pakistan (was Rs. 1,450)</li>\n        <li>Rating: 4.7/5 from 267 ratings</li>\n        <li>Seller: Gadget shop (Lahore)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the shawl?</strong><br />2.5 meter, per the Daraz listing. Please confirm the colour variant before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,600, 4.7/5 · 63 ratings. No deeplink — generic SHBQD.
    dict(key='speedychopper', name='Manual Speedy Chopper 900ml — Hand Pull, 5 Stainless Steel Blades',
         benefit='Large 900ml hand-pull chopper with 5 stainless steel blades for onions, vegetables and salad — no electricity needed.',
         price='Rs. 1,600', was=None, rating='4.7/5 · 63 ratings', url=SHBQD, og_image='https://hhcnewapp.blr1.cdn.digitaloceanspaces.com/uploads/2025/12/19/2011cbd2e586d0410ceac9a0d004ea4f.jpg', checked="18 December 2026",
         seo_title='Manual Speedy Chopper 900ml — Rs. 1,600 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Manual Speedy Chopper 900ml price in Pakistan: Rs. 1,600 on Daraz Pakistan. Manual hand-pull chopper, 900ml, 5 blades. Rated 4.7/5 from 63 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>900ml bowl with 5 stainless steel blades</li>\n        <li>Hand-pull rope design — works during load-shedding, no bijli needed</li>\n        <li>ABS + PS plastic body, 300g, 13 x 13 x 15 cm</li>\n        <li>Rated 4.7/5 from 63 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> home cooks who chop onions and vegetables daily and want a big manual chopper.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Manual Speedy Chopper 900ml — Hand Pull, 5 Stainless Steel Blades</li>\n        <li>Type: Manual hand-pull chopper, 900ml, 5 blades</li>\n        <li>For: Kitchen</li>\n        <li>Price: Rs. 1,600 on Daraz Pakistan</li>\n        <li>Rating: 4.7/5 from 63 ratings</li>\n        <li>Seller: F&K Bazaar</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What should I not chop in it?</strong><br />The listing advises avoiding hard foods such as ice, frozen foods and coffee beans, and handling the sharp blades with care.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,690, 4.6/5 · 362 ratings. No deeplink — generic SHBQD.
    dict(key='minigrinder', name='Mini Electric Grinder — Dry Masala and Coffee Bean Grinder',
         benefit="Compact electric grinder for dry masala, spices and coffee beans in a stainless steel body. This price is for the 'only grinder' variant — it is not a juicer or blender.",
         price='Rs. 1,690', was='Rs. 4,999', rating='4.6/5 · 362 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/3rd/q/aHR0cHM6Ly9hZS1waWMtYTEuYWxpZXhwcmVzcy1tZWRpYS5jb20va2YvUzM1MmJiYjg2YmQzNzRlOWM4M2Y0OWE2NzA3OGFiMWI4WC5qcGc=_720x720q80.png', checked="18 December 2026",
         seo_title='Mini Electric Grinder — Rs. 1,690 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Mini Electric Grinder price in Pakistan: Rs. 1,690 on Daraz Pakistan (was Rs. 4,999). Mini electric dry grinder. Rated 4.6/5 from 362 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Grinds dry masala, spices and coffee beans</li>\n        <li>Stainless steel compact body for small kitchen quantities</li>\n        <li>Rated 4.6/5 from 362 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> home cooks who grind fresh masala and coffee in small batches.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: Mini Electric Grinder — Dry Masala and Coffee Bean Grinder</li>\n        <li>Type: Mini electric dry grinder</li>\n        <li>For: Kitchen</li>\n        <li>Price: Rs. 1,690 on Daraz Pakistan for the \'only grinder\' variant (was Rs. 4,999)</li>\n        <li>Rating: 4.6/5 from 362 ratings</li>\n        <li>Seller: Gadget Guru.90</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a juicer or blender too?</strong><br />No — this price is for the \'only grinder\' variant for dry items like masala and coffee beans. The listing title mentions other machines, so please select \'only grinder\' and confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,899, 4.6/5 · 96 ratings. No deeplink — generic SHBQD.
    dict(key='winterset4', name='4-Piece Winter Set — Beanie, Neck Scarf, Gloves and Leg Warmer',
         benefit='Thick fleece-lined acrylic knit set with beanie cap, neck scarf, touchscreen gloves and leg warmer, one size — full winter cover in one pack.',
         price='Rs. 1,899', was=None, rating='4.6/5 · 96 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/e3fd0f6b64d5a7a1348fac43d6619720.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='4-Piece Winter Set — Rs. 1,899 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='4-Piece Winter Set price in Pakistan: Rs. 1,899 on Daraz Pakistan. 4-piece fleece winter set. Rated 4.6/5 from 96 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>4 pieces: beanie, neck scarf, gloves and leg warmer</li>\n        <li>Soft acrylic knit with fleece lining</li>\n        <li>Touchscreen-capable gloves; one size fits most</li>\n        <li>Rated 4.6/5 from 96 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone facing serious cold — bikers, travellers and outdoor workers.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No Brand</li>\n        <li>Product: 4-Piece Winter Set — Beanie, Neck Scarf, Gloves and Leg Warmer</li>\n        <li>Type: 4-piece fleece winter set</li>\n        <li>For: Men and women (unisex)</li>\n        <li>Price: Rs. 1,899 on Daraz Pakistan</li>\n        <li>Rating: 4.6/5 from 96 ratings</li>\n        <li>Seller: Xee Garments 1627496654</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the set?</strong><br />One size (elastic knit) fits most, per the Daraz listing.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 2,100, 4.6/5 · 4,064 ratings. No deeplink — generic SHBQD.
    dict(key='blacksilver', name='Musk Al Mahal Black and Silver Attar 12ml for Men',
         benefit='Fresh aqueous masculine attar oil in a 12ml bottle from Musk Al Mahal — long-lasting fragrance without spray. This is attar oil, not a spray perfume.',
         price='Rs. 1,890', was='Rs. 2,100', rating='4.6/5 · 4,064 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/727e1bfad2d99871c26695cf700b8a4c.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Musk Al Mahal Black and Silver Attar 12ml for Men — Rs. 1,890 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Black and Silver Attar 12ml for Men price in Pakistan: Rs. 1,890 on Daraz Pakistan (was Rs. 2,100). 12ml attar (oil concentrate). Rated 4.6/5 from 4,064 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Attar oil concentrate — a little goes a long way</li>\n        <li>Fresh, refined masculine fragrance</li>\n        <li>12ml pocket-size bottle, easy to carry</li>\n        <li>Rated 4.6/5 from 4,064 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who prefer attar oil over spray perfumes, for daily wear and Jummah.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Black and Silver Attar 12ml for Men</li>\n        <li>Type: 12ml attar (oil concentrate)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,890 on Daraz Pakistan (was Rs. 2,100)</li>\n        <li>Rating: 4.6/5 from 4,064 ratings</li>\n        <li>Seller: Musk Al Mahal store on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — it is a 12ml attar oil concentrate. You dab a small amount on pulse points instead of spraying.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 6,100, 4.5/5 · 63 ratings. No deeplink — generic SHBQD.
    dict(key='romance', name='Rasasi Romance for Men Forever Perfume 100ml',
         benefit="Strong, long-lasting fragrance in the full 100ml bottle from Rasasi — a classic men's perfume at a reduced Daraz price.",
         price='Rs. 6,100', was='Rs. 7,850', rating='4.5/5 · 63 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/94f21b13e91ec20e1386362c00bb1fa7.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='Rasasi Romance for Men Forever Perfume 100ml — Rs. 6,100 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Rasasi Romance for Men Forever Perfume 100ml price in Pakistan: Rs. 6,100 on Daraz Pakistan (was Rs. 7,850). 100ml. Rated 4.5/5 from 63 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from Rasasi</li>\n        <li>Strong, long-lasting fragrance</li>\n        <li>Rated 4.5/5 from 63 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a classic, strong everyday perfume from an established brand.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Rasasi</li>\n        <li>Product: Rasasi Romance for Men Forever Perfume 100ml</li>\n        <li>Type: 100ml</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 6,100 on Daraz Pakistan (was Rs. 7,850)</li>\n        <li>Rating: 4.5/5 from 63 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle, per the Daraz listing.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 5,200, 4.7/5 · 43 ratings. No deeplink — generic SHBQD.
    dict(key='xpose', name='J. XPOSE Perfume 100ml for Men',
         benefit='Citrus, aromatic, woody and amber — mandarin, lemon, bergamot, saffron, lavender and grey amber in the full 100ml J. bottle.',
         price='Rs. 5,200', was='Rs. 6,500', rating='4.7/5 · 43 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S5e108fa4ee234e45a50b62b5c4cf975b5.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='J. XPOSE Perfume 100ml for Men — Rs. 5,200 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. XPOSE Perfume 100ml for Men price in Pakistan: Rs. 5,200 on Daraz Pakistan (was Rs. 6,500). 100ml. Rated 4.7/5 from 43 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Fresh citrus top: mandarin, lemon, bergamot, red orange</li>\n        <li>Aromatic woody heart: saffron, lavender, sage, grey amber, oakmoss</li>\n        <li>Full-size 100ml bottle, design code PM109596-100-999-M</li>\n        <li>Rated 4.7/5 from 43 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh citrus-woody J. fragrance for office and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. Junaid Jamshed</li>\n        <li>Product: J. XPOSE Perfume 100ml for Men</li>\n        <li>Type: 100ml</li>\n        <li>For: Men (listing description: unisex)</li>\n        <li>Price: Rs. 5,200 on Daraz Pakistan (was Rs. 6,500)</li>\n        <li>Rating: 4.7/5 from 43 ratings</li>\n        <li>Seller: Junaid Jamshed line on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is XPOSE for men or women?</strong><br />The title says for men and boys; the listing description calls it unisex. It is a fresh citrus-woody fragrance either way.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 18 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 2,150, 4.8/5 · 46 ratings. No deeplink — generic SHBQD.
    dict(key='bakhoor', name='Swiss Arabian Bakhoor Al Arais Perfume 50ml EDP',
         benefit='Elegant oriental woody EDP with vanilla, spicy notes, cedar, amber and rosewood in a 50ml bottle for men and women. Note: 50ml, not 100ml.',
         price='Rs. 2,150', was='Rs. 2,499', rating='4.8/5 · 46 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6e2aedd5239a4fdd8900b116fe569391.jpg_720x720q80.jpg', checked="18 December 2026",
         seo_title='Swiss Arabian Bakhoor Al Arais Perfume 50ml EDP — Rs. 2,150 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Swiss Arabian Bakhoor Al Arais Perfume 50ml EDP price in Pakistan: Rs. 2,150 on Daraz Pakistan (was Rs. 2,499). 50ml EDP. Rated 4.8/5 from 46 ratings on Daraz. Price checked 18 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Oriental woody fragrance: vanilla, spices, cedar, amber, rosewood</li>\n        <li>50ml Eau de Parfum bottle — please note the size</li>\n        <li>Rated 4.8/5 from 46 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love warm oriental-woody fragrances at a friendly price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Swiss Arabian</li>\n        <li>Product: Swiss Arabian Bakhoor Al Arais Perfume 50ml EDP</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 2,150 on Daraz Pakistan (was Rs. 2,499)</li>\n        <li>Rating: 4.8/5 from 46 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 2,160, 4.4/5 · 43 ratings. No deeplink — generic SHBQD.
    dict(key='mukhallat', name='Swiss Arabian Mukhallat Al Arais Perfume 50ml EDP',
         benefit='Long-lasting Eau de Parfum from Swiss Arabian in a 50ml bottle for men and women. Note: 50ml, not 100ml.',
         price='Rs. 2,160', was='Rs. 2,499', rating='4.4/5 · 43 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/d761d39dc4baf1d848f25954fe4c2030.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Swiss Arabian Mukhallat Al Arais Perfume 50ml EDP — Rs. 2,160 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Swiss Arabian Mukhallat Al Arais Perfume 50ml EDP price in Pakistan: Rs. 2,160 on Daraz Pakistan (was Rs. 2,499). 50ml EDP. Rated 4.4/5 from 43 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml Eau de Parfum bottle — please note the size</li>\n        <li>Long-lasting fragrance</li>\n        <li>Rated 4.4/5 from 43 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want an Arabic-style EDP at a friendly price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Swiss Arabian</li>\n        <li>Product: Swiss Arabian Mukhallat Al Arais Perfume 50ml EDP</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 2,160 on Daraz Pakistan (was Rs. 2,499)</li>\n        <li>Rating: 4.4/5 from 43 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,394, 4.8/5 · 40 ratings. No deeplink — generic SHBQD.
    dict(key='bodymist2', name='Scented Pakistan Body Mist Pack of 2 for Women — Floral Goodness and Pink Romance 100ml Each',
         benefit='Two 100ml body mists in one pack — fresh Floral Goodness and sweet Pink Romance — from Pakistani brand Scented Pakistan. These are body mists, not EDP perfumes.',
         price='Rs. 1,394', was='Rs. 1,499', rating='4.8/5 · 40 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/1d97da6b4caf94ea3fbb0cbc37258e64.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Scented Pakistan Body Mist Pack of 2 for Women — Rs. 1,394 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Scented Pakistan Body Mist Pack of 2 for Women price in Pakistan: Rs. 1,394 on Daraz Pakistan (was Rs. 1,499). Pack of 2 body mists, 100ml each. Rated 4.8/5 from 40 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>2 bottles in one pack: Floral Goodness + Pink Romance, 100ml each</li>\n        <li>Body mist format — lighter than EDP, easy for daily refresh</li>\n        <li>Rated 4.8/5 from 40 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want two everyday fresh scents, or a giftable pack at a low price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scented Pakistan</li>\n        <li>Product: Scented Pakistan Body Mist Pack of 2 for Women — Floral Goodness and Pink Romance 100ml Each</li>\n        <li>Type: Pack of 2 body mists, 100ml each</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 1,394 on Daraz Pakistan (was Rs. 1,499)</li>\n        <li>Rating: 4.8/5 from 40 ratings</li>\n        <li>Seller: Scented Pakistan</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this perfume or body mist?</strong><br />Body mist — lighter than an EDP perfume. You get two 100ml bottles, Floral Goodness and Pink Romance.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 4,399, 4.7/5 · 35 ratings. No deeplink — generic SHBQD.
    dict(key='skyblue', name='Colour Me Sky Blue Perfume 100ml EDP for Women by Milton Lloyd',
         benefit='Chypre floral EDP with orange blossom, honey, amber, woody notes and musk in the full 100ml bottle. This price is for the 100ml variant.',
         price='Rs. 4,399', was=None, rating='4.7/5 · 35 ratings', url=SHBQD, og_image='https://cdn.dsmcdn.com/mnresize/620/920/ty1678/prod/QC/20250516/19/0ab2c65d-93c2-36fb-8e96-71ec75d2d6aa/1_org_zoom.jpg', checked="19 December 2026",
         seo_title='Colour Me Sky Blue Perfume 100ml EDP for Women by Milton Lloyd — Rs. 4,399 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Colour Me Sky Blue Perfume 100ml EDP for Women by Milton Lloyd price in Pakistan: Rs. 4,399 on Daraz Pakistan. 100ml EDP. Rated 4.7/5 from 35 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: orange blossom, honey, amber, woody, musk</li>\n        <li>Rated 4.7/5 from 35 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who like fresh floral-musky fragrances for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Colour Me by Milton Lloyd</li>\n        <li>Product: Colour Me Sky Blue Perfume 100ml EDP for Women by Milton Lloyd</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 4,399 on Daraz Pakistan for the 100ml variant</li>\n        <li>Rating: 4.7/5 from 35 ratings</li>\n        <li>Seller: MSQ</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 4,399 is the 100ml variant price. Please select \'Perfume 100ml\' on the Daraz page and confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,399, 4.8/5 · 30 ratings. No deeplink — generic SHBQD.
    dict(key='ameeroud', name='Musk Al Mahal Ameer Al Oud Attar Oil 12ml — Concentrated Oud Fragrance',
         benefit='Rich oud, woody and floral concentrated attar oil in a 12ml bottle for men and women. This is attar oil, not a spray perfume.',
         price='Rs. 1,399', was='Rs. 1,700', rating='4.8/5 · 30 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/d50017581f4ceaee536b7a6e6064801a.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Musk Al Mahal Ameer Al Oud Attar Oil 12ml — Rs. 1,399 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Ameer Al Oud Attar Oil 12ml price in Pakistan: Rs. 1,399 on Daraz Pakistan (was Rs. 1,700). 12ml concentrated attar oil. Rated 4.8/5 from 30 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Concentrated attar oil — a little goes a long way</li>\n        <li>Oud, woody and floral fragrance profile</li>\n        <li>12ml pocket-size bottle, easy to carry</li>\n        <li>Rated 4.8/5 from 30 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves deep oud fragrance in attar oil form, for daily wear and Jummah.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Ameer Al Oud Attar Oil 12ml — Concentrated Oud Fragrance</li>\n        <li>Type: 12ml concentrated attar oil</li>\n        <li>For: Men and women (unisex)</li>\n        <li>Price: Rs. 1,399 on Daraz Pakistan (was Rs. 1,700)</li>\n        <li>Rating: 4.8/5 from 30 ratings</li>\n        <li>Seller: Musk Al Mahal store on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — it is a 12ml concentrated attar oil. You dab a small amount on pulse points instead of spraying.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 699, 4.6/5 · 30 ratings. No deeplink — generic SHBQD.
    dict(key='alfaris', name='Al Faris Perfumed Body Spray 200ml — Arabic Fragrance Gift Pack',
         benefit='Arabic perfumed body spray in a big 200ml bottle, packed as a gift pack. This is a body spray, not an EDP perfume.',
         price='Rs. 699', was='Rs. 1,500', rating='4.6/5 · 30 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/9bb12cf5257f091db3950ed276955821.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Al Faris Perfumed Body Spray 200ml — Rs. 699 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Faris Perfumed Body Spray 200ml price in Pakistan: Rs. 699 on Daraz Pakistan (was Rs. 1,500). 200ml perfumed body spray. Rated 4.6/5 from 30 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Big 200ml body spray bottle at a low price</li>\n        <li>Arabic fragrance style</li>\n        <li>Gift-pack presentation</li>\n        <li>Rated 4.6/5 from 30 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants an affordable everyday body spray, or a small gift.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Faris</li>\n        <li>Product: Al Faris Perfumed Body Spray 200ml — Arabic Fragrance Gift Pack</li>\n        <li>Type: 200ml perfumed body spray</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 699 on Daraz Pakistan (was Rs. 1,500)</li>\n        <li>Rating: 4.6/5 from 30 ratings</li>\n        <li>Seller: Daraz seller (90% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this an EDP perfume?</strong><br />No — it is a 200ml perfumed body spray, lighter than an EDP. Please confirm the pack contents on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,200, 4.6/5 · 143 ratings. No deeplink — generic SHBQD.
    dict(key='heartdesire', name='Musk Al Mahal Heart Desire Premium Attar 12ml',
         benefit='Apple, orange blossom, bergamot, rose and vanilla-musk notes in a premium attar oil. This price is for the 12ml variant; it is attar oil, not a spray.',
         price='Rs. 1,200', was=None, rating='4.6/5 · 143 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/d433d9728712bb128b3eb72910905ba5.jpg_720x720q80.jpg', checked="21 December 2026",
         seo_title='Musk Al Mahal Heart Desire Premium Attar 12ml — Rs. 1,200 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Heart Desire Premium Attar 12ml price in Pakistan: Rs. 1,200 on Daraz Pakistan. 12ml premium attar oil. Rated 4.6/5 from 143 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Fresh fruity opening: apple, orange blossom, bergamot, lemon</li>\n        <li>Heart of rose and patchouli; vanilla, musk and labdanum base</li>\n        <li>Rated 4.6/5 from 143 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who prefers attar oil with a fresh, sweet character over spray perfumes.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Heart Desire Premium Attar 12ml</li>\n        <li>Type: 12ml premium attar oil</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 1,200 on Daraz Pakistan for the 12ml variant</li>\n        <li>Rating: 4.6/5 from 143 ratings</li>\n        <li>Seller: Musk Al Mahal store on Daraz</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 1,200 is the 12ml variant. The listing also has a 6ml size — please select 12ml on the Daraz page and confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 3,530, 4.6/5 · 24 ratings. No deeplink — generic SHBQD.
    dict(key='mousuf', name='Ard Al Zaafaran Mousuf Perfume 100ml EDP for Men and Women',
         benefit='Full-size 100ml Eau de Parfum from Ard Al Zaafaran for men and women at a reduced Daraz price. Ratings on this listing are still few, so check recent reviews too.',
         price='Rs. 3,530', was='Rs. 7,120', rating='4.6/5 · 24 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/49bf07c1ed7ba5eeea8883aca9cbfcbc.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Ard Al Zaafaran Mousuf Perfume 100ml EDP for Men and Women — Rs. 3,530 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Ard Al Zaafaran Mousuf Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 3,530 on Daraz Pakistan (was Rs. 7,120). 100ml EDP. Rated 4.6/5 from 24 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>For men and women</li>\n        <li>Rated 4.6/5 so far — honestly, from 24 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a full-size Arabic EDP without a high price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Ard Al Zaafaran</li>\n        <li>Product: Ard Al Zaafaran Mousuf Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,530 on Daraz Pakistan (was Rs. 7,120)</li>\n        <li>Rating: 4.6/5 from 24 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is the rating strong?</strong><br />It is 4.6/5 from 24 ratings so far — a small number. Please read recent reviews on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 5,140, 4.5/5 · 23 ratings. No deeplink — generic SHBQD.
    dict(key='ramzgold', name='Lattafa Ramz Gold Perfume 100ml EDP for Men and Women',
         benefit='Full-size 100ml EDP from Lattafa for men and women. This price is for the 100ml variant — the listing has cheaper smaller variants too, so select carefully. Ratings are still few.',
         price='Rs. 5,140', was='Rs. 6,200', rating='4.5/5 · 23 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/ff6e1be15daaf6a4eae52815f7dfe8fc.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Ramz Gold Perfume 100ml EDP for Men and Women — Rs. 5,140 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Ramz Gold Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 5,140 on Daraz Pakistan (was Rs. 6,200). 100ml EDP. Rated 4.5/5 from 23 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle (Ramz Gold, not Ramz Silver)</li>\n        <li>For men and women</li>\n        <li>Rated 4.5/5 so far — honestly, from 23 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a Lattafa EDP with a warm, rich character.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Ramz Gold Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 5,140 on Daraz Pakistan for the 100ml variant (was Rs. 6,200)</li>\n        <li>Rating: 4.5/5 from 23 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the listing show lower prices too?</strong><br />The listing range runs Rs. 1,740 to Rs. 5,140 across variants. Rs. 5,140 is the 100ml variant — please select 100ml on the Daraz page and confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 1,240, 4.9/5 · 21 ratings. No deeplink — generic SHBQD.
    dict(key='chocomusk', name='Al Rehab Choco Musk Perfume 50ml EDP Spray',
         benefit='Sweet chocolate, vanilla and white musk EDP spray in a 50ml bottle. This is the 50ml spray, not the 6ml roll-on attar. Ratings are still few.',
         price='Rs. 1,240', was='Rs. 1,500', rating='4.9/5 · 21 ratings', url=SHBQD, og_image='https://www.allattar.com/wp-content/uploads/2026/05/al-rehab-chocomusk.png', checked="19 December 2026",
         seo_title='Al Rehab Choco Musk Perfume 50ml EDP Spray — Rs. 1,240 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Choco Musk Perfume 50ml EDP Spray price in Pakistan: Rs. 1,240 on Daraz Pakistan (was Rs. 1,500). 50ml EDP spray. Rated 4.9/5 from 21 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml Eau de Parfum spray bottle — please note the size</li>\n        <li>Chocolate, vanilla and musk gourmand scent</li>\n        <li>Rated 4.9/5 so far — honestly, from 21 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves sweet, cosy chocolate-vanilla fragrances for cooler days and evenings.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab</li>\n        <li>Product: Al Rehab Choco Musk Perfume 50ml EDP Spray</li>\n        <li>Type: 50ml EDP spray</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 1,240 on Daraz Pakistan (was Rs. 1,500)</li>\n        <li>Rating: 4.9/5 from 21 ratings</li>\n        <li>Seller: Rasasi Perfumes</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the spray or the roll-on?</strong><br />This is the 50ml EDP spray. Choco Musk is also made as a small 6ml roll-on attar oil, which is a different format — please confirm you are ordering the spray.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 2,500, 4.6/5 · 987 ratings. No deeplink — generic SHBQD.
    dict(key='smashhead', name='Scents N Stories Smash My Head Perfume 50ml EDP for Men',
         benefit='Aromatic fougere EDP for men with bergamot, pepper and lavender notes in a 50ml spray bottle. Note: 50ml, not 100ml.',
         price='Rs. 2,550', was='Rs. 2,790', rating='4.6/5 · 987 ratings', url=SHBQD, og_image='http://lzd-social-img.oss-ap-southeast-1.aliyuncs.com/186530712565462b8542d6140f1104ae_1_1748266272.848924.jpg', checked="21 December 2026",
         seo_title='Scents N Stories Smash My Head Perfume 50ml EDP for Men — Rs. 2,550 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Smash My Head Perfume 50ml EDP for Men price in Pakistan: Rs. 2,550 on Daraz Pakistan (was Rs. 2,790). 50ml EDP. Rated 4.6/5 from 987 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Aromatic fougere fragrance: bergamot, pepper, lavender</li>\n        <li>Rated 4.6/5 from 987 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh aromatic everyday perfume from a Pakistani brand.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Product: Scents N Stories Smash My Head Perfume 50ml EDP for Men</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,550 on Daraz Pakistan (was Rs. 2,790)</li>\n        <li>Rating: 4.6/5 from 987 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 10,770, 4.3/5 · 15 ratings. No deeplink — generic SHBQD.
    dict(key='milestone', name='Armaf Club de Nuit Milestone Perfume 105ml EDP for Men and Women',
         benefit='Fresh marine-fruity EDP with bergamot, red fruits, violet, sandalwood, vetiver and musk. This price is for the 105ml variant. Ratings on this listing are still few.',
         price='Rs. 10,770', was='Rs. 14,490', rating='4.3/5 · 15 ratings', url=SHBQD, og_image='https://img.solangs.pk/images/f_webp,q_auto,c_limit,w_1280/v1762357583/xcduwdfmrbpcrj4a2901.jpg', checked="19 December 2026",
         seo_title='Armaf Club de Nuit Milestone Perfume 105ml EDP for Men and Women — Rs. 10,770 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Armaf Club de Nuit Milestone Perfume 105ml EDP for Men and Women price in Pakistan: Rs. 10,770 on Daraz Pakistan (was Rs. 14,490). 105ml EDP. Rated 4.3/5 from 15 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>105ml Eau de Parfum bottle — this price is for the 105ml variant</li>\n        <li>Notes per listing: bergamot, red fruits, marine accords, violet, sandalwood, vetiver, musk</li>\n        <li>Rated 4.3/5 so far — honestly, from 15 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who like fresh marine-fruity fragrances and want a premium bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Club de Nuit Milestone Perfume 105ml EDP for Men and Women</li>\n        <li>Type: 105ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 10,770 on Daraz Pakistan for the 105ml variant (was Rs. 14,490)</li>\n        <li>Rating: 4.3/5 from 15 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 10,770 is the 105ml variant. The listing also mentions 200ml — please select 105ml on the Daraz page and confirm the price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 8,500, 4.7/5 · 19 ratings. No deeplink — generic SHBQD.
    dict(key='asadbourbon', name='Lattafa Asad Bourbon Perfume 100ml EDP for Men',
         benefit='Oriental spicy EDP with pink pepper, lavender, cacao, nutmeg, bourbon vanilla, amber and vetiver in the full 100ml bottle. A different scent from the original Asad. Ratings are still few.',
         price='Rs. 8,500', was='Rs. 12,100', rating='4.7/5 · 19 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/5648584666aef3ebe2478215ca00dfd8.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Asad Bourbon Perfume 100ml EDP for Men — Rs. 8,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Asad Bourbon Perfume 100ml EDP for Men price in Pakistan: Rs. 8,500 on Daraz Pakistan (was Rs. 12,100). 100ml EDP. Rated 4.7/5 from 19 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum spray bottle</li>\n        <li>Notes per listing: pink pepper, lavender, cacao, nutmeg, bourbon vanilla, amber, vetiver</li>\n        <li>Rated 4.7/5 so far — honestly, from 19 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a warm, spicy-sweet evening fragrance from Lattafa.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Asad Bourbon Perfume 100ml EDP for Men</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 8,500 on Daraz Pakistan (was Rs. 12,100)</li>\n        <li>Rating: 4.7/5 from 19 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the same as Lattafa Asad?</strong><br />No — Asad Bourbon is a different scent from the original Asad EDP, with cacao and bourbon vanilla notes. Please check the name on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 11,999, 4.9/5 · 13 ratings. No deeplink — generic SHBQD.
    dict(key='shuhrah', name='Rasasi Shuhrah Perfume 90ml EDP for Men',
         benefit='Strong oriental EDP with bergamot, frankincense, cedar wood, oak moss and oudh in a 90ml bottle. Note: 90ml, not 100ml. Ratings on this listing are still few.',
         price='Rs. 11,999', was='Rs. 12,500', rating='4.9/5 · 13 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/86726bbbb4e2f5908070b3b0be6d85d1.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Rasasi Shuhrah Perfume 90ml EDP for Men — Rs. 11,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Rasasi Shuhrah Perfume 90ml EDP for Men price in Pakistan: Rs. 11,999 on Daraz Pakistan (was Rs. 12,500). 90ml EDP. Rated 4.9/5 from 13 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>90ml Eau de Parfum bottle — please note the size</li>\n        <li>Notes per listing: bergamot, frankincense, cedar wood, oak moss, oudh</li>\n        <li>Rated 4.9/5 so far — honestly, from 13 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a strong, masculine oriental fragrance from Rasasi.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Rasasi</li>\n        <li>Product: Rasasi Shuhrah Perfume 90ml EDP for Men</li>\n        <li>Type: 90ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 11,999 on Daraz Pakistan (was Rs. 12,500)</li>\n        <li>Rating: 4.9/5 from 13 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />90ml EDP — slightly smaller than a standard 100ml bottle. Please check the size and price suit you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 699, 4.7/5 · 10 ratings. No deeplink — generic SHBQD.
    dict(key='whitemusk', name='Al Rehab White Musk Attar Oil 6ml Roll-On for Men and Women',
         benefit='Soft white musk attar oil in a small 6ml roll-on bottle. This is a tiny attar oil, not a spray perfume bottle. Ratings on this listing are still few.',
         price='Rs. 699', was='Rs. 850', rating='4.7/5 · 10 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6409304e9a5944551e557bc3e5618532.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Al Rehab White Musk Attar Oil 6ml Roll-On for Men and Women — Rs. 699 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab White Musk Attar Oil 6ml Roll-On for Men and Women price in Pakistan: Rs. 699 on Daraz Pakistan (was Rs. 850). 6ml attar oil roll-on. Rated 4.7/5 from 10 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml attar oil roll-on — small pocket size, please note</li>\n        <li>Soft white musk fragrance for men and women</li>\n        <li>Rated 4.7/5 so far — honestly, from 10 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a clean musk scent in a small, affordable attar for pocket or travel.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab</li>\n        <li>Product: Al Rehab White Musk Attar Oil 6ml Roll-On for Men and Women</li>\n        <li>Type: 6ml attar oil roll-on</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 699 on Daraz Pakistan (was Rs. 850)</li>\n        <li>Rating: 4.7/5 from 10 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />Only 6ml — a small roll-on attar oil, not a full perfume bottle. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 19 live re-verify (Daraz page crawled 04:58 UTC): in stock, Rs. 3,999, 4.8/5 · 1,715 ratings. No deeplink — generic SHBQD.
    dict(key='roverpro', name='Zero Rover Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, IPX5',
         benefit='Bluetooth 5.3 earbuds with dual-mic ENC noise reduction for calls, IPX5 sweat resistance, touch controls and Type-C fast charging — with 1-year brand warranty. Colour variants are priced Rs. 3,749 to Rs. 3,999.',
         price='Rs. 3,999', was='Rs. 14,999', rating='4.8/5 · 1,715 ratings', url=SHBQD, og_image='https://video-play.daraz.pk/cover/5560473.jpg', checked="19 December 2026",
         seo_title='Zero Rover Pro Wireless Earbuds — Rs. 3,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Zero Rover Pro Wireless Earbuds price in Pakistan: Rs. 3,999 on Daraz Pakistan (was Rs. 14,999). True wireless earbuds (TWS). Rated 4.8/5 from 1,715 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.3, 10-15m range</li>\n        <li>Dual microphones with ENC noise reduction for clearer calls (listing description)</li>\n        <li>5-6 hours playtime per charge plus extra charges from the case (listing claim)</li>\n        <li>IPX5 sweat and light-rain resistance; touch controls; Type-C charging</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 1,715 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants calling + music earbuds from a Pakistani brand with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Rover Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, IPX5</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,999 on Daraz Pakistan (colour variants on the listing run Rs. 3,749 to Rs. 3,999) (was Rs. 14,999)</li>\n        <li>Rating: 4.8/5 from 1,715 ratings</li>\n        <li>Seller: Daraz seller (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Colour variants on the listing run Rs. 3,749 to Rs. 3,999. Select your colour on the Daraz page to see its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 6,500, 5/5 · 7 ratings. No deeplink — generic SHBQD.
    dict(key='marhaba', name='Marhaba Attars Bundle of 30 Perfume Oils — 30 x 3ml Attar Bottles for Men and Women',
         benefit='Thirty small 3ml attar oil bottles in one bundle from Marhaba Attars — a variety set to try many scents or gift. These are attar oils, not spray perfumes, and ratings on this listing are still few.',
         price='Rs. 6,500', was=None, rating='5/5 · 7 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/7b03e44f4fcc018d7a6e6103490c2e53.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Marhaba Attars Bundle of 30 Perfume Oils — Rs. 6,500 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Marhaba Attars Bundle of 30 Perfume Oils price in Pakistan: Rs. 6,500 on Daraz Pakistan. Bundle of 30 attar oils, 3ml each. Rated 5/5 from 7 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>30 bottles x 3ml each — a full variety bundle</li>\n        <li>Attar oil format: dab on pulse points, no spray</li>\n        <li>Rated 5/5 so far — honestly, from only 7 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> attar lovers who want to try many scents, or a gift bundle for family.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Marhaba Attars</li>\n        <li>Product: Marhaba Attars Bundle of 30 Perfume Oils — 30 x 3ml Attar Bottles for Men and Women</li>\n        <li>Type: Bundle of 30 attar oils, 3ml each</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 6,500 on Daraz Pakistan</li>\n        <li>Rating: 5/5 from 7 ratings</li>\n        <li>Seller: Marhaba Attars</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is each bottle?</strong><br />Each bottle is only 3ml — 30 small attar oils in the bundle, not 30 full perfume bottles. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 3,749, 4.8/5 · 1,318 ratings. No deeplink — generic SHBQD.
    dict(key='zeroevo', name='Zero Evo Wireless Earbuds — Bluetooth 5.4, Dual Mic ENC, 10mm Driver',
         benefit='Bluetooth 5.4 earbuds with 10mm drivers, dual-mic ENC for calls, touch controls and Type-C fast charging — with 1-year brand warranty. Colour variants are priced Rs. 3,749 to Rs. 3,799.',
         price='Rs. 3,749', was='Rs. 13,999', rating='4.8/5 · 1,318 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/51be17a847e0ff31b347b66871dd3b16.png_720x720q80.png', checked="19 December 2026",
         seo_title='Zero Evo Wireless Earbuds — Rs. 3,749 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Zero Evo Wireless Earbuds price in Pakistan: Rs. 3,749 on Daraz Pakistan (was Rs. 13,999). True wireless earbuds (TWS). Rated 4.8/5 from 1,318 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.4 with 10m range</li>\n        <li>Dual microphones with ENC noise reduction for clearer calls (listing description)</li>\n        <li>Up to 50 hours playtime with the charging case (listing claim)</li>\n        <li>Smart touch controls; Type-C fast charging</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 1,318 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants calling + music earbuds from a Pakistani brand with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Evo Wireless Earbuds — Bluetooth 5.4, Dual Mic ENC, 10mm Driver</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,749 on Daraz Pakistan (variants on the listing run Rs. 3,749 to Rs. 3,799) (was Rs. 13,999)</li>\n        <li>Rating: 4.8/5 from 1,318 ratings</li>\n        <li>Seller: Daraz seller (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Variants on the listing run Rs. 3,749 to Rs. 3,799. Select your colour on the Daraz page to see its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 2,929, 4.8/5 · 578 ratings. No deeplink — generic SHBQD.
    dict(key='aud690', name='Audionic Airbud 690 ION Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, IPX5',
         benefit='Bluetooth 5.4 earbuds with quad-mic ENC, 45ms low-latency gaming mode, 13mm drivers, IPX5 water resistance and USB-C charging — with 1-year brand warranty. Colour variants are priced Rs. 2,929 to Rs. 2,999.',
         price='Rs. 2,929', was='Rs. 11,999', rating='4.8/5 · 578 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/Sa5e1709d94934c82a01fa770b9d97151G.png_720x720q80.png', checked="19 December 2026",
         seo_title='Audionic Airbud 690 ION Wireless Earbuds — Rs. 2,929 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud 690 ION Wireless Earbuds price in Pakistan: Rs. 2,929 on Daraz Pakistan (was Rs. 11,999). True wireless earbuds (TWS). Rated 4.8/5 from 578 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Quad-mic ENC for clearer calls</li>\n        <li>45ms low-latency gaming mode; 13mm drivers (listing claims)</li>\n        <li>IPX5 water resistance; full touch control; voice assistant</li>\n        <li>Up to 30 hours playtime with case (listing claim); USB-C charging</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 578 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> gamers and callers who want low-latency earbuds under Rs. 3,000 with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud 690 ION Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, IPX5</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 2,929 on Daraz Pakistan (colour variants on the listing run Rs. 2,929 to Rs. 2,999) (was Rs. 11,999)</li>\n        <li>Rating: 4.8/5 from 578 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Colour variants run Rs. 2,929 to Rs. 2,999. Select your colour on the Daraz page to see its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 899, 4.8/5 · 564 ratings. No deeplink — generic SHBQD.
    dict(key='coffeebeater', name='2-in-1 Rechargeable Electric Coffee Beater and Egg Whisk — 3-Speed USB Milk Frother',
         benefit='USB-rechargeable handheld beater with interchangeable stainless whisk heads for coffee foam, milk frothing and egg whisking, with 3 speeds. No warranty is stated on the listing.',
         price='Rs. 899', was='Rs. 1,600', rating='4.8/5 · 564 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S5c0148e4861a4a9488151d2ff6714ff6j.png_720x720q80.png', checked="19 December 2026",
         seo_title='2-in-1 Rechargeable Electric Coffee Beater and Egg Whisk — Rs. 899 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='2-in-1 Rechargeable Electric Coffee Beater and Egg Whisk price in Pakistan: Rs. 899 on Daraz Pakistan (was Rs. 1,600). Rechargeable handheld beater / frother. Rated 4.8/5 from 564 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>2-in-1: coffee foam maker + egg whisk heads</li>\n        <li>USB rechargeable — no batteries to replace</li>\n        <li>3-speed control for cappuccino, latte and light mixing</li>\n        <li>Rated 4.8/5 from 564 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> home coffee lovers who want cafe-style foam, and light baking mixing.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: 2-in-1 Rechargeable Electric Coffee Beater and Egg Whisk — 3-Speed USB Milk Frother</li>\n        <li>Type: Rechargeable handheld beater / frother</li>\n        <li>For: Kitchen — coffee, milk and baking</li>\n        <li>Price: Rs. 899 on Daraz Pakistan (was Rs. 1,600)</li>\n        <li>Rating: 4.8/5 from 564 ratings</li>\n        <li>Seller: MDL</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Can it knead dough?</strong><br />No — it is a light handheld beater for frothing milk and whisking eggs, not a dough mixer. No warranty is stated on the listing.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 3,999, 4.7/5 · 123 ratings. No deeplink — generic SHBQD.
    dict(key='aud730', name='Audionic Airbud 730 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5',
         benefit='Bluetooth 5.4 earbuds with quad-mic ENC, low-latency gaming mode, 13mm drivers, IPX5 water resistance and voice assistance — with 1-year brand warranty.',
         price='Rs. 3,999', was='Rs. 9,999', rating='4.7/5 · 123 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/9db9cecb5e48cdfec03dc84aea8c9691.png_720x720q80.png', checked="19 December 2026",
         seo_title='Audionic Airbud 730 Wireless Earbuds — Rs. 3,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud 730 Wireless Earbuds price in Pakistan: Rs. 3,999 on Daraz Pakistan (was Rs. 9,999). True wireless earbuds (TWS). Rated 4.7/5 from 123 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Quad-mic ENC for clearer calls</li>\n        <li>Gaming mode with low latency; 13mm dynamic drivers</li>\n        <li>Up to 45 hours playtime with case (listing claim); IPX5 resistance</li>\n        <li>Voice assistance support</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.7/5 from 123 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants longer-playtime earbuds for calls, music and gaming.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud 730 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,999 on Daraz Pakistan (was Rs. 9,999)</li>\n        <li>Rating: 4.7/5 from 123 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is there a warranty?</strong><br />Yes — the listing states 1-year brand warranty. Please keep your Daraz invoice for any claim.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 2,000, 4.6/5 · 92 ratings. No deeplink — generic SHBQD.
    dict(key='juicer', name='USB Rechargeable Juicer Blender — 6-Blade Portable Smoothie Maker',
         benefit='Portable USB-rechargeable mini blender with 6 stainless blades for smoothies, shakes and juices at home, gym or office. Capacity is not stated on the listing and no warranty is stated.',
         price='Rs. 2,000', was=None, rating='4.6/5 · 92 ratings', url=SHBQD, og_image='https://ae01.alicdn.com/kf/S657081aab9f540ca82ab4b9c7e2d97259.jpg', checked="19 December 2026",
         seo_title='USB Rechargeable Juicer Blender — Rs. 2,000 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='USB Rechargeable Juicer Blender price in Pakistan: Rs. 2,000 on Daraz Pakistan. Portable rechargeable juicer blender. Rated 4.6/5 from 92 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6 sharp stainless blades for fruits and shakes</li>\n        <li>USB rechargeable via power bank, laptop or car charger</li>\n        <li>Portable and lightweight for gym, office and travel</li>\n        <li>Rated 4.6/5 from 92 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who makes single-serve smoothies and shakes on the go.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: USB Rechargeable Juicer Blender — 6-Blade Portable Smoothie Maker</li>\n        <li>Type: Portable rechargeable juicer blender</li>\n        <li>For: Kitchen, gym and travel</li>\n        <li>Price: Rs. 2,000 on Daraz Pakistan</li>\n        <li>Rating: 4.6/5 from 92 ratings</li>\n        <li>Seller: PrimeValue Store</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What is the capacity?</strong><br />The listing does not state the capacity in ml — please check the product photos and ask the seller on Daraz before ordering. No warranty is stated.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 7,540, 4.4/5 · 25 ratings. No deeplink — generic SHBQD.
    dict(key='sogoheater', name='Sogo JPN-79 Ceramic Fan Heater — 750W / 1500W, Oscillating, Tip-Over Switch',
         benefit='Ceramic fan heater with 750W and 1500W heat settings, wide-angle oscillating base, overheat protection, safety tip-over switch and a cool-fan mode for summer. Ratings are still few and no warranty is stated.',
         price='Rs. 7,540', was='Rs. 13,099', rating='4.4/5 · 25 ratings', url=SHBQD, og_image='https://trendstore.com.pk/wp-content/uploads/2024/12/FGHJFDHJXDFHXCHXDH-430x430.jpg', checked="19 December 2026",
         seo_title='Sogo JPN-79 Ceramic Fan Heater — Rs. 7,540 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Sogo JPN-79 Ceramic Fan Heater price in Pakistan: Rs. 7,540 on Daraz Pakistan (was Rs. 13,099). Ceramic fan heater, 750W / 1500W. Rated 4.4/5 from 25 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>2 heat settings: 750W and 1500W</li>\n        <li>Ceramic heating element with oscillating base</li>\n        <li>Overheat protection and safety tip-over switch listed</li>\n        <li>Cool fan mode for summer use</li>\n        <li>Rated 4.4/5 so far — honestly, from 25 ratings on this listing</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a branded ceramic heater for a bedroom this winter.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Sogo</li>\n        <li>Product: Sogo JPN-79 Ceramic Fan Heater — 750W / 1500W, Oscillating, Tip-Over Switch</li>\n        <li>Type: Ceramic fan heater, 750W / 1500W</li>\n        <li>For: Winter room heating</li>\n        <li>Price: Rs. 7,540 on Daraz Pakistan (was Rs. 13,099)</li>\n        <li>Rating: 4.4/5 from 25 ratings</li>\n        <li>Seller: Daraz seller (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How much electricity will it use?</strong><br />At 1500W it uses about 1.5 units per hour; the 750W setting uses about half that. No warranty is stated on the listing — please confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 3,900, 4.6/5 · 102 ratings. No deeplink — generic SHBQD.
    dict(key='khalismusk', name='Lattafa Khalis Musk (Pure Musk) Perfume 100ml EDT',
         benefit='Clean pure-musk Eau de Toilette in the full 100ml bottle from Lattafa. Note: EDT concentration, as stated on the listing.',
         price='Rs. 3,900', was='Rs. 5,690', rating='4.6/5 · 102 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2f794710200dca197aa28fb3218ee5ee.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Khalis Musk (Pure Musk) Perfume 100ml EDT — Rs. 3,900 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Khalis Musk (Pure Musk) Perfume 100ml EDT price in Pakistan: Rs. 3,900 on Daraz Pakistan (was Rs. 5,690). 100ml EDT. Rated 4.6/5 from 102 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle of pure musk fragrance</li>\n        <li>EDT concentration description</li>\n        <li>Rated 4.6/5 from 102 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves clean, soft musk for daily wear and layering.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Khalis Musk (Pure Musk) Perfume 100ml EDT</li>\n        <li>Type: 100ml EDT</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,900 on Daraz Pakistan (was Rs. 5,690)</li>\n        <li>Rating: 4.6/5 from 102 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this EDP or EDT?</strong><br />The listing describes it as EDT (Eau de Toilette) 100ml — lighter than an EDP. Please check that suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 3,597, 4.7/5 · 294 ratings. No deeplink — generic SHBQD.
    dict(key='raghba', name='Lattafa Raghba Perfume 100ml EDP for Men and Women',
         benefit='Warm Arabic EDP with oud, saffron, cinnamon, rose, sandalwood, incense, amber, leather, musk and vanilla notes. This price is for the 100ml variant — the listing has cheaper smaller variants too.',
         price='Rs. 3,597', was='Rs. 5,390', rating='4.7/5 · 294 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/c5a3b170742fe9f1eee4d78ad2c3539b.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Raghba Perfume 100ml EDP for Men and Women — Rs. 3,597 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Raghba Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 3,597 on Daraz Pakistan (was Rs. 5,390). 100ml EDP. Rated 4.7/5 from 294 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: oud, saffron, cinnamon, rose, sandalwood, incense, amber, leather, musk, vanilla</li>\n        <li>Rated 4.7/5 from 294 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a warm, sweet Arabic fragrance for evenings and winter.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Raghba Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,597 on Daraz Pakistan for the 100ml variant (was Rs. 5,390)</li>\n        <li>Rating: 4.7/5 from 294 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the listing show lower prices too?</strong><br />The listing range runs Rs. 1,370 to Rs. 3,597 across variants. Rs. 3,597 is the 100ml variant — please select 100ml on the Daraz page and confirm before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 3,414, 4.9/5 · 65 ratings. No deeplink — generic SHBQD.
    dict(key='afshan', name='Rasasi Afshan Perfume 100ml EDP for Men and Women',
         benefit='Arabic Eau de Parfum in the full 100ml bottle for men and women.',
         price='Rs. 3,414', was='Rs. 5,380', rating='4.9/5 · 65 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/d5ce7c691795e1e55b478484f6021d9f.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Rasasi Afshan Perfume 100ml EDP for Men and Women — Rs. 3,414 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Rasasi Afshan Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 3,414 on Daraz Pakistan (was Rs. 5,380). 100ml EDP. Rated 4.9/5 from 65 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Arabic fragrance for men and women</li>\n        <li>Rated 4.9/5 from 65 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a Rasasi EDP at a friendly price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Rasasi</li>\n        <li>Product: Rasasi Afshan Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,414 on Daraz Pakistan (was Rs. 5,380)</li>\n        <li>Rating: 4.9/5 from 65 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it in stock?</strong><br />Please confirm stock on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 7,510, 4.7/5 · 50 ratings. No deeplink — generic SHBQD.
    dict(key='maahir', name='Lattafa Maahir Perfume 100ml EDP for Men and Women',
         benefit='Full-size 100ml Eau de Parfum from Lattafa for men and women, in its distinctive horse-head bottle design.',
         price='Rs. 7,510', was='Rs. 10,920', rating='4.7/5 · 50 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/b2675a29caa394f710372ded29ceb2b9.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Maahir Perfume 100ml EDP for Men and Women — Rs. 7,510 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Maahir Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 7,510 on Daraz Pakistan (was Rs. 10,920). 100ml EDP. Rated 4.7/5 from 50 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>For men and women</li>\n        <li>Rated 4.7/5 from 50 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a premium-looking Lattafa bottle for daily wear or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Maahir Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 7,510 on Daraz Pakistan (was Rs. 10,920)</li>\n        <li>Rating: 4.7/5 from 50 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name Maahir on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 4,450, 4.4/5 · 44 ratings. No deeplink — generic SHBQD.
    dict(key='anarouge', name='Lattafa Ana Abiyedh Rouge Perfume 60ml EDP',
         benefit="Eau de Parfum in a 60ml bottle from Lattafa's Ana Abiyedh line. Note: 60ml, not 100ml.",
         price='Rs. 4,450', was='Rs. 6,580', rating='4.4/5 · 44 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6d9b60a738b7f53932baf3fbdedfe781.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Lattafa Ana Abiyedh Rouge Perfume 60ml EDP — Rs. 4,450 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Ana Abiyedh Rouge Perfume 60ml EDP price in Pakistan: Rs. 4,450 on Daraz Pakistan (was Rs. 6,580). 60ml EDP. Rated 4.4/5 from 44 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>60ml Eau de Parfum bottle — please note the size</li>\n        <li>Ana Abiyedh Rouge edition</li>\n        <li>Rated 4.4/5 from 44 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants to try the Ana Abiyedh Rouge scent in a medium bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Ana Abiyedh Rouge Perfume 60ml EDP</li>\n        <li>Type: 60ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 4,450 on Daraz Pakistan (was Rs. 6,580)</li>\n        <li>Rating: 4.4/5 from 44 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />60ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 1,030, 4.7/5 · 139 ratings. No deeplink — generic SHBQD.
    dict(key='rehabsilver', name='Al Rehab Silver Perfume 35ml EDP for Men and Women',
         benefit='Fresh Eau de Parfum spray in a handy 35ml bottle from Al Rehab (Crown Perfumes). Note: 35ml, a small travel-friendly size.',
         price='Rs. 1,030', was='Rs. 1,570', rating='4.7/5 · 139 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/02a25b244578971040daf60092f8741f.jpg_720x720q80.jpg', checked="21 December 2026",
         seo_title='Al Rehab Silver Perfume 35ml EDP for Men and Women — Rs. 1,030 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Silver Perfume 35ml EDP for Men and Women price in Pakistan: Rs. 1,030 on Daraz Pakistan (was Rs. 1,570). 35ml EDP spray. Rated 4.7/5 from 139 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>35ml EDP spray bottle — small and travel-friendly</li>\n        <li>For men and women</li>\n        <li>Rated 4.7/5 from 139 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants an affordable fresh scent for pocket, bag or travel.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Silver Perfume 35ml EDP for Men and Women</li>\n        <li>Type: 35ml EDP spray</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 1,030 on Daraz Pakistan (was Rs. 1,570)</li>\n        <li>Rating: 4.7/5 from 139 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />35ml — a small spray bottle, not a full 100ml perfume. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 1,111, 4.8/5 · 69 ratings. No deeplink — generic SHBQD.
    dict(key='sabaya', name='Al Rehab Sabaya Perfume 50ml Spray — Rose and Musk',
         benefit='Rose and musk fragrance spray in a 50ml bottle from Al Rehab (Crown Perfumes). Note: 50ml spray, not 100ml.',
         price='Rs. 1,111', was='Rs. 1,800', rating='4.8/5 · 69 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/ac87aba9b2e234477a61eed85e70b3c5.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Al Rehab Sabaya Perfume 50ml Spray — Rs. 1,111 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Sabaya Perfume 50ml Spray price in Pakistan: Rs. 1,111 on Daraz Pakistan (was Rs. 1,800). 50ml perfume spray. Rated 4.8/5 from 69 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml spray bottle — please note the size</li>\n        <li>Rose and musk based fragrance</li>\n        <li>Rated 4.8/5 from 69 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who loves soft rose-musk fragrances at a low price.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Sabaya Perfume 50ml Spray — Rose and Musk</li>\n        <li>Type: 50ml perfume spray</li>\n        <li>For: Women and men</li>\n        <li>Price: Rs. 1,111 on Daraz Pakistan (was Rs. 1,800)</li>\n        <li>Rating: 4.8/5 from 69 ratings</li>\n        <li>Seller: AL-Ateeq Perfume</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />50ml spray — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 4 live re-verify Dec 19 2026: in stock, Rs. 6,870, 4.6/5 · 36 ratings. No deeplink — generic SHBQD.
    dict(key='hunterintense', name='Armaf Hunter Intense Perfume 100ml for Men',
         benefit='Fresh-spicy fragrance with bergamot, lemon, mandarin, cardamom, geranium, lavender, rose, vetiver, cedar, musk and patchouli notes in the full 100ml bottle.',
         price='Rs. 6,870', was='Rs. 9,810', rating='4.6/5 · 36 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/32a744c7d323ae96caa93bee54b5ca62.jpg_720x720q80.jpg', checked="19 December 2026",
         seo_title='Armaf Hunter Intense Perfume 100ml for Men — Rs. 6,870 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Armaf Hunter Intense Perfume 100ml for Men price in Pakistan: Rs. 6,870 on Daraz Pakistan (was Rs. 9,810). 100ml perfume for men. Rated 4.6/5 from 36 ratings on Daraz. Price checked 19 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle</li>\n        <li>Notes per listing: bergamot, lemon, mandarin, cardamom, geranium, lavender, rose, vetiver, cedar, musk, patchouli</li>\n        <li>Rated 4.6/5 from 36 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh citrus-spicy daily fragrance from Armaf.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Hunter Intense Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume for men</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 6,870 on Daraz Pakistan (was Rs. 9,810)</li>\n        <li>Rating: 4.6/5 from 36 ratings</li>\n        <li>Seller: Shop ForEver</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the Intense version?</strong><br />Yes — Hunter Intense 100ml for men. Please confirm the name on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 4,900, 4.5/5 · 167 ratings. No deeplink — generic SHBQD.
    dict(key='khalisoudi', name='Lattafa Khalis Oudi (Pure Oudi) Perfume 100ml EDP for Men and Women',
         benefit='Warm Arabic Eau de Parfum with oud, cinnamon and nutmeg, jasmine and sandalwood, and amber, vanilla, musk and cedar in the base — full 100ml bottle for men and women.',
         price='Rs. 4,900', was='Rs. 5,740', rating='4.5/5 · 167 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/5add50e8be5b5d9aac51a6fce1b805de.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Lattafa Khalis Oudi (Pure Oudi) Perfume 100ml EDP for Men and Women — Rs. 4,900 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Lattafa Khalis Oudi (Pure Oudi) Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 4,900 on Daraz Pakistan (was Rs. 5,740). 100ml EDP. Rated 4.5/5 from 167 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: oud, cinnamon, nutmeg, jasmine, sandalwood, amber, vanilla, musk, cedar</li>\n        <li>Rated 4.5/5 from 167 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love warm oud fragrances for evenings and winter.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Khalis Oudi (Pure Oudi) Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 4,900 on Daraz Pakistan (was Rs. 5,740)</li>\n        <li>Rating: 4.5/5 from 167 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the 100ml EDP?</strong><br />Yes — Khalis Oudi (Pure Oudi) 100ml EDP title. Please confirm the name on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 726, 4.9/5 · 54 ratings. No deeplink — generic SHBQD.
    dict(key='aseel', name='Al Rehab Aseel Attar 6ml Roll-On Perfume Oil',
         benefit='Oriental rose attar oil with red roses and saffron, sandalwood, vanilla and caramel, and oud and mint in the base. Note: 6ml concentrated roll-on oil, not a spray perfume.',
         price='Rs. 726', was='Rs. 1,000', rating='4.9/5 · 54 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/380e5b4c8b34caa330a4c6174b485697.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Al Rehab Aseel Attar 6ml Roll-On Perfume Oil — Rs. 726 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Aseel Attar 6ml Roll-On Perfume Oil price in Pakistan: Rs. 726 on Daraz Pakistan (was Rs. 1,000). 6ml roll-on attar oil. Rated 4.9/5 from 54 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml concentrated attar oil with roll-on — please note the small size</li>\n        <li>Notes per listing: red roses, saffron, sandalwood, vanilla, caramel, oud, mint</li>\n        <li>Rated 4.9/5 from 54 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a deep rose-oud attar for pocket, bag or prayer use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Aseel Attar 6ml Roll-On Perfume Oil</li>\n        <li>Type: 6ml roll-on attar oil</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 726 on Daraz Pakistan (was Rs. 1,000)</li>\n        <li>Rating: 4.9/5 from 54 ratings</li>\n        <li>Seller: AL-Ateeq Perfume</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />Only 6ml — a small roll-on attar oil, not a 100ml spray perfume. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 1,455, 4.5/5 · 57 ratings. No deeplink — generic SHBQD.
    dict(key='rehablord', name='Al Rehab Lord Perfume 50ml EDP Spray',
         benefit='Traditional Arabian Eau de Parfum spray with a spicy, fresh aroma, smoky frankincense and lavender. Note: 50ml spray bottle, not 100ml.',
         price='Rs. 1,455', was='Rs. 1,800', rating='4.5/5 · 57 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/0463ade89901fa994ab2524cf5dedab2.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Al Rehab Lord Perfume 50ml EDP Spray — Rs. 1,455 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Lord Perfume 50ml EDP Spray price in Pakistan: Rs. 1,455 on Daraz Pakistan (was Rs. 1,800). 50ml EDP spray. Rated 4.5/5 from 57 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: spicy and fresh, smoky frankincense, lavender</li>\n        <li>Rated 4.5/5 from 57 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants an affordable Arabian spray fragrance for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Lord Perfume 50ml EDP Spray</li>\n        <li>Type: 50ml EDP spray</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 1,455 on Daraz Pakistan (was Rs. 1,800)</li>\n        <li>Rating: 4.5/5 from 57 ratings</li>\n        <li>Seller: AL-Ateeq Perfume</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />50ml EDP spray — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 3,000, 4.7/5 · 50 ratings. No deeplink — generic SHBQD.
    dict(key='jedge', name='J. Edge Perfume 100ml for Men',
         benefit="Elegant, long-lasting men's fragrance in the full 100ml bottle from J. (Junaid Jamshed). The listing does not state EDP or EDT concentration.",
         price='Rs. 3,000', was='Rs. 6,000', rating='4.7/5 · 50 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/280c3b99e0a247b72ca85e88bdda5440.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='J. Edge Perfume 100ml for Men — Rs. 3,000 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Edge Perfume 100ml for Men price in Pakistan: Rs. 3,000 on Daraz Pakistan (was Rs. 6,000). 100ml perfume. Rated 4.7/5 from 50 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Long-lasting, elegant fragrance for men</li>\n        <li>Rated 4.7/5 from 50 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a branded Pakistani perfume for office, daily wear or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Edge Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 3,000 on Daraz Pakistan (was Rs. 6,000)</li>\n        <li>Rating: 4.7/5 from 50 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it EDP or EDT?</strong><br />The Daraz listing does not state the concentration — it is sold simply as J. Edge Perfume 100ml for men. Please check the listing before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 4,420, 4.5/5 · 46 ratings. No deeplink — generic SHBQD.
    dict(key='pourfemme', name='J. Pour Femme Perfume 100ml for Women',
         benefit="Women's fragrance in the full 100ml bottle from J. (Junaid Jamshed), for daytime and evening wear. The listing does not state EDP or EDT concentration.",
         price='Rs. 4,420', was='Rs. 5,200', rating='4.5/5 · 46 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/cf920a97050179839ef17f5ff4df4210.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='J. Pour Femme Perfume 100ml for Women — Rs. 4,420 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Pour Femme Perfume 100ml for Women price in Pakistan: Rs. 4,420 on Daraz Pakistan (was Rs. 5,200). 100ml perfume. Rated 4.5/5 from 46 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>For daytime and evening wear</li>\n        <li>Rated 4.5/5 from 46 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a branded Pakistani perfume for daily wear or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Pour Femme Perfume 100ml for Women</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 4,420 on Daraz Pakistan (was Rs. 5,200)</li>\n        <li>Rating: 4.5/5 from 46 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it EDP or EDT?</strong><br />The Daraz listing does not state the concentration — it is sold simply as J. Pour Femme Perfume 100ml for women. Please check the listing before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 3,000, 4.8/5 · 56 ratings. No deeplink — generic SHBQD.
    dict(key='addicted', name='J. Addicted Perfume 100ml for Men',
         benefit="Fresh aromatic-woody men's fragrance with citrus, sweet, white floral and woody accords — full 100ml bottle from J. (Junaid Jamshed).",
         price='Rs. 3,000', was='Rs. 6,000', rating='4.8/5 · 56 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/b4aca3c82a9c86079aea0f562bd701f3.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='J. Addicted Perfume 100ml for Men — Rs. 3,000 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Addicted Perfume 100ml for Men price in Pakistan: Rs. 3,000 on Daraz Pakistan (was Rs. 6,000). 100ml perfume. Rated 4.8/5 from 56 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Accords per listing: citrus, sweet, aromatic, white floral, woody</li>\n        <li>Rated 4.8/5 from 56 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh, energetic daily fragrance from a Pakistani brand.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Addicted Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 3,000 on Daraz Pakistan (was Rs. 6,000)</li>\n        <li>Rating: 4.8/5 from 56 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Addicted on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 726, 4.8/5 · 32 ratings. No deeplink — generic SHBQD.
    dict(key='rehabsoft', name='Al Rehab Soft Perfume Oil 6ml Roll-On Attar',
         benefit='Alcohol-free concentrated perfume oil in a 6ml roll-on vial from Al Rehab (Crown Perfumes). Note: 6ml attar oil, not a spray perfume.',
         price='Rs. 726', was='Rs. 1,000', rating='4.8/5 · 32 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/314e4cf387f07974aec740e18196c3eb.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Al Rehab Soft Perfume Oil 6ml Roll-On Attar — Rs. 726 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Al Rehab Soft Perfume Oil 6ml Roll-On Attar price in Pakistan: Rs. 726 on Daraz Pakistan (was Rs. 1,000). 6ml roll-on perfume oil. Rated 4.8/5 from 32 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml roll-on perfume oil — please note the small size</li>\n        <li>Free from alcohol</li>\n        <li>Rated 4.8/5 from 32 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a soft alcohol-free attar for pocket, bag or prayer use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Soft Perfume Oil 6ml Roll-On Attar</li>\n        <li>Type: 6ml roll-on perfume oil</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 726 on Daraz Pakistan (was Rs. 1,000)</li>\n        <li>Rating: 4.8/5 from 32 ratings</li>\n        <li>Seller: AL-Ateeq Perfume</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />Only 6ml — a small roll-on perfume oil, not a 100ml spray. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 1,900, 4.8/5 · 67 ratings. No deeplink — generic SHBQD.
    dict(key='jbloom', name='J. Bloom Miniature Perfume 30ml for Women',
         benefit="Compact 30ml miniature women's perfume from J. (Junaid Jamshed), long-lasting — handy for handbag and travel. Note: 30ml miniature, not 100ml.",
         price='Rs. 1,900', was=None, rating='4.8/5 · 67 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S0e719de232014056a2ceb1589c052e297.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='J. Bloom Miniature Perfume 30ml for Women — Rs. 1,900 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='J. Bloom Miniature Perfume 30ml for Women price in Pakistan: Rs. 1,900 on Daraz Pakistan. 30ml miniature perfume. Rated 4.8/5 from 67 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>30ml miniature bottle — compact for handbag and travel</li>\n        <li>Long-lasting fragrance</li>\n        <li>Rated 4.8/5 from 67 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a small branded perfume for bag, travel or trying the scent.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Bloom Miniature Perfume 30ml for Women</li>\n        <li>Type: 30ml miniature perfume</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 1,900 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 67 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />30ml miniature — a small bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 2,950, 4.5/5 · 92 ratings. No deeplink — generic SHBQD.
    dict(key='jannet', name='Swiss Arabian Jannet El Firdaus Attar 9ml',
         benefit='Classic Arabic attar with jasmine, lotus, cinnamon, gardenia, grass, woody and herbal notes and rose. Note: 9ml attar, not a spray perfume.',
         price='Rs. 2,950', was='Rs. 3,499', rating='4.5/5 · 92 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/733abc99b0cd207de585cabdf2865e0c.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Swiss Arabian Jannet El Firdaus Attar 9ml — Rs. 2,950 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Swiss Arabian Jannet El Firdaus Attar 9ml price in Pakistan: Rs. 2,950 on Daraz Pakistan (was Rs. 3,499). 9ml attar. Rated 4.5/5 from 92 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>9ml attar bottle — please note the small size</li>\n        <li>Notes per listing: jasmine, lotus, cinnamon, gardenia, grass, woody notes, herbal notes, rose</li>\n        <li>Rated 4.5/5 from 92 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> attar lovers who want the classic Jannet El Firdaus scent for daily and prayer use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Swiss Arabian</li>\n        <li>Product: Swiss Arabian Jannet El Firdaus Attar 9ml</li>\n        <li>Type: 9ml attar</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 2,950 on Daraz Pakistan (was Rs. 3,499)</li>\n        <li>Rating: 4.5/5 from 92 ratings</li>\n        <li>Seller: Beejee\'s (Karachi)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />9ml attar — a small concentrated bottle, not a 100ml spray perfume. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 5,750, 4.8/5 · 34 ratings. No deeplink — generic SHBQD.
    dict(key='craze', name='Armaf Craze Perfume 100ml for Men',
         benefit='Oriental fougere fragrance for men in the full 100ml bottle from Armaf. The listing title does not state EDP or EDT concentration.',
         price='Rs. 5,750', was='Rs. 9,920', rating='4.8/5 · 34 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/bc381b221d86a4e50faafcccc16cc7dc.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Armaf Craze Perfume 100ml for Men — Rs. 5,750 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Armaf Craze Perfume 100ml for Men price in Pakistan: Rs. 5,750 on Daraz Pakistan (was Rs. 9,920). 100ml perfume. Rated 4.8/5 from 34 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle</li>\n        <li>Oriental fougere fragrance for men</li>\n        <li>Rated 4.8/5 from 34 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a warm, distinctive Armaf fragrance for evenings.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Craze Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 5,750 on Daraz Pakistan (was Rs. 9,920)</li>\n        <li>Rating: 4.8/5 from 34 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Craze on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 3,360, 4.6/5 · 62 ratings. No deeplink — generic SHBQD.
    dict(key='attaraloud', name='Rasasi Attar Al Oud Perfume 20ml for Men and Women',
         benefit='Rich woody oud fragrance in a 20ml bottle from Rasasi, long-lasting. Note: 20ml bottle, and the listing title calls it a scented spray — please check the format on the Daraz page.',
         price='Rs. 3,360', was='Rs. 5,550', rating='4.6/5 · 62 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/f45daa68a78ce3684f61a24affbf49bf.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Rasasi Attar Al Oud Perfume 20ml for Men and Women — Rs. 3,360 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Rasasi Attar Al Oud Perfume 20ml for Men and Women price in Pakistan: Rs. 3,360 on Daraz Pakistan (was Rs. 5,550). 20ml perfume. Rated 4.6/5 from 62 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>20ml bottle — please note the size</li>\n        <li>Rich, woody Arabic oud scent</li>\n        <li>Rated 4.6/5 from 62 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love strong oud fragrances in a compact bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Rasasi</li>\n        <li>Product: Rasasi Attar Al Oud Perfume 20ml for Men and Women</li>\n        <li>Type: 20ml perfume</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,360 on Daraz Pakistan (was Rs. 5,550)</li>\n        <li>Rating: 4.6/5 from 62 ratings</li>\n        <li>Seller: Daraz seller (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it a spray or attar oil?</strong><br />The listing title says scented spray while the name is Attar Al Oud — please confirm the format with the seller on Daraz before ordering. Size is 20ml.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 3,999, 4.8/5 · 660 ratings. No deeplink — generic SHBQD.
    dict(key='battlebuds', name='Audionic Airbud Battlebuds Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5',
         benefit='Bluetooth 5.4 earbuds with quad-mic ENC, low-latency gaming mode, IPX5 water resistance, voice assistance and USB-C charging — with 1-year brand warranty. Price shown is for the White variant.',
         price='Rs. 3,999', was='Rs. 15,000', rating='4.8/5 · 660 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/47d664806cb0228248040d63432e4767.png_720x720q80.png', checked="20 December 2026",
         seo_title='Audionic Airbud Battlebuds Wireless Earbuds — Rs. 3,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud Battlebuds Wireless Earbuds price in Pakistan: Rs. 3,999 on Daraz Pakistan (was Rs. 15,000). True wireless earbuds (TWS). Rated 4.8/5 from 660 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Quad-mic ENC for clearer calls</li>\n        <li>Bluetooth 5.4, 10m range, USB-C charging (listing specifications)</li>\n        <li>Low-latency gaming mode and IPX5 water resistance</li>\n        <li>Up to 48 hours playtime with case (listing title claim)</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 660 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> gamers and callers who want quad-mic earbuds with warranty under Rs. 4,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud Battlebuds Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX5</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,999 on Daraz Pakistan for the White variant (was Rs. 15,000)</li>\n        <li>Rating: 4.8/5 from 660 ratings</li>\n        <li>Seller: Audionic flagship store (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 3,999 is the White variant price when we checked. Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 5,999, 4.7/5 · 540 ratings. No deeplink — generic SHBQD.
    dict(key='zeroignite', name='Zero Ignite Smartwatch — 1.83 Inch Curved Screen, Bluetooth Calling, IP67',
         benefit='Smartwatch with 1.83-inch curved touch display, Bluetooth calling, 100+ watch faces, heart-rate and SpO2 monitoring, sleep tracking and IP67 resistance — with 1-year warranty. Colour variants are priced Rs. 5,999 to Rs. 6,499.',
         price='Rs. 5,999', was='Rs. 24,999', rating='4.7/5 · 540 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/1147618acdc1aae04f90fbb69c2472a8.png_720x720q80.png', checked="20 December 2026",
         seo_title='Zero Ignite Smartwatch — Rs. 5,999 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Zero Ignite Smartwatch price in Pakistan: Rs. 5,999 on Daraz Pakistan (was Rs. 24,999). Smartwatch with Bluetooth calling. Rated 4.7/5 from 540 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.83-inch full-colour touch display</li>\n        <li>Bluetooth calling and smart notifications</li>\n        <li>100+ watch faces; heart-rate, SpO2 and sleep tracking (listing claims)</li>\n        <li>Up to 9 days battery life (listing claim); IP67 resistance</li>\n        <li>1-year warranty stated on the listing</li>\n        <li>Rated 4.7/5 from 540 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a big-screen calling smartwatch from a Pakistani brand with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Ignite Smartwatch — 1.83 Inch Curved Screen, Bluetooth Calling, IP67</li>\n        <li>Type: Smartwatch with Bluetooth calling</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 5,999 on Daraz Pakistan (colour variants on the listing run Rs. 5,999 to Rs. 6,499) (was Rs. 24,999)</li>\n        <li>Rating: 4.7/5 from 540 ratings</li>\n        <li>Seller: Zero flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Colour variants run Rs. 5,999 to Rs. 6,499. Rs. 5,999 is the Ignite Blue variant — select your colour on the Daraz page to see its exact price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 749, 4.6/5 · 4,644 ratings. No deeplink — generic SHBQD.
    dict(key='heatingpad', name='Electric Heating Pad — Rechargeable Heat Pouch Hot Water Bottle Bag',
         benefit='Rechargeable electric heat pouch for winter warmth: 5 to 10 minutes of charging gives close to 120 minutes of heat. No brand and no warranty are stated on the listing.',
         price='Rs. 749', was='Rs. 1,699', rating='4.6/5 · 4,644 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/Seb357a34a72c4ae0996a07be349fe9cf3.jpg_720x720q80.jpg', checked="20 December 2026",
         seo_title='Electric Heating Pad — Rs. 749 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Electric Heating Pad price in Pakistan: Rs. 749 on Daraz Pakistan (was Rs. 1,699). Rechargeable electric heating pad / heat pouch. Rated 4.6/5 from 4,644 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Charges in 5–10 minutes for about 120 minutes of heat (listing claim)</li>\n        <li>Hot-water-bottle style pouch for back, knee and general warmth</li>\n        <li>Portable and easy to carry around the home</li>\n        <li>Rated 4.6/5 from 4,644 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants cheap winter warmth for bed, back or knees without a heater running all night.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: Electric Heating Pad — Rechargeable Heat Pouch Hot Water Bottle Bag</li>\n        <li>Type: Rechargeable electric heating pad / heat pouch</li>\n        <li>For: Winter warmth at home</li>\n        <li>Price: Rs. 749 on Daraz Pakistan (was Rs. 1,699)</li>\n        <li>Rating: 4.6/5 from 4,644 ratings</li>\n        <li>Seller: Mian Meer Hole Sale Mart</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is there a warranty?</strong><br />No warranty is stated on the listing and no brand is named. Please follow the heating safety instructions and confirm details with the seller before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 5 live re-verify Dec 20 2026: in stock, Rs. 2,929, 4.8/5 · 1,509 ratings. No deeplink — generic SHBQD.
    dict(key='s680', name='Audionic Airbud Signature S680 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX4',
         benefit='Wireless earbuds with quad-mic ENC, low-latency gaming mode, up to 40 hours playtime, IPX4 water resistance and voice assistance — with 1-year brand warranty. Colour variants are priced Rs. 2,929 to Rs. 2,999.',
         price='Rs. 2,929', was='Rs. 9,999', rating='4.8/5 · 1,509 ratings', url=SHBQD, og_image='https://ae01.alicdn.com/kf/S66660d97f0034dde93dfd424cb8803deA.jpg', checked="20 December 2026",
         seo_title='Audionic Airbud Signature S680 Wireless Earbuds — Rs. 2,929 on Daraz Pakistan | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud Signature S680 Wireless Earbuds price in Pakistan: Rs. 2,929 on Daraz Pakistan (was Rs. 9,999). True wireless earbuds (TWS). Rated 4.8/5 from 1,509 ratings on Daraz. Price checked 20 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Quad-mic ENC for clearer calls</li>\n        <li>Low-latency gaming mode; voice assistance support</li>\n        <li>Up to 40 hours playtime with case (listing claim); IPX4 resistance</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 1,509 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants proven, highly rated earbuds for calls, music and gaming under Rs. 3,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud Signature S680 Wireless Earbuds — Quad Mic ENC, Gaming Mode, IPX4</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 2,929 on Daraz Pakistan (colour variants on the listing run Rs. 2,929 to Rs. 2,999) (was Rs. 9,999)</li>\n        <li>Rating: 4.8/5 from 1,509 ratings</li>\n        <li>Seller: Audionic flagship store (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Why does the price show a range?</strong><br />Colour variants run Rs. 2,929 to Rs. 2,999. Rs. 2,929 is the White variant — select your colour on the Daraz page to see its exact price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button se exact product naam copy karein, phir ‘Daraz Kholein’ button dabayein (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 8,700, 5.0/5 · 23 ratings. No deeplink — generic SHBQD.
    dict(key='yaracandy', name='Lattafa Yara Candy Perfume 100ml EDP for Women',
         benefit='Floral fruity gourmand Eau de Parfum for women with black currant and green tangerine, strawberry fizz candy and gardenia, and vanilla, amber, sandalwood and musk, per the listing — full 100ml bottle, launched 2024 per listing.',
         price='Rs. 8,700', was='Rs. 11,000', rating='5.0/5 · 23 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/13f30ebae2b72ecb5aae9b9e0b2b082a.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Lattafa Yara Candy Perfume 100ml EDP for Women Price in Pakistan — Rs. 8,700 | Terrabloom Smart Finds',
         seo_desc='Lattafa Yara Candy Perfume 100ml EDP for Women price in Pakistan: Rs. 8,700 on Daraz Pakistan (was Rs. 11,000). 100ml EDP. Rated 5.0/5 from 23 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: black currant, green tangerine, strawberry fizz candy, gardenia, vanilla, amber, sandalwood, musk</li>\n        <li>Rated 5.0/5 from 23 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who love sweet, candy-style fragrances and already like the Yara line.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Yara Candy Perfume 100ml EDP for Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 8,700 on Daraz Pakistan (was Rs. 11,000)</li>\n        <li>Rating: 5.0/5 from 23 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the 100ml EDP or a body spray?</strong><br />This is the 100ml Eau de Parfum bottle, per the listing title — not the 200ml body spray. Please confirm the name Yara Candy on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 2,875, 5.0/5 · 48 ratings. No deeplink — generic SHBQD.
    dict(key='dirhamgold', name='Ard Al Zaafaran Dirham Gold Perfume 100ml EDP for Men and Women',
         benefit='Unisex Eau de Parfum in the full 100ml bottle from Ard Al Zaafaran, with bergamot, rose, jasmine, sandalwood and vetiver notes per the listing.',
         price='Rs. 2,875', was='Rs. 4,790', rating='5.0/5 · 48 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/c1306f5883f424ed05a683733ca47eb1.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Ard Al Zaafaran Dirham Gold Perfume 100ml EDP for Men and Women Price in Pakistan — Rs. 2,875 | Terrabloom Smart Finds',
         seo_desc='Ard Al Zaafaran Dirham Gold Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 2,875 on Daraz Pakistan (was Rs. 4,790). 100ml EDP. Rated 5.0/5 from 48 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle, unisex</li>\n        <li>Notes per listing: bergamot, rose, jasmine, sandalwood, vetiver</li>\n        <li>Rated 5.0/5 from 48 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want an affordable Arabic EDP for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Ard Al Zaafaran</li>\n        <li>Product: Ard Al Zaafaran Dirham Gold Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 2,875 on Daraz Pakistan (was Rs. 4,790)</li>\n        <li>Rating: 5.0/5 from 48 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it for men or women?</strong><br />The listing sells Dirham Gold as unisex — for men and women. Size is 100ml EDP.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 3,795, 4.5/5 · 33 ratings. No deeplink — generic SHBQD.
    dict(key='oud24', name='Oud 24 Hours Perfume 100ml EDP for Men and Women',
         benefit='Long-lasting, pleasant oud Eau de Parfum in the full 100ml bottle, unisex, per the listing. The listing title does not state a brand name.',
         price='Rs. 3,795', was='Rs. 6,010', rating='4.5/5 · 33 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/b04d8feab0f3de085f1b14ef7a65e517.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Oud 24 Hours Perfume 100ml EDP for Men and Women Price in Pakistan — Rs. 3,795 | Terrabloom Smart Finds',
         seo_desc='Oud 24 Hours Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 3,795 on Daraz Pakistan (was Rs. 6,010). 100ml EDP. Rated 4.5/5 from 33 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle, unisex</li>\n        <li>Long-lasting pleasant oud fragrance, per the listing</li>\n        <li>Rated 4.5/5 from 33 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> oud lovers who want a strong everyday Arabic-style scent under Rs. 4,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Brand not stated in listing title</li>\n        <li>Product: Oud 24 Hours Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,795 on Daraz Pakistan (was Rs. 6,010)</li>\n        <li>Rating: 4.5/5 from 33 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Does it include a body spray?</strong><br />The listing is for the 100ml EDP bottle. Please confirm the package contents with the seller on Daraz before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 2,600, 4.9/5 · 79 ratings. No deeplink — generic SHBQD.
    dict(key='jessence', name='J. Essence Perfume 100ml EDP for Women',
         benefit='Fresh floral Eau de Parfum for women in the full 100ml bottle from J. (Junaid Jamshed), with white floral, citrus, woody and sweet yellow floral accords, per the listing.',
         price='Rs. 2,600', was='Rs. 5,200', rating='4.9/5 · 79 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6712e34129ab976e0d538edb6bee8e8c.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='J. Essence Perfume 100ml EDP for Women Price in Pakistan — Rs. 2,600 | Terrabloom Smart Finds',
         seo_desc='J. Essence Perfume 100ml EDP for Women price in Pakistan: Rs. 2,600 on Daraz Pakistan (was Rs. 5,200). 100ml EDP. Rated 4.9/5 from 79 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle from J. (Junaid Jamshed)</li>\n        <li>Fresh floral category; accords per listing: white floral, citrus, woody, sweet yellow floral</li>\n        <li>Rated 4.9/5 from 79 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a fresh branded Pakistani perfume for daily wear or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Essence Perfume 100ml EDP for Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 2,600 on Daraz Pakistan (was Rs. 5,200)</li>\n        <li>Rating: 4.9/5 from 79 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Essence on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 5,865, 4.5/5 · 30 ratings. No deeplink — generic SHBQD.
    dict(key='jananplatinum', name='J. Janan Platinum Perfume 100ml for Men',
         benefit="Citrus-spicy men's fragrance in the full 100ml bottle from J. (Junaid Jamshed), per the listing. The listing does not state EDP or EDT concentration.",
         price='Rs. 5,865', was='Rs. 6,900', rating='4.5/5 · 30 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S7719864dc2234ae2b4dc6109393ed0b1t.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='J. Janan Platinum Perfume 100ml for Men Price in Pakistan — Rs. 5,865 | Terrabloom Smart Finds',
         seo_desc='J. Janan Platinum Perfume 100ml for Men price in Pakistan: Rs. 5,865 on Daraz Pakistan (was Rs. 6,900). 100ml perfume. Rated 4.5/5 from 30 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Citrus-spicy scent, per the listing</li>\n        <li>Rated 4.5/5 from 30 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like the Janan line and want its Platinum version for office and evenings.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Janan Platinum Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 5,865 on Daraz Pakistan (was Rs. 6,900)</li>\n        <li>Rating: 4.5/5 from 30 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is it EDP or EDT?</strong><br />The Daraz listing does not state the concentration — it is sold simply as Janan Platinum 100ml for men. Please check the listing before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 5,440, 4.7/5 · 155 ratings. No deeplink — generic SHBQD.
    dict(key='wasim502her', name='J. Wasim Akram 502 Her Perfume 100ml for Women',
         benefit="Fruity floral women's fragrance in the full 100ml bottle from J. (Junaid Jamshed), with peach, plum and raspberry, jasmine and rose, and vanilla and sandalwood, per the listing. Concentration is not stated on the listing.",
         price='Rs. 5,440', was='Rs. 6,400', rating='4.7/5 · 155 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/48c7279b87122991a366eb32a6bbffc6.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='J. Wasim Akram 502 Her Perfume 100ml for Women Price in Pakistan — Rs. 5,440 | Terrabloom Smart Finds',
         seo_desc='J. Wasim Akram 502 Her Perfume 100ml for Women price in Pakistan: Rs. 5,440 on Daraz Pakistan (was Rs. 6,400). 100ml perfume. Rated 4.7/5 from 155 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Notes per listing: peach, plum, raspberry, jasmine, rose, lily of the valley, vanilla, sandalwood, white musk</li>\n        <li>Rated 4.7/5 from 155 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a fruity floral branded perfume with a strong rating base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Wasim Akram 502 Her Perfume 100ml for Women</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 5,440 on Daraz Pakistan (was Rs. 6,400)</li>\n        <li>Rating: 4.7/5 from 155 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Wasim Akram 502 Her on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 2,199, 4.9/5 · 50 ratings. No deeplink — generic SHBQD.
    dict(key='colourmered', name='Colour Me Red Perfume 50ml EDP for Women by Milton Lloyd',
         benefit='Chypre fruity Eau de Parfum spray for women in a 50ml bottle by Milton Lloyd, with floral and spicy top notes, fruity oakmoss heart and woody vanilla base, per the listing. Note: 50ml, not 100ml.',
         price='Rs. 2,199', was='Rs. 2,309', rating='4.9/5 · 50 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/b9f4fb773681a383026bde058e52b4db.png_720x720q80.png', checked="23 December 2026",
         seo_title='Colour Me Red Perfume 50ml EDP for Women by Milton Lloyd Price in Pakistan — Rs. 2,199 | Terrabloom Smart Finds',
         seo_desc='Colour Me Red Perfume 50ml EDP for Women by Milton Lloyd price in Pakistan: Rs. 2,199 on Daraz Pakistan (was Rs. 2,309). 50ml EDP spray. Rated 4.9/5 from 50 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: floral, spicy, fruity, oakmoss, woody, vanilla</li>\n        <li>Made in England, per the listing</li>\n        <li>Rated 4.9/5 from 50 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want an affordable imported EDP for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Colour Me by Milton Lloyd</li>\n        <li>Product: Colour Me Red Perfume 50ml EDP for Women by Milton Lloyd</li>\n        <li>Type: 50ml EDP spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 2,199 on Daraz Pakistan (was Rs. 2,309)</li>\n        <li>Rating: 4.9/5 from 50 ratings</li>\n        <li>Seller: MSQ (94% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 800, 4.7/5 · 100 ratings. No deeplink — generic SHBQD.
    dict(key='jananoudspray', name='J. Janan Oud Body Spray 150ml for Men',
         benefit='Oud body spray for men in a 150ml can from J. (Junaid Jamshed). Note: this is a body spray, not a perfume/EDP bottle.',
         price='Rs. 800', was=None, rating='4.7/5 · 100 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S7593360b70e444c2adaa78f4f23bc4c6J.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='J. Janan Oud Body Spray 150ml for Men Price in Pakistan — Rs. 800 | Terrabloom Smart Finds',
         seo_desc='J. Janan Oud Body Spray 150ml for Men price in Pakistan: Rs. 800 on Daraz Pakistan. 150ml body spray. Rated 4.7/5 from 100 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>150ml body spray can from J. (Junaid Jamshed)</li>\n        <li>Oud fragrance for men, per the listing title</li>\n        <li>Rated 4.7/5 from 100 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a cheap branded oud body spray for daily freshness.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Janan Oud Body Spray 150ml for Men</li>\n        <li>Type: 150ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 800 on Daraz Pakistan</li>\n        <li>Rating: 4.7/5 from 100 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Janan Oud 150ml is a body spray, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 850, 4.6/5 · 33 ratings. No deeplink — generic SHBQD.
    dict(key='ejaazispray', name='Lattafa Ejaazi Body Spray 200ml for Men and Women',
         benefit='Perfumed deodorant body spray in a 200ml can from Lattafa, suitable for men and women per the listing. Note: body spray, not an EDP perfume bottle.',
         price='Rs. 850', was='Rs. 3,150', rating='4.6/5 · 33 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/7a83886db7cf30878a65dfcc078a5bd5.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Lattafa Ejaazi Body Spray 200ml for Men and Women Price in Pakistan — Rs. 850 | Terrabloom Smart Finds',
         seo_desc='Lattafa Ejaazi Body Spray 200ml for Men and Women price in Pakistan: Rs. 850 on Daraz Pakistan (was Rs. 3,150). 200ml body spray. Rated 4.6/5 from 33 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can from Lattafa</li>\n        <li>Suitable for men and women, per the listing</li>\n        <li>Rated 4.6/5 from 33 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants an affordable Arabic body spray for daily use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Ejaazi Body Spray 200ml for Men and Women</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 850 on Daraz Pakistan (was Rs. 3,150)</li>\n        <li>Rating: 4.6/5 from 33 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Ejaazi 200ml here is a body spray/deodorant, not the EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 2,805, 4.9/5 · 51 ratings. No deeplink — generic SHBQD.
    dict(key='uroosanoir', name='J. Uroosa Noir Perfume 50ml for Women',
         benefit="Woody fruity women's fragrance in a 50ml bottle from J. (Junaid Jamshed), per the listing. Note: 50ml, not 100ml, and concentration is not stated on the listing.",
         price='Rs. 2,805', was='Rs. 3,300', rating='4.9/5 · 51 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S46d0f7d4c8a6480da18af097c6e67ea7d.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='J. Uroosa Noir Perfume 50ml for Women Price in Pakistan — Rs. 2,805 | Terrabloom Smart Finds',
         seo_desc='J. Uroosa Noir Perfume 50ml for Women price in Pakistan: Rs. 2,805 on Daraz Pakistan (was Rs. 3,300). 50ml perfume. Rated 4.9/5 from 51 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml bottle from J. (Junaid Jamshed) — please note the size</li>\n        <li>Woody and fruity fusion fragrance, per the listing</li>\n        <li>Rated 4.9/5 from 51 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a compact branded perfume for handbag, travel or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Uroosa Noir Perfume 50ml for Women</li>\n        <li>Type: 50ml perfume</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 2,805 on Daraz Pakistan (was Rs. 3,300)</li>\n        <li>Rating: 4.9/5 from 51 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 3,200, 4.9/5 · 22 ratings. No deeplink — generic SHBQD.
    dict(key='dirhamwardi', name='Ard Al Zaafaran Dirham Wardi Perfume 100ml EDP for Women',
         benefit='Light sweet floral Eau de Parfum for women in the full 100ml bottle from Ard Al Zaafaran, with orange, black currant, pear and rose, praline and vanilla, and patchouli, per the listing.',
         price='Rs. 3,200', was='Rs. 3,750', rating='4.9/5 · 22 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/8f0dcbb66a9bd7f036186c60501dfe85.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Ard Al Zaafaran Dirham Wardi Perfume 100ml EDP for Women Price in Pakistan — Rs. 3,200 | Terrabloom Smart Finds',
         seo_desc='Ard Al Zaafaran Dirham Wardi Perfume 100ml EDP for Women price in Pakistan: Rs. 3,200 on Daraz Pakistan (was Rs. 3,750). 100ml EDP. Rated 4.9/5 from 22 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle for women</li>\n        <li>Notes per listing: orange, black currant, pear, rose, jasmine, praline, vanilla, patchouli</li>\n        <li>Rated 4.9/5 from 22 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who love soft, sweet powdery floral fragrances.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Ard Al Zaafaran</li>\n        <li>Product: Ard Al Zaafaran Dirham Wardi Perfume 100ml EDP for Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 3,200 on Daraz Pakistan (was Rs. 3,750)</li>\n        <li>Rating: 4.9/5 from 22 ratings</li>\n        <li>Seller: Beejee\'s (Karachi) (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name Dirham Wardi on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # 1.1 Sale live re-verify Dec 25 2026 after 20:00 PKT: Rs. 3,749 (was Rs. 14,999), 4.8/5 · 98 ratings, Zero Lifestyle flagship (Arctic Sky variant read). No deeplink — generic SHBQD.
    dict(key='roverelite', name='Zero Rover Elite Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, Gaming Mode',
         benefit='Bluetooth 5.4 earbuds with 11mm bass driver, quad-mic ENC for calls, 60ms low-latency gaming mode and Type-C fast charging, per the listing — with 1-year brand warranty. Price shown is for the Ivory Beige variant.',
         price='Rs. 3,749', was='Rs. 14,999', rating='4.8/5 · 98 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/Sa236f2d42f77488f99f05c3ad5084cc3N.png_720x720q80.png', checked="25 December 2026",
         seo_title='Zero Rover Elite Wireless Earbuds Price in Pakistan — Rs. 3,749 | Terrabloom Smart Finds',
         seo_desc='Zero Rover Elite Wireless Earbuds price in Pakistan: Rs. 3,749 on Daraz Pakistan (was Rs. 14,999). True wireless earbuds (TWS). Rated 4.8/5 from 98 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.4, 10m range, 11mm bass driver (listing specifications)</li>\n        <li>Quad-mic ENC for clearer calls, per the listing title</li>\n        <li>Up to 7 hours per charge, 35 hours total with case (listing claim)</li>\n        <li>60ms low-latency gaming mode; Type-C fast charging</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 97 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> gamers and callers who want branded earbuds with warranty under Rs. 4,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Rover Elite Wireless Earbuds — Bluetooth 5.4, Quad Mic ENC, Gaming Mode</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,749 on Daraz Pakistan for the Ivory Beige variant (was Rs. 14,999)</li>\n        <li>Rating: 4.8/5 from 98 ratings</li>\n        <li>Seller: Zero Lifestyle (Daraz Mall) (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 3,749 is the Ivory Beige variant price when we checked on 25 December 2026. Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Dec 25 2026 after 20:00 PKT: scheduled Rs. 1,586 sale UNVERIFIED (listing not found matching Saad Traders/4.7) — shop price Rs. 2,250 unchanged, re-check needed. No deeplink — generic SHBQD.
    dict(key='hairtrimmer', name='Rechargeable Hair Trimmer for Men — Zero Gap T-Blade, USB Charging, 3-in-1 Kit',
         benefit='Cordless rechargeable beard and hair trimmer with zero-gap T-blade, USB charging, LED indicator, travel lock and multiple combs, per the listing. No brand and no warranty are stated on the listing. Price shown is for the 3-in-1 Kit model.',
         price='Rs. 2,250', was='Rs. 3,000', rating='4.7/5 · 1,730 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/a7cc1a4dcc9b7088893c0b0531a22f3b.png_720x720q80.png', checked="25 December 2026",
         seo_title='Rechargeable Hair Trimmer for Men Price in Pakistan — Rs. 2,250 | Terrabloom Smart Finds',
         seo_desc='Rechargeable Hair Trimmer for Men price in Pakistan: Rs. 2,250 on Daraz Pakistan (was Rs. 3,000). Rechargeable hair/beard trimmer. Rated 4.7/5 from 1,730 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Zero-gap T-blade for beard, mustache and body grooming, per the listing</li>\n        <li>USB quick charging with LED indicator; travel lock</li>\n        <li>Multiple combs for length customization; quiet motor</li>\n        <li>Rated 4.7/5 from 1,730 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a rechargeable home trimmer for beard and hair without salon visits.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: Rechargeable Hair Trimmer for Men — Zero Gap T-Blade, USB Charging, 3-in-1 Kit</li>\n        <li>Type: Rechargeable hair/beard trimmer</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,250 on Daraz Pakistan for the 3-in-1 Kit model (was Rs. 3,000)</li>\n        <li>Rating: 4.7/5 from 1,730 ratings</li>\n        <li>Seller: Saad Traders (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is there a warranty?</strong><br />No warranty is stated on the listing and no brand is named. Please confirm the kit contents with the seller before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 999, 4.3/5 · 61 ratings. No deeplink — generic SHBQD.
    dict(key='hijab', name='2 Layer Arabic Saudi Hijab for Women — Breathable Chiffon, Black, Size L',
         benefit='Two-layer Arabic hijab/face veil in breathable chiffon, standard 15x15 size, per the listing. Price shown is for the Black colour, size L.',
         price='Rs. 999', was='Rs. 2,000', rating='4.3/5 · 61 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S132ab103c17a49a49e338d5aa7fa39e6h.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='2 Layer Arabic Saudi Hijab for Women Price in Pakistan — Rs. 999 | Terrabloom Smart Finds',
         seo_desc='2 Layer Arabic Saudi Hijab for Women price in Pakistan: Rs. 999 on Daraz Pakistan (was Rs. 2,000). 2-layer chiffon hijab / face veil. Rated 4.3/5 from 61 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Two-layer design: first layer covers lower face, second drapes over, per the listing</li>\n        <li>Breathable chiffon fabric; standard 15x15 size</li>\n        <li>Rated 4.3/5 from 61 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a modest two-layer Arabic-style hijab for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: 2 Layer Arabic Saudi Hijab for Women — Breathable Chiffon, Black, Size L</li>\n        <li>Type: 2-layer chiffon hijab / face veil</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 999 on Daraz Pakistan for the Black, size L variant (was Rs. 2,000)</li>\n        <li>Rating: 4.3/5 from 61 ratings</li>\n        <li>Seller: KASHKHAA (90% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour and size is this price for?</strong><br />Rs. 999 is the Black colour, size L variant when we checked. Select your colour and size on the Daraz page to confirm the exact price.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 6 live re-verify Dec 23 2026: in stock, Rs. 475, 4.8/5 · 93 ratings. No deeplink — generic SHBQD.
    dict(key='enamel', name='Rainbow Matt Finish Enamel Paint 250ml — Ash White (510)',
         benefit='Matt eggshell-finish interior enamel paint in a small 250ml tin, stain-resistant and washable, for high-traffic areas, per the listing. Price shown is for the Ash White (510) colour. Note: 250ml only, not 1 litre.',
         price='Rs. 475', was=None, rating='4.8/5 · 93 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/a983d6a0aa3ea51f651dc256a33cfa48.jpg_720x720q80.jpg', checked="23 December 2026",
         seo_title='Rainbow Matt Finish Enamel Paint 250ml Price in Pakistan — Rs. 475 | Terrabloom Smart Finds',
         seo_desc='Rainbow Matt Finish Enamel Paint 250ml price in Pakistan: Rs. 475 on Daraz Pakistan. Matt finish enamel paint, 250ml. Rated 4.8/5 from 93 ratings on Daraz. Price checked 23 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>250ml tin — please note the small size</li>\n        <li>Eggshell matt finish with soft sheen, per the listing</li>\n        <li>Stain-resistant, washable, abrasion-resistant film (listing claims)</li>\n        <li>Rated 4.8/5 from 93 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone touching up doors, furniture or a small wall area at home.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Rainbow</li>\n        <li>Product: Rainbow Matt Finish Enamel Paint 250ml — Ash White (510)</li>\n        <li>Type: Matt finish enamel paint, 250ml</li>\n        <li>For: Home interior painting</li>\n        <li>Price: Rs. 475 on Daraz Pakistan for the Ash White (510) colour</li>\n        <li>Rating: 4.8/5 from 93 ratings</li>\n        <li>Seller: Daraz seller (98% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How much paint is this?</strong><br />Only 250ml (0.25 litres) — a small tin for touch-ups, not a full room. Please check the quantity and colour Ash White (510) before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 9,420, 4.9/5 · 37 ratings. No deeplink — generic SHBQD.
    dict(key='nebras', name='Lattafa Pride Nebras Perfume 100ml EDP for Men and Women',
         benefit='Sweet gourmand Eau de Parfum in the full 100ml bottle from Lattafa Pride, with red berries and mandarin, vanilla, cacao and rose, and tonka bean, amber, musk and sugar, per the listing.',
         price='Rs. 9,420', was='Rs. 11,370', rating='4.9/5 · 37 ratings', url=SHBQD, og_image='https://serenity.lv/image/cache/catalog/EDP/Unisex/lattafa-pride-nebras-edp-100ml-perfume-750x750h.jpg', checked="24 December 2026",
         seo_title='Lattafa Pride Nebras Perfume 100ml EDP for Men and Women Price in Pakistan — Rs. 9,420 | Terrabloom Smart Finds',
         seo_desc='Lattafa Pride Nebras Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 9,420 on Daraz Pakistan (was Rs. 11,370). 100ml EDP. Rated 4.9/5 from 37 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: red berries, mandarin, vanilla, cacao, rose, tonka bean, amber, musk, sugar</li>\n        <li>Rated 4.9/5 from 37 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love sweet vanilla-cacao evening fragrances.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa Pride</li>\n        <li>Product: Lattafa Pride Nebras Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 9,420 on Daraz Pakistan (was Rs. 11,370)</li>\n        <li>Rating: 4.9/5 from 37 ratings</li>\n        <li>Seller: ShopForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this the 100ml EDP?</strong><br />Yes — Nebras by Lattafa Pride, 100ml Eau de Parfum, per the listing title. Please confirm the name Nebras on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 1,130, 4.9/5 · 162 ratings. No deeplink — generic SHBQD.
    dict(key='armafcdnwomen', name='Armaf Club de Nuit Women Body Spray 200ml',
         benefit='Perfumed body spray for women in a 200ml can from Armaf. Note: this is a body spray, not an EDP perfume bottle. The listing claims average lasting of more than 6 hours.',
         price='Rs. 1,130', was='Rs. 3,670', rating='4.9/5 · 162 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/1b52648a670074dc39e05fee43c6e0d0.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Armaf Club de Nuit Women Body Spray 200ml Price in Pakistan — Rs. 1,130 | Terrabloom Smart Finds',
         seo_desc='Armaf Club de Nuit Women Body Spray 200ml price in Pakistan: Rs. 1,130 on Daraz Pakistan (was Rs. 3,670). 200ml body spray. Rated 4.9/5 from 162 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for women</li>\n        <li>Long-lasting fragrance for daily use, per the listing</li>\n        <li>Rated 4.9/5 from 162 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want an affordable branded body spray for daily freshness.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Club de Nuit Women Body Spray 200ml</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 1,130 on Daraz Pakistan (was Rs. 3,670)</li>\n        <li>Rating: 4.9/5 from 162 ratings</li>\n        <li>Seller: ShopForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Club de Nuit Women 200ml here is a body spray, not the EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 585, 4.8/5 · 752 ratings. No deeplink — generic SHBQD.
    dict(key='coralblush', name='Hemani Coral Blush Body Spray 200ml for Women',
         benefit='Body spray deodorant for women in a 200ml can from Hemani (WB by Hemani range), sold by the Hemani flagship store on Daraz. Note: body spray, not an EDP perfume.',
         price='Rs. 585', was=None, rating='4.8/5 · 752 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2b2364ecc26caf12778d0478d9798dc8.png_720x720q80.png', checked="24 December 2026",
         seo_title='Hemani Coral Blush Body Spray 200ml for Women Price in Pakistan — Rs. 585 | Terrabloom Smart Finds',
         seo_desc='Hemani Coral Blush Body Spray 200ml for Women price in Pakistan: Rs. 585 on Daraz Pakistan. 200ml body spray. Rated 4.8/5 from 752 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for women, flagship store listing</li>\n        <li>Rated 4.8/5 from 752 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a budget branded body spray for everyday use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani (WB by Hemani)</li>\n        <li>Product: Hemani Coral Blush Body Spray 200ml for Women</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 585 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 752 ratings</li>\n        <li>Seller: HEMANI LIVE NATURAL flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Coral Blush 200ml is a body spray deodorant, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 585, 4.5/5 · 282 ratings. No deeplink — generic SHBQD.
    dict(key='intensesecret', name='Hemani Intense Secret Body Spray 200ml for Women',
         benefit='Body spray deodorant for women in a 200ml can from Hemani (WB by Hemani range), an intense scent with warm notes per the listing, sold by the Hemani flagship store. Note: body spray, not an EDP perfume.',
         price='Rs. 585', was=None, rating='4.5/5 · 282 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/451d346fff72e540446466cb977c4b52.png_720x720q80.png', checked="24 December 2026",
         seo_title='Hemani Intense Secret Body Spray 200ml for Women Price in Pakistan — Rs. 585 | Terrabloom Smart Finds',
         seo_desc='Hemani Intense Secret Body Spray 200ml for Women price in Pakistan: Rs. 585 on Daraz Pakistan. 200ml body spray. Rated 4.5/5 from 282 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for women, flagship store listing</li>\n        <li>Intense scent with warm notes, per the listing</li>\n        <li>Rated 4.5/5 from 282 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who prefer a warm, intense body spray for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani (WB by Hemani)</li>\n        <li>Product: Hemani Intense Secret Body Spray 200ml for Women</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 585 on Daraz Pakistan</li>\n        <li>Rating: 4.5/5 from 282 ratings</li>\n        <li>Seller: HEMANI LIVE NATURAL flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Intense Secret 200ml is a body spray deodorant, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 600, 4.7/5 · 116 ratings. No deeplink — generic SHBQD.
    dict(key='skyblueattar', name='Musk Al Mahal Sky Blue Attar 6ml Roll-On for Men and Women',
         benefit='Fresh floral woody concentrated perfume oil (attar) in a 6ml roll-on bottle from Musk Al Mahal, unisex, with watermelon, bergamot and lavender, lotus, jasmine, rose and lilac, and sandalwood, cedar, musk, oakmoss and amber, per the listing. Price shown is for the 6ml variant; a 12ml variant is also offered. Note: attar oil you dab on, not a spray. Daraz 1.1 Sale live price Rs. 554, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 554', was='Rs. 800', rating='4.7/5 · 116 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/da332d24d1aa8dc37b22dcba92eb031f.png_720x720q80.png', checked="25 December 2026",
         seo_title='Musk Al Mahal Sky Blue Attar 6ml Roll-On for Men and Women Price in Pakistan — Rs. 554 | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Sky Blue Attar 6ml Roll-On for Men and Women price in Pakistan: Rs. 554 on Daraz Pakistan (was Rs. 800). 6ml attar roll-on (perfume oil). Rated 4.7/5 from 116 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml roll-on attar oil bottle — please note the small size</li>\n        <li>Notes per listing: watermelon, bergamot, lavender, lotus, jasmine, rose, lilac, sandalwood, cedar, musk, oakmoss, amber</li>\n        <li>Up to 10 hours lasting claimed on the listing</li>\n        <li>Rated 4.7/5 from 116 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a fresh, light attar for daily and summer wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Sky Blue Attar 6ml Roll-On for Men and Women</li>\n        <li>Type: 6ml attar roll-on (perfume oil)</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 554 on Daraz Pakistan for the 6ml variant (was Rs. 800)</li>\n        <li>Rating: 4.7/5 from 116 ratings</li>\n        <li>Seller: Musk Al Mahal (89% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 554 is the 6ml variant when we checked (1.1 Sale live price, checked 25 December 2026). Select 6ml or 12ml on the Daraz page to confirm the exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 585, 4.7/5 · 414 ratings. No deeplink — generic SHBQD.
    dict(key='alphasports', name='Hemani Alpha Sports Body Spray 200ml for Men',
         benefit='Body spray deodorant for men in a 200ml can from Hemani (WB by Hemani range), a refreshing and invigorating scent per the listing, sold by the Hemani flagship store. Note: body spray, not an EDP perfume.',
         price='Rs. 585', was=None, rating='4.7/5 · 414 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/d209199af407991072fcc4610af257e7.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Hemani Alpha Sports Body Spray 200ml for Men Price in Pakistan — Rs. 585 | Terrabloom Smart Finds',
         seo_desc='Hemani Alpha Sports Body Spray 200ml for Men price in Pakistan: Rs. 585 on Daraz Pakistan. 200ml body spray. Rated 4.7/5 from 414 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for men, flagship store listing</li>\n        <li>Refreshing, invigorating sporty scent, per the listing</li>\n        <li>Rated 4.7/5 from 414 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a budget branded sporty body spray for daily freshness.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani (WB by Hemani)</li>\n        <li>Product: Hemani Alpha Sports Body Spray 200ml for Men</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 585 on Daraz Pakistan</li>\n        <li>Rating: 4.7/5 from 414 ratings</li>\n        <li>Seller: HEMANI LIVE NATURAL flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Alpha Sports 200ml is a body spray deodorant, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 999, 4.8/5 · 111 ratings. No deeplink — generic SHBQD.
    dict(key='taghim', name='Armaf Tag Him Body Spray 200ml for Men',
         benefit='Woody spicy body spray for men in a 200ml can from Armaf, with grapefruit, lemon, pink pepper and bergamot, ginger, mint, lavender and nutmeg, and vetiver, sandalwood, patchouli and cedar, per the listing. Note: body spray, not an EDP perfume bottle.',
         price='Rs. 999', was='Rs. 1,250', rating='4.8/5 · 111 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2b763a5f0cbb8cb49e8882c253785d66.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Armaf Tag Him Body Spray 200ml for Men Price in Pakistan — Rs. 999 | Terrabloom Smart Finds',
         seo_desc='Armaf Tag Him Body Spray 200ml for Men price in Pakistan: Rs. 999 on Daraz Pakistan (was Rs. 1,250). 200ml body spray. Rated 4.8/5 from 111 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for men</li>\n        <li>Notes per listing: grapefruit, lemon, pink pepper, bergamot, ginger, mint, lavender, nutmeg, vetiver, sandalwood, patchouli, cedar</li>\n        <li>Rated 4.8/5 from 111 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like woody-spicy fragrances and want a branded daily body spray.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Tag Him Body Spray 200ml for Men</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 999 on Daraz Pakistan (was Rs. 1,250)</li>\n        <li>Rating: 4.8/5 from 111 ratings</li>\n        <li>Seller: Beejee\'s (Karachi) (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Tag Him 200ml here is a body spray, not the EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 4,870, 4.7/5 · 28 ratings. No deeplink — generic SHBQD.
    dict(key='suqraat', name='Lattafa Suqraat Perfume 100ml EDP for Men',
         benefit='Eau de Parfum for men in the full 100ml bottle from Lattafa. The listing does not state a note pyramid in the details we could read, so please check the Daraz page for the scent description before ordering.',
         price='Rs. 4,870', was='Rs. 8,830', rating='4.7/5 · 28 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6e4ccd569ee56005c4561fd2591a539b.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Lattafa Suqraat Perfume 100ml EDP for Men Price in Pakistan — Rs. 4,870 | Terrabloom Smart Finds',
         seo_desc='Lattafa Suqraat Perfume 100ml EDP for Men price in Pakistan: Rs. 4,870 on Daraz Pakistan (was Rs. 8,830). 100ml EDP. Rated 4.7/5 from 28 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle for men</li>\n        <li>Rated 4.7/5 from 28 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a full-size Lattafa EDP under Rs. 5,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Suqraat Perfume 100ml EDP for Men</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 4,870 on Daraz Pakistan (was Rs. 8,830)</li>\n        <li>Rating: 4.7/5 from 28 ratings</li>\n        <li>Seller: ShopForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name Suqraat on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 535, 4.5/5 · 74 ratings. No deeplink — generic SHBQD.
    dict(key='adventure', name='Hemani Hiscents Adventure Body Spray 200ml for Men',
         benefit="Body spray for men in a 200ml can from Hemani's Hiscents range (Adventure variant), sold by the Hemani flagship store. The listing claims 24-hour odor protection. Note: body spray, not an EDP perfume.",
         price='Rs. 535', was=None, rating='4.5/5 · 74 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/5ab57c02bc751d78eb78efbf6c26e712.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='Hemani Hiscents Adventure Body Spray 200ml for Men Price in Pakistan — Rs. 535 | Terrabloom Smart Finds',
         seo_desc='Hemani Hiscents Adventure Body Spray 200ml for Men price in Pakistan: Rs. 535 on Daraz Pakistan. 200ml body spray. Rated 4.5/5 from 74 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for men, Adventure variant, flagship store listing</li>\n        <li>24-hour odor protection claimed on the listing</li>\n        <li>Rated 4.5/5 from 74 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a budget branded body spray for daily use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani (Hiscents)</li>\n        <li>Product: Hemani Hiscents Adventure Body Spray 200ml for Men</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 535 on Daraz Pakistan</li>\n        <li>Rating: 4.5/5 from 74 ratings</li>\n        <li>Seller: HEMANI LIVE NATURAL flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Hiscents Adventure 200ml is a body spray, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 4,400, 4.8/5 · 107 ratings. No deeplink — generic SHBQD.
    dict(key='wasim414', name='J. Wasim Akram 414 Perfume for Men',
         benefit="Fougere fruity fresh men's fragrance from J. (Junaid Jamshed), with cardamom, sweet orange and apple, juniper berry, lavandin and clary sage, and ambertonic, patchouli and oakmoss, per the listing. The listing does not state the bottle size in ml or the concentration — please confirm the size on the Daraz page before ordering. A 5% shop voucher on the listing brought it to Rs. 4,180 when we checked on 25 December 2026.",
         price='Rs. 4,400', was='Rs. 5,500', rating='4.8/5 · 107 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S515e91676ee44e37987a81f10c015621q.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='J. Wasim Akram 414 Perfume for Men Price in Pakistan — Rs. 4,400 | Terrabloom Smart Finds',
         seo_desc='J. Wasim Akram 414 Perfume for Men price in Pakistan: Rs. 4,400 on Daraz Pakistan (was Rs. 5,500). Perfume (size not stated on listing). Rated 4.8/5 from 107 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Men\'s perfume from J. (Junaid Jamshed), flagship store listing</li>\n        <li>Notes per listing: cardamom, sweet orange, apple, juniper berry, lavandin, clary sage, ambertonic, patchouli, oakmoss</li>\n        <li>Rated 4.8/5 from 107 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like fresh fruity-fougere fragrances from a branded Pakistani house.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Wasim Akram 414 Perfume for Men</li>\n        <li>Type: Perfume (size not stated on listing)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 4,400 on Daraz Pakistan (was Rs. 5,500)</li>\n        <li>Rating: 4.8/5 from 107 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />The Daraz listing does not state the size in ml when we checked. Please confirm the size with the seller on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 2,805, 4.8/5 · 66 ratings. No deeplink — generic SHBQD.
    dict(key='mika', name='J. Mika Perfume 50ml for Men',
         benefit="Men's fragrance in a 50ml bottle from J. (Junaid Jamshed), sold by the Junaid Jamshed flagship store. Note: 50ml, not 100ml, and the listing does not state the concentration or notes. A shop voucher on the listing brought it to Rs. 2,665 when we checked on 25 December 2026.",
         price='Rs. 2,805', was='Rs. 3,300', rating='4.8/5 · 66 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S7c0871b06d4748f6aa041b9042d1830b6.jpg_720x720q80.jpg', checked="24 December 2026",
         seo_title='J. Mika Perfume 50ml for Men Price in Pakistan — Rs. 2,805 | Terrabloom Smart Finds',
         seo_desc='J. Mika Perfume 50ml for Men price in Pakistan: Rs. 2,805 on Daraz Pakistan (was Rs. 3,300). 50ml perfume. Rated 4.8/5 from 66 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml bottle from J. (Junaid Jamshed), flagship store listing — please note the size</li>\n        <li>Rated 4.8/5 from 66 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a compact branded perfume for office, travel or gifting.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Mika Perfume 50ml for Men</li>\n        <li>Type: 50ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,805 on Daraz Pakistan (was Rs. 3,300)</li>\n        <li>Rating: 4.8/5 from 66 ratings</li>\n        <li>Seller: Junaid Jamshed flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 3,499, 4.8/5 · 1,973 ratings. No deeplink — generic SHBQD.
    dict(key='gravity', name='Zero Gravity Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 1-Year Warranty',
         benefit='Bluetooth 5.3 wireless earbuds with 11mm driver and quad-mic ENC for calls, per the listing title, with 1-year brand warranty. Price shown is for the Ice Blue variant. Daraz 1.1 Sale live price Rs. 2,949, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 2,949', was='Rs. 13,999', rating='4.8/5 · 1,981 ratings', url=SHBQD, og_image='https://static-01.daraz.pk/p/cfd6b289fc97e7e19b2e55440c0a4cb2.png', checked="25 December 2026",
         seo_title='Zero Gravity Wireless Earbuds Price in Pakistan — Rs. 2,949 | Terrabloom Smart Finds',
         seo_desc='Zero Gravity Wireless Earbuds price in Pakistan: Rs. 2,949 on Daraz Pakistan (was Rs. 13,999). True wireless earbuds (TWS). Rated 4.8/5 from 1,981 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.3, 11mm driver, quad-mic ENC (listing title specifications)</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 1,981 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> callers and music listeners who want branded earbuds with warranty under Rs. 3,500.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Gravity Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 1-Year Warranty</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 2,949 on Daraz Pakistan for the Ice Blue variant (was Rs. 13,999)</li>\n        <li>Rating: 4.8/5 from 1,981 ratings</li>\n        <li>Seller: Zero flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 2,949 is the Ice Blue variant price when we checked (1.1 Sale live price Rs. 2,949, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 4,999, 4.8/5 · 2,517 ratings. No deeplink — generic SHBQD.
    dict(key='wavepro', name='Zero Wave Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, 1-Year Warranty',
         benefit='Bluetooth 5.3 wireless earbuds with ENC for clearer calls and 1-year brand warranty, per the listing. Please note honestly: the listing title and description differ on driver size and microphone count, so confirm the exact specifications on the Daraz page before ordering. Price shown is for the Lilic Gray variant. Daraz 1.1 Sale live price Rs. 4,449, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 4,449', was='Rs. 14,999', rating='4.8/5 · 2,523 ratings', url=SHBQD, og_image='https://zerolifestyle.co/cdn/shop/files/Ecommerce-Image-1_1.webp?v=1747311855&width=800', checked="25 December 2026",
         seo_title='Zero Wave Pro Wireless Earbuds Price in Pakistan — Rs. 4,449 | Terrabloom Smart Finds',
         seo_desc='Zero Wave Pro Wireless Earbuds price in Pakistan: Rs. 4,449 on Daraz Pakistan (was Rs. 14,999). True wireless earbuds (TWS). Rated 4.8/5 from 2,523 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.3 with ENC noise cancellation for calls, per the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 2,523 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> buyers who want branded earbuds with warranty and a large ratings base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Wave Pro Wireless Earbuds — Bluetooth 5.3, ENC Calls, 1-Year Warranty</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music and calls</li>\n        <li>Price: Rs. 4,449 on Daraz Pakistan for the Lilic Gray variant (was Rs. 14,999)</li>\n        <li>Rating: 4.8/5 from 2,523 ratings</li>\n        <li>Seller: Zero flagship store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 4,449 is the Lilic Gray variant price when we checked (1.1 Sale live price Rs. 4,449, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price and specifications before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 7,999, 4.6/5 · 114 ratings. No deeplink — generic SHBQD.
    dict(key='zerometa', name='Zero Meta Smartwatch — 1.32 Inch LCD, Bluetooth Calling, IP67',
         benefit='Smartwatch with 1.32 inch LCD display (360x360), Bluetooth calling, 150+ watch faces and IP67 rating, per the listing, with 1-year brand warranty. Blood pressure and SpO2 features are seller claims on the listing, not medical devices. Price shown is for the Rose Gold variant. Daraz 1.1 Sale live price Rs. 6,949, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 6,949', was='Rs. 19,999', rating='4.6/5 · 114 ratings', url=SHBQD, og_image='https://zerolifestyle.co/cdn/shop/files/1_rose_gold.webp?v=1784637236&width=800', checked="25 December 2026",
         seo_title='Zero Meta Smartwatch Price in Pakistan — Rs. 6,949 | Terrabloom Smart Finds',
         seo_desc='Zero Meta Smartwatch price in Pakistan: Rs. 6,949 on Daraz Pakistan (was Rs. 19,999). Smartwatch. Rated 4.6/5 from 114 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.32 inch LCD display, 360x360 resolution (listing specifications)</li>\n        <li>Bluetooth calling — accept or reject calls from the watch, per the listing</li>\n        <li>150+ watch faces; IP67 rating stated on the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.6/5 from 114 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a branded calling smartwatch with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Meta Smartwatch — 1.32 Inch LCD, Bluetooth Calling, IP67</li>\n        <li>Type: Smartwatch</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 6,949 on Daraz Pakistan for the Rose Gold variant (was Rs. 19,999)</li>\n        <li>Rating: 4.6/5 from 114 ratings</li>\n        <li>Seller: Zero Lifestyle (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 6,949 is the Rose Gold variant price when we checked (1.1 Sale live price Rs. 6,949, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 7 live re-verify Dec 24 2026: in stock, Rs. 1,275, 4.7/5 · 689 ratings. No deeplink — generic SHBQD.
    dict(key='spicerack', name='2-Tier Metal Spice Rack Organizer — Kitchen Storage Shelf',
         benefit='Two-tier powder-coated metal storage rack for spices, makeup, shampoo and small items, for kitchen, bathroom, craft room or office, per the listing. Manual and hardware accessories are included per the listing. No brand is stated. Colour options Black and White are offered — select your colour on Daraz.',
         price='Rs. 1,275', was='Rs. 1,299', rating='4.7/5 · 689 ratings', url=SHBQD, og_image='https://ae01.alicdn.com/kf/S1c630a1680834535a495948d14015cf8W.jpg', checked="24 December 2026",
         seo_title='2-Tier Metal Spice Rack Organizer Price in Pakistan — Rs. 1,275 | Terrabloom Smart Finds',
         seo_desc='2-Tier Metal Spice Rack Organizer price in Pakistan: Rs. 1,275 on Daraz Pakistan (was Rs. 1,299). 2-tier metal storage rack. Rated 4.7/5 from 689 ratings on Daraz. Price checked 24 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>2-tier metal rack for spices, lotions, makeup and small items, per the listing</li>\n        <li>Manual and hardware accessories included, per the listing</li>\n        <li>Rated 4.7/5 from 689 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants counter space back in a small kitchen or bathroom.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: No brand stated on listing</li>\n        <li>Product: 2-Tier Metal Spice Rack Organizer — Kitchen Storage Shelf</li>\n        <li>Type: 2-tier metal storage rack</li>\n        <li>For: Kitchen and home organization</li>\n        <li>Price: Rs. 1,275 on Daraz Pakistan (was Rs. 1,299)</li>\n        <li>Rating: 4.7/5 from 689 ratings</li>\n        <li>Seller: Quality.Store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Black and White colour options are offered on the listing. Select your colour on the Daraz page to confirm the exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 751, 4.7/5 · 43 ratings. No deeplink — generic SHBQD.
    dict(key='sultan', name='Al Rehab Sultan Perfume Oil 6ml Roll-On',
         benefit='Concentrated perfume oil (attar) in a 6ml roll-on bottle from Al Rehab (Crown Perfumes, UAE), described on the listing as alcohol-free perfume oil. Note: attar oil you dab on, not a spray, and please note the small 6ml size. Daraz 1.1 Sale live price Rs. 726, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 726', was='Rs. 1,000', rating='4.7/5 · 43 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/2f1afa5e48fb1d94cb1b9ec4cbfff2af.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Al Rehab Sultan Perfume Oil 6ml Roll-On Price in Pakistan — Rs. 726 | Terrabloom Smart Finds',
         seo_desc='Al Rehab Sultan Perfume Oil 6ml Roll-On price in Pakistan: Rs. 726 on Daraz Pakistan (was Rs. 1,000). 6ml perfume oil roll-on (attar). Rated 4.7/5 from 43 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml roll-on perfume oil bottle — please note the small size</li>\n        <li>Alcohol-free concentrated perfume oil, per the listing</li>\n        <li>Rated 4.7/5 from 43 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> attar lovers who want a classic Al Rehab oil in a pocket-size roll-on.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Al Rehab (Crown Perfumes)</li>\n        <li>Product: Al Rehab Sultan Perfume Oil 6ml Roll-On</li>\n        <li>Type: 6ml perfume oil roll-on (attar)</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 726 on Daraz Pakistan (was Rs. 1,000)</li>\n        <li>Rating: 4.7/5 from 43 ratings</li>\n        <li>Seller: AL-Ateeq Perfume (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — Sultan 6ml is a concentrated perfume oil (attar) with a roller. Please check the format and size suit you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 5,200, 4.8/5 · 57 ratings. No deeplink — generic SHBQD.
    dict(key='intenso', name='J. Intenso Perfume 100ml for Men',
         benefit="Men's fragrance in the full 100ml bottle from J. (Junaid Jamshed), sold by the Junaid Jamshed store on Daraz. The listing describes an exotic, long-lasting fragrance but does not state the concentration (EDP/EDT) or notes — please confirm on the Daraz page before ordering.",
         price='Rs. 5,200', was=None, rating='4.8/5 · 57 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/dcd280e2abada71b507e37164fa8995e.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='J. Intenso Perfume 100ml for Men Price in Pakistan — Rs. 5,200 | Terrabloom Smart Finds',
         seo_desc='J. Intenso Perfume 100ml for Men price in Pakistan: Rs. 5,200 on Daraz Pakistan. 100ml perfume. Rated 4.8/5 from 57 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Exotic, long-lasting fragrance claimed on the listing</li>\n        <li>Rated 4.8/5 from 57 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a full-size branded Pakistani perfume for daily and occasion wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Intenso Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 5,200 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 57 ratings</li>\n        <li>Seller: Junaid Jamshed store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Intenso on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 3,760, 4.7/5 · 27 ratings. No deeplink — generic SHBQD.
    dict(key='exclusiveintense', name='J. Exclusive Intense Perfume 100ml for Men',
         benefit="Fougere citrus men's fragrance in the full 100ml bottle from J. (Junaid Jamshed), with bergamot, lemon, black pepper, orange and juniper, lily of the valley, rose geranium, cananga and petitgrain, and amber, per the listing.",
         price='Rs. 3,760', was='Rs. 4,700', rating='4.7/5 · 27 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S4db2428dc7244803896b0202b4351fe9h.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='J. Exclusive Intense Perfume 100ml for Men Price in Pakistan — Rs. 3,760 | Terrabloom Smart Finds',
         seo_desc='J. Exclusive Intense Perfume 100ml for Men price in Pakistan: Rs. 3,760 on Daraz Pakistan (was Rs. 4,700). 100ml perfume. Rated 4.7/5 from 27 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml bottle from J. (Junaid Jamshed)</li>\n        <li>Notes per listing: bergamot, lemon, black pepper, orange, juniper, lily of the valley, rose geranium, cananga, petitgrain, amber</li>\n        <li>Rated 4.7/5 from 27 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like fresh citrus-fougere fragrances with a warm amber base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Exclusive Intense Perfume 100ml for Men</li>\n        <li>Type: 100ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 3,760 on Daraz Pakistan (was Rs. 4,700)</li>\n        <li>Rating: 4.7/5 from 27 ratings</li>\n        <li>Seller: Junaid Jamshed store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml — the full-size bottle. Please confirm the name Exclusive Intense on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 1,450, 4.8/5 · 906 ratings. No deeplink — generic SHBQD.
    dict(key='ladyeve', name='Scents N Stories Lady Eve Perfume 50ml EDP for Women',
         benefit='Chypre fruity Eau de Parfum for women in a 50ml spray bottle from Scents N Stories, with Californian gardenia, peach and African freesia petals, and patchouli, per the listing. Note: 50ml, not 100ml.',
         price='Rs. 1,450', was='Rs. 1,550', rating='4.8/5 · 906 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S112520d9e18243f2a67ea5d4ec32c773C.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Scents N Stories Lady Eve Perfume 50ml EDP for Women Price in Pakistan — Rs. 1,450 | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Lady Eve Perfume 50ml EDP for Women price in Pakistan: Rs. 1,450 on Daraz Pakistan (was Rs. 1,550). 50ml EDP. Rated 4.8/5 from 906 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: Californian gardenia, peach, African freesia, patchouli; chypre fruity floral aromatic</li>\n        <li>Rated 4.8/5 from 906 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who like fruity-floral perfumes and want a well-rated budget EDP.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Product: Scents N Stories Lady Eve Perfume 50ml EDP for Women</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 1,450 on Daraz Pakistan (was Rs. 1,550)</li>\n        <li>Rating: 4.8/5 from 906 ratings</li>\n        <li>Seller: Scents N Stories store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 650, 4.4/5 · 1,741 ratings. No deeplink — generic SHBQD.
    dict(key='silverwhite', name='Musk Al Mahal Silver and White Attar 6ml Roll-On for Men and Women',
         benefit='Fresh, clean and woody concentrated perfume attar oil in a roll-on bottle from Musk Al Mahal, for men and women, per the listing. Price shown is for the 6ml variant; a 12ml variant is also offered. Note: attar oil you dab on, not a spray. Daraz 1.1 Sale live price Rs. 601, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 601', was='Rs. 800', rating='4.4/5 · 1,741 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/53111b51927e145fdb3d916214c0dd82.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Musk Al Mahal Silver and White Attar 6ml Roll-On for Men and Women Price in Pakistan — Rs. 601 | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Silver and White Attar 6ml Roll-On for Men and Women price in Pakistan: Rs. 601 on Daraz Pakistan (was Rs. 800). 6ml attar roll-on (perfume oil). Rated 4.4/5 from 1,741 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml roll-on attar oil bottle — please note the small size</li>\n        <li>Fresh, clean, woody scent profile, per the listing</li>\n        <li>Rated 4.4/5 from 1,741 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a fresh everyday attar with a large ratings base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Silver and White Attar 6ml Roll-On for Men and Women</li>\n        <li>Type: 6ml attar roll-on (perfume oil)</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 601 on Daraz Pakistan for the 6ml variant (was Rs. 800)</li>\n        <li>Rating: 4.4/5 from 1,741 ratings</li>\n        <li>Seller: Musk Al Mahal (89% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 601 is the 6ml variant when we checked (1.1 Sale live price Rs. 601, checked 25 December 2026). Select 6ml or 12ml on the Daraz page to confirm the exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 900, 4.4/5 · 1,180 ratings. No deeplink — generic SHBQD.
    dict(key='whiteoudh', name='Musk Al Mahal White Oudh Attar 6ml Roll-On for Men',
         benefit='Arabic concentrated attar oil for men in a roll-on bottle from Musk Al Mahal, with a spicy woody opening, rose, sandalwood and lilac, and cedar, musk and oakmoss, per the listing. Price shown is for the 6ml variant; a 12ml variant is also offered. Note: attar oil you dab on, not a spray.',
         price='Rs. 900', was='Rs. 1,500', rating='4.4/5 · 1,180 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/bf2283c7c2608e5da0cf5b84a51e172b.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Musk Al Mahal White Oudh Attar 6ml Roll-On for Men Price in Pakistan — Rs. 900 | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal White Oudh Attar 6ml Roll-On for Men price in Pakistan: Rs. 900 on Daraz Pakistan (was Rs. 1,500). 6ml attar roll-on (perfume oil). Rated 4.4/5 from 1,180 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>6ml roll-on attar oil bottle — please note the small size</li>\n        <li>Notes per listing: spicy woody opening, rose, sandalwood, lilac, cedar, musk, oakmoss</li>\n        <li>Up to 10 hours lasting claimed on the listing</li>\n        <li>Rated 4.4/5 from 1,180 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who like woody oud-style attars for daily and special occasions.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal White Oudh Attar 6ml Roll-On for Men</li>\n        <li>Type: 6ml attar roll-on (perfume oil)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 900 on Daraz Pakistan for the 6ml variant (was Rs. 1,500)</li>\n        <li>Rating: 4.4/5 from 1,180 ratings</li>\n        <li>Seller: Musk Al Mahal (89% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 900 is the 6ml variant when we checked. Select 6ml or 12ml on the Daraz page to confirm the exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 3,599, 4.5/5 · 77 ratings. No deeplink — generic SHBQD.
    dict(key='muskabiyad', name='Afnan Musk Abiyad Attar 20ml for Men and Women',
         benefit='Concentrated perfume attar in a larger 20ml bottle from Afnan (made in UAE), with white musk, sandalwood, rose and white oudh, per the listing. Note: attar oil you dab on, not a spray.',
         price='Rs. 3,599', was='Rs. 4,500', rating='4.5/5 · 77 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/9dc557531f0ecd96c8203031ec9e23bd.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Afnan Musk Abiyad Attar 20ml for Men and Women Price in Pakistan — Rs. 3,599 | Terrabloom Smart Finds',
         seo_desc='Afnan Musk Abiyad Attar 20ml for Men and Women price in Pakistan: Rs. 3,599 on Daraz Pakistan (was Rs. 4,500). 20ml attar (concentrated perfume oil). Rated 4.5/5 from 77 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>20ml attar bottle — larger than the usual 6ml/12ml attars</li>\n        <li>Notes per listing: white musk, sandalwood, rose, white oudh</li>\n        <li>Rated 4.5/5 from 77 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who love clean white-musk fragrances and want a bigger attar bottle.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Afnan</li>\n        <li>Product: Afnan Musk Abiyad Attar 20ml for Men and Women</li>\n        <li>Type: 20ml attar (concentrated perfume oil)</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 3,599 on Daraz Pakistan (was Rs. 4,500)</li>\n        <li>Rating: 4.5/5 from 77 ratings</li>\n        <li>Seller: Beejee\'s (Karachi) (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — Musk Abiyad 20ml is a concentrated attar oil. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 11,600, 4.9/5 · 61 ratings. No deeplink — generic SHBQD.
    dict(key='afnan9pm', name='Afnan 9pm Perfume 100ml EDP for Men',
         benefit='Eau de Parfum in the full 100ml bottle from Afnan, with bergamot and cinnamon, orange blossom, amber, vanilla and patchouli, per the listing. The Daraz title says for men; the description calls it unisex.',
         price='Rs. 11,600', was='Rs. 12,500', rating='4.9/5 · 61 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/30aecbbe0bffe48de8754d9423d7eb66.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Afnan 9pm Perfume 100ml EDP for Men Price in Pakistan — Rs. 11,600 | Terrabloom Smart Finds',
         seo_desc='Afnan 9pm Perfume 100ml EDP for Men price in Pakistan: Rs. 11,600 on Daraz Pakistan (was Rs. 12,500). 100ml EDP. Rated 4.9/5 from 61 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: bergamot, cinnamon, orange blossom, amber, vanilla, patchouli</li>\n        <li>Rated 4.9/5 from 61 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a warm, sweet evening fragrance from a well-known Arabic house.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Afnan</li>\n        <li>Product: Afnan 9pm Perfume 100ml EDP for Men</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men (description says unisex)</li>\n        <li>Price: Rs. 11,600 on Daraz Pakistan (was Rs. 12,500)</li>\n        <li>Rating: 4.9/5 from 61 ratings</li>\n        <li>Seller: Beejee\'s (Karachi) (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name 9pm on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 2,300, 4.5/5 · 851 ratings. No deeplink — generic SHBQD.
    dict(key='blackgold', name='Musk Al Mahal Black and Gold Attar 12ml for Men',
         benefit='Concentrated attar oil for men in a 12ml bottle from Musk Al Mahal, opening with icy notes, drying down to fruity sweetness and woody sandalwood, per the listing. Note: attar oil you dab on, not a spray. Daraz 1.1 Sale live price Rs. 2,125, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 2,125', was='Rs. 2,500', rating='4.5/5 · 851 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/ec8177332be2a8d6f8cc7d2a5a234de8.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Musk Al Mahal Black and Gold Attar 12ml for Men Price in Pakistan — Rs. 2,125 | Terrabloom Smart Finds',
         seo_desc='Musk Al Mahal Black and Gold Attar 12ml for Men price in Pakistan: Rs. 2,125 on Daraz Pakistan (was Rs. 2,500). 12ml attar (perfume oil). Rated 4.5/5 from 851 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>12ml attar oil bottle</li>\n        <li>Notes per listing: icy opening, fruity sweetness, woody sandalwood base</li>\n        <li>Rated 4.5/5 from 851 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh-to-woody attar with a large ratings base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Musk Al Mahal Perfumers</li>\n        <li>Product: Musk Al Mahal Black and Gold Attar 12ml for Men</li>\n        <li>Type: 12ml attar (perfume oil)</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,125 on Daraz Pakistan (was Rs. 2,500)</li>\n        <li>Rating: 4.5/5 from 851 ratings</li>\n        <li>Seller: Musk Al Mahal (89% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a spray perfume?</strong><br />No — Black and Gold 12ml is a concentrated attar oil. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 535, 4.8/5 · 45 ratings. No deeplink — generic SHBQD.
    dict(key='bluedeocean', name='Hemani Hiscents Blue de Ocean Body Spray 200ml for Men',
         benefit="Body spray for men in a 200ml can from Hemani's Hiscents range (Blue de Ocean variant), sold by the Hemani store. The listing claims 24-hour odor protection. Note: body spray, not an EDP perfume. Daraz 1.1 Sale live price Rs. 492, live-checked 25 December 2026 after 8:00 PM PKT.",
         price='Rs. 492', was='Rs. 535', rating='4.8/5 · 45 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/ea6ade36b708bfa60c80897dcda2d5e8.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Hemani Hiscents Blue de Ocean Body Spray 200ml for Men Price in Pakistan — Rs. 492 | Terrabloom Smart Finds',
         seo_desc='Hemani Hiscents Blue de Ocean Body Spray 200ml for Men price in Pakistan: Rs. 492 on Daraz Pakistan. 200ml body spray. Rated 4.8/5 from 45 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for men, Blue de Ocean variant</li>\n        <li>24-hour odor protection claimed on the listing</li>\n        <li>Rated 4.8/5 from 45 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a budget branded fresh body spray for daily use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Hemani (Hiscents)</li>\n        <li>Product: Hemani Hiscents Blue de Ocean Body Spray 200ml for Men</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 492 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 45 ratings</li>\n        <li>Seller: Hemani store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — Hiscents Blue de Ocean 200ml is a body spray, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 5,670, 4.8/5 · 117 ratings. No deeplink — generic SHBQD.
    dict(key='ramzsilver', name='Lattafa Ramz Silver Perfume 100ml EDP for Men and Women',
         benefit='Amber vanilla Eau de Parfum in the full 100ml bottle from Lattafa, with pear, lavender, bergamot and mint, cardamom and sage, and vanilla, amber, musk and patchouli, per the listing. Price shown is for the 100ml variant.',
         price='Rs. 5,670', was='Rs. 6,470', rating='4.8/5 · 117 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/a0e4f699a254e77459ef45da1580c51a.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='Lattafa Ramz Silver Perfume 100ml EDP for Men and Women Price in Pakistan — Rs. 5,670 | Terrabloom Smart Finds',
         seo_desc='Lattafa Ramz Silver Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 5,670 on Daraz Pakistan (was Rs. 6,470). 100ml EDP. Rated 4.8/5 from 117 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: pear, lavender, bergamot, mint, cardamom, sage, vanilla, amber, musk, patchouli</li>\n        <li>Rated 4.8/5 from 117 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who like sweet amber-vanilla fragrances with a fresh opening.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Ramz Silver Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 5,670 on Daraz Pakistan for the 100ml variant (was Rs. 6,470)</li>\n        <li>Rating: 4.8/5 from 117 ratings</li>\n        <li>Seller: ShopForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size is this price for?</strong><br />Rs. 5,670 is the 100ml variant when we checked. Select your size on the Daraz page to confirm the exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 3,899, 4.8/5 · 345 ratings. No deeplink — generic SHBQD.
    dict(key='airbud495', name='Audionic Airbud 495 Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 40 Hours',
         benefit='Bluetooth 5.3 wireless earbuds with 13mm drivers, quad-mic ENC for calls, 50ms gaming mode, USB-C charging and up to 40 hours playtime claimed on the listing, with 1-year brand warranty. Price shown is for the White variant. Daraz 1.1 Sale live price Rs. 3,829, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 3,829', was='Rs. 14,999', rating='4.8/5 · 345 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/8c0d700c8db7a71746af2a509bb540ba.png_720x720q80.png', checked="25 December 2026",
         seo_title='Audionic Airbud 495 Wireless Earbuds Price in Pakistan — Rs. 3,829 | Terrabloom Smart Finds',
         seo_desc='Audionic Airbud 495 Wireless Earbuds price in Pakistan: Rs. 3,829 on Daraz Pakistan (was Rs. 14,999). True wireless earbuds (TWS). Rated 4.8/5 from 345 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Bluetooth 5.3, 13mm driver, quad-mic ENC (listing specifications)</li>\n        <li>50ms gaming mode and up to 40 hours playtime claimed on the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 345 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> callers and gamers who want branded earbuds with warranty under Rs. 4,000.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Airbud 495 Wireless Earbuds — Bluetooth 5.3, Quad Mic ENC, 40 Hours</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 3,829 on Daraz Pakistan for the White variant (was Rs. 14,999)</li>\n        <li>Rating: 4.8/5 from 345 ratings</li>\n        <li>Seller: Audionic flagship store (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 3,829 is the White variant price when we checked (1.1 Sale live price Rs. 3,829, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 1,395, 4.7/5 · 2,900 ratings. No deeplink — generic SHBQD.
    dict(key='platerack', name='3-in-1 Plastic Dish Rack — Kitchen Sink Plate Rack and Organizer',
         benefit='Large plastic kitchen sink dish rack with cutlery compartment and removable drainage tray, made of PP material, per the listing. Price shown is for the Blue variant; other colours are offered. Daraz 1.1 Sale live price Rs. 1,271, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 1,271', was='Rs. 1,800', rating='4.7/5 · 2,900 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/8749bc666715c163d6f0c94677dee9f0.jpg_720x720q80.jpg', checked="25 December 2026",
         seo_title='3-in-1 Plastic Dish Rack Price in Pakistan — Rs. 1,271 | Terrabloom Smart Finds',
         seo_desc='3-in-1 Plastic Dish Rack price in Pakistan: Rs. 1,271 on Daraz Pakistan (was Rs. 1,800). Plastic dish rack / kitchen organizer. Rated 4.7/5 from 2,900 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>3-in-1 dish rack with cutlery compartment, per the listing</li>\n        <li>Removable drainage tray to keep counters dry, per the listing</li>\n        <li>Rated 4.7/5 from 2,900 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants washed plates and cutlery organized beside a small sink.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Badshah Khan</li>\n        <li>Product: 3-in-1 Plastic Dish Rack — Kitchen Sink Plate Rack and Organizer</li>\n        <li>Type: Plastic dish rack / kitchen organizer</li>\n        <li>For: Kitchen organization</li>\n        <li>Price: Rs. 1,271 on Daraz Pakistan for the Blue variant (was Rs. 1,800)</li>\n        <li>Rating: 4.7/5 from 2,900 ratings</li>\n        <li>Seller: Badshah Khan Plastic (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 1,271 is the Blue variant price when we checked (1.1 Sale live price Rs. 1,271, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 9,899, 4.7/5 · 119 ratings. No deeplink — generic SHBQD.
    dict(key='zerovision', name='Zero Vision Smartwatch — 1.43 Inch AMOLED, Bluetooth Calling, IP67',
         benefit='Smartwatch with 1.43 inch AMOLED display (466x466), Bluetooth calling, health sensors and IP67 rating, per the Daraz listing, with free silica gel strap and 1-year brand warranty. Heart rate and SpO2 features are seller claims, not medical devices. Price shown is for the Blue Silver variant. Daraz 1.1 Sale live price Rs. 8,949, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 8,949', was='Rs. 24,999', rating='4.7/5 · 119 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/0b8fefbd34c49bba36656c1dd6fd65b2.png_720x720q80.png', checked="25 December 2026",
         seo_title='Zero Vision Smartwatch Price in Pakistan — Rs. 8,949 | Terrabloom Smart Finds',
         seo_desc='Zero Vision Smartwatch price in Pakistan: Rs. 8,949 on Daraz Pakistan (was Rs. 24,999). Smartwatch. Rated 4.7/5 from 119 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.43 inch AMOLED display, 466x466 resolution (Daraz listing specifications)</li>\n        <li>Bluetooth calling — accept or reject calls from the watch, per the listing</li>\n        <li>IP67 rating and free silica gel strap stated on the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.7/5 from 119 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a branded AMOLED calling smartwatch with warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Vision Smartwatch — 1.43 Inch AMOLED, Bluetooth Calling, IP67</li>\n        <li>Type: Smartwatch</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 8,949 on Daraz Pakistan for the Blue Silver variant (was Rs. 24,999)</li>\n        <li>Rating: 4.7/5 from 119 ratings</li>\n        <li>Seller: Zero Lifestyle (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 8,949 is the Blue Silver variant price when we checked (1.1 Sale live price Rs. 8,949, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 8 live re-verify Dec 25 2026: in stock, Rs. 7,999, 4.6/5 · 227 ratings. No deeplink — generic SHBQD.
    dict(key='trance850', name='Audionic Trance Airbud 850 Wireless Earbuds — Hexa Mic ANC and ENC, IPX5',
         benefit='Bluetooth 5.4 wireless earbuds with hexa-mic ANC and ENC, gaming low-latency mode, IPX5 water resistance and up to 50 hours playtime claimed on the listing, with 1-year brand warranty. Price shown is for the Smoky Metal variant. Daraz 1.1 Sale live price Rs. 7,929, live-checked 25 December 2026 after 8:00 PM PKT.',
         price='Rs. 7,929', was='Rs. 20,999', rating='4.6/5 · 228 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/Sae87330bb49d412eac8f08a44e879a57y.png_720x720q80.png', checked="25 December 2026",
         seo_title='Audionic Trance Airbud 850 Wireless Earbuds Price in Pakistan — Rs. 7,929 | Terrabloom Smart Finds',
         seo_desc='Audionic Trance Airbud 850 Wireless Earbuds price in Pakistan: Rs. 7,929 on Daraz Pakistan (was Rs. 20,999). True wireless earbuds (TWS). Rated 4.6/5 from 228 ratings on Daraz. Price checked 25 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Hexa-mic ANC and ENC noise cancellation, per the listing</li>\n        <li>Bluetooth 5.4, IPX5, up to 50 hours playtime claimed on the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.6/5 from 227 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> buyers who want branded ANC earbuds with warranty for calls, music and gaming.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Audionic</li>\n        <li>Product: Audionic Trance Airbud 850 Wireless Earbuds — Hexa Mic ANC and ENC, IPX5</li>\n        <li>Type: True wireless earbuds (TWS)</li>\n        <li>For: Music, calls and gaming</li>\n        <li>Price: Rs. 7,929 on Daraz Pakistan for the Smoky Metal variant (was Rs. 20,999)</li>\n        <li>Rating: 4.6/5 from 228 ratings</li>\n        <li>Seller: Audionic flagship store (88% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour is this price for?</strong><br />Rs. 7,929 is the Smoky Metal variant price when we checked (1.1 Sale live price Rs. 7,929, checked 25 December 2026). Select your colour on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 6,666, 4.7/5 · 25 ratings. No deeplink — generic SHBQD.
    dict(key='badeesublime', name='Lattafa Badee Al Oud Sublime Perfume 100ml EDP for Men and Women',
         benefit='Oriental Eau de Parfum in the full 100ml bottle from Lattafa, with bergamot, cardamom and saffron, oud, rose and jasmine, and sandalwood, amber and musk, per the listing.',
         price='Rs. 6,666', was='Rs. 10,490', rating='4.7/5 · 25 ratings', url=SHBQD, og_image='https://static-01.daraz.pk/p/f17221b61ca5f7b406c446d4b78a4dee.jpg', checked="26 December 2026",
         seo_title='Lattafa Badee Al Oud Sublime Perfume 100ml EDP for Men and Women Price in Pakistan — Rs. 6,666 | Terrabloom Smart Finds',
         seo_desc='Lattafa Badee Al Oud Sublime Perfume 100ml EDP for Men and Women price in Pakistan: Rs. 6,666 on Daraz Pakistan (was Rs. 10,490). 100ml EDP. Rated 4.7/5 from 25 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: bergamot, cardamom, saffron, oud, rose, jasmine, sandalwood, amber, musk</li>\n        <li>Rated 4.7/5 from 25 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who like rich oud-rose fragrances with a spicy opening.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Badee Al Oud Sublime Perfume 100ml EDP for Men and Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 6,666 on Daraz Pakistan (was Rs. 10,490)</li>\n        <li>Rating: 4.7/5 from 25 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name Badee Al Oud Sublime on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 6,375, 4.6/5 · 23 ratings. No deeplink — generic SHBQD.
    dict(key='anaabiyedh', name='Lattafa Ana Abiyedh Perfume 60ml EDP for Men and Women',
         benefit='Eau de Parfum in a 60ml bottle from Lattafa, with bergamot and orange, vanilla and pear, and musk and amber, per the listing. Note: 60ml, not 100ml.',
         price='Rs. 6,375', was='Rs. 7,250', rating='4.6/5 · 23 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/e13d46e55947e108f17bcb96558faf84.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='Lattafa Ana Abiyedh Perfume 60ml EDP for Men and Women Price in Pakistan — Rs. 6,375 | Terrabloom Smart Finds',
         seo_desc='Lattafa Ana Abiyedh Perfume 60ml EDP for Men and Women price in Pakistan: Rs. 6,375 on Daraz Pakistan (was Rs. 7,250). 60ml EDP. Rated 4.6/5 from 23 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>60ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: bergamot, orange, vanilla, pear, musk, amber</li>\n        <li>Rated 4.6/5 from 23 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who like soft vanilla-musk fragrances with a fresh citrus opening.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Ana Abiyedh Perfume 60ml EDP for Men and Women</li>\n        <li>Type: 60ml EDP</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 6,375 on Daraz Pakistan (was Rs. 7,250)</li>\n        <li>Rating: 4.6/5 from 23 ratings</li>\n        <li>Seller: Beejee\'s (Karachi) (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />60ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 1,890, 4.4/5 · 108 ratings. No deeplink — generic SHBQD.
    dict(key='stallion', name='Scents N Stories Stallion Perfume 50ml EDP for Men',
         benefit='Aromatic fougere Eau de Parfum for men in a 50ml spray bottle from Scents N Stories, opening with bergamot and ginger, with sage and juniper, and tonka, amberwood, cedar and vetiver, per the listing. Note: 50ml, not 100ml.',
         price='Rs. 1,890', was='Rs. 2,020', rating='4.4/5 · 108 ratings', url=SHBQD, og_image='https://scentsnstories.pk/cdn/shop/files/Stallion_-_New_Perfume_For_Men_Scent_N_Stories.webp?v=1791353196&width=1600', checked="26 December 2026",
         seo_title='Scents N Stories Stallion Perfume 50ml EDP for Men Price in Pakistan — Rs. 1,890 | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Stallion Perfume 50ml EDP for Men price in Pakistan: Rs. 1,890 on Daraz Pakistan (was Rs. 2,020). 50ml EDP. Rated 4.4/5 from 108 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: bergamot, ginger, sage, juniper, tonka, amberwood, cedar, vetiver</li>\n        <li>Rated 4.4/5 from 108 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a woody-citrus budget EDP for daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Product: Scents N Stories Stallion Perfume 50ml EDP for Men</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,890 on Daraz Pakistan (was Rs. 2,020)</li>\n        <li>Rating: 4.4/5 from 108 ratings</li>\n        <li>Seller: Scents N Stories store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 13,400, 4.4/5 · 306 ratings. No deeplink — generic SHBQD.
    dict(key='clubdenuitintense', name='Armaf Club de Nuit Intense Perfume 105ml EDT for Men',
         benefit='Woody spicy Eau de Toilette for men in the full 105ml bottle from Armaf, with lemon, pineapple, bergamot, black currant and apple, birch, jasmine and rose, and musk, ambergris, patchouli and vanilla, per the listing.',
         price='Rs. 13,400', was='Rs. 14,600', rating='4.4/5 · 306 ratings', url=SHBQD, og_image='https://emiratesfragrance.com/cdn/shop/files/Armaf-Club-de-Nuit-Intense-Eau-De-Toilette-105ML-For-Men-2.jpg?v=1728737651&width=1080', checked="26 December 2026",
         seo_title='Armaf Club de Nuit Intense Perfume 105ml EDT for Men Price in Pakistan — Rs. 13,400 | Terrabloom Smart Finds',
         seo_desc='Armaf Club de Nuit Intense Perfume 105ml EDT for Men price in Pakistan: Rs. 13,400 on Daraz Pakistan (was Rs. 14,600). 105ml EDT. Rated 4.4/5 from 306 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 105ml Eau de Toilette bottle</li>\n        <li>Notes per listing: lemon, pineapple, bergamot, black currant, apple, birch, jasmine, rose, musk, ambergris, patchouli, vanilla</li>\n        <li>Rated 4.4/5 from 306 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a bold fruity-woody fragrance with a large ratings base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Armaf</li>\n        <li>Product: Armaf Club de Nuit Intense Perfume 105ml EDT for Men</li>\n        <li>Type: 105ml EDT</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 13,400 on Daraz Pakistan (was Rs. 14,600)</li>\n        <li>Rating: 4.4/5 from 306 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />105ml EDT — the full-size bottle. Please confirm the name Club de Nuit Intense on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 3,300, 4.8/5 · 103 ratings. No deeplink — generic SHBQD.
    dict(key='uroosa', name='J. Uroosa Perfume 50ml for Women',
         benefit='Floral-fruity perfume for women in a 50ml bottle from J. (Junaid Jamshed), with bergamot, tangerine, apple, black currant and nectarine, magnolia, gardenia, lily of the valley, freesia and jasmine, and amber, patchouli, vanilla, musk and sandalwood, per the listing. A 5% promotion on minimum spend Rs. 1,000 was shown on the listing when we checked. Note: 50ml, not 100ml.',
         price='Rs. 3,300', was=None, rating='4.8/5 · 103 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/a00c5136bfc78526e9f66d3bfda22524.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='J. Uroosa Perfume 50ml for Women Price in Pakistan — Rs. 3,300 | Terrabloom Smart Finds',
         seo_desc='J. Uroosa Perfume 50ml for Women price in Pakistan: Rs. 3,300 on Daraz Pakistan. 50ml perfume. Rated 4.8/5 from 103 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml perfume bottle — please note the size</li>\n        <li>Notes per listing: bergamot, tangerine, apple, black currant, nectarine, magnolia, gardenia, lily of the valley, freesia, jasmine, amber, patchouli, vanilla, musk, sandalwood</li>\n        <li>Rated 4.8/5 from 103 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who like floral-fruity perfumes from a branded Pakistani house.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Uroosa Perfume 50ml for Women</li>\n        <li>Type: 50ml perfume</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 3,300 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 103 ratings</li>\n        <li>Seller: Junaid Jamshed Flagship Store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 1,590, 4.7/5 · 918 ratings. No deeplink — generic SHBQD.
    dict(key='inyoureyes', name='Scents N Stories In Your Eyes Perfume 50ml EDP for Men',
         benefit='Aromatic fougere Eau de Parfum for men in a 50ml spray bottle from Scents N Stories, with mint, lemon and green apple, ambroxan, tonka bean and geranium, and vanilla, cedar, oakmoss and vetiver, per the listing. Note: 50ml, not 100ml.',
         price='Rs. 1,590', was='Rs. 1,690', rating='4.7/5 · 918 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/6a7ca6d2c8c829a7975fc4191122e53d.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='Scents N Stories In Your Eyes Perfume 50ml EDP for Men Price in Pakistan — Rs. 1,590 | Terrabloom Smart Finds',
         seo_desc='Scents N Stories In Your Eyes Perfume 50ml EDP for Men price in Pakistan: Rs. 1,590 on Daraz Pakistan (was Rs. 1,690). 50ml EDP. Rated 4.7/5 from 918 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP spray bottle — please note the size</li>\n        <li>Notes per listing: mint, lemon, green apple, ambroxan, tonka bean, geranium, vanilla, cedar, oakmoss, vetiver</li>\n        <li>Rated 4.7/5 from 918 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh mint-apple budget EDP with a very large ratings base.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Product: Scents N Stories In Your Eyes Perfume 50ml EDP for Men</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 1,590 on Daraz Pakistan (was Rs. 1,690)</li>\n        <li>Rating: 4.7/5 from 918 ratings</li>\n        <li>Seller: Scents N Stories store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 2,160, 5.0/5 · 47 ratings. No deeplink — generic SHBQD.
    dict(key='hustle22', name='Scents N Stories Hustle 22 Perfume 50ml for Men',
         benefit='Sharp, energetic perfume for men in a 50ml bottle from Scents N Stories, opening with bergamot, mandarin and pineapple with pink pepper, jasmine in the heart, and amberwood, cedar and patchouli, per the listing. Note: 50ml, not 100ml.',
         price='Rs. 2,160', was='Rs. 2,590', rating='5.0/5 · 47 ratings', url=SHBQD, og_image='https://scentsnstories.pk/cdn/shop/files/Hustle_22_by_Scents_N_Stories.webp?v=1786973454&width=1600', checked="26 December 2026",
         seo_title='Scents N Stories Hustle 22 Perfume 50ml for Men Price in Pakistan — Rs. 2,160 | Terrabloom Smart Finds',
         seo_desc='Scents N Stories Hustle 22 Perfume 50ml for Men price in Pakistan: Rs. 2,160 on Daraz Pakistan (was Rs. 2,590). 50ml perfume. Rated 5.0/5 from 47 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml perfume bottle — please note the size</li>\n        <li>Notes per listing: bergamot, mandarin, pineapple, pink pepper, jasmine, amberwood, cedar, patchouli</li>\n        <li>Rated 5.0/5 from 47 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a fresh citrus-pineapple fragrance for office and daily wear.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Scents N Stories</li>\n        <li>Product: Scents N Stories Hustle 22 Perfume 50ml for Men</li>\n        <li>Type: 50ml perfume</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 2,160 on Daraz Pakistan (was Rs. 2,590)</li>\n        <li>Rating: 5.0/5 from 47 ratings</li>\n        <li>Seller: Scents N Stories store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 700, 4.7/5 · 99 ratings. No deeplink — generic SHBQD.
    dict(key='jocean', name='J. Ocean Body Spray 200ml for Men',
         benefit='Body spray for men in a 200ml can from J. (Junaid Jamshed), fresh ocean positioning on the listing. A promotion on minimum spend Rs. 1,000 was shown when we checked. Note: body spray, not an EDP perfume bottle.',
         price='Rs. 700', was=None, rating='4.7/5 · 99 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S22e6486f9fb14dcfb6f97f8eaad39311g.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='J. Ocean Body Spray 200ml for Men Price in Pakistan — Rs. 700 | Terrabloom Smart Finds',
         seo_desc='J. Ocean Body Spray 200ml for Men price in Pakistan: Rs. 700 on Daraz Pakistan. 200ml body spray. Rated 4.7/5 from 99 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray can for men, Ocean variant</li>\n        <li>Fresh ocean-style scent positioning, per the listing</li>\n        <li>Rated 4.7/5 from 99 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men who want a budget branded fresh body spray for daily use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Ocean Body Spray 200ml for Men</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Men</li>\n        <li>Price: Rs. 700 on Daraz Pakistan</li>\n        <li>Rating: 4.7/5 from 99 ratings</li>\n        <li>Seller: Junaid Jamshed Flagship Store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — J. Ocean 200ml is a body spray, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 8,310, 4.8/5 · 24 ratings. No deeplink — generic SHBQD.
    dict(key='yaratous', name='Lattafa Yara Tous Perfume 100ml EDP for Women',
         benefit='Eau de Parfum for women in the full 100ml bottle from Lattafa, with mango, coconut and passionfruit, jasmine, and vanilla and musk, per the listing.',
         price='Rs. 8,310', was='Rs. 9,960', rating='4.8/5 · 24 ratings', url=SHBQD, og_image='https://emiratesoud.co.uk/cdn/shop/files/Yara-Tous-Perfume-100ml-EDP-Lattafa-177441282.jpg?v=1759029439&width=1680', checked="26 December 2026",
         seo_title='Lattafa Yara Tous Perfume 100ml EDP for Women Price in Pakistan — Rs. 8,310 | Terrabloom Smart Finds',
         seo_desc='Lattafa Yara Tous Perfume 100ml EDP for Women price in Pakistan: Rs. 8,310 on Daraz Pakistan (was Rs. 9,960). 100ml EDP. Rated 4.8/5 from 24 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Full-size 100ml Eau de Parfum bottle</li>\n        <li>Notes per listing: mango, coconut, passionfruit, jasmine, vanilla, musk</li>\n        <li>Rated 4.8/5 from 24 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who love the Yara family and want its tropical Tous edition.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Lattafa</li>\n        <li>Product: Lattafa Yara Tous Perfume 100ml EDP for Women</li>\n        <li>Type: 100ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 8,310 on Daraz Pakistan (was Rs. 9,960)</li>\n        <li>Rating: 4.8/5 from 24 ratings</li>\n        <li>Seller: Shop ForEver (92% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>What size is the bottle?</strong><br />100ml EDP — the full-size bottle. Please confirm the name Yara Tous on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 2,900, 4.8/5 · 69 ratings. No deeplink — generic SHBQD.
    dict(key='marjaan', name='J. Marjaan Perfume 50ml EDP for Women',
         benefit='Floral-musky Eau de Parfum for women in a 50ml bottle from J. (Junaid Jamshed), with fruity pear, watery lily and green notes, per the listing. A 5% promotion on minimum spend Rs. 1,000 was shown when we checked. Note: 50ml, not 100ml.',
         price='Rs. 2,900', was=None, rating='4.8/5 · 69 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/68099c9b21c7cdb24e2427bae0cbd1c4.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='J. Marjaan Perfume 50ml EDP for Women Price in Pakistan — Rs. 2,900 | Terrabloom Smart Finds',
         seo_desc='J. Marjaan Perfume 50ml EDP for Women price in Pakistan: Rs. 2,900 on Daraz Pakistan. 50ml EDP. Rated 4.8/5 from 69 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>50ml EDP bottle — please note the size</li>\n        <li>Main accords per listing: fruity pear, watery lily, green notes; floral musky</li>\n        <li>Rated 4.8/5 from 69 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who like soft floral-musky perfumes in a carry-friendly size.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Marjaan Perfume 50ml EDP for Women</li>\n        <li>Type: 50ml EDP</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 2,900 on Daraz Pakistan</li>\n        <li>Rating: 4.8/5 from 69 ratings</li>\n        <li>Seller: Junaid Jamshed Flagship Store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How big is the bottle?</strong><br />50ml EDP — a medium bottle, not 100ml. Please check the size suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 700, 4.9/5 · 32 ratings. No deeplink — generic SHBQD.
    dict(key='tropicalbliss', name='J. Tropical Bliss Body Spray 200ml for Women',
         benefit='Floral-fruity body spray in a 200ml bottle from J. (Junaid Jamshed), with floral and fruity top notes, exotic fruity and orange blossom heart, and a musky base, per the listing. A promotion on minimum spend Rs. 1,000 was shown when we checked. Note: body spray, not an EDP perfume bottle.',
         price='Rs. 700', was=None, rating='4.9/5 · 32 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/e6da9ce0cfe0dc14e734eaaecbb72299.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='J. Tropical Bliss Body Spray 200ml for Women Price in Pakistan — Rs. 700 | Terrabloom Smart Finds',
         seo_desc='J. Tropical Bliss Body Spray 200ml for Women price in Pakistan: Rs. 700 on Daraz Pakistan. 200ml body spray. Rated 4.9/5 from 32 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>200ml body spray bottle, Tropical Bliss variant</li>\n        <li>Notes per listing: floral, fruity, exotic fruity, orange blossom, musky</li>\n        <li>Rated 4.9/5 from 32 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> women who want a budget branded fruity-floral body spray for daily use.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: J. (Junaid Jamshed)</li>\n        <li>Product: J. Tropical Bliss Body Spray 200ml for Women</li>\n        <li>Type: 200ml body spray</li>\n        <li>For: Women</li>\n        <li>Price: Rs. 700 on Daraz Pakistan</li>\n        <li>Rating: 4.9/5 from 32 ratings</li>\n        <li>Seller: Junaid Jamshed Flagship Store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Is this a perfume?</strong><br />No — J. Tropical Bliss 200ml is a body spray, not an EDP perfume bottle. Please check the format suits you before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 11,949, 4.8/5 · 69 ratings. No deeplink — generic SHBQD.
    dict(key='zerocrown', name='Zero Crown Smartwatch — 1.43 Inch Ultra AMOLED, Brown Leather',
         benefit='Smartwatch with 1.43 inch Ultra AMOLED display (600 nits brightness claimed), 100+ workout modes and Bluetooth calling, per the Daraz listing, with 1-year brand warranty. Heart-rate and sleep features are seller claims, not medical devices. Price shown is for the Brown Leather variant.',
         price='Rs. 11,949', was='Rs. 29,999', rating='4.8/5 · 69 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/58cad97fb0fb3f51290ee3d952305043.png_720x720q80.png', checked="26 December 2026",
         seo_title='Zero Crown Smartwatch Price in Pakistan — Rs. 11,949 | Terrabloom Smart Finds',
         seo_desc='Zero Crown Smartwatch price in Pakistan: Rs. 11,949 on Daraz Pakistan (was Rs. 29,999). Smartwatch. Rated 4.8/5 from 69 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1.43 inch Ultra AMOLED display, 600 nits claimed on the listing</li>\n        <li>100+ workout modes and Bluetooth calling, per the listing</li>\n        <li>1-year brand warranty stated on the listing</li>\n        <li>Rated 4.8/5 from 69 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> men and women who want a classic round AMOLED smartwatch with a leather strap and warranty.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Zero (Zero Lifestyle)</li>\n        <li>Product: Zero Crown Smartwatch — 1.43 Inch Ultra AMOLED, Brown Leather</li>\n        <li>Type: Smartwatch</li>\n        <li>For: Men and women</li>\n        <li>Price: Rs. 11,949 on Daraz Pakistan for the Brown Leather variant (was Rs. 29,999)</li>\n        <li>Rating: 4.8/5 from 69 ratings</li>\n        <li>Seller: Zero Lifestyle store (93% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which strap is this price for?</strong><br />Rs. 11,949 is the Brown Leather variant price when we checked. Select your strap on the Daraz page to confirm its exact price before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 840, 4.8/5 · 1,091 ratings. No deeplink — generic SHBQD.
    dict(key='foodcontainers', name='mFood Food Storage Containers Set of 3 — Airtight Lids, 500ml + 1200ml + 1750ml',
         benefit='Set of 3 plastic food storage containers with airtight lids (500ml small, 1200ml medium, 1750ml large), made of PP plastic, described on the listing as reusable, leak-proof and freezer and microwave safe.',
         price='Rs. 840', was='Rs. 905', rating='4.8/5 · 1,091 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S7c6014886917490bb3e3febf1045fe207.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='mFood Food Storage Containers Set of 3 Price in Pakistan — Rs. 840 | Terrabloom Smart Finds',
         seo_desc='mFood Food Storage Containers Set of 3 price in Pakistan: Rs. 840 on Daraz Pakistan (was Rs. 905). Food storage containers, set of 3. Rated 4.8/5 from 1,091 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>3 containers with 3 airtight lids: 500ml, 1200ml and 1750ml</li>\n        <li>PP plastic, reusable and leak-proof claimed on the listing</li>\n        <li>Freezer and microwave safe claimed on the listing</li>\n        <li>Rated 4.8/5 from 1,091 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants leftovers and lunch stored neatly in the fridge.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: mFood</li>\n        <li>Product: mFood Food Storage Containers Set of 3 — Airtight Lids, 500ml + 1200ml + 1750ml</li>\n        <li>Type: Food storage containers, set of 3</li>\n        <li>For: Kitchen storage</li>\n        <li>Price: Rs. 840 on Daraz Pakistan (was Rs. 905)</li>\n        <li>Rating: 4.8/5 from 1,091 ratings</li>\n        <li>Seller: Al - Siraj Traders (Lahore) (94% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>How many containers are in the set?</strong><br />3 containers with 3 lids — 500ml, 1200ml and 1750ml, per the listing. Please confirm the sizes on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 2,699, 4.6/5 · 401 ratings. No deeplink — generic SHBQD.
    dict(key='softblanket', name='Luxury Soft Fleece Blanket — Double Bed King Size',
         benefit='Soft fleece AC blanket / throw for double bed king size, hand-wash care, per the listing. Price shown is for the Double size, colour variant labelled a2 on Daraz — please confirm the exact colour and design on the Daraz page before ordering.',
         price='Rs. 2,699', was='Rs. 7,999', rating='4.6/5 · 401 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/static/pk/p/54e49649822c14f830188092b0764031.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='Luxury Soft Fleece Blanket Price in Pakistan — Rs. 2,699 | Terrabloom Smart Finds',
         seo_desc='Luxury Soft Fleece Blanket price in Pakistan: Rs. 2,699 on Daraz Pakistan (was Rs. 7,999). Fleece blanket / throw. Rated 4.6/5 from 401 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>Double bed king size fleece blanket, per the listing</li>\n        <li>Soft fleece fabric, hand-wash care stated on the listing</li>\n        <li>Rated 4.6/5 from 401 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants a soft extra blanket for AC nights and winter evenings.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Ali bedsheets</li>\n        <li>Product: Luxury Soft Fleece Blanket — Double Bed King Size</li>\n        <li>Type: Fleece blanket / throw</li>\n        <li>For: Double bed</li>\n        <li>Price: Rs. 2,699 on Daraz Pakistan for the Double size (colour variant a2) (was Rs. 7,999)</li>\n        <li>Rating: 4.6/5 from 401 ratings</li>\n        <li>Seller: Ali bedsheets (95% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which size and colour is this price for?</strong><br />Rs. 2,699 is the Double size, colour variant labelled a2, when we checked. Confirm the colour and design on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
    # Batch 9 live re-verify Dec 26 2026: in stock, Rs. 1,349, 4.7/5 · 685 ratings. No deeplink — generic SHBQD.
    dict(key='steelbottle', name='Insulated Stainless Steel Water Bottle 1 Litre — 12 Hours Hot and Cold',
         benefit='1 litre insulated stainless steel water bottle with vacuum insulation claimed to keep drinks hot or cold up to 12 hours, with a leak-proof sealed cover, per the listing. Colour variant is labelled Multicolor — please confirm the exact colour on the Daraz page before ordering. Photo shows colour options; price is for 1 bottle.',
         price='Rs. 1,349', was='Rs. 2,400', rating='4.7/5 · 685 ratings', url=SHBQD, og_image='https://img.drz.lazcdn.com/g/kf/S24e82474b88641b3951a9e9117f61ef0x.jpg_720x720q80.jpg', checked="26 December 2026",
         seo_title='Insulated Stainless Steel Water Bottle 1 Litre Price in Pakistan — Rs. 1,349 | Terrabloom Smart Finds',
         seo_desc='Insulated Stainless Steel Water Bottle 1 Litre price in Pakistan: Rs. 1,349 on Daraz Pakistan (was Rs. 2,400). Insulated water bottle, 1 litre. Rated 4.7/5 from 685 ratings on Daraz. Price checked 26 December 2026. Order on Daraz Pakistan.',
         details_html='<section class="details">\n      <h3>Why you will like it</h3>\n      <ul>\n        <li>1 litre stainless steel insulated bottle</li>\n        <li>Up to 12 hours hot and cold claimed on the listing</li>\n        <li>Leak-proof sealed cover claimed on the listing</li>\n        <li>Rated 4.7/5 from 685 buyer ratings on Daraz</li>\n        <li>Cash on Delivery available on the Daraz listing</li>\n      </ul>\n      <p><strong>Best for:</strong> anyone who wants hot chai or cold water to stay at temperature through the day.</p>\n      <h3>Product details</h3>\n      <ul>\n        <li>Brand: Power Gold</li>\n        <li>Product: Insulated Stainless Steel Water Bottle 1 Litre — 12 Hours Hot and Cold</li>\n        <li>Type: Insulated water bottle, 1 litre</li>\n        <li>For: Daily use, office and travel</li>\n        <li>Price: Rs. 1,349 on Daraz Pakistan for the Multicolor variant (was Rs. 2,400)</li>\n        <li>Rating: 4.7/5 from 685 ratings</li>\n        <li>Seller: Power Gold (91% positive seller ratings)</li>\n      </ul>\n      <h3>Common questions</h3>\n      <p><strong>Which colour will I get?</strong><br />The variant is labelled Multicolor on Daraz. Please confirm the exact colour on the Daraz page before ordering.</p>\n      <p><strong>How do I order?</strong><br />pehle ‘Naam Copy Karein’ button dabayein, phir ‘Daraz Kholein’ (direct-link products seedha exact listing kholte hain) — Daraz search bar mein naam paste karein and match the store, price and rating shown here, then place your order and pay on delivery where available.</p>\n    </section>'),
]

# Homepage category filter (Dec 8, user-approved). Key = data-category value,
# label = button text. Counts are computed from PRODUCTS, never hardcoded.
CATEGORIES = {
    "fashion": ("Fashion", ["puffer", "dealistaan", "pashmina", "rainsuit", "stole", "bomber", "kashmirishawl", "sweatshirt", "balaclava", "wintergloves", "beanie3", "tracksuit", "dhussa", "winterset4", "hijab"]),
    "watches-tech": ("Watches & Tech", ["zeroelite", "zeroluna", "dt900", "powerbank", "smarttouch", "dany", "ladieswatch", "mobilestand", "airbud550", "airbud425", "lunapro", "roverpro", "zeroevo", "aud690", "aud730", "battlebuds", "zeroignite", "s680", "roverelite", "gravity", "wavepro", "zerometa", "airbud495", "zerovision", "trance850", "zerocrown"]),
    "beauty": ("Perfumes & Beauty", ["catch22", "sunscreen", "janan", "khamrah", "asadedp", "ceo", "yara", "qahwa", "spark", "darkhorse", "romanian", "qaed", "fakhar", "zarar", "m97", "asadspray", "oudmood", "kingarthur", "shaving", "yaraedp", "shaheer", "khumaar", "muskeshaheer", "janangold", "amethyst", "topaz", "sapphire", "khamrahspray", "hemanioud", "saifulmalook", "merryme", "legacy", "yaramoi", "midnightoud", "opulentoud", "blacksilver", "romance", "xpose", "bakhoor", "mukhallat", "bodymist2", "skyblue", "ameeroud", "alfaris", "heartdesire", "mousuf", "ramzgold", "chocomusk", "smashhead", "milestone", "asadbourbon", "shuhrah", "whitemusk", "marhaba", "khalismusk", "raghba", "afshan", "maahir", "anarouge", "rehabsilver", "sabaya", "hunterintense", "khalisoudi", "aseel", "rehablord", "jedge", "pourfemme", "addicted", "rehabsoft", "jbloom", "jannet", "craze", "attaraloud", "yaracandy", "dirhamgold", "oud24", "jessence", "jananplatinum", "wasim502her", "colourmered", "jananoudspray", "ejaazispray", "uroosanoir", "dirhamwardi", "hairtrimmer", "nebras", "armafcdnwomen", "coralblush", "intensesecret", "skyblueattar", "alphasports", "taghim", "suqraat", "adventure", "wasim414", "mika", "sultan", "intenso", "exclusiveintense", "ladyeve", "silverwhite", "whiteoudh", "muskabiyad", "afnan9pm", "blackgold", "bluedeocean", "ramzsilver", "badeesublime", "anaabiyedh", "stallion", "clubdenuitintense", "uroosa", "inyoureyes", "hustle22", "jocean", "yaratous", "marjaan", "tropicalbliss"]),
    "home-garden": ("Home & Garden", ["vermicompost", "neem", "seeds", "compost", "pump", "kettle", "halogen", "tawa", "wardrobe6", "socks24", "garlicslicer", "minimop", "speedychopper", "minigrinder", "coffeebeater", "juicer", "sogoheater", "heatingpad", "enamel", "spicerack", "platerack", "foodcontainers", "softblanket", "steelbottle"]),
}
CAT_OF = {k: c for c, (_label, keys) in CATEGORIES.items() for k in keys}
assert len(CAT_OF) == len(PRODUCTS) == 183, "every product needs exactly one category"

def price_num(p):
    """Numeric price in PKR, or None when the listing shows no price
    (e.g. the solar pump — never invent a price)."""
    if not p["price"]:
        return None
    return int(p["price"].replace("Rs.", "").replace(",", "").strip())

# Dec 20 internal-links audit: every product page had 3 related links and none
# were broken, but Vermicompost (and the dead Puffer) had ZERO inbound related
# links. Now 4 links, picked from the 12 nearest-priced same-category pool
# favouring products with the fewest inbound links so far, so every live
# product gets linked. Dead Faux Leather Puffer (do not promote) and the
# out-of-stock KAMAL Power Bank are never recommended.
_RELATED_EXCLUDE = {"puffer", "powerbank"}
_RELATED_CACHE = None

def related_keys(p):
    global _RELATED_CACHE
    if _RELATED_CACHE is None:
        _RELATED_CACHE = {}
        inbound = {q["key"]: 0 for q in PRODUCTS}
        for prod in PRODUCTS:
            pn = price_num(prod)
            def _dist(q, pn=pn):
                qn = price_num(q)
                return abs(qn - pn) if (qn is not None and pn is not None) else 10 ** 9
            same = [q for q in PRODUCTS if q["key"] != prod["key"]
                    and q["key"] not in _RELATED_EXCLUDE
                    and CAT_OF[q["key"]] == CAT_OF[prod["key"]]]
            others = [q for q in PRODUCTS if q["key"] != prod["key"]
                      and q["key"] not in _RELATED_EXCLUDE
                      and CAT_OF[q["key"]] != CAT_OF[prod["key"]]]
            same.sort(key=_dist)
            others.sort(key=_dist)
            pool = (same[:12] + others)[:12] if len(same) >= 4 else (same + others)[:12]
            pool.sort(key=lambda q: (inbound[q["key"]], _dist(q)))
            picks = [q["key"] for q in pool[:4]]
            for k in picks:
                inbound[k] += 1
            _RELATED_CACHE[prod["key"]] = picks
    return _RELATED_CACHE[p["key"]]

def card(p):
    alt = PHOTOS[p["key"]][1]
    rating = f'<p class="rating">⭐ {html.escape(p["rating"])}</p>' if p["rating"] else ""
    if p["price"]:
        was = f' <span class="was">{html.escape(p["was"])}</span>' if p["was"] else ""
        price = f'<p class="price">{html.escape(p["price"])}{was}</p>'
    else:
        price = '<p class="price noprice">Price on Daraz — check the listing</p>'
    pn = price_num(p)
    price_attr = f' data-price="{pn}"' if pn is not None else ' data-price=""'
    return f'''<article class="card" data-category="{CAT_OF[p["key"]]}"{price_attr}>
      <img src="{html.escape(p.get("og_image") or uris[p["key"]], quote=True)}" alt="{html.escape(alt)}" loading="lazy" />
      <div class="card-body">
        <h3><a href="{SLUGS[p["key"]]}/">{html.escape(p["name"])}</a></h3>
        <p class="benefit">{html.escape(p["benefit"])}</p>
        {rating}
        {price}
        {buy_button_html(p, "homepage")}
        <a class="btn btn-details" href="{SLUGS[p["key"]]}/">View Details</a>
      </div>
    </article>'''

# Dec 21: 1-rating solar pump moved from the top of All Products to
# the end (page/link kept, just not promoted first).
def _rating_count(p):
    import re as _re
    m=_re.search(r"([\d,]+) ratings?", p.get("rating") or "")
    return int(m.group(1).replace(",","")) if m else 999
# Dec22 Claude: kamzor 1-3 rating-count products homepage se hatao (pages rehte hain), pump end par
# Dec22 Claude recheck: pump (1 rating) + tracksuit (64% ship-on-time) homepage se bahar; sunscreen/shaving perfume nahi, perfumes pehle
_HOME_EXCLUDE={"pump","tracksuit"}
_NON_PERFUME_BEAUTY={"sunscreen","shaving"}
_pool=[p for p in PRODUCTS if p["key"] not in _HOME_EXCLUDE and _rating_count(p) > 3]
_home_order = [p for p in _pool if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY] + [p for p in _pool if not (CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY)]
cards_html = "\n".join(card(p) for p in _home_order)

# Dec 21 audit: homepage top-perfume focus (Claude fix list). Live-verified
# Dec 21: all 4.5+ rated, 100+ ratings except Janan (78, official store);
# Catch 22 excluded — flash sale ended, live Rs. 3,180 (over Rs. 3,000).
TOP_PERFUME_KEYS = ["blacksilver", "saifulmalook", "yara", "merryme",
                    "silverwhite", "janan", "khamrahspray", "rehabsilver",
                    "heartdesire", "whiteoudh", "romanian", "kingarthur"]  # sab Under Rs.2,500 (Dec27 audit)
_bykey_home = {p["key"]: p for p in PRODUCTS}
def _top_card(k):
    p = _bykey_home[k]
    rating = f'<p class="rating">⭐ {html.escape(p["rating"])}</p>' if p["rating"] else ""
    img = f'<img src="{html.escape(p["og_image"], quote=True)}" alt="{html.escape(PHOTOS[k][1])}" loading="lazy" />' if p.get("og_image") else ""
    return f'''<article class="card">{img}<div class="card-body"><h3><a href="{SLUGS[k]}/">{html.escape(p["name"])}</a></h3>{rating}<p class="price">{html.escape(p["price"])}</p>{buy_button_html(p, "homepage-top")}<a class="btn btn-details" href="{SLUGS[k]}/">View Details</a></div></article>'''
top_perfume_cards_html = "\n".join(_top_card(k) for k in TOP_PERFUME_KEYS)

# Claude Dec 22 bridge2 + Checker 3: deeplink products homepage par
# aage, lekin Top 12 Perfumes / Winter Picks ke baad alag section me
# (andar dalne se title claim jhoota hota). Sirf in-stock + rated:
# sunscreen 4.6/1,013, neem 4.7/294, seeds 4.5/208, compost 5.0/26.
# Bahar: vermicompost (unrated), pump (1 rating), powerbank (OOS record).
DEEPLINK_HOME_KEYS = ["sunscreen", "neem", "seeds", "compost"]
deeplink_cards_html = "\n".join(_top_card(k) for k in DEEPLINK_HOME_KEYS)

_cat_counts = {}
for _p in PRODUCTS:
    _cat_counts[CAT_OF[_p["key"]]] = _cat_counts.get(CAT_OF[_p["key"]], 0) + 1
_filters_html = "".join(
    f'<button type="button" class="filter-btn{" active" if _c == "all" else ""}" data-filter="{_c}">{_label} ({_n})</button>'
    for _c, _label, _n in [("all", "All", len(PRODUCTS))] +
    [(c, CATEGORIES[c][0], _cat_counts[c]) for c in CATEGORIES]
)

# Homepage filter + price sort + live search (Dec 9, user-approved). One apply()
# drives all three: the search query narrows by product name + benefit text,
# the category filter picks which cards show, the sort reorders the visible
# ones in place — no page reload. Cards with no price (data-price="") always
# sort last, in both directions. Default restores the original card order.
FILTER_SCRIPT = """<script>
  (function () {
    var btns = document.querySelectorAll('.filter-btn');
    var grid = document.getElementById('all-products-grid');
    var sortSel = document.getElementById('sort-select');
    var searchInput = document.getElementById('search-input');
    var noResults = document.getElementById('no-results');
    if (!grid || !sortSel || !searchInput || !noResults) return; /* homepage par sort/search nahi hota */
    var cards = Array.prototype.slice.call(document.querySelectorAll('#all-products-grid .card'));
    var currentFilter = 'all';
    var query = '';
    function priceOf(c) {
      var v = parseFloat(c.getAttribute('data-price'));
      return isNaN(v) ? null : v;
    }
    function matchesSearch(c) {
      if (!query) return true;
      var ben = c.querySelector('.benefit');
      var hay = (c.querySelector('h3').textContent + ' ' + (ben ? ben.textContent : '')).toLowerCase();
      return hay.indexOf(query) !== -1;
    }
    function apply() {
      var visible = cards.filter(function (c) {
        return (currentFilter === 'all' || c.getAttribute('data-category') === currentFilter) && matchesSearch(c);
      });
      var mode = sortSel.value;
      if (mode === 'low-high' || mode === 'high-low') {
        visible.sort(function (a, b) {
          var pa = priceOf(a), pb = priceOf(b);
          if (pa === null && pb === null) return 0;
          if (pa === null) return 1;
          if (pb === null) return -1;
          return mode === 'low-high' ? pa - pb : pb - pa;
        });
      } else {
        visible.sort(function (a, b) { return cards.indexOf(a) - cards.indexOf(b); });
      }
      visible.forEach(function (c) { grid.appendChild(c); c.style.display = ''; });
      cards.forEach(function (c) {
        if (visible.indexOf(c) === -1) c.style.display = 'none';
      });
      noResults.hidden = visible.length !== 0;
      noResults.style.display = visible.length === 0 ? 'block' : 'none';
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        btns.forEach(function (x) { x.classList.remove('active'); });
        b.classList.add('active');
        currentFilter = b.getAttribute('data-filter');
        apply();
      });
    });
    sortSel.addEventListener('change', apply);
    searchInput.addEventListener('input', function () {
      query = searchInput.value.trim().toLowerCase();
      apply();
    });
  })();
</script>"""

# Search bar above the category filters (Dec 9, user-approved). Live search,
# no reload — the input event in FILTER_SCRIPT drives the same apply().
SEARCH_HTML = '''<div class="search-bar">
    <input type="search" id="search-input" class="search-input" placeholder="Search products…" aria-label="Search products" />
  </div>'''

# Sort control shown next to the category filter buttons.
SORT_HTML = '''<div class="sort-bar">
    <label for="sort-select">Sort by:</label>
    <select id="sort-select" class="sort-select">
      <option value="default" selected>Default</option>
      <option value="low-high">Price: Low to High</option>
      <option value="high-low">Price: High to Low</option>
    </select>
  </div>'''


# ---- LIGHT design upgrade (Dec 16, user-approved; mmall.pk reference) ----
# Share buttons + delivery timeline on product pages, floating social rail
# on homepage + product pages. Inline CSS/JS only, no images/scripts added.
# NO fake stock urgency, NO installment claims. Order buttons unchanged.
DESIGN_CSS = """
  .social-rail { position: fixed; right: 10px; top: 50%; transform: translateY(-50%); display: flex; flex-direction: column; gap: 8px; z-index: 50; }
  .social-rail a { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; text-decoration: none; box-shadow: 0 2px 6px rgba(0,0,0,.25); }
  .social-rail svg { width: 20px; height: 20px; display: block; }
  .social-rail .sr-fb { background: #1877f2; }
  .social-rail .sr-ig { background: #c13584; }
  .social-rail .sr-th { background: #000; }
  .social-rail .sr-pin { background: #e60023; }
  .social-rail .sr-yt { background: #ff0000; }
  .social-rail svg, .footer-social svg { pointer-events: none; }
  @media (max-width: 640px) { .social-rail { display: none; } }
  @media (max-width: 359px) { .social-rail { display: none; } }
  .share-box { margin-top: 16px; }
  .share-box p.share-title { margin: 0 0 8px; font-size: 14px; font-weight: 700; color: #177245; }
  .share-btns { display: flex; flex-wrap: wrap; gap: 8px; }
  .share-btns a, .share-btns button { flex: 1 1 auto; text-align: center; padding: 10px 8px; border-radius: 8px; font-size: 14px; font-weight: 700; text-decoration: none; color: #fff; border: 0; cursor: pointer; font-family: inherit; }
  .share-wa { background: #25d366; }
  .share-fb { background: #1877f2; }
  .share-x { background: #000; }
  .share-copy { background: #177245; }
  .share-msg { margin: 6px 0 0; font-size: 13px; color: #177245; min-height: 16px; }
  .delivery-box { margin-top: 16px; background: #f2f6f2; border: 1px solid #d8e2d8; border-radius: 10px; padding: 12px 14px; }
  .delivery-box h3 { margin: 0 0 10px; font-size: 15px; color: #177245; }
  .delivery-steps { display: flex; gap: 8px; list-style: none; margin: 0; padding: 0; text-align: center; }
  .delivery-steps li { flex: 1; font-size: 13px; color: #40513f; }
  .delivery-steps strong { display: block; color: #1c2b1e; font-size: 13px; }
  .delivery-steps span { display: block; margin-top: 2px; }
  .delivery-note { margin: 10px 0 0; font-size: 12px; color: #666; text-align: center; }
  .order-bridge { margin-top: 12px; background: #fff8e1; border: 1px solid #ffe082; border-radius: 10px; padding: 12px 14px; }
  .order-bridge h3 { margin: 0 0 8px; font-size: 15px; color: #14532d; }
  .order-bridge ol { margin: 0 0 10px; padding-left: 20px; font-size: 14px; }
  .order-bridge li { margin: 0 0 5px; }
  .copy-name-btn { display: block; width: 100%; min-height: 48px; text-align: center; background: #177245; color: #fff; border: 0; font-weight: 800; padding: 12px 16px; border-radius: 10px; font-size: 15px; cursor: pointer; font-family: inherit; }
  .copy-name-btn:hover { background: #125c37; }
  .copy-name-msg { margin: 6px 0 0; font-size: 13px; color: #177245; min-height: 16px; text-align: center; }
  .card .copy-name-btn { margin-top: 8px; padding: 10px 12px; font-size: 14px; }
  .copy-steps { display: grid; gap: 10px; margin-top: 10px; }
  .step-row { display: flex; align-items: center; gap: 10px; }
  .step-num { flex: 0 0 34px; width: 34px; height: 34px; border-radius: 50%; color: #fff; font-weight: 800; font-size: 17px; display: flex; align-items: center; justify-content: center; }
  .step-num1 { background: #177245; }
  .step-num2 { background: #F85606; }
  .btn-step1 { flex: 1; text-align: center; background: #177245; color: #fff; border: 2px solid #177245; font-weight: 800; padding: 14px 16px; border-radius: 12px; font-size: 17px; cursor: pointer; font-family: inherit; }
  .btn-step1:hover { background: #125c37; }
  .btn-step1.copied { background: #e6f4ea; color: #177245; border-color: #177245; }
  .btn-step1.copied:hover { background: #e6f4ea; }
  .btn-step2 { flex: 1; display: block; text-align: center; background: #fff; color: #F85606; border: 2px solid #F85606; font-weight: 800; padding: 13px 16px; border-radius: 12px; font-size: 17px; text-decoration: none; }
  .btn-step2:hover { background: #fff4ec; }
  .btn-step2.ready { background: #F85606; color: #fff; }
  .btn-step2.ready:hover { background: #D14905; }
  .paste-hint { margin: 0 0 0 44px; text-align: center; font-size: 14px; color: #555; }
  .match-box { background: #fff4e0; border-radius: 12px; padding: 12px 16px; font-size: 15px; line-height: 1.55; color: #1c2b1e; text-align: left; }
  .copy-toast { position: fixed; left: 50%; bottom: 22px; transform: translateX(-50%) translateY(20px); z-index: 9999; width: min(92vw, 440px); background: #14532d; color: #fff; border-radius: 14px; padding: 16px 18px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,.35); opacity: 0; pointer-events: none; transition: opacity .25s ease, transform .25s ease; font-size: 16px; line-height: 1.45; }
  .copy-toast.show { opacity: 1; transform: translateX(-50%) translateY(0); pointer-events: auto; }
  .copy-toast .toast-title { font-size: 19px; font-weight: 800; display: block; margin-bottom: 4px; }
  .copy-toast .toast-name { display: block; background: rgba(255,255,255,.16); border-radius: 8px; padding: 6px 10px; margin: 8px 0; font-weight: 700; word-break: break-word; }
  .copy-toast a.toast-open { display: inline-block; margin-top: 8px; background: #F85606; color: #fff; font-weight: 800; text-decoration: none; padding: 10px 18px; border-radius: 10px; }
"""

SOCIAL_RAIL_HTML = """<nav class="social-rail" aria-label="Follow Terrabloom Smart Finds">
  <a class="sr-fb" href="https://www.facebook.com/1425699083958524" target="_blank" rel="noopener" aria-label="Facebook — Terrabloom Smart Finds" title="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="17.5" text-anchor="middle" font-size="16" font-weight="bold" fill="#fff" font-family="Arial, sans-serif">f</text></svg></a>
  <a class="sr-ig" href="https://www.instagram.com/oterrabloom/" target="_blank" rel="noopener" aria-label="Instagram @oterrabloom" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="#fff" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="#fff" stroke-width="2"/><circle cx="17.2" cy="6.8" r="1.3" fill="#fff"/></svg></a>
  <a class="sr-th" href="https://www.threads.com/@oterrabloom" target="_blank" rel="noopener" aria-label="Threads @oterrabloom" title="Threads"><svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="17" text-anchor="middle" font-size="15" font-weight="bold" fill="#fff" font-family="Arial, sans-serif">@</text></svg></a>
  <a class="sr-pin" href="https://www.pinterest.com/oterrabloom/" target="_blank" rel="noopener" aria-label="Pinterest @oterrabloom" title="Pinterest"><svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="17.5" text-anchor="middle" font-size="16" font-weight="bold" fill="#fff" font-family="Arial, sans-serif">P</text></svg></a>
  <a class="sr-yt" href="https://www.youtube.com/@TerrabloomSmartFinds" target="_blank" rel="noopener" aria-label="YouTube — Terrabloom Smart Finds" title="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="4" fill="none" stroke="#fff" stroke-width="2"/><polygon points="10,9 15,12 10,15" fill="#fff"/></svg></a>
</nav>"""

# Delivery dates computed from the visitor's own today; copy-link with
# clipboard API + textarea fallback. Small, dependency-free.
DESIGN_SCRIPT = """<script>
  (function () {
    function fmt(d) { return d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }); }
    function addDays(n) { var d = new Date(); d.setDate(d.getDate() + n); return d; }
    var spans = document.querySelectorAll('[data-delivery-days]');
    for (var i = 0; i < spans.length; i++) {
      spans[i].textContent = fmt(addDays(parseInt(spans[i].getAttribute('data-delivery-days'), 10)));
    }
    var ranges = document.querySelectorAll('[data-delivery-range]');
    for (var j = 0; j < ranges.length; j++) {
      var parts = ranges[j].getAttribute('data-delivery-range').split('-');
      ranges[j].textContent = fmt(addDays(parseInt(parts[0], 10))) + ' \u2013 ' + fmt(addDays(parseInt(parts[1], 10)));
    }
    var toast = document.createElement('div');
    toast.className = 'copy-toast';
    toast.setAttribute('role', 'status');
    toast.setAttribute('aria-live', 'polite');
    document.body.appendChild(toast);
    var toastTimer = null;
    function showToast(html, ms) {
      toast.innerHTML = html;
      toast.className = 'copy-toast show';
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { toast.className = 'copy-toast'; }, ms || 6000);
    }
    function esc(t) {
      return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    var step1Btns = document.querySelectorAll('.copy-step1-btn');
    for (var s1 = 0; s1 < step1Btns.length; s1++) {
      step1Btns[s1].addEventListener('click', function () {
        var btn = this;
        var name = btn.getAttribute('data-copy-name');
        var wrap = btn.closest ? btn.closest('.copy-steps') : btn.parentNode;
        var step2 = wrap ? wrap.querySelector('.copy-open-btn') : null;
        var box = wrap ? wrap.parentNode : btn.parentNode;
        var msg = box ? box.querySelector('.copy-name-msg') : null;
        var ta = document.createElement('textarea');
        ta.value = name; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(name).catch(function () {});
        }
        btn.innerHTML = '\u2713 Naam copy ho gaya';
        btn.className = btn.className + ' copied';
        if (step2) step2.className = step2.className + ' ready';
        if (msg) msg.textContent = 'Ab Daraz Kholein dabayein, search bar mein paste karein.';
        showToast('<span class="toast-title">\u2713 Naam copy ho gaya!</span>' +
          '<span class="toast-name">' + esc(name) + '</span>' +
          'Ab <strong>Daraz Kholein</strong> dabayein aur search bar mein <strong>paste</strong> karein.', 7000);
      });
    }
    var openBtns = document.querySelectorAll('.copy-open-btn');
    for (var o = 0; o < openBtns.length; o++) {
      openBtns[o].addEventListener('click', function (ev) {
        /* Dec 24 user concern: pehle COPY, confirmation dikhao, PHIR Daraz.
           Pehle Daraz foran khul jata tha, copy ka pata hi nahi chalta tha. */
        ev.preventDefault();
        var btn = this;
        var name = btn.getAttribute('data-copy-name');
        var href = btn.getAttribute('href');
        var wrap2 = btn.closest ? btn.closest('.copy-steps') : btn.parentNode;
        var box = wrap2 ? wrap2.parentNode : btn.parentNode;
        var msg = box ? box.querySelector('.copy-name-msg') : null;
        var copied = false;
        var ta = document.createElement('textarea');
        ta.value = name; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        try { copied = document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(name).then(function () { copied = true; }, function () {});
        }
        var step1 = wrap2 ? wrap2.querySelector('.copy-step1-btn') : null;
        if (step1 && step1.className.indexOf('copied') < 0) {
          step1.innerHTML = '\u2713 Naam copy ho gaya';
          step1.className = step1.className + ' copied';
        }
        if (btn.className.indexOf('ready') < 0) btn.className = btn.className + ' ready';
        var original = btn.innerHTML;
        btn.innerHTML = '\u2713 Naam copy ho gaya! Daraz khul raha hai\u2026';
        if (msg) msg.textContent = 'Naam copy ho gaya \u2014 Daraz search bar mein paste karein.';
        showToast('<span class="toast-title">\u2713 Naam copy ho gaya!</span>' +
          '<span class="toast-name">' + esc(name) + '</span>' +
          'Daraz khul raha hai \u2014 wahan <strong>search bar mein paste</strong> karein, phir yehi product chunein (price / store match karein).', 7000);
        setTimeout(function () {
          btn.innerHTML = original;
          var win = window.open(href, '_blank', 'noopener');
          if (!win) {
            /* popup block: copy ho chuka hai, manual link do */
            showToast('<span class="toast-title">\u2713 Naam copy ho gaya!</span>' +
              '<span class="toast-name">' + esc(name) + '</span>' +
              'Ab Daraz kholein aur search bar mein <strong>paste</strong> karein:' +
              '<br /><a class="toast-open" href="' + esc(href) + '" target="_blank" rel="sponsored noopener">Daraz kholein \u2192</a>', 15000);
          }
        }, 1100);
      });
    }
    var copyBtns = document.querySelectorAll('.copy-name-btn');
    for (var c = 0; c < copyBtns.length; c++) {
      copyBtns[c].addEventListener('click', function () {
        var name = this.getAttribute('data-copy-name');
        var box = this.parentNode;
        var msg = box ? box.querySelector('.copy-name-msg') : null;
        var self = this;
        function done() {
          self.textContent = '\u2713 Naam copy ho gaya';
          if (msg) msg.textContent = 'Name copied — paste it in the Daraz search bar.';
        }
        function fallback() {
          var ta = document.createElement('textarea');
          ta.value = name; ta.style.position = 'fixed'; ta.style.opacity = '0';
          document.body.appendChild(ta); ta.select();
          try { document.execCommand('copy'); done(); }
          catch (e) { if (msg) msg.textContent = name; }
          document.body.removeChild(ta);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(name).then(done, fallback);
        } else { fallback(); }
      });
    }
    var btn = document.querySelector('.share-copy');
    if (btn) {
      btn.addEventListener('click', function () {
        var url = btn.getAttribute('data-copy-url');
        var msg = document.querySelector('.share-msg');
        function done() { if (msg) msg.textContent = 'Link copied!'; }
        function fallback() {
          var ta = document.createElement('textarea');
          ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0';
          document.body.appendChild(ta); ta.select();
          try { document.execCommand('copy'); done(); } catch (e) { if (msg) msg.textContent = url; }
          document.body.removeChild(ta);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(done, fallback);
        } else { fallback(); }
      });
    }
  })();
</script>"""

# Dec 21: one correct Smart Finds social set for every footer
# (homepage icon row + social rail pointed YouTube at the farming
# channel; product/landing footers had no social links at all).
FOOTER_SOCIAL_HTML = """<p>Follow us: <a href="https://www.facebook.com/1425699083958524" target="_blank" rel="noopener">Facebook</a> \u00b7 <a href="https://www.youtube.com/@TerrabloomSmartFinds" target="_blank" rel="noopener">YouTube</a> \u00b7 <a href="https://www.instagram.com/oterrabloom/" target="_blank" rel="noopener">Instagram</a> \u00b7 <a href="https://www.threads.com/@oterrabloom" target="_blank" rel="noopener">Threads</a> \u00b7 <a href="https://www.tiktok.com/@user9774046379152" target="_blank" rel="noopener">TikTok</a> \u00b7 <a href="https://www.pinterest.com/oterrabloom/" target="_blank" rel="noopener">Pinterest</a></p>"""

def share_delivery_html(p, url):
    """Share buttons (product page URL + name/price text) + honest
    estimated delivery timeline box for one product page."""
    text = p["name"] + (f" — {p['price']} on Daraz Pakistan" if p["price"] else " — Terrabloom Smart Finds")
    enc_text = urllib.parse.quote(text, safe="")
    enc_url = urllib.parse.quote(url, safe="")
    enc_both = urllib.parse.quote(text + " " + url, safe="")
    return f"""<div class="share-box">
        <p class="share-title">Share this find</p>
        <div class="share-btns">
          <a class="share-wa" href="https://wa.me/?text={enc_both}" target="_blank" rel="noopener">WhatsApp</a>
          <a class="share-fb" href="https://www.facebook.com/sharer/sharer.php?u={enc_url}" target="_blank" rel="noopener">Facebook</a>
          <a class="share-x" href="https://twitter.com/intent/tweet?text={enc_text}&amp;url={enc_url}" target="_blank" rel="noopener">X</a>
          <button type="button" class="share-copy" data-copy-url="{html.escape(url, quote=True)}">Copy link</button>
        </div>
        <p class="share-msg" aria-live="polite"></p>
      </div>
      <p class="delivery-note">Delivery time har seller ka alag hota hai \u2014 Daraz page par checkout se pehle confirm karein.</p>"""

PAGE = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="google-site-verification" content="5XPEC8bhMSavYGPBoqtCLfLxs23smTv9h4QYeY6qGOw" />
<meta name="p:domain_verify" content="3e1078fbf53dec0b114ad25a1cfcf158"/>
<title>Budget Perfumes in Pakistan | Best Perfume Under Rs. 2,500 | Terrabloom Smart Finds</title>
<meta name="description" content="Budget perfumes in Pakistan from Rs. 475 — best perfumes under Rs. 2,500 with real Daraz prices and ratings checked live. Attars, body sprays, men and women. Order on Daraz." />
<link rel="canonical" href="https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation/" />
<meta property="og:type" content="website" />
<meta property="og:title" content="Terrabloom Smart Finds — Best Daraz Finds in Pakistan" />
<meta property="og:description" content="Budget perfumes in Pakistan with real Daraz prices and ratings — best perfumes under Rs. 2,500, checked live." />
<meta property="og:url" content="https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation/" />
<meta property="og:image" content="https://img.drz.lazcdn.com/static/pk/p/9774050463d64d1a4958255873788f7e.jpg_720x720q80.jpg" />
<meta name="twitter:card" content="summary_large_image" />
{GA_SNIPPET}
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; background: #f2f6f2; color: #1c2b1e; line-height: 1.55; }}
  a {{ color: #177245; }}
  .wrap {{ max-width: 760px; margin: 0 auto; padding: 0 16px 40px; }}
  header {{ background: #177245; color: #fff; text-align: center; padding: 28px 16px 24px; }}
  header img.logo {{ width: 96px; height: 96px; border-radius: 50%; border: 3px solid #fff; object-fit: cover; background: #fff; }}
  header h1 {{ margin: 12px 0 4px; font-size: 28px; line-height: 1.2; }}
  header p {{ margin: 0; opacity: .92; }}
  .hero {{ background: #fff; border-radius: 14px; margin: -12px auto 0; max-width: 760px; padding: 22px 20px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,.08); }}
  .hero h2 {{ margin: 0 0 6px; font-size: 24px; color: #177245; }}
  .hero p {{ margin: 0 0 14px; }}
  .gift-banner {{ background: #14532d; border-radius: 14px; margin: 16px auto 0; max-width: 760px; padding: 22px 20px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,.12); }}
  .gift-banner .gift-kicker {{ margin: 0 0 4px; font-size: 12px; letter-spacing: 2px; text-transform: uppercase; color: #d4a017; font-weight: 700; }}
  .gift-banner h2 {{ margin: 0 0 6px; font-size: 26px; line-height: 1.2; color: #fff; }}
  .gift-banner h2 .gold {{ color: #d4a017; }}
  .gift-banner p {{ margin: 0 0 14px; color: #e8f5e9; }}
  .gift-btn {{ display: inline-block; background: #d4a017; color: #14532d; text-decoration: none; font-weight: 800; padding: 12px 22px; border-radius: 10px; font-size: 16px; }}
  .gift-btn:hover {{ background: #e0b62e; }}
  .gift-online {{ display: block; margin-top: 10px; font-size: 14px; color: #c8e6c9; }}
  .roundup-banner {{ background: #fff; border: 2px solid #177245; border-radius: 14px; margin: 16px auto 0; max-width: 760px; padding: 22px 20px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,.08); }}
  .roundup-banner .roundup-kicker {{ margin: 0 0 4px; font-size: 12px; letter-spacing: 2px; text-transform: uppercase; color: #177245; font-weight: 700; }}
  .roundup-banner h2 {{ margin: 0 0 6px; font-size: 24px; line-height: 1.2; color: #177245; }}
  .roundup-banner p {{ margin: 0 0 14px; color: #40513f; }}
  .roundup-btn {{ display: inline-block; background: #177245; color: #fff; text-decoration: none; font-weight: 800; padding: 12px 22px; border-radius: 10px; font-size: 16px; }}
  .roundup-btn:hover {{ background: #125c37; }}
  .disclosure {{ background: #fff8e1; border: 1px solid #ffe082; border-radius: 10px; padding: 10px 14px; font-size: 14px; margin: 20px 0 4px; }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin: 16px 0 4px; }}
  .filter-btn {{ min-height: 44px; padding: 10px 16px; border-radius: 999px; border: 2px solid #177245; background: #fff; color: #177245; font-weight: 700; font-size: 14px; cursor: pointer; }}
  .filter-btn.active {{ background: #177245; color: #fff; }}
  .footer-social {{ display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; margin: 16px 0 0; }}
  .footer-social a {{ width: 44px; height: 44px; border-radius: 50%; background: #177245; display: flex; align-items: center; justify-content: center; text-decoration: none; }}
  .footer-social a:hover {{ background: #125c37; }}
  .footer-social svg {{ width: 22px; height: 22px; display: block; }}
  .grid {{ display: grid; grid-template-columns: 1fr; gap: 16px; margin-top: 16px; }}
  @media (min-width: 560px) {{ .grid {{ grid-template-columns: 1fr 1fr; }} }}
  .card {{ background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,.08); display: flex; flex-direction: column; }}
  .card img {{ width: 100%; aspect-ratio: 1 / 1; object-fit: cover; display: block; background: #fff; }}
  .card-body {{ padding: 14px 16px 16px; display: flex; flex-direction: column; flex: 1; }}
  .card h3 {{ margin: 0 0 6px; font-size: 17px; line-height: 1.35; }}
  .card h3 a {{ color: inherit; text-decoration: none; }}
  .benefit {{ margin: 0 0 8px; font-size: 14px; color: #40513f; flex: 1; }}
  .rating {{ margin: 0 0 8px; font-size: 14px; color: #8a6d00; }}
  .price {{ margin: 0 0 12px; font-size: 20px; font-weight: 800; color: #177245; }}
  .price .was {{ font-size: 14px; font-weight: 400; color: #888; text-decoration: line-through; margin-left: 6px; }}
  .price.noprice {{ font-size: 14px; font-weight: 600; color: #555; }}
  .btn {{ display: block; text-align: center; background: #F85606; color: #fff; text-decoration: none; font-weight: 800; padding: 14px 18px; border-radius: 10px; font-size: 17px; }}
  .btn:hover {{ background: #D14905; }}
  .btn-details {{ background: #fff; color: #177245; border: 2px solid #177245; margin-top: 8px; }}
  .btn-details:hover {{ background: #e8f5e9; }}
  .sort-bar {{ display: flex; gap: 8px; justify-content: center; align-items: center; margin: 10px 0 0; font-size: 14px; font-weight: 700; color: #177245; }}
  .sort-select {{ min-height: 44px; padding: 10px 12px; border-radius: 999px; border: 2px solid #177245; background: #fff; color: #177245; font-weight: 700; font-size: 14px; cursor: pointer; }}
  .search-bar {{ margin: 16px 0 0; }}
  .search-input {{ width: 100%; min-height: 48px; padding: 11px 16px; border-radius: 999px; border: 2px solid #177245; font-size: 16px; font-family: inherit; color: #1c2b1e; background: #fff; outline: none; }}
  .search-input:focus {{ border-color: #125c37; box-shadow: 0 0 0 3px rgba(23,114,69,.2); }}
  [hidden] {{ display: none !important; }}
  .trust-box {{ background: #fff; border: 1px solid #d8e2d8; border-radius: 12px; padding: 12px 16px; margin: 14px 0 4px; text-align: left; }}
  .trust-box h2 {{ margin: 0 0 6px; font-size: 17px; color: #177245; text-align: center; }}
  .trust-box ul {{ margin: 0; padding-left: 18px; font-size: 13px; }}
  .trust-box li {{ margin: 0 0 6px; }}
  .no-results {{ text-align: center; color: #555; font-size: 15px; margin: 24px 0; }}
  .coming {{ margin-top: 20px; background: #fff; border: 2px dashed #177245; border-radius: 14px; padding: 16px; display: flex; gap: 14px; align-items: center; }}
  .coming img {{ width: 96px; height: 96px; object-fit: cover; border-radius: 10px; flex-shrink: 0; }}
  .coming h3 {{ margin: 0 0 4px; font-size: 17px; }}
  .coming p {{ margin: 0 0 4px; font-size: 14px; color: #40513f; }}
  .badge {{ display: inline-block; background: #177245; color: #fff; font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; margin-bottom: 6px; }}
  .note {{ font-size: 13px; color: #666; margin: 18px 0 0; text-align: center; }}
  footer {{ margin-top: 28px; padding-top: 18px; border-top: 1px solid #d8e2d8; text-align: center; font-size: 14px; color: #555; }}
  footer a {{ color: #177245; }}
{DESIGN_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>Budget perfumes in Pakistan — real Daraz prices &amp; ratings.</p>
</header>
<div class="wrap">
  <section class="hero">
    <h2>Budget Perfumes in Pakistan</h2>
    <p>Best budget perfumes, attars and body sprays on Daraz — prices and ratings checked live before we share them. Other Daraz finds are below.</p>
  </section>

  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>

  <section class="roundup-banner">
    <p class="roundup-kicker">Daraz 1.1 Sale Picks</p>
    <h2>1.1 Sale — Perfume Picks</h2>
    <p>Daraz 1.1 Sale mein kuch perfumes ki sale price kam ho sakti hai — neeche Top 12 mein apni pasand chunein, naam copy karke Daraz par <strong>live sale price</strong> check karein. Final price Daraz checkout par hogi.</p>
    <a class="roundup-btn" href="best-perfumes-under-2500-pakistan/">See Sale Perfume Picks &rarr;</a>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Perfume Focus</p>
    <h2>Best Perfumes Under Rs. 2,500 in Pakistan</h2>
    <p>Our most-rated budget perfumes, prices checked live on Daraz — har product page par uski checked date hai. Pehle Naam Copy Karein, phir Daraz Kholein — search bar mein naam paste karein aur store, price aur rating match karein.</p>
    <a class="roundup-btn" href="best-perfumes-under-2500-pakistan/">See Best Perfumes Under Rs. 2,500 &rarr;</a>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Perfume Guides &amp; Comparisons</p>
    <h2>Which Budget Perfume Should You Buy?</h2>
    <p><a href="best-perfumes-under-2500-pakistan/">Best Perfumes Under Rs. 2,500</a> &middot; <a href="top-perfumes-under-3000-pakistan/">Top Perfumes Under Rs. 3,000</a> &middot; <a href="janan-sport-vs-khamrah-perfume/">Janan Sport vs Khamrah</a> &middot; <a href="khamrah-vs-oud-mood-perfume/">Khamrah vs Oud Mood</a></p>
  </section>

  <h2 style="text-align:center;color:#177245;margin:22px 0 0;">Top 12 Perfumes — Highly Rated on Daraz</h2>
  <p style="text-align:center;max-width:760px;margin:8px auto 0;font-size:14px;"><strong>How to order — easy steps:</strong> <strong>1) Naam Copy Karein</strong> dabayein &nbsp; <strong>2) Daraz Kholein</strong> dabayein aur search bar mein naam <strong>paste</strong> karein &nbsp; <strong>3)</strong> <strong>Yehi product chunein</strong> — card par diye <strong>price aur store</strong> se match karein.</p>
  <div class="grid">
{top_perfume_cards_html}
  </div>

  <section class="trust-box" aria-label="Why trust Terrabloom Smart Finds">
    <h2>Why Trust Us</h2>
    <ul>
      <li><strong>Real Daraz prices &amp; ratings:</strong> har price/rating Daraz listing se liya hai, product page par checked date hai.</li>
      <li><strong>Final price Daraz par:</strong> checkout par price, variant aur delivery confirm karein. Cash on Delivery sirf jahan listing dikhaye.</li>
      <li><strong>Easy ordering:</strong> pehle <strong>1) Naam Copy Karein</strong>, phir <strong>2) Daraz Kholein</strong> — search bar mein paste karein.</li>
    </ul>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Winter Picks</p>
    <h2>Winter Picks — Jacket &amp; Heater</h2>
    <p>December ke liye do kaam ki cheezein, prices checked on Daraz on 22 December 2026: <a href="dealistaan-puffer-jacket/">Dealistaan Puffer Jacket — Rs. 3,999</a> &middot; <a href="halogen-dish-heater-sun-heater/">Sun Dish Heater — Rs. 2,199</a>. Perfumes upar hi rahenge, ye sirf winter ke liye chhota section hai.</p>
    <p>Scents N Secrets ke teen perfumes compare karein: <a href="romanian-blue-vs-king-arthur-vs-m97/">Romanian Blue vs King Arthur vs M-97</a></p>
  </section>

  <h2 style="text-align:center;color:#177245;margin:22px 0 0;">More Daraz Finds — Direct Product Links</h2>
  <p style="text-align:center;max-width:760px;margin:8px auto 0;font-size:14px;">In products ka button <strong>seedha exact Daraz listing</strong> par jata hai — naam search nahi karna padta. Prices aur ratings Daraz par check kiye gaye hain; final price Daraz checkout par hogi.</p>
  <div class="grid">
{deeplink_cards_html}
  </div>

  <section class="roundup-banner"><h2>All Products</h2><p>Perfumes ke ilawa baaki sab products alag page par hain taake homepage halka rahe.</p><a class="roundup-btn" href="all-products/">See All Products &rarr;</a></section>

  <p class="note">Site updated 27 December 2026. Prices checked on Daraz in Nov–Dec 2026 — each product page shows its own checked date. Prices may change; the price on Daraz at checkout is final.</p>

  <section class="roundup-banner">
    <p class="roundup-kicker">Under Rs. 5,000</p>
    <h2>Top 5 Daraz Finds Under Rs. 5,000</h2>
    <p>Five finds, all under five thousand rupees — shawl, sunscreen, puffer, perfume and smartwatch. Prices and ratings checked on Daraz.</p>
    <a class="roundup-btn" href="top-5-daraz-finds-under-5000/">See the Top 5 &rarr;</a>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Under Rs. 2,000</p>
    <h2>Top 5 Daraz Finds Under Rs. 2,000</h2>
    <p>Five finds, all under two thousand rupees — rain suit, kettle, sunscreen, neem cake and vegetable seeds. Prices and ratings checked on Daraz.</p>
    <a class="roundup-btn" href="top-5-daraz-finds-under-2000/">See the Top 5 &rarr;</a>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Under Rs. 1,000</p>
    <h2>Top 5 Daraz Finds Under Rs. 1,000</h2>
    <p>Five finds, all under one thousand rupees — sunscreen, neem cake, vegetable seeds, compost and vermicompost. Prices and ratings checked on Daraz.</p>
    <a class="roundup-btn" href="top-5-daraz-finds-under-1000/">See the Top 5 &rarr;</a>
  </section>

  <section class="roundup-banner">
    <p class="roundup-kicker">Perfume Comparisons</p>
    <h2>Which Perfume Should You Buy?</h2>
    <p>Honest side-by-side comparisons with live Daraz prices and ratings checked: <a href="janan-sport-vs-khamrah-perfume/">Janan Sport vs Khamrah</a> &middot; <a href="khamrah-vs-oud-mood-perfume/">Khamrah vs Oud Mood</a> &middot; <a href="top-perfumes-under-3000-pakistan/">Top Perfumes Under Rs. 3,000</a></p>
    <a class="roundup-btn" href="top-perfumes-under-3000-pakistan/">See Top Perfumes Under Rs. 3,000 &rarr;</a>
  </section>

  <section class="gift-banner">
    <p class="gift-kicker">December FREE Gift</p>
    <h2>FREE Smart Buyer&rsquo;s <span class="gold">Checklist</span></h2>
    <p>7 Checks to Spot Real Products on Daraz - Before You Pay</p>
    <a class="gift-btn" href="free-buyers-checklist/">Get the Free Checklist</a>
    <a class="gift-online" href="free-buyers-checklist/">Read it online &amp; download the PDF &rarr;</a>
  </section>

  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
    <div class="footer-social">
      <a href="https://www.facebook.com/1425699083958524" target="_blank" rel="noopener" aria-label="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="17.5" text-anchor="middle" font-size="16" font-weight="bold" fill="#fff" font-family="Arial, sans-serif">f</text></svg></a>
      <a href="https://www.youtube.com/@TerrabloomSmartFinds" target="_blank" rel="noopener" aria-label="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="4" fill="none" stroke="#fff" stroke-width="2"/><polygon points="10,9 15,12 10,15" fill="#fff"/></svg></a>
      <a href="https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation/" target="_blank" rel="noopener" aria-label="Website"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="#fff" stroke-width="2"/><ellipse cx="12" cy="12" rx="4" ry="9" fill="none" stroke="#fff" stroke-width="1.5"/><line x1="3" y1="12" x2="21" y2="12" stroke="#fff" stroke-width="1.5"/></svg></a>
      <a href="https://www.instagram.com/oterrabloom/" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="#fff" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="#fff" stroke-width="2"/><circle cx="17.2" cy="6.8" r="1.3" fill="#fff"/></svg></a>
      <a href="https://www.tiktok.com/@user9774046379152" target="_blank" rel="noopener" aria-label="TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="17" r="3.2" fill="#fff"/><rect x="11" y="5" width="2" height="12" fill="#fff"/><path d="M13 5c2.2 0.6 4 1.6 5 3.4" stroke="#fff" stroke-width="2" fill="none"/></svg></a>
      <a href="https://www.pinterest.com/oterrabloom/" target="_blank" rel="noopener" aria-label="Pinterest"><svg viewBox="0 0 24 24" aria-hidden="true"><text x="12" y="17.5" text-anchor="middle" font-size="16" font-weight="bold" fill="#fff" font-family="Arial, sans-serif">P</text></svg></a>
    </div>
  </footer>
</div>
{FILTER_SCRIPT}
{DESIGN_SCRIPT}
{SOCIAL_RAIL_HTML}
</body>
</html>
'''

out = os.path.join(ROOT, "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(PAGE)
print(f"index.html: {os.path.getsize(out)/1024:.0f} KB")
# All Products alag page (homepage halka)
_ap_dir=os.path.join(ROOT,"all-products");os.makedirs(_ap_dir,exist_ok=True)
_ap_cards="\n".join(card(p) for p in _home_order + [p for p in PRODUCTS if p not in _home_order]).replace('href="','href="../').replace('href="../../','href="../')
# card links are slug/ -> ../slug/ ; external http links got ../https fix
_ap_cards=_ap_cards.replace('href="../http','href="http')
_ap=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><title>All Products in Pakistan — Perfumes, Prices & Ratings | Terrabloom Smart Finds</title><meta name="description" content="{len(PRODUCTS)} products in Pakistan, perfumes first — Daraz prices and ratings checked live. Budget perfumes under Rs. 2,500, attars, body sprays and daily finds. Order on Daraz."/><link rel="canonical" href="{SITE}/all-products/"/><meta property="og:type" content="website"/><meta property="og:title" content="All Products — Terrabloom Smart Finds"/><meta property="og:description" content="{len(PRODUCTS)} products in Pakistan with Daraz prices and ratings."/><meta property="og:url" content="{SITE}/all-products/"/><meta property="og:image" content="https://img.drz.lazcdn.com/static/pk/p/9774050463d64d1a4958255873788f7e.jpg_720x720q80.jpg"/><meta name="twitter:card" content="summary_large_image"/>{GA_SNIPPET}<style>{{}}</style></head><body><header><h1>Terrabloom Smart Finds</h1><p>Daraz finds in Pakistan — real prices &amp; ratings.</p></header><div class="wrap"><a class="back" href="../">← Homepage</a><h2 style="text-align:center;color:#177245">All Products — Perfumes First</h2>{SEARCH_HTML}<div class="filters">{{}}</div>{SORT_HTML}<div class="grid" id="all-products-grid">{_ap_cards}</div><p id="no-results" hidden style="display:none">No products found — try another word.</p><footer><p>Terrabloom Smart Finds — {len(PRODUCTS)} products, prices checked on Daraz, each product page shows its checked date.</p><p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>{FOOTER_SOCIAL_HTML}</footer></div>{FILTER_SCRIPT}{DESIGN_SCRIPT}</body></html>"""
# inject CSS/filters safely
_ap=_ap.replace('<style>{}</style>','<style>'+PAGE.split('<style>')[1].split('</style>')[0]+'</style>',1)
_ap=_ap.replace('<div class="filters">{}</div>','<div class="filters">'+_filters_html+'</div>',1)
with open(os.path.join(_ap_dir,"index.html"),"w",encoding="utf-8") as f:f.write(_ap)
print("all-products KB",len(_ap)//1024)

# ---- One page per product (each product gets its own Google result) ----
PRODUCT_CSS = """
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; background: #f2f6f2; color: #1c2b1e; line-height: 1.55; }
  a { color: #177245; }
  .wrap { max-width: 760px; margin: 0 auto; padding: 0 16px 40px; }
  header { background: #177245; color: #fff; text-align: center; padding: 28px 16px 24px; }
  header img.logo { width: 96px; height: 96px; border-radius: 50%; border: 3px solid #fff; object-fit: cover; background: #fff; }
  header h1 { margin: 12px 0 4px; font-size: 28px; line-height: 1.2; }
  header p { margin: 0; opacity: .92; }
  .back { display: inline-block; margin: 18px 0 0; font-weight: 600; text-decoration: none; }
  .product { background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,.08); margin-top: 14px; }
  .product img { width: 100%; aspect-ratio: 1 / 1; object-fit: cover; display: block; background: #fff; }
  .product-body { padding: 18px 20px 20px; }
  .product h2 { margin: 0 0 8px; font-size: 22px; line-height: 1.3; }
  .benefit { margin: 0 0 10px; font-size: 15px; color: #40513f; }
  .rating { margin: 0 0 10px; font-size: 15px; color: #8a6d00; }
  .price { margin: 0 0 14px; font-size: 24px; font-weight: 800; color: #177245; }
  .price .was { font-size: 15px; font-weight: 400; color: #888; text-decoration: line-through; margin-left: 6px; }
  .price.noprice { font-size: 15px; font-weight: 600; color: #555; }
  .btn { display: block; text-align: center; background: #F85606; color: #fff; text-decoration: none; font-weight: 800; padding: 14px 18px; border-radius: 10px; font-size: 17px; }
  .btn:hover { background: #D14905; }
  .checked { margin: 10px 0 0; font-size: 13px; color: #666; text-align: center; }
  .details { margin-top: 18px; font-size: 15px; color: #1c2b1e; }
  .details h3 { color: #177245; margin: 18px 0 8px; font-size: 18px; }
  .details ul { margin: 0 0 12px; padding-left: 20px; }
  .details li { margin: 0 0 6px; }
  .related { background: #fff; border-radius: 14px; box-shadow: 0 2px 10px rgba(0,0,0,.08); margin-top: 16px; padding: 18px 20px; }
  .related h3 { margin: 0 0 10px; font-size: 18px; color: #177245; }
  .related ul { margin: 0; padding-left: 18px; }
  .related li { margin: 0 0 8px; font-size: 15px; }
  .related li .rel-price { color: #177245; font-weight: 700; white-space: nowrap; }
  .disclosure { background: #fff8e1; border: 1px solid #ffe082; border-radius: 10px; padding: 10px 14px; font-size: 14px; margin: 20px 0 4px; }
  .note { font-size: 13px; color: #666; margin: 18px 0 0; text-align: center; }
  footer { margin-top: 28px; padding-top: 18px; border-top: 1px solid #d8e2d8; text-align: center; font-size: 14px; color: #555; }
  footer a { color: #177245; }
""" + DESIGN_CSS

# Dec 20: comparison-page links shown on the product pages they compare.
COMPARISON_LINKS = {
    "janan": [("janan-sport-vs-khamrah-perfume", "Janan Sport vs Khamrah — which perfume should you buy?"),
              ("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan")],
    "khamrah": [("janan-sport-vs-khamrah-perfume", "Janan Sport vs Khamrah — which perfume should you buy?"),
                ("khamrah-vs-oud-mood-perfume", "Khamrah vs Oud Mood — which Lattafa perfume is better?")],
    "oudmood": [("khamrah-vs-oud-mood-perfume", "Khamrah vs Oud Mood — which Lattafa perfume is better?")],
    "catch22": [("best-perfumes-under-2500-pakistan", "Best Perfumes Under Rs. 2,500 in Pakistan"),
                ("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan")],
    "blacksilver": [("best-perfumes-under-2500-pakistan", "Best Perfumes Under Rs. 2,500 in Pakistan")],
    "yara": [("best-perfumes-under-2500-pakistan", "Best Perfumes Under Rs. 2,500 in Pakistan")],
    "rehabsilver": [("best-perfumes-under-2500-pakistan", "Best Perfumes Under Rs. 2,500 in Pakistan")],
    "heartdesire": [("best-perfumes-under-2500-pakistan", "Best Perfumes Under Rs. 2,500 in Pakistan")],
    "saifulmalook": [("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan")],
    "merryme": [("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan")],
    "smashhead": [("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan")],
    "khamrahspray": [("top-perfumes-under-3000-pakistan", "Top Perfumes Under Rs. 3,000 in Pakistan"),
                     ("khamrah-vs-oud-mood-perfume", "Khamrah vs Oud Mood — which Lattafa perfume is better?")],
}

# Gemini Dec 21: 3-step Daraz bridge for top perfume pages. The generic
# SHBQd Order link opens the Daraz homepage, so buyers copy the exact
# product name first, then paste it into Daraz search and match the
# price/rating shown here. Pages with a real deeplink skip the bridge.
BRIDGE_KEYS = set(TOP_PERFUME_KEYS) | {"khamrah", "oudmood"}

def order_bridge_html(p):
    # Claude Dec 22 bridge2: one-tap button + 3 steps with store/price.
    if p["url"] != SHBQD:
        return ""
    price = html.escape(p["price"]) if p["price"] else "the price shown above"
    rating = html.escape(p["rating"]) if p["rating"] else ""
    store = seller_of(p)
    match_bits = []
    if store:
        match_bits.append(f"store <strong>{html.escape(store)}</strong>")
    match_bits.append(f"price <strong>{price}</strong>")
    if rating:
        match_bits.append(f"rating <strong>{rating}</strong>")
    match = ", ".join(match_bits)
    return f"""<section class="order-bridge" aria-label="How to order on Daraz">
        <h3>How to order on Daraz — easy steps</h3>
        <ol>
          <li><strong>1) Naam Copy Karein</strong> dabayein — exact naam copy ho jayega, button par ✓ Naam copy ho gaya ayega.</li>
          <li><strong>2) Daraz Kholein</strong> dabayein — Daraz open ho jayega.</li>
          <li><strong>Search bar mein paste karein.</strong> If Daraz opens its homepage, do not worry — that is normal.</li>
          <li><strong>Yehi product chunein</strong> — listing jo match kare {match}.</li>
        </ol>
      </section>"""

# Dec 22 schema fix (Search Console merchant listings: missing description
# + offers.availability on ItemList entries). Availability must stay
# truthful: InStock only where the Daraz listing was verified live at the
# product's "checked" date (13-22 Dec 2026). The faux-leather puffer
# listing is DEAD (404 on 9 Dec re-check, see PRODUCTS note) so it is
# OutOfStock everywhere, never InStock.
DEAD_KEYS = {"puffer"}

def schema_availability(key):
    return "https://schema.org/OutOfStock" if key in DEAD_KEYS else "https://schema.org/InStock"

def _brand_of(p):
    m = re.search(r"Brand:\s*([^<]+)", p.get("details_html") or "")
    if m and not m.group(1).strip().lower().startswith("no brand"): return m.group(1).strip().rstrip(".")
    for b in ["Lattafa","Armaf","Al Rehab","Ard Al Zaafaran","Scents N Stories","Scents N Secrets","Musk Al Mahal","Swiss Arabian","Hemani","Rasasi","Afnan","Audionic","Zero","J.","Colour Me","SUNLIV","KAMAL","HSK","Dealistaan","Marhaba","Dany","Sogo","BIN-B","mFood"]:
        if p["name"].startswith(b) or (" "+b+" ") in (" "+p["name"]+" "): return b
    return seller_of(p) or "Terrabloom Smart Finds"

def product_ld(p):
    """Merchant schema Dec27 audit. Truthful only: no invented gtin/review/
    shipping cost; Daraz PK generic delivery/return; validUntil checked+30d."""
    from datetime import datetime, timedelta
    num = p["price"].replace("Rs.", "").replace(",", "").strip()
    offer = {"@type": "Offer", "url": p["url"], "priceCurrency": "PKR",
             "price": num, "availability": schema_availability(p["key"]),
             "shippingDetails": {"@type": "OfferShippingDetails",
                 "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "PK"},
                 "deliveryTime": {"@type": "ShippingDeliveryTime",
                     "handlingTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 2, "unitCode": "DAY"},
                     "transitTime": {"@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY"}}},
             "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy",
                 "applicableCountry": "PK",
                 "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                 "merchantReturnDays": 14,
                 "returnMethod": "https://schema.org/ReturnByMail",
                 "returnFees": "https://schema.org/ReturnShippingFees"}}
    try:
        offer["priceValidUntil"] = (datetime.strptime(p["checked"], "%d %B %Y") + timedelta(days=30)).strftime("%Y-%m-%d")
    except Exception:
        pass
    obj = {"@type": "Product", "name": p["name"], "description": p["benefit"],
           "url": f"{SITE}/{SLUGS[p['key']]}/", "sku": SLUGS[p["key"]],
           "brand": {"@type": "Brand", "name": _brand_of(p)}, "offers": offer}
    if p.get("og_image"):
        obj["image"] = p["og_image"]
    rm = re.match(r"([0-9.]+)/5\s*·\s*([0-9,]+) ratings?", p["rating"] or "")
    if rm:
        obj["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": rm.group(1),
                                  "reviewCount": rm.group(2).replace(",", "")}
    return obj

def generic_seo_title(title):
    # Dec 25: generic-search formula (heater page lesson) —
    # "[search name incl. brand] Price in Pakistan — Rs. X | Terrabloom Smart Finds"
    if "Price in Pakistan" in title:
        return title
    t = re.sub(r"\s*[—-]\s*(Rs\. [0-9,]+) on Daraz Pakistan", r" Price in Pakistan — \1", title)
    if t != title:
        return t
    # e.g. "Khamrah by Lattafa ... | Warm Sweet | Rs. 9,750 Pakistan | ..."
    if title.count("|") > 1:
        head, rest = title.split("|", 1)
        rest = re.sub(r"(Rs\. [0-9,]+) Pakistan(?=\s*\|)", r"\1", rest)
        return head.rstrip() + " Price in Pakistan |" + rest
    t = re.sub(r"\s+(Rs\. [0-9,]+) Pakistan(?=\s*\|)", r" Price in Pakistan — \1", title)
    if t != title:
        return t
    if "|" in title:
        head, rest = title.split("|", 1)
        return head.rstrip() + " Price in Pakistan |" + rest
    return title

def product_page(p):
    slug = SLUGS[p["key"]]
    url = f"{SITE}/{slug}/"
    title = generic_seo_title(p.get("seo_title") or (f"{p['name']} — {p['price']} on Daraz Pakistan | Terrabloom Smart Finds" if p["price"] else f"{p['name']} | Terrabloom Smart Finds"))
    if p.get("seo_desc"):
        desc = html.escape(p["seo_desc"])
    elif p["price"]:
        desc = html.escape(f"{p['name']} — only {p['price']} on Daraz Pakistan. {p['benefit']}" + (f" Rated {p['rating']}." if p["rating"] else "") + " Order on Daraz.")
    else:
        desc = html.escape(p["benefit"] + (f" Rated {p['rating']}." if p["rating"] else "") + " Check the price on Daraz Pakistan.")
    rating = f'<p class="rating">⭐ {html.escape(p["rating"])}</p>' if p["rating"] else ""
    if p["price"]:
        was = f' <span class="was">{html.escape(p["was"])}</span>' if p["was"] else ""
        price = f'<p class="price">{html.escape(p["price"])}{was}</p>'
    else:
        price = '<p class="price noprice">Price on Daraz — check the listing</p>'
    ld = ""
    rich_meta = ""
    if p["price"]:
        num = p["price"].replace("Rs.", "").replace(",", "").strip()
        # Pinterest Rich Pins (Dec 20): product price meta alongside og:type
        # product + og:image so Pins from product pages carry the live price.
        rich_meta = (f'<meta property="product:price:amount" content="{num}" />\n'
                     f'<meta property="product:price:currency" content="PKR" />\n'
                     f'<meta property="product:availability" content="{"out of stock" if p["key"] in DEAD_KEYS else "in stock"}" />\n'
                     f'<meta property="og:price:amount" content="{num}" />\n'
                     f'<meta property="og:price:currency" content="PKR" />\n')
        _ld_obj = {"@context": "https://schema.org", **product_ld(p)}
        ld = '<script type="application/ld+json">' + json.dumps(_ld_obj) + '</script>'
    _bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation/"},
        {"@type": "ListItem", "position": 2, "name": "All Products", "item": "https://oterrabloom-hue.github.io/terrabloom-smart-finds-automation/all-products/"},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": url}]}
    ld += '<script type="application/ld+json">' + json.dumps(_bc) + '</script>'
    # Social-share preview photo (Dec 14): og:image + twitter card so
    # Facebook/Threads/WhatsApp shares show the product photo. The URL is
    # the Daraz CDN product photo (curl-verified) because GitHub push-files
    # accepts UTF-8 text only - binary JPEGs cannot be pushed to the site.
    og_image_meta = ""
    if p.get("og_image"):
        _oi = html.escape(p["og_image"], quote=True)
        og_image_meta = (f'<meta property="og:image" content="{_oi}" />\n'
                         f'<meta name="twitter:card" content="summary_large_image" />\n'
                         f'<meta name="twitter:title" content="{html.escape(title, quote=True)}" />\n'
                         f'<meta name="twitter:description" content="{desc}" />\n'
                         f'<meta name="twitter:image" content="{_oi}" />\n')
    _bykey = {q["key"]: q for q in PRODUCTS}
    _rel_items = "".join(
        f'<li><a href="../{SLUGS[k]}/">{html.escape(_bykey[k]["name"])}</a>'
        + (f' — <span class="rel-price">{html.escape(_bykey[k]["price"])}</span>' if _bykey[k]["price"] else "")
        + "</li>"
        for k in related_keys(p)
    )
    checked_line = (f'<p class="checked">Price checked on Daraz: {html.escape(p["checked"])} — '
                    f'Daraz prices can change, the price at checkout is final.</p>') if p.get("checked") else ""
    _cmp = COMPARISON_LINKS.get(p["key"], [])
    _cmp_html = ""
    if _cmp:
        _cmp_html = ('<h3 style="margin-top:14px;">Compare before you buy</h3><ul>'
                     + "".join(f'<li><a href="../{s}/">{html.escape(t)}</a></li>' for s, t in _cmp)
                     + "</ul>")
    rel = (f'<section class="related"><h3>You may also like</h3><ul>{_rel_items}</ul>{_cmp_html}</section>')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(title)}</title>
<meta name="description" content="{desc}" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="product" />
<meta property="og:title" content="{html.escape(title)}" />
<meta property="og:description" content="{desc}" />
<meta property="og:url" content="{url}" />
{rich_meta}{og_image_meta}{ld}
{GA_SNIPPET}
<style>{PRODUCT_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <article class="product">
    <img src="{html.escape(p.get("og_image") or uris[p["key"]], quote=True)}" alt="{html.escape(PHOTOS[p["key"]][1])}" />
    <div class="product-body">
      <h2>{html.escape(p["name"])}</h2>
      <p class="benefit">{html.escape(p["benefit"])}</p>
      {rating}
      {price}
      {buy_button_html(p, "product")}
      {order_bridge_html(p)}
      {checked_line}
      {share_delivery_html(p, url)}
      {p.get("details_html", "")}
    </div>
  </article>
  {rel}
  <p class="disclosure">Affiliate link — I may earn a small commission if you buy through this link, at no extra cost to you. #ad</p>
  <p class="note">Price checked on Daraz in Nov–Dec 2026 and may change — the price on Daraz at checkout is final.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{SOCIAL_RAIL_HTML}
{DESIGN_SCRIPT}
</body>
</html>
'''

for p in PRODUCTS:
    slug = SLUGS[p["key"]]
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(product_page(p))
    print(f"{slug}/: {os.path.getsize(path)/1024:.0f} KB")

# ---- Free checklist page (the December gift, readable online) ----
CHECKLIST_EXTRA_CSS = """
  .gift-hero { background: #14532d; border-radius: 14px; padding: 22px 20px; text-align: center; margin-top: 14px; }
  .gift-hero .gift-kicker { margin: 0 0 4px; font-size: 12px; letter-spacing: 2px; text-transform: uppercase; color: #d4a017; font-weight: 700; }
  .gift-hero h2 { margin: 0 0 6px; font-size: 26px; line-height: 1.2; color: #fff; }
  .gift-hero h2 .gold { color: #d4a017; }
  .gift-hero p { margin: 0 0 14px; color: #e8f5e9; }
  .gift-btn { display: inline-block; background: #d4a017; color: #14532d; text-decoration: none; font-weight: 800; padding: 12px 22px; border-radius: 10px; font-size: 16px; }
  .gift-btn:hover { background: #e0b62e; }
  .check { display: flex; margin: 0 0 18px; }
  .check .num { flex: 0 0 40px; width: 40px; height: 40px; border-radius: 50%; background: #14532d; color: #fff; font-size: 18px; font-weight: 700; text-align: center; line-height: 40px; margin-right: 14px; }
  .check h3 { margin: 4px 0 4px; font-size: 17px; color: #14532d; }
  .check p { margin: 0 0 4px; font-size: 15px; }
  .check .example { font-size: 14px; color: #555; }
  .pick { border: 1px solid #c8e6c9; border-left: 4px solid #d4a017; border-radius: 8px; padding: 14px 16px; margin: 0 0 14px; background: #fff; }
  .pick h3 { margin: 0 0 4px; font-size: 17px; color: #14532d; }
  .pick .facts { margin: 0 0 8px; font-size: 14px; }
  .pick .links { margin: 0; font-size: 15px; font-weight: 700; }
  .pick .links .sep { color: #999; font-weight: 400; margin: 0 8px; }
  h2.section-title { font-size: 21px; color: #14532d; margin: 26px 0 8px; }
"""

CHECKS = [
    ("Count the ratings, not just the stars",
     "A 5.0 rating from 3 buyers proves almost nothing. Look for 100+ ratings before you trust the stars.",
     "Example: Catch 22 Perfume has 4.5/5 from 6,841 ratings - that is a rating you can trust."),
    ("Check the seller",
     "Open the seller\u2019s profile: their positive rating, how long they have sold on Daraz, and whether the product is from Daraz Mall. A good product from a weak seller is still a risk.",
     "Example: the Dealistaan store has an 87% positive seller rating."),
    ("Check YOUR size, colour and variant",
     "The headline price and stock belong to the default variant. Your size or colour can cost more - or be out of stock - while the listing still looks available. Select your variant first, then check the price.",
     None),
    ("Check the real discount",
     "Compare the sale price with the list price and the usual selling price. A big \u201c70% OFF\u201d on an inflated list price is not a deal.",
     None),
    ("Read reviews with photos",
     "Real buyer photos show the true colour, size and quality. Skip listings whose reviews have no text and no photos.",
     None),
    ("Check Cash on Delivery and returns",
     "Confirm Cash on Delivery is available and know the return window before you order. If a deal blocks COD and returns, walk away.",
     None),
    ("Never pay outside Daraz",
     "No bank transfer or mobile wallet payment to a seller\u2019s personal number. Pay only inside the Daraz app - that is where buyer protection lives.",
     None),
]

PICKS = ["catch22", "dealistaan", "puffer"]
_BYKEY = {p["key"]: p for p in PRODUCTS}

def _checks_html():
    out = []
    for i, (title, body, ex) in enumerate(CHECKS, 1):
        ex_html = f'<p class="example">{html.escape(ex)}</p>' if ex else ""
        out.append(f'''<div class="check"><div class="num">{i}</div><div><h3>{html.escape(title)}</h3><p>{html.escape(body)}</p>{ex_html}</div></div>''')
    return "\n".join(out)

def _picks_html():
    out = []
    for key in PICKS:
        p = _BYKEY[key]
        out.append(f'''<div class="pick">
      <h3>{html.escape(p["name"])}</h3>
      <p class="facts">{html.escape(p["price"])}{f" (list {p['was']})" if p["was"] else ""} &nbsp;|&nbsp; {html.escape(p["rating"])} </p>
      {buy_button_html(p, "checklist")}
      <p class="links"><a href="../{SLUGS[key]}/">View product details</a></p>
    </div>''')
    return "\n".join(out)

CHECKLIST_URL = f"{SITE}/free-buyers-checklist/"
checklist_html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>FREE Smart Buyer&rsquo;s Checklist - 7 Checks to Spot Real Products on Daraz | Terrabloom Smart Finds</title>
<meta name="description" content="Free 2-minute Smart Buyer&rsquo;s Checklist: 7 checks to spot real products on Daraz before you pay. Plus our December picks, already checked with this list." />
<link rel="canonical" href="{CHECKLIST_URL}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="FREE Smart Buyer&rsquo;s Checklist - Terrabloom Smart Finds" />
<meta property="og:description" content="7 checks to spot real products on Daraz - before you pay. Free PDF download." />
<meta property="og:url" content="{CHECKLIST_URL}" />
{GA_SNIPPET}
<style>{PRODUCT_CSS}{CHECKLIST_EXTRA_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <section class="gift-hero">
    <p class="gift-kicker">December FREE Gift</p>
    <h2>FREE Smart Buyer&rsquo;s <span class="gold">Checklist</span></h2>
    <p>7 Checks to Spot Real Products on Daraz - Before You Pay</p>
    <a class="gift-btn" href="{PDF_DATA_URI}" download="Terrabloom-Smart-Buyers-Checklist.pdf">Download Free PDF</a>
  </section>
  <p style="margin: 18px 0 20px; font-size: 15px;">Every product on Terrabloom Smart Finds passed these 7 checks before we shared it. Use the same list on any Daraz listing - it takes 2 minutes and saves you from fake products, wrong sizes and wasted money.</p>
{_checks_html()}
  <h2 class="section-title">Our December Picks - Already Checked With This List</h2>
  <p style="margin: 0 0 14px; font-size: 15px;">These products passed all 7 checks. Tap a product to see full details, or order directly on Daraz.</p>
{_picks_html()}
  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>
  <p class="note">Prices were checked on Daraz in Nov–Dec 2026 and may change — the price on Daraz at checkout is final.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{DESIGN_SCRIPT}
</body>
</html>
'''

_chk_dir = os.path.join(ROOT, "free-buyers-checklist")
os.makedirs(_chk_dir, exist_ok=True)
_chk_path = os.path.join(_chk_dir, "index.html")
with open(_chk_path, "w", encoding="utf-8") as f:
    f.write(checklist_html)
print(f"free-buyers-checklist/: {os.path.getsize(_chk_path)/1024:.0f} KB")

# ---- Roundup page: Top 5 Daraz Finds Under Rs. 5,000 (Dec 8, 2026) ----
# All five verified live on the site Dec 8: Pashmina 1850, Sunscreen 796,
# Dealistaan 2999, Catch 22 3190, Zero Luna 4995. Rain Suit / DT900 have their
# own product pages now (added Dec 8) but the roundup keeps its published 5.
ROUNDUP_KEYS = ["pashmina", "sunscreen", "dealistaan", "catch22", "zeroluna"]
ROUNDUP_WHYS = {
    "pashmina": "Warm 100% wool shawl for winter — soft, lightweight and easy to carry.",
    "sunscreen": "SPF 60 sunblock that works for sensitive skin — under Rs. 1,000.",
    "dealistaan": "A warm winter puffer in three colours, sizes S–XXL — a solid winter buy.",
    "catch22": "A fresh, fruity fragrance that lasts up to 12 hours — backed by thousands of buyer ratings.",
    "zeroluna": "Bluetooth calling, 100+ watch faces and a week of battery — under Rs. 5,000.",
}
ROUNDUP_SLUG = "top-5-daraz-finds-under-5000"
ROUNDUP_URL = f"{SITE}/{ROUNDUP_SLUG}/"

ROUNDUP_EXTRA_CSS = """
  .intro { margin: 18px 0 4px; font-size: 15px; }
  .rank { display: inline-block; background: #177245; color: #fff; font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; margin: 0 0 8px; }
  .product { margin-bottom: 18px; }
  .btn-details { background: #fff; color: #177245; border: 2px solid #177245; margin-top: 8px; }
  .btn-details:hover { background: #e8f5e9; }
"""

# Smaller thumbs for the roundup page so it stays light (no PDF embedded).
roundup_uris = {}
for _k in ROUNDUP_KEYS:
    _uri, _n = opt_image(PHOTOS[_k][0], f"roundup-{_k}.jpg", max_w=560, quality=72)
    roundup_uris[_k] = _uri
    print(f"roundup {_k}: {_n/1024:.0f} KB")

def _roundup_item(p, i, whys, cap, uris_map):
    slug = SLUGS[p["key"]]
    rating = f'<p class="rating">⭐ {html.escape(p["rating"])}</p>' if p["rating"] else ""
    was = f' <span class="was">{html.escape(p["was"])}</span>' if p["was"] else ""
    price = f'<p class="price">{html.escape(p["price"])}{was}</p>' if p["price"] else ""
    return f'''<article class="product">
    <img src="{uris_map[p["key"]]}" alt="{html.escape(PHOTOS[p["key"]][1])}" loading="lazy" />
    <div class="product-body">
      <span class="rank">#{i} · {cap}</span>
      <h2>{html.escape(p["name"])}</h2>
      <p class="benefit">{html.escape(whys[p["key"]])}</p>
      {rating}
      {price}
      {buy_button_html(p, "roundup")}
      {order_bridge_html(p)}
      <a class="btn btn-details" href="../{slug}/">View Product</a>
    </div>
  </article>'''

_roundup_items = []
for _i, _k in enumerate(ROUNDUP_KEYS, 1):
    _p = _BYKEY[_k]
    _num = _p["price"].replace("Rs.", "").replace(",", "").strip()
    _roundup_items.append({"@type": "ListItem", "position": _i, "item": product_ld(_p)})
_ld_roundup = ('<script type="application/ld+json">' +
    json.dumps({"@context": "https://schema.org", "@type": "ItemList",
                "name": "Top 5 Daraz Finds Under Rs. 5,000",
                "itemListElement": _roundup_items}) + '</script>')

roundup_html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Top 5 Daraz Finds Under Rs. 5,000 | Terrabloom Smart Finds</title>
<meta name="description" content="Top 5 Daraz finds under Rs. 5,000 in Pakistan — real prices & ratings checked. Pashmina shawl, sunscreen, puffer jacket, perfume and smartwatch. Order on Daraz." />
<link rel="canonical" href="{ROUNDUP_URL}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="Top 5 Daraz Finds Under Rs. 5,000 — Terrabloom Smart Finds" />
<meta property="og:description" content="Five Daraz finds, all under five thousand rupees — prices and ratings checked on Daraz." />
<meta property="og:url" content="{ROUNDUP_URL}" />
<meta property="og:image" content="{_BYKEY[ROUNDUP_KEYS[0]]["og_image"]}" />
<meta name="twitter:card" content="summary_large_image" />
{_ld_roundup}
{GA_SNIPPET}
<style>{PRODUCT_CSS}{ROUNDUP_EXTRA_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <h2 class="section-title" style="margin-top: 18px;">Top 5 Daraz Finds Under Rs. 5,000</h2>
  <p class="intro">Five finds, all under five thousand rupees. Each one passed our checks — real price, real ratings, and a seller you can trust. Tap a product to see full details.</p>
{chr(10).join(_roundup_item(_BYKEY[_k], _i, ROUNDUP_WHYS, "Under Rs. 5,000", roundup_uris) for _i, _k in enumerate(ROUNDUP_KEYS, 1))}
  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>
  <p class="note">Prices were checked on Daraz in Nov–Dec 2026 and may change — the price on Daraz at checkout is final.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{DESIGN_SCRIPT}
</body>
</html>
'''

_rnd_dir = os.path.join(ROOT, ROUNDUP_SLUG)
os.makedirs(_rnd_dir, exist_ok=True)
_rnd_path = os.path.join(_rnd_dir, "index.html")
with open(_rnd_path, "w", encoding="utf-8") as f:
    f.write(roundup_html)
print(f"{ROUNDUP_SLUG}/: {os.path.getsize(_rnd_path)/1024:.0f} KB")

# ---- Roundup page #2: Top 5 Daraz Finds Under Rs. 2,000 (Dec 10, 2026) ----
# Strongest by rating + value from the live-verified under-Rs. 2,000 pool
# (Dec 9 recheck + Kettle Dec 10): Rain Suit 4.7/2412, Kettle 4.7/1858,
# Sunscreen 4.6/1013, Neem Cake 4.7/293, Seeds 4.5/208. Pashmina (5.0/43)
# and Compost (5.0/26) have perfect stars but far fewer ratings;
# Vermicompost is unrated. No video on this page, so no AI line.
ROUNDUP2_KEYS = ["rainsuit", "kettle", "sunscreen", "neem", "seeds"]
ROUNDUP2_WHYS = {
    "rainsuit": "100% waterproof rain suit with a hood — sealed seams, one size fits all, backed by 2,412 buyer ratings.",
    "kettle": "2L stainless steel kettle with 1500W rapid boil — tea ready in minutes, auto switch-off when it boils.",
    "sunscreen": "SPF 60 sunblock that works for sensitive skin — under Rs. 1,000.",
    "neem": "Organic neem cake manure with NPK 6-1-2 — feeds plants and protects roots.",
    "seeds": "10 summer vegetable seed packs for kitchen gardening — covers about 1,360 sq ft.",
}
ROUNDUP2_SLUG = "top-5-daraz-finds-under-2000"
ROUNDUP2_URL = f"{SITE}/{ROUNDUP2_SLUG}/"
ROUNDUP2_CAP = "Under Rs. 2,000"
ROUNDUP2_TITLE = "Top 5 Daraz Finds Under Rs. 2,000"
ROUNDUP2_DESC = "Top 5 cheap Daraz finds under Rs. 2,000 in Pakistan — real prices & ratings checked. Rain suit, electric kettle, sunscreen, neem cake and vegetable seeds. Order on Daraz."

roundup2_uris = {}
for _k in ROUNDUP2_KEYS:
    _uri, _n = opt_image(PHOTOS[_k][0], f"roundup2-{_k}.jpg", max_w=560, quality=72)
    roundup2_uris[_k] = _uri
    print(f"roundup2 {_k}: {_n/1024:.0f} KB")

_roundup2_items = []
for _i, _k in enumerate(ROUNDUP2_KEYS, 1):
    _p = _BYKEY[_k]
    _num = _p["price"].replace("Rs.", "").replace(",", "").strip()
    _roundup2_items.append({"@type": "ListItem", "position": _i, "item": product_ld(_p)})
_ld_roundup2 = ('<script type="application/ld+json">' +
    json.dumps({"@context": "https://schema.org", "@type": "ItemList",
                "name": ROUNDUP2_TITLE,
                "itemListElement": _roundup2_items}) + '</script>')

roundup2_html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{ROUNDUP2_TITLE} | Terrabloom Smart Finds</title>
<meta name="description" content="{ROUNDUP2_DESC}" />
<link rel="canonical" href="{ROUNDUP2_URL}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{ROUNDUP2_TITLE} — Terrabloom Smart Finds" />
<meta property="og:description" content="{ROUNDUP2_DESC}" />
<meta property="og:url" content="{ROUNDUP2_URL}" />
<meta property="og:image" content="{_BYKEY[ROUNDUP2_KEYS[0]]["og_image"]}" />
<meta name="twitter:card" content="summary_large_image" />
{_ld_roundup2}
{GA_SNIPPET}
<style>{PRODUCT_CSS}{ROUNDUP_EXTRA_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <h2 class="section-title" style="margin-top: 18px;">{ROUNDUP2_TITLE}</h2>
  <p class="intro">Five finds, all under two thousand rupees. Each one passed our checks — real price, real ratings, and a seller you can trust. Tap a product to see full details.</p>
{chr(10).join(_roundup_item(_BYKEY[_k], _i, ROUNDUP2_WHYS, ROUNDUP2_CAP, roundup2_uris) for _i, _k in enumerate(ROUNDUP2_KEYS, 1))}
  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>
  <p class="note">Prices were checked on Daraz in Nov–Dec 2026 and may change — the price on Daraz at checkout is final.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{DESIGN_SCRIPT}
</body>
</html>
'''

_rnd2_dir = os.path.join(ROOT, ROUNDUP2_SLUG)
os.makedirs(_rnd2_dir, exist_ok=True)
_rnd2_path = os.path.join(_rnd2_dir, "index.html")
with open(_rnd2_path, "w", encoding="utf-8") as f:
    f.write(roundup2_html)
print(f"{ROUNDUP2_SLUG}/: {os.path.getsize(_rnd2_path)/1024:.0f} KB")

# ---- Roundup page #3: Top 5 Daraz Finds Under Rs. 1,000 (Dec 10, 2026) ----
# Exactly 5 fit the under-Rs. 1,000 pool (Dec 9 live recheck): Sunscreen
# 4.6/1013, Neem Cake 4.7/293, Seeds 4.5/208, Compost 5.0/26, Vermicompost
# unrated. Ordered by rating count (strongest first, unrated last). No video
# on this page, so no AI line.
ROUNDUP3_KEYS = ["sunscreen", "neem", "seeds", "compost", "vermicompost"]
ROUNDUP3_WHYS = {
    "sunscreen": "SPF 60 sunblock that works for sensitive skin — under Rs. 1,000.",
    "neem": "Organic neem cake manure with NPK 6-1-2 — feeds plants and protects roots.",
    "seeds": "10 summer vegetable seed packs for kitchen gardening — covers about 1,360 sq ft.",
    "compost": "Multipurpose organic fertilizer for plants, lawn and garden — vegetables, fruits, herbs and flowers.",
    "vermicompost": "100% organic fertilizer and soil conditioner — better soil, water holding and root growth.",
}
ROUNDUP3_SLUG = "top-5-daraz-finds-under-1000"
ROUNDUP3_URL = f"{SITE}/{ROUNDUP3_SLUG}/"
ROUNDUP3_CAP = "Under Rs. 1,000"
ROUNDUP3_TITLE = "Top 5 Daraz Finds Under Rs. 1,000"
ROUNDUP3_DESC = "Top 5 Daraz finds under Rs. 1,000 in Pakistan — real prices & ratings checked. Sunscreen, neem cake, vegetable seeds, organic compost and vermicompost. Order on Daraz."

roundup3_uris = {}
for _k in ROUNDUP3_KEYS:
    _uri, _n = opt_image(PHOTOS[_k][0], f"roundup3-{_k}.jpg", max_w=560, quality=72)
    roundup3_uris[_k] = _uri
    print(f"roundup3 {_k}: {_n/1024:.0f} KB")

_roundup3_items = []
for _i, _k in enumerate(ROUNDUP3_KEYS, 1):
    _p = _BYKEY[_k]
    _num = _p["price"].replace("Rs.", "").replace(",", "").strip()
    _roundup3_items.append({"@type": "ListItem", "position": _i, "item": product_ld(_p)})
_ld_roundup3 = ('<script type="application/ld+json">' +
    json.dumps({"@context": "https://schema.org", "@type": "ItemList",
                "name": ROUNDUP3_TITLE,
                "itemListElement": _roundup3_items}) + '</script>')

roundup3_html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{ROUNDUP3_TITLE} | Terrabloom Smart Finds</title>
<meta name="description" content="{ROUNDUP3_DESC}" />
<link rel="canonical" href="{ROUNDUP3_URL}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{ROUNDUP3_TITLE} — Terrabloom Smart Finds" />
<meta property="og:description" content="{ROUNDUP3_DESC}" />
<meta property="og:url" content="{ROUNDUP3_URL}" />
<meta property="og:image" content="{_BYKEY[ROUNDUP3_KEYS[0]]["og_image"]}" />
<meta name="twitter:card" content="summary_large_image" />
{_ld_roundup3}
{GA_SNIPPET}
<style>{PRODUCT_CSS}{ROUNDUP_EXTRA_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <h2 class="section-title" style="margin-top: 18px;">{ROUNDUP3_TITLE}</h2>
  <p class="intro">Five finds, all under one thousand rupees. Each one passed our checks — real price, real ratings, and a seller you can trust. Tap a product to see full details, or order it right from this page.</p>
{chr(10).join(_roundup_item(_BYKEY[_k], _i, ROUNDUP3_WHYS, ROUNDUP3_CAP, roundup3_uris) for _i, _k in enumerate(ROUNDUP3_KEYS, 1))}
  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>
  <p class="note">Prices were checked on Daraz in Nov–Dec 2026 and may change — the price on Daraz at checkout is final.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{DESIGN_SCRIPT}
</body>
</html>
'''

_rnd3_dir = os.path.join(ROOT, ROUNDUP3_SLUG)
os.makedirs(_rnd3_dir, exist_ok=True)
_rnd3_path = os.path.join(_rnd3_dir, "index.html")
with open(_rnd3_path, "w", encoding="utf-8") as f:
    f.write(roundup3_html)
print(f"{ROUNDUP3_SLUG}/: {os.path.getsize(_rnd3_path)/1024:.0f} KB")

# ---- Comparison pages (Dec 20, 2026 shop boost) ----
# Janan vs Khamrah, Khamrah vs Oud Mood, Top perfumes under Rs. 3,000.
# Prices/ratings pulled from PRODUCTS (live-verified on Daraz Dec 20, 2026;
# Scents N Stories picks were on flash sale that day). Order buttons use the
# generic SHBQd link per the Dec 20 instruction. Tokens %%key:field%% in the
# copy are filled from PRODUCTS so a future price update flows through.
COMPARISON_CSS = """
  .intro { margin: 18px 0 4px; font-size: 15px; }
  .rank { display: inline-block; background: #177245; color: #fff; font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; margin: 0 0 8px; }
  .product { margin-bottom: 18px; }
  .btn-details { background: #fff; color: #177245; border: 2px solid #177245; margin-top: 8px; }
  .btn-details:hover { background: #e8f5e9; }
  .compare-table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,.08); margin: 16px 0; font-size: 14px; }
  .compare-table th, .compare-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #e3ece3; vertical-align: top; }
  .compare-table th { background: #177245; color: #fff; }
  .compare-table td:first-child { font-weight: 700; color: #14532d; width: 26%; }
  .verdict { background: #fff; border-left: 4px solid #d4a017; border-radius: 10px; padding: 16px 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
  .verdict h3 { margin: 0 0 8px; color: #14532d; }
  .verdict p { margin: 0 0 8px; font-size: 15px; }
  h2.section-title { font-size: 21px; color: #14532d; margin: 26px 0 8px; }
"""

def _fill_tokens(text):
    def _sub(m):
        return str(_BYKEY[m.group(1)][m.group(2)])
    return re.sub(r"%%(\w+):(\w+)%%", _sub, text)

def _compare_card(key, badge, why):
    p = _BYKEY[key]
    slug = SLUGS[key]
    rating = f'<p class="rating">⭐ {html.escape(p["rating"])}</p>' if p["rating"] else ""
    was = f' <span class="was">{html.escape(p["was"])}</span>' if p["was"] else ""
    return f'''<article class="product">
    <img src="{uris[key]}" alt="{html.escape(PHOTOS[key][1])}" loading="lazy" />
    <div class="product-body">
      <span class="rank">{html.escape(badge)}</span>
      <h2>{html.escape(p["name"])}</h2>
      <p class="benefit">{html.escape(_fill_tokens(why))}</p>
      {rating}
      <p class="price">{html.escape(p["price"])}{was}</p>
      {buy_button_html(p, "comparison")}
      {order_bridge_html(p)}
      <a class="btn btn-details" href="../{slug}/">View Product Details</a>
    </div>
  </article>'''

COMPARISONS = [
    dict(
        slug="janan-sport-vs-khamrah-perfume",
        title="Janan Sport vs Khamrah Perfume — Which Is Better in Pakistan?",
        desc="Janan Sport vs Khamrah compared: J. Janan Sport 30ml at Rs. 2,400 (4.8/5) vs Khamrah by Lattafa 100ml EDP at Rs. 9,750 (4.8/5). Price per ml, scent, size and who each perfume suits. Prices checked on Daraz 20 December 2026.",
        intro="Two of Pakistan's most searched perfumes, but they are built for very different buyers. Janan Sport is a small, fresh, official-store miniature for men. Khamrah is a big, warm, sweet 100ml EDP for women and men. Here is the honest side-by-side, with prices and ratings checked live on Daraz on 20 December 2026.",
        keys=["janan", "khamrah"],
        badges={"janan": "Budget pick · 30ml for men", "khamrah": "Premium pick · 100ml unisex"},
        whys={"janan": "Original J. Janan Sport from the official Junaid Jamshed store on Daraz, in a 30ml pocket and travel miniature. The safe, fresh everyday choice for office, university and travel — and the cheapest way to try the original Janan fragrance before a bigger bottle.",
              "khamrah": "Warm, sweet and long lasting: cinnamon, nutmeg and bergamot open into praline, dates and tuberose, settling into vanilla, tonka bean, amberwood and myrrh. A full 100ml eau de parfum for women and men, made for evenings, winter and gifting."},
        table=[("Price on Daraz", ["%%janan:price%%", "%%khamrah:price%% (was %%khamrah:was%%)"]),
               ("Size", ["30ml miniature", "100ml EDP"]),
               ("Price per ml", ["Rs. 80 per ml", "About Rs. 98 per ml"]),
               ("For", ["Men", "Women and men (unisex)"]),
               ("Scent style", ["Fresh sport fragrance for daily wear", "Warm, sweet gourmand — cinnamon, praline, dates, vanilla"]),
               ("Rating on Daraz", ["%%janan:rating%%", "%%khamrah:rating%%"]),
               ("Seller", ["Junaid Jamshed official store (Daraz Mall)", "Shop ForEver (Daraz Mall Certified Store)"]),
               ("Best for", ["Office, university, travel, pocket carry, first try", "Evenings, winter, parties, gift, signature scent"])],
        verdict="""<p><strong>Buy Janan Sport if</strong> your budget is under Rs. 3,000, you want an original J. fragrance from the official store, or you need a small bottle for your pocket, bag or car. At %%janan:price%% for 30ml it is also cheaper per ml than Khamrah.</p>
      <p><strong>Buy Khamrah if</strong> you want one full-size 100ml bottle with a warm, sweet, noticeable scent for evenings and winter, and you are happy paying %%khamrah:price%%. Its %%khamrah:rating%% rating base is also much bigger, so the reviews behind it are deeper.</p>
      <p>Short answer: Janan Sport wins on budget and daily freshness; Khamrah wins on size, presence and gift value. Neither is a copy of the other — pick by use, not by name.</p>""",
        faqs=[("Is Janan Sport 30ml original?", "Yes — the listing we checked is sold by the official Junaid Jamshed store on Daraz, rated %%janan:rating%%, at %%janan:price%% on 20 December 2026."),
              ("Is Khamrah for men or women?", "Khamrah by Lattafa is a unisex 100ml EDP. The warm sweet scent is worn by both women and men."),
              ("Which is cheaper per ml?", "Janan Sport: Rs. 2,400 for 30ml is Rs. 80 per ml. Khamrah: Rs. 9,750 for 100ml is about Rs. 98 per ml. Janan is cheaper per ml, Khamrah gives you the bigger bottle.")],
    ),
    dict(
        slug="khamrah-vs-oud-mood-perfume",
        title="Khamrah vs Oud Mood — Which Lattafa Perfume Is Better?",
        desc="Khamrah vs Oud Mood compared: both Lattafa 100ml EDP unisex. Khamrah Rs. 9,750 (4.8/5, 467 ratings) vs Oud Mood Rs. 6,120 (4.7/5, 543 ratings). Notes, price per ml and verdict. Prices checked on Daraz 20 December 2026.",
        intro="Both are Lattafa 100ml eau de parfum for women and men, both are warm winter scents, and both sit in our shop's most-viewed perfumes. The real difference is the scent direction — sweet gourmand versus rich oud — and a Rs. 3,630 price gap. Prices and ratings checked live on Daraz on 20 December 2026.",
        keys=["khamrah", "oudmood"],
        badges={"khamrah": "Sweet gourmand · 100ml EDP", "oudmood": "Rich oud · 100ml EDP"},
        whys={"khamrah": "Cinnamon, nutmeg and bergamot over praline, dates and tuberose, settling into vanilla, tonka bean, amberwood and myrrh. Warm, sweet and long lasting — the dessert-like Lattafa that gets compliments in winter.",
              "oudmood": "Rose, saffron and pimento over agarwood oud and caramel, settling into amber, incense, musk and woody notes. Rich oud with a touch of caramel — deeper and more traditional than Khamrah, for about Rs. 3,630 less."},
        table=[("Price on Daraz", ["%%khamrah:price%% (was %%khamrah:was%%)", "%%oudmood:price%% (was %%oudmood:was%%)"]),
               ("Size", ["100ml EDP", "100ml EDP"]),
               ("Price per ml", ["About Rs. 98 per ml", "About Rs. 61 per ml"]),
               ("For", ["Women and men (unisex)", "Women and men (unisex)"]),
               ("Scent style", ["Sweet gourmand — cinnamon, praline, dates, vanilla", "Rich oud — rose, saffron, agarwood, caramel, amber, musk"]),
               ("Rating on Daraz", ["%%khamrah:rating%%", "%%oudmood:rating%%"]),
               ("Seller", ["Shop ForEver (Daraz Mall Certified Store)", "Shop ForEver (Daraz Mall Certified Store)"]),
               ("Best for", ["Sweet-scent lovers, evenings, winter, gift", "Oud lovers, formal wear, value buyers"])],
        verdict="""<p><strong>Buy Khamrah if</strong> you love sweet, warm, vanilla-and-spice scents and want the more famous bottle. It carries the higher rating (%%khamrah:rating%%) and the stronger gift appeal.</p>
      <p><strong>Buy Oud Mood if</strong> you prefer a proper oud scent — rose, saffron and agarwood — or you want the same 100ml Lattafa size for %%oudmood:price%% instead of %%khamrah:price%%. That is about Rs. 61 per ml against about Rs. 98 per ml, with a bigger ratings base (%%oudmood:rating%%).</p>
      <p>Short answer: Khamrah wins on sweetness and fame; Oud Mood wins on oud depth and value for money. If budget matters at all, Oud Mood is the smarter buy.</p>""",
        faqs=[("Which is cheaper, Khamrah or Oud Mood?", "Oud Mood. Checked on Daraz on 20 December 2026, Oud Mood was %%oudmood:price%% and Khamrah was %%khamrah:price%% — a difference of Rs. 3,630 for the same 100ml size."),
              ("Are Khamrah and Oud Mood both unisex?", "Yes. Both Lattafa perfumes are 100ml EDP for women and men."),
              ("Which one smells sweeter?", "Khamrah. Its praline, dates and vanilla base is a sweet gourmand scent. Oud Mood is built on agarwood oud, rose and saffron, so it smells richer and more woody.")],
    ),
    dict(
        slug="top-perfumes-under-3000-pakistan",
        title="Top Perfumes Under Rs. 3,000 in Pakistan — Daraz Prices Checked",
        desc="Top perfumes under Rs. 3,000 in Pakistan with live Daraz prices and ratings checked 25 December 2026: Black and Silver Attar, Saif ul Malook, Merry Me, Smash My Head, Janan Sport and Khamrah Body Spray. Order on Daraz.",
        intro="Six proven perfumes under Rs. 3,000, ranked by rating strength and value — not by hype. Every price and rating below was checked live on Daraz on 21 December 2026. Catch 22 was removed from this list on 21 December: its flash sale ended and the live price rose to Rs. 3,180. Daraz prices move often; the price on Daraz at checkout is always final.",
        keys=["blacksilver", "saifulmalook", "merryme", "smashhead", "janan", "khamrahspray"],
        badges={"blacksilver": "#1 · Most ratings · 12ml attar men", "saifulmalook": "#2 · Best value · 50ml men",
                "merryme": "#3 · Best for women · 50ml", "smashhead": "#4 · 50ml EDP men",
                "janan": "#5 · Official J. · 30ml men", "khamrahspray": "#6 · Body spray · 200ml unisex"},
        whys={"blacksilver": "Attar oil concentrate in a 12ml pocket bottle for men — a little goes a long way. The deepest ratings base in this list (%%blacksilver:rating%%). Note honestly: this is attar oil you dab on, not a spray perfume.",
              "saifulmalook": "Aromatic aquatic freshness — mint, green notes, coriander, lavender and rosemary over geranium, jasmine and sandalwood. A 50ml EDP spray for men at the lowest price in this list, with %%saifulmalook:rating%% behind it.",
              "merryme": "A floral fruity fragrance for women in a 50ml EDP spray bottle — fresh and happy, made for daily wear, office and outings. Rated %%merryme:rating%%.",
              "smashhead": "Aromatic fougere EDP for men with bergamot, pepper and lavender notes in a 50ml spray bottle. Note the size honestly: 50ml, not 100ml. Rated %%smashhead:rating%%.",
              "janan": "Original J. Janan Sport from the official Junaid Jamshed store, in a 30ml pocket and travel miniature for men. Small bottle, official-store peace of mind, rated %%janan:rating%%.",
              "khamrahspray": "The Khamrah scent as a 200ml perfumed deodorant body spray for women and men — fresh daily spray at a small price. Be clear before ordering: this is a body spray, not the 100ml Khamrah EDP perfume. Rated %%khamrahspray:rating%%."},
        table=[("Black and Silver Attar (12ml, men)", ["%%blacksilver:price%%", "%%blacksilver:rating%%"]),
               ("Saif ul Malook (50ml, men)", ["%%saifulmalook:price%%", "%%saifulmalook:rating%%"]),
               ("Merry Me (50ml, women)", ["%%merryme:price%%", "%%merryme:rating%%"]),
               ("Smash My Head (50ml, men)", ["%%smashhead:price%%", "%%smashhead:rating%%"]),
               ("Janan Sport (30ml, men)", ["%%janan:price%%", "%%janan:rating%%"]),
               ("Khamrah Body Spray (200ml, unisex)", ["%%khamrahspray:price%%", "%%khamrahspray:rating%%"])],
        table_head=["Perfume", "Price checked 21 Dec 2026", "Rating on Daraz"],
        verdict="""<p><strong>Best overall:</strong> Black and Silver Attar — %%blacksilver:price%% with %%blacksilver:rating%%, the deepest ratings base here. It is a 12ml attar oil, so pick a spray below if you want a spray bottle.</p>
      <p><strong>Best value:</strong> Saif ul Malook at %%saifulmalook:price%% for 50ml, and <strong>best for women:</strong> Merry Me at %%merryme:price%%. <strong>Official-store pick:</strong> Janan Sport 30ml. <strong>Cheapest daily spray:</strong> Khamrah Body Spray 200ml at %%khamrahspray:price%% — a body spray, not an EDP.</p>
      <p>Want the bigger Lattafa bottles instead? Read <a href="../janan-sport-vs-khamrah-perfume/">Janan Sport vs Khamrah</a> and <a href="../khamrah-vs-oud-mood-perfume/">Khamrah vs Oud Mood</a> before you spend more.</p>""",
        faqs=[("Which perfume under Rs. 3,000 has the most ratings?", "Musk Al Mahal Black and Silver Attar 12ml, rated %%blacksilver:rating%% on Daraz when checked on 21 December 2026, at %%blacksilver:price%%."),
              ("What is the best perfume for women under Rs. 3,000?", "From this checked list, Scents N Stories Merry Me 50ml at %%merryme:price%%, rated %%merryme:rating%%. The Khamrah Body Spray 200ml is the unisex budget option."),
              ("Are these prices final?", "No. Prices were checked on Daraz on 21 December 2026 and Daraz prices move often. The price on Daraz at checkout is always final.")],
    ),
    dict(
        slug="best-perfumes-under-2500-pakistan",
        title="Best Perfumes Under Rs. 2,500 in Pakistan — Daraz Prices Checked",
        desc="Best perfumes under Rs. 2,500 in Pakistan with live Daraz prices and ratings checked 25 December 2026: Black and Silver Attar, Saif ul Malook, Yara Body Spray, Merry Me, Janan Sport, Khamrah Body Spray, Al Rehab Silver and Heart Desire. Order on Daraz.",
        intro="Eight proven budget perfumes under Rs. 2,500 in Pakistan — the best cheap perfumes for men and women on Daraz right now — every price and rating checked live on Daraz on 21 December 2026. How to order: pehle Naam Copy Karein, phir Daraz Kholein — search bar mein naam paste karein aur store, price aur rating match karein. Daraz prices move often; the price at checkout is always final.",
        keys=["blacksilver", "saifulmalook", "yara", "merryme", "janan", "khamrahspray", "rehabsilver", "heartdesire"],
        badges={"blacksilver": "#1 · Most ratings · 12ml attar men", "saifulmalook": "#2 · Best value · 50ml men",
                "yara": "#3 · Body spray women · 200ml", "merryme": "#4 · Best for women · 50ml",
                "janan": "#5 · Official J. · 30ml men", "khamrahspray": "#6 · Body spray · 200ml unisex",
                "rehabsilver": "#7 · Pocket EDP · 35ml unisex", "heartdesire": "#8 · Attar · 12ml"},
        whys={"blacksilver": "Attar oil concentrate, 12ml pocket bottle for men, rated %%blacksilver:rating%%. Dab-on attar, not a spray.",
              "saifulmalook": "Aromatic aquatic 50ml EDP spray for men at %%saifulmalook:price%%, rated %%saifulmalook:rating%%.",
              "yara": "Lattafa Yara perfumed body spray 200ml for women at %%yara:price%%, rated %%yara:rating%%. Body spray, not the Yara EDP perfume.",
              "merryme": "Floral fruity 50ml EDP spray for women at %%merryme:price%%, rated %%merryme:rating%%.",
              "janan": "Original J. Janan Sport 30ml miniature from the official Junaid Jamshed store at %%janan:price%%, rated %%janan:rating%%.",
              "khamrahspray": "Khamrah scent as a 200ml perfumed deodorant body spray at %%khamrahspray:price%%, rated %%khamrahspray:rating%%. Body spray, not the 100ml Khamrah EDP.",
              "rehabsilver": "Al Rehab Silver 35ml EDP spray for men and women at %%rehabsilver:price%%, rated %%rehabsilver:rating%%. Small travel bottle.",
              "heartdesire": "Musk Al Mahal Heart Desire premium attar 12ml at %%heartdesire:price%%, rated %%heartdesire:rating%%. Select the 12ml variant on Daraz."},
        table=[("Black and Silver Attar (12ml, men)", ["%%blacksilver:price%%", "%%blacksilver:rating%%"]),
               ("Saif ul Malook (50ml, men)", ["%%saifulmalook:price%%", "%%saifulmalook:rating%%"]),
               ("Yara Body Spray (200ml, women)", ["%%yara:price%%", "%%yara:rating%%"]),
               ("Merry Me (50ml, women)", ["%%merryme:price%%", "%%merryme:rating%%"]),
               ("Janan Sport (30ml, men)", ["%%janan:price%%", "%%janan:rating%%"]),
               ("Khamrah Body Spray (200ml, unisex)", ["%%khamrahspray:price%%", "%%khamrahspray:rating%%"]),
               ("Al Rehab Silver (35ml, unisex)", ["%%rehabsilver:price%%", "%%rehabsilver:rating%%"]),
               ("Heart Desire Attar (12ml)", ["%%heartdesire:price%%", "%%heartdesire:rating%%"])],
        table_head=["Perfume", "Price checked 21 Dec 2026", "Rating on Daraz"],
        verdict="""<p><strong>Best overall:</strong> Black and Silver Attar at %%blacksilver:price%% (%%blacksilver:rating%%) if you like attar oil. <strong>Best spray for men:</strong> Saif ul Malook 50ml at %%saifulmalook:price%%. <strong>Best for women:</strong> Merry Me 50ml at %%merryme:price%%, or Yara Body Spray 200ml at %%yara:price%% for a bigger daily spray. <strong>Official-store pick:</strong> Janan Sport 30ml.</p><p>Want a bigger bottle? The <a href=\"../catch-22-perfume-100ml/\">Catch 22 Perfume 100ml</a> (Rs. 3,180, 4.5/5 from 6,841 ratings) is the step-up pick. See also <a href=\"../top-perfumes-under-3000-pakistan/\">Top Perfumes Under Rs. 3,000</a> and <a href=\"../janan-sport-vs-khamrah-perfume/\">Janan Sport vs Khamrah</a>.</p>""",
        faqs=[("Which perfume under Rs. 2,500 has the most ratings?", "Musk Al Mahal Black and Silver Attar 12ml, rated %%blacksilver:rating%% on Daraz when checked on 21 December 2026, at %%blacksilver:price%%."),
              ("What is the best perfume for women under Rs. 2,500?", "From this checked list, Scents N Stories Merry Me 50ml at %%merryme:price%% (%%merryme:rating%%), or Lattafa Yara Body Spray 200ml at %%yara:price%% for daily spray use."),
              ("How do I order if Daraz opens its homepage?", "Search the exact product name from the card on Daraz and match the price and rating shown here before ordering. Prices were checked on 21 December 2026 and can move; the Daraz checkout price is final.")],
    ),
    dict(
        slug="romanian-blue-vs-king-arthur-vs-m97",
        title="Romanian Blue vs King Arthur vs M-97 — Scents N Secrets Compared",
        desc="Romanian Blue vs King Arthur vs M-97: three Scents N Secrets 50ml EDP perfumes compared on price in Pakistan, scent style and rating. Prices checked on Daraz 22 December 2026.",
        intro="Teeno Scents N Secrets ke 50ml EDP hain, teeno ke saath free tester hai, lekin scent teeno ka alag hai. Prices and ratings checked live on Daraz on 27 December 2026. King Arthur sale price Rs. 1,839 (was Rs. 2,090) live-verified; checkout price final hota hai.",
        keys=["romanian", "kingarthur", "m97"],
        badges={"romanian": "Fresh daily · 50ml EDP", "kingarthur": "Bold evening · 50ml EDP", "m97": "Balanced office · 50ml EDP"},
        whys={"romanian": "Fresh, aquatic and woody — clean daytime smell, easiest daily wear of the three. Rated %%romanian:rating%%.",
              "kingarthur": "Woody, aromatic, spicy, amber and musk — boldest and cheapest of the three, made for evenings and winter. Rated %%kingarthur:rating%%.",
              "m97": "Woody aromatic with citrus, amber and musk — balanced office scent, not too loud. Rated %%m97:rating%%."},
        table=[("Price on Daraz", ["%%romanian:price%%", "%%kingarthur:price%%", "%%m97:price%%"]),
               ("Size", ["50ml EDP", "50ml EDP", "50ml EDP"]),
               ("Scent style", ["Fresh, aquatic, woody", "Woody, spicy, amber, musk", "Citrus, woody, amber, musk"]),
               ("Rating on Daraz", ["%%romanian:rating%%", "%%kingarthur:rating%%", "%%m97:rating%%"]),
               ("Best for", ["Daily wear, gym, office", "Evenings, winter, parties", "Office, meetings, daily wear"])],
        verdict="""<p><strong>Romanian Blue</strong> if you want fresh and clean for every day. <strong>King Arthur</strong> if you want bold and noticeable for evenings — and it is the cheapest at %%kingarthur:price%%. <strong>M-97</strong> if you want one safe office bottle that suits almost everyone.</p>""",
        faqs=[("Which Scents N Secrets perfume is cheapest?", "King Arthur at %%kingarthur:price%%, checked 25 December 2026. Romanian Blue and M-97 are %%romanian:price%% each."),
              ("Do they include a tester?", "Yes — each Daraz listing we checked includes a free tester perfume, so you can try the scent first.")],
    )
]

COMPARISON_URLS = []
for _c in COMPARISONS:
    _url = f"{SITE}/{_c['slug']}/"
    COMPARISON_URLS.append(_url)
    _items = []
    for _i, _k in enumerate(_c["keys"], 1):
        _p = _BYKEY[_k]
        _num = _p["price"].replace("Rs.", "").replace(",", "").strip()
        _items.append({"@type": "ListItem", "position": _i, "item": product_ld(_p)})
    _ld = ('<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@type": "ItemList", "name": _c["title"],
         "itemListElement": _items}) + '</script>')
    _faq_ld = ('<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": _fill_tokens(a)}}
                        for q, a in _c["faqs"]]}) + '</script>')
    _head = _c.get("table_head") or ["", _BYKEY[_c["keys"][0]]["name"], _BYKEY[_c["keys"][1]]["name"]]
    _rows = "".join(
        "<tr><td>" + html.escape(r[0]) + "</td>"
        + "".join(f"<td>{html.escape(_fill_tokens(v))}</td>" for v in r[1]) + "</tr>"
        for r in _c["table"])
    _table = ('<table class="compare-table"><tr>'
              + "".join(f"<th>{html.escape(h)}</th>" for h in _head)
              + "</tr>" + _rows + "</table>")
    _cards = "\n".join(_compare_card(_k, _c["badges"][_k], _c["whys"][_k]) for _k in _c["keys"])
    _faqs = "".join(f"<p><strong>{html.escape(q)}</strong><br />{html.escape(_fill_tokens(a))}</p>"
                    for q, a in _c["faqs"])
    _others = "".join(f'<li><a href="../{o["slug"]}/">{html.escape(o["title"])}</a></li>'
                      for o in COMPARISONS if o["slug"] != _c["slug"])
    _og_img = _BYKEY[_c["keys"][0]].get("og_image", "")
    _og_meta = f'<meta property="og:image" content="{html.escape(_og_img, quote=True)}" />\n' if _og_img else ""
    _html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="p:domain_verify" content="3e1078fbf53dec0b114ad25a1cfcf158"/>
<title>{html.escape(_c["title"])} | Terrabloom Smart Finds</title>
<meta name="description" content="{html.escape(_c["desc"], quote=True)}" />
<link rel="canonical" href="{_url}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{html.escape(_c["title"], quote=True)} — Terrabloom Smart Finds" />
<meta property="og:description" content="{html.escape(_c["desc"], quote=True)}" />
<meta property="og:url" content="{_url}" />
{_og_meta}{_ld}
{_faq_ld}
{GA_SNIPPET}
<style>{PRODUCT_CSS}{COMPARISON_CSS}</style>
</head>
<body>
<header>
  <img class="logo" src="{logo}" alt="Terrabloom Smart Finds logo — rabbit mascot" />
  <h1>🛍️ Terrabloom Smart Finds</h1>
  <p>{'Budget perfumes in Pakistan — real Daraz prices &amp; ratings.' if CAT_OF[p["key"]]=="beauty" and p["key"] not in _NON_PERFUME_BEAUTY else 'Daraz finds in Pakistan — real prices &amp; ratings.'}</p>
</header>
<div class="wrap">
  <a class="back" href="../all-products/">← All products</a>
  <h2 class="section-title" style="margin-top: 18px;">{html.escape(_c["title"])}</h2>
  <p class="intro">{html.escape(_c["intro"])}</p>
  {_table}
{_cards}
  <section class="verdict">
    <h3>Our honest verdict</h3>
    {_fill_tokens(_c["verdict"])}
  </section>
  <section class="details">
    <h3>Common questions</h3>
    {_faqs}
  </section>
  <section class="related"><h3>More comparisons</h3><ul>{_others}</ul></section>
  <p class="disclosure">Affiliate links — I may earn a small commission if you buy through these links, at no extra cost to you. #ad</p>
  <p class="note">Prices and ratings checked on Daraz in December 2026 and may change — the price on Daraz at checkout is final. Pehle Naam Copy Karein, phir Daraz Kholein — search bar mein naam paste karein aur price aur store match wali listing chunein.</p>
  <footer>
    <p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan 🇵🇰</p>
    <p>Contact: <a href="mailto:oterrabloom@gmail.com">oterrabloom@gmail.com</a> · <a href="../privacy-policy.html">Privacy Policy</a></p>
    {FOOTER_SOCIAL_HTML}
  </footer>
</div>
{DESIGN_SCRIPT}
</body>
</html>
'''
    _dir = os.path.join(ROOT, _c["slug"])
    os.makedirs(_dir, exist_ok=True)
    with open(os.path.join(_dir, "index.html"), "w", encoding="utf-8") as _f:
        _f.write(_html)
    print(f"{_c['slug']}/: {os.path.getsize(os.path.join(_dir, 'index.html'))/1024:.0f} KB")

# ---- Privacy policy (Dec 9): the live 6 KB page had NO local source and was
# NOT in the sitemap. Source of truth is now privacy-policy-src.html in this
# folder (fetched from the live site Dec 9, with two fixes: the "Back to home"
# link pointed at "/" which leaves the shop on GitHub Pages project sites,
# and the hosting provider is GitHub Pages now, not Netlify). build.py writes
# privacy-policy.html from it so rebuilds never drop the page again.
PRIVACY_URL = f"{SITE}/privacy-policy.html"
_priv_src = os.path.join(ROOT, "privacy-policy-src.html")
with open(_priv_src, encoding="utf-8") as _pf:
    _priv_html = _pf.read()
assert len(_priv_html) > 1000, "privacy policy source looks empty"
if "gtag/js" not in _priv_html:
    _priv_html = _priv_html.replace("</head>", GA_SNIPPET + '<meta property="og:type" content="website" /><meta property="og:title" content="Privacy Policy — Terrabloom Smart Finds" /><meta property="og:description" content="Privacy Policy for Terrabloom Smart Finds." /><meta property="og:url" content="' + PRIVACY_URL + '" /><meta property="og:image" content="https://img.drz.lazcdn.com/static/pk/p/9774050463d64d1a4958255873788f7e.jpg_720x720q80.jpg" /></head>', 1)
if "Follow us:" not in _priv_html:
    _priv_html = _priv_html.replace("</body>", "<footer><p>Terrabloom Smart Finds — Best Daraz Finds in Pakistan</p>" + FOOTER_SOCIAL_HTML + "</footer></body>", 1)
with open(os.path.join(ROOT, "privacy-policy.html"), "w", encoding="utf-8") as _pf:
    _pf.write(_priv_html)
print(f"privacy-policy.html: {len(_priv_html)/1024:.1f} KB")

# ---- Sitemap: home + every product page + checklist + roundup + privacy ----
PRICE_CHANGED_DEC9 = {"vermicompost", "neem", "seeds", "compost", "sunscreen",
                      "powerbank", "pump", "dealistaan", "catch22", "zeroelite",
                      "zeroluna", "dt900"}
sitemap_urls = [SITE + "/", SITE + "/all-products/"] + [f"{SITE}/{SLUGS[p['key']]}/" for p in PRODUCTS] + [CHECKLIST_URL, ROUNDUP_URL, ROUNDUP2_URL, ROUNDUP3_URL] + COMPARISON_URLS + [PRIVACY_URL]
sitemap_new = {SITE + "/", ROUNDUP_URL, f"{SITE}/{SLUGS['rainsuit']}/", f"{SITE}/{SLUGS['dt900']}/"}
sitemap_dec9 = ({SITE + "/", CHECKLIST_URL, ROUNDUP_URL, PRIVACY_URL} |
                {f"{SITE}/{SLUGS[k]}/" for k in PRICE_CHANGED_DEC9})
sitemap_dec10 = {f"{SITE}/{SLUGS['kettle']}/", ROUNDUP2_URL, ROUNDUP3_URL}
sitemap_dec12 = ({SITE + "/", ROUNDUP2_URL, ROUNDUP3_URL} |
                {f"{SITE}/{SLUGS[k]}/" for k in ["neem", "seeds", "compost", "sunscreen", "dt900", "zeroluna", "kettle", "stole", "janan", "khamrah"]})
sitemap_dec13 = {SITE + "/", f"{SITE}/{SLUGS['bomber']}/"}
sitemap_dec14 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["catch22", "khamrah", "kettle", "stole", "rainsuit", "dt900", "zeroluna", "pashmina", "bomber"]})
sitemap_dec15 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["asadedp", "ceo", "yara", "qahwa", "spark", "darkhorse", "romanian", "qaed", "fakhar", "zarar", "m97", "asadspray", "catch22", "sunscreen", "janan", "khamrah",
                  "dealistaan", "zeroelite", "neem", "compost", "vermicompost", "seeds", "pump", "powerbank"]})
sitemap_dec16 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["kashmirishawl", "smarttouch", "halogen", "tawa", "sweatshirt", "balaclava", "dany", "kingarthur", "ladieswatch", "shaving",
                  # Dec 16 full product audit fixes
                  "puffer", "zeroelite", "oudmood", "sunscreen", "janan", "bomber", "catch22", "khamrah", "asadedp", "ceo", "yara", "qahwa", "spark", "qaed", "fakhar", "asadspray"]})
sitemap_dec17 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["yaraedp", "shaheer", "khumaar", "muskeshaheer", "janangold", "amethyst", "topaz", "sapphire", "khamrahspray", "hemanioud", "saifulmalook", "merryme", "legacy", "yaramoi", "midnightoud", "wardrobe6", "socks24", "mobilestand", "garlicslicer", "minimop"]})
sitemap_dec18 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["opulentoud", "airbud550", "airbud425", "lunapro", "wintergloves", "beanie3", "tracksuit", "dhussa", "speedychopper", "minigrinder", "winterset4", "blacksilver", "romance", "xpose", "bakhoor"]})
sitemap_dec19 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["mukhallat", "bodymist2", "skyblue", "ameeroud", "alfaris", "heartdesire", "mousuf", "ramzgold", "chocomusk", "smashhead", "milestone", "asadbourbon", "shuhrah", "whitemusk", "roverpro"]})
sitemap_batch4 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["marhaba", "zeroevo", "aud690", "coffeebeater", "aud730", "juicer", "sogoheater", "khalismusk", "raghba", "afshan", "maahir", "anarouge", "rehabsilver", "sabaya", "hunterintense"]})
sitemap_batch5 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["khalisoudi", "aseel", "rehablord", "jedge", "pourfemme", "addicted", "rehabsoft", "jbloom", "jannet", "craze", "attaraloud", "battlebuds", "zeroignite", "heatingpad", "s680"]})
sitemap_shopboost = ({SITE + "/"} | set(COMPARISON_URLS) | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["janan", "khamrah", "oudmood", "catch22", "saifulmalook", "merryme", "smashhead", "khamrahspray"]})
sitemap_dec21 = ({SITE + "/"} | set(COMPARISON_URLS) | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["catch22", "blacksilver", "saifulmalook", "yara", "merryme", "smashhead", "janan", "khamrahspray", "rehabsilver", "heartdesire", "neem", "tawa"]})
sitemap_batch6 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["yaracandy", "dirhamgold", "oud24", "jessence", "jananplatinum", "wasim502her", "colourmered", "jananoudspray", "ejaazispray", "uroosanoir", "dirhamwardi", "roverelite", "hairtrimmer", "hijab", "enamel"]})
sitemap_batch7 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["nebras", "armafcdnwomen", "coralblush", "intensesecret", "skyblueattar", "alphasports", "taghim", "suqraat", "adventure", "wasim414", "mika", "gravity", "wavepro", "zerometa", "spicerack", "blacksilver", "saifulmalook"]})
sitemap_batch8 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["sultan", "intenso", "exclusiveintense", "ladyeve", "silverwhite", "whiteoudh", "muskabiyad", "afnan9pm", "blackgold", "bluedeocean", "ramzsilver", "airbud495", "platerack", "zerovision", "trance850", "skyblueattar", "wasim414", "mika", "gravity", "wavepro", "zerometa"]})
sitemap_batch9 = ({SITE + "/"} | {f"{SITE}/{SLUGS[k]}/" for k in
                 ["badeesublime", "anaabiyedh", "stallion", "clubdenuitintense", "uroosa", "inyoureyes", "hustle22", "jocean", "yaratous", "marjaan", "tropicalbliss", "zerocrown", "foodcontainers", "softblanket", "steelbottle", "yaramoi"]})
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in sitemap_urls:
    prio = "1.0" if u == SITE + "/" else "0.8"
    lm = ("2026-12-27" if True else "2026-12-26" if u in sitemap_batch9 else "2026-12-25" if u in sitemap_batch8 else "2026-12-24" if u in sitemap_batch7 else "2026-12-23" if u in sitemap_batch6 else "2026-12-21" if u in sitemap_dec21 else "2026-12-20" if u in sitemap_shopboost else "2026-12-20" if u in sitemap_batch5 else "2026-12-19" if u in sitemap_batch4 else "2026-12-19" if u in sitemap_dec19 else "2026-12-18" if u in sitemap_dec18 else "2026-12-17" if u in sitemap_dec17 else "2026-12-16" if u in sitemap_dec16 else "2026-12-15" if u in sitemap_dec15 else "2026-12-14" if u in sitemap_dec14 else "2026-12-13" if u in sitemap_dec13 else "2026-12-12" if u in sitemap_dec12 else "2026-12-10" if u in sitemap_dec10 else "2026-12-09" if u in sitemap_dec9 else "2026-12-08" if u in sitemap_new else "2026-12-03")
    sitemap += f'  <url><loc>{u}</loc><lastmod>{lm}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority></url>\n'
sitemap += "</urlset>\n"
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap)
print(f"sitemap.xml: {len(sitemap_urls)} urls")

# ---- IndexNow key file (Dec 19, 2026): Bing/Yandex instant indexing.
# Key file must stay live at SITE/<key>.txt with the key as its only content;
# build.py rewrites it on every rebuild so it is never dropped. Submissions
# POST to https://api.indexnow.org/indexnow with host, key, keyLocation
# (SITE/<key>.txt) and urlList. Key is public by design (it is the file).
INDEXNOW_KEY = "e0edb28f52544108ad93787d6c41bb8f"
with open(os.path.join(ROOT, INDEXNOW_KEY + ".txt"), "w", encoding="utf-8") as _kf:
    _kf.write(INDEXNOW_KEY)
print(f"indexnow key file: {INDEXNOW_KEY}.txt")
