"""Dust from the meteor of 7 February 2022 off Namibia, in public Meteosat pictures.

Fetches the 20:00 and 20:15 UTC pictures from two satellites, redraws them side by side, and works out
the place and height of the pink spot from the two lines of sight.

    pip install -r requirements.txt
    python before_after.py

Writes out/namibia_2022.png and out/namibia_2022.json. No account or key is needed.
"""

import json
import os
import urllib.request

import matplotlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.optimize import least_squares

SOUTH, WEST, STEP, SIDE = -32.7, 7.4, 0.01, 800  # the part of the map fetched, in degrees and pixels
NASA = (-28.7, 11.4, 26.5)  # latitude, longitude, height in km, from NASA's fireball list
SATELLITES = {
    # service name: (label, longitude the satellite sat over in February 2022)
    "msg_fes": ("Meteosat over 0°", 0.0),
    "msg_iodc": ("Meteosat over the Indian Ocean", 41.5),
}
TIMES = ("20:00", "20:15")
FONT = os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf")


def picture(service, time):
    name = f"data/{service}_{time.replace(':', '')}.png"
    if not os.path.exists(name):
        box = f"{SOUTH},{WEST},{SOUTH + SIDE * STEP:.1f},{WEST + SIDE * STEP:.1f}"
        url = (
            f"https://view.eumetsat.int/geoserver/{service}/ows?service=WMS&version=1.3.0&request=GetMap"
            f"&layers=rgb_dust&styles=&crs=EPSG:4326&bbox={box}&width={SIDE}&height={SIDE}"
            f"&format=image/png&time=2022-02-07T{time}:00.000Z"
        )
        ask = urllib.request.Request(url, headers={"User-Agent": "archive-check/1.0"})
        with urllib.request.urlopen(ask, timeout=120) as reply:
            body = reply.read()
        if body[:4] != b"\x89PNG":
            raise SystemExit(f"EUMETSAT did not send a picture for {service} {time}: {body[:300]}")
        with open(name, "wb") as f:
            f.write(body)
    return Image.open(name).convert("RGB")


def spot(image):
    """The strongest patch near the blast that is redder and less green than its surroundings: strength, place, pixel."""
    a = np.asarray(image, float)
    score = a[..., 0] - a[..., 1]
    around = ndimage.zoom(ndimage.median_filter(score[::4, ::4], 25), 4, order=0)
    top, left = 340, 320  # look within about 70 km of NASA's position, clear of the clouds to the north-east
    extra = (score - around)[top:460, left:480]
    parts, count = ndimage.label(extra > extra.max() / 2)
    best = 1 + np.argmax(ndimage.sum(extra, parts, range(1, count + 1)))
    y, x = ndimage.center_of_mass(np.where(parts == best, extra, 0))
    y, x = y + top, x + left
    return round(extra.max()), SOUTH + SIDE * STEP - (y + 0.5) * STEP, WEST + (x + 0.5) * STEP, int(y), int(x)


def seen_from(lat, lon, height, satellite):
    """Where a point at this height appears on the map, seen from a satellite over this longitude."""
    a, b = 6378.137, 6356.752
    e2 = 1 - (b / a) ** 2
    p, q, s = np.radians([lat, lon, satellite])
    n = a / np.sqrt(1 - e2 * np.sin(p) ** 2)
    flat = (n + height) * np.cos(p)
    point = np.array([flat * np.cos(q), flat * np.sin(q), (n * (1 - e2) + height) * np.sin(p)])
    eye = 42164.0 * np.array([np.cos(s), np.sin(s), 0])
    ray, scale = point - eye, np.array([1 / a, 1 / a, 1 / b])
    u, v, w = ((ray * scale) ** 2).sum(), 2 * (eye * ray * scale**2).sum(), ((eye * scale) ** 2).sum() - 1
    x, y, z = eye + ray * (-v - np.sqrt(v * v - 4 * u * w)) / (2 * u)
    return np.degrees(np.arctan2(z, (1 - e2) * np.hypot(x, y))), np.degrees(np.arctan2(y, x))


def km(north, east):
    return np.array([north * 110.9, east * 111.32 * np.cos(np.radians(NASA[0]))])


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    result, found, tiles = {}, {}, {}
    for service, (label, _) in SATELLITES.items():
        before, after = (picture(service, t) for t in TIMES)
        strength, lat, lon, y, x = spot(after)
        found[service] = lat, lon
        result[label] = {
            "strongest_spot_near_blast_at_20:00": spot(before)[0],
            "strongest_spot_near_blast_at_20:15": strength,
            "where_it_appears_at_20:15_lat_lon": [round(lat, 2), round(lon, 2)],
            "red_green_blue_there_at_20:00": list(before.getpixel((x, y))),
            "red_green_blue_there_at_20:15": list(after.getpixel((x, y))),
        }
        tiles[service] = (before, after, x, y)

    def miss(guess):
        off = []
        for service, (_, over) in SATELLITES.items():
            lat, lon = seen_from(*guess, over)
            off += list(km(lat - found[service][0], lon - found[service][1]))
        return off

    fit = least_squares(miss, [NASA[0], NASA[1], 20])
    lat, lon, height = fit.x
    result["from_both_satellites"] = {
        "lat_lon": [round(lat, 2), round(lon, 2)],
        "height_km": round(height, 1),
        "distance_from_nasa_position_km": round(float(np.hypot(*km(lat - NASA[0], lon - NASA[1]))), 1),
        "north_south_disagreement_km": round(abs(fit.fun[0] - fit.fun[2]), 1),
    }

    half, size, top = 100, 760, 70
    page = Image.new("RGB", (2 * size + 20, 2 * (size + top) + 60), "black")
    draw = ImageDraw.Draw(page)
    for row, (service, (before, after, x, y)) in enumerate(tiles.items()):
        for col, (time, image) in enumerate(zip(TIMES, (before, after))):
            left, down = col * (size + 20), row * (size + top)
            piece = image.crop((x - half, y - half, x + half, y + half)).resize((size, size), Image.NEAREST)
            page.paste(piece, (left, down + top))
            draw.text((left + 14, down + 10), f"{time} UTC", font=ImageFont.truetype(FONT, 28), fill="white")
            draw.text((left + 14, down + 42), SATELLITES[service][0], font=ImageFont.truetype(FONT, 20), fill=(190, 190, 190))
            cx, cy = left + size / 2, down + top + size / 2
            draw.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], outline="white", width=3)
    credit = "Infrared false colour, 7 February 2022. Contains modified EUMETSAT Meteosat product 2022. Cropped, enlarged and marked by us."
    draw.text((14, page.height - 44), credit, font=ImageFont.truetype(FONT, 20), fill="white")
    page.save("out/namibia_2022.png")
    text = json.dumps(result, indent=1, ensure_ascii=False)
    with open("out/namibia_2022.json", "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
