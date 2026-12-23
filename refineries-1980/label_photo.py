"""Basra and Abadan burning in one frame, 28 September 1980.

Downloads the US Geological Survey's free preview of one declassified spy-satellite frame, raises the contrast,
crops it and adds our labels.

    pip install -r requirements.txt
    python label_photo.py

Writes out/basra-abadan.jpg. No account or key is needed.
"""

import os
import urllib.request

import matplotlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

FRAME = "D3C1216-300815F018"
URL = f"https://ims.cr.usgs.gov/browse/declass3/1216-3/00815/F/{FRAME}.jpg"
SCALE = 14  # metres per preview pixel near the river, approximate
YELLOW, DARK, GREY = (255, 214, 0), (16, 16, 16), (200, 200, 200)
WIDTH = 2400
BOX = (900, 120, 6300, 1830)  # the part of the preview shown, in its own pixels
ZOOM = WIDTH / (BOX[2] - BOX[0])
FONTS = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")


def font(size, bold=False):
    return ImageFont.truetype(os.path.join(FONTS, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)


def stretch(piece):
    return ImageOps.autocontrast(piece, cutoff=0.4).convert("RGB")


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    raw = f"data/{FRAME}.jpg"
    if not os.path.exists(raw):
        ask = urllib.request.Request(URL, headers={"User-Agent": "archive-check/1.0"})
        with urllib.request.urlopen(ask, timeout=120) as reply:
            body = reply.read()
        with open(raw, "wb") as f:
            f.write(body)
    photo = Image.open(raw).convert("L")

    wide = stretch(photo.crop(BOX)).resize((WIDTH, int((BOX[3] - BOX[1]) * ZOOM)), Image.LANCZOS)
    high = wide.height
    page = Image.new("RGB", (WIDTH, 120 + high + 20 + 800 + 110), DARK)
    draw = ImageDraw.Draw(page)
    title = "28 September 1980: smoke at Basra (Iraq) and Abadan (Iran) in one spy-satellite frame"
    draw.text((24, 16), title, font=font(44, True), fill="white")
    under = "US KH-9 HEXAGON satellite, six days after the Iran-Iraq war began. North is roughly up."
    draw.text((24, 76), under, font=font(28), fill=GREY)
    page.paste(wide, (0, 120))

    def label(x, y, text, dx, dy):
        px, py = (x - BOX[0]) * ZOOM, (y - BOX[1]) * ZOOM + 120
        tx, ty = px + dx, py + dy
        w = draw.textlength(text, font=font(28, True))
        draw.line([(px, py), (tx + (0 if dx > 0 else w), ty + 18)], fill=YELLOW, width=3)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], outline=YELLOW, width=3)
        draw.rectangle([tx - 8, ty - 4, tx + w + 8, ty + 38], fill=DARK)
        draw.text((tx, ty), text, font=font(28, True), fill=YELLOW)

    label(1590, 1245, "Basra refinery, Az Zubayr (Iraq)", 60, -110)
    label(4850, 1000, "Khorramshahr", -120, -150)
    label(5700, 1600, "Abadan (Iran)", -420, 40)
    label(3300, 880, "Shatt al-Arab river", -160, -190)

    bar, x0, y0 = 10000 / SCALE * ZOOM, 60, 120 + high - 50
    draw.rectangle([x0 - 16, y0 - 44, x0 + bar + 16, y0 + 18], fill=DARK)
    draw.line([(x0, y0), (x0 + bar, y0)], fill="white", width=8)
    draw.text((x0, y0 - 40), "about 10 km", font=font(26), fill="white")

    top = 120 + high + 20
    details = (((1150, 1000, 2350, 1800), "Detail: Basra refinery"), ((5300, 1030, 6500, 1830), "Detail: Abadan"))
    for k, (box, text) in enumerate(details):
        x = k * 1210
        page.paste(stretch(photo.crop(box)).resize((1190, 793), Image.LANCZOS), (x, top))
        w = draw.textlength(text, font=font(28, True))
        draw.rectangle([x + 10, top + 10, x + 22 + w, top + 52], fill=DARK)
        draw.text((x + 16, top + 14), text, font=font(28, True), fill=YELLOW)

    credit = f"Credit: U.S. Geological Survey. Declassified frame {FRAME}, free online preview (not a full-resolution scan)."
    note = "Contrast stretched, cropped and labelled by us. Vertical bands are in the preview file. Place names matched to OpenStreetMap, approximate."
    draw.text((24, top + 810), credit, font=font(26), fill="white")
    draw.text((24, top + 850), note, font=font(26), fill=GREY)
    page.save("out/basra-abadan.jpg", quality=88)
    print("out/basra-abadan.jpg", page.size)


if __name__ == "__main__":
    main()
