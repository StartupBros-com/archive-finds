"""V1675 Herculis on Harvard plates of February 1935.

Fetches small cut-outs of five plates from Harvard's public archive, lines each one up with
its own catalogued stars, and measures what is at the place of V1675 Her.

    pip install -r requirements.txt
    python check_plates.py

Writes out/v1675her_1935.png and out/v1675her_1935.json. No account or key is needed.
The place of V1675 Her is never used to line a plate up.
"""

import base64
import gzip
import io
import json
import os
import urllib.parse
import urllib.request
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore")

RA, DEC = 241.25565, 20.51583  # catalogue place of V1675 Her (J2000)
PIX = 1.44  # arcsec per pixel
N = 2400  # side of the working image
BIG, SMALL = "3-inch Ross-Fecker camera", "a second, smaller camera"
SETTINGS = {
    # camera: (filter width, search box for bright stars, search box at the target), in pixels.
    # The small camera's star images are about 45 pixels wide, so it gets a wider filter.
    BIG: (9, 9, 4),
    SMALL: (24, 14, 8),
}
PLATES = {
    # plate: (camera, middle of exposure, error of the archive's pointing in arcsec east and north).
    # The archive's automatic pointing of ai31990 is off by a quarter of a degree. We found that with a
    # wider search. It is only a starting point here: measure() finds the exact line-up from the stars.
    "ai31990": (SMALL, "1 February 1935, 08:25 UT", (906, -51)),
    "rh06441": (BIG, "6 February 1935, 10:14 UT", (0, 0)),
    "ai32001": (SMALL, "7 February 1935, 09:39 UT", (0, 0)),
    "rh06447": (BIG, "7 February 1935, 10:00 UT", (0, 0)),
    "rh06556": (BIG, "26 April 1935, 06:44 UT", (0, 0)),
}


def get(url, data=None):
    head = {"User-Agent": "plate-check/1.0", "Content-Type": "application/json"}
    for turn in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data, head), timeout=60).read()
        except Exception:
            if turn == 3:
                raise


def cutout(job):
    plate, i, j = job
    name = f"data/{plate}_{i}{j}.fits.gz"
    if not os.path.exists(name):
        east, north = PLATES[plate][2]
        dec = DEC + (j - 1) * 0.30 + north / 3600
        ra = RA + ((i - 1) * 0.30 + east / 3600) / np.cos(np.radians(DEC))
        body = json.dumps(dict(plate_id=plate, solution_number=0, center_ra_deg=ra, center_dec_deg=dec))
        raw = get("https://api.starglass.cfa.harvard.edu/public/dasch/dr7/cutout", body.encode())
        raw = base64.b64decode(json.loads(raw))
        with open(name, "wb") as f:
            f.write(raw if raw[:2] == b"\x1f\x8b" else gzip.compress(raw))
    hdu = [h for h in fits.open(io.BytesIO(gzip.open(name).read())) if h.data is not None][0]
    return plate, hdu.data.astype(float), WCS(hdu.header)


def flat(ra, dec):
    """Sky to pixels: east left, north up, V1675 Her's catalogue place at the centre."""
    r0, d0, r, d = np.radians(RA), np.radians(DEC), np.radians(ra), np.radians(dec)
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(r - r0)
    x = np.cos(d) * np.sin(r - r0) / c
    y = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)) / c
    k = np.degrees(1) * 3600 / PIX
    return N / 2 - x * k, N / 2 + y * k


def catalogue():
    """ATLAS-REFCAT2 stars moved back to 1935, with an approximate blue magnitude."""
    name = "data/refcat2.tsv"
    if not os.path.exists(name):
        q = {"-source": "J/ApJ/867/105/refcat2", "-c": f"{RA} +{DEC}", "-c.bm": "100x100", "gmag": "<14.5"}
        q.update({"-out": "RA_ICRS,DE_ICRS,gmag,rmag,pmRA,pmDE", "-out.max": "20000"})
        path = "/viz-bin/asu-tsv?" + urllib.parse.urlencode(q)
        try:
            raw = get("https://vizier.cds.unistra.fr" + path)
            assert raw.count(b"\n2") > 100
        except Exception:
            raw = get("https://vizier.cfa.harvard.edu" + path)
        with open(name, "wb") as f:
            f.write(raw)
    rows = [line.split("\t") for line in open(name) if line[:1].isdigit()]
    t = np.array([[float(v.strip() or "nan") for v in r] for r in rows])
    t = t[np.isfinite(t[:, 2]) & np.isfinite(t[:, 3])]
    ra, dec, g, r, pmra, pmdec = np.nan_to_num(t).T
    years = 1935.1 - 2015.5
    ra = ra + pmra * years / 3.6e6 / np.cos(np.radians(dec))
    dec = dec + pmdec * years / 3.6e6
    return np.stack(flat(ra, dec), 1), g + 0.213 + 0.587 * (g - r)


def measure(plate, tiles, stars, blue):
    camera, _, (east, north) = PLATES[plate]
    width, box, reach_here = SETTINGS[camera]
    img = np.full((N, N), np.nan)
    for d, w in tiles:
        ny, nx = d.shape
        cx, cy = flat(*[float(v) for v in w.pixel_to_world_values((nx - 1) / 2, (ny - 1) / 2)])
        x0, y0 = int(round(cx + east / PIX - nx / 2)), int(round(cy - north / PIX - ny / 2))
        a, b, e, f = max(0, y0), max(0, x0), min(N, y0 + ny), min(N, x0 + nx)
        new, old = d[a - y0 : e - y0, b - x0 : f - x0], img[a:e, b:f]
        img[a:e, b:f] = np.where(np.isnan(old) & (new > 0), new, old)
    good = np.isfinite(img)
    d = np.where(good, img, np.nanmedian(img))
    sky = ndimage.uniform_filter(ndimage.median_filter(d[::4, ::4], 25), 9)
    d = d - ndimage.zoom(sky, 4, order=1)[:N, :N]
    s = ndimage.gaussian_filter(d, width / 2.355) - ndimage.gaussian_filter(d, 3 * width / 2.355)
    s /= 1.4826 * np.median(np.abs(s[good] - np.median(s[good])))

    # Line up. Slide the catalogue over the plate, adding up the plate's strength at every star brighter
    # than blue magnitude 13. The right shift stands out. Then a linear fit on the brightest stars.
    reach = 170
    total = np.zeros((2 * reach + 1, 2 * reach + 1))
    for x, y in np.rint(stars[blue < 13]).astype(int):
        if reach < x < N - reach - 1 and reach < y < N - reach - 1:
            total += np.log1p(np.clip(s[y - reach : y + reach + 1, x - reach : x + reach + 1], 0, None))
    dy, dx = np.unravel_index(total.argmax(), total.shape)
    yy, xx = np.indices(total.shape)
    runner_up = total[np.hypot(yy - dy, xx - dx) > max(20, 3 * width)].max()
    place = stars + (dx - reach, dy - reach)
    grid = np.c_[(stars - N / 2) / 1000, np.ones(len(stars))]
    for _ in range(3):
        spots, rows = [], []
        for k in np.nonzero(blue < 11.9)[0]:
            x, y = (int(round(v)) for v in place[k])
            if 30 < np.hypot(*(stars[k] - N / 2)) < 900 and 20 < x < N - 20 and 20 < y < N - 20:
                w = s[y - box : y + box + 1, x - box : x + box + 1]
                if w.max() > 6:
                    q = np.unravel_index(w.argmax(), w.shape)
                    spots.append((x - box + q[1], y - box + q[0]))
                    rows.append(grid[k])
        spots, rows = np.array(spots, float), np.array(rows)
        fit = np.linalg.lstsq(rows, spots, rcond=None)[0]
        place = grid @ fit
    scatter = float(np.sqrt(((rows @ fit - spots) ** 2).sum(1).mean())) * PIX
    target = np.array([0, 0, 1.0]) @ fit

    def strength(p, r=reach_here):
        x, y = (int(round(v)) for v in p)
        if not (14 < x < N - 14 and 14 < y < N - 14 and good[y - 9 : y + 10, x - 9 : x + 10].all()):
            return None
        return float(s[y - r : y + r + 1, x - r : x + r + 1].max())

    here = strength(target)
    rng, near, empty = np.random.default_rng(7), cKDTree(place[blue < 14.6]), []
    while len(empty) < 4000:
        p = target + rng.uniform(-840, 840, 2)
        v = strength(p) if near.query(p)[0] > 30 and np.hypot(*(p - target)) > 30 else None
        if v is not None:
            empty.append(v)
    empty = np.array(empty)
    limit = float(np.percentile(empty, 99))
    known = [(b, strength(p)) for p, b in zip(place, blue) if 10.5 < b < 14.4 and np.hypot(*(p - target)) < 1000]
    known = np.array([k for k in known if k[1] is not None])
    seen = {}
    for lo in (11.5, 12.0, 12.5, 13.0, 13.5):
        k = known[(known[:, 0] >= lo) & (known[:, 0] < lo + 0.5)]
        if len(k):
            seen[f"{lo}-{lo + 0.5}"] = f"{int((k[:, 1] > limit).sum())} of {len(k)}"
    use = known[(known[:, 0] > 11) & (known[:, 0] < 13.6)]
    curve = np.polyfit(np.log(np.clip(use[:, 1], 1, None)), use[:, 0], 1)
    out = dict(
        archive_pointing_error_arcsec_east_north=[
            round(east - float(target[0] - N / 2) * PIX),
            round(north + float(target[1] - N / 2) * PIX),
        ],
        best_line_up_over_next_best=round(float(total.max() / runner_up), 2),
        stars_in_final_fit=len(rows),
        line_up_scatter_arcsec=round(scatter, 1),
        strength_at_V1675_Her=round(here, 1),
        strongest_of_4000_empty_places=round(float(empty.max()), 1),
        empty_places_as_strong=int((empty >= here).sum()),
        catalogue_stars_seen_by_blue_magnitude=seen,
    )
    if (empty >= here).mean() < 0.01:
        out["approx_blue_magnitude"] = round(float(np.polyval(curve, np.log(here))), 1)
        out["magnitude_scatter"] = round(float(np.std(use[:, 0] - np.polyval(curve, np.log(np.clip(use[:, 1], 1, None))))), 1)
    return out, d, target


def panel(d, target, title, foot, small):
    half, size = 190, 480
    x, y = (int(round(v)) for v in target)
    c = ndimage.gaussian_filter(d, 3.5 if small else 2)[y - half : y + half, x - half : x + half]
    noise = 1.4826 * np.median(np.abs(c - np.median(c)))
    grey = 255 - np.clip((c - np.median(c) + 3 * noise) / ((13 if small else 22) * noise) * 255, 0, 255)
    im = Image.fromarray(grey[::-1].astype("uint8")).resize((size, size), Image.BICUBIC).convert("RGB")
    q = ImageDraw.Draw(im)
    q.ellipse([size / 2 - 26, size / 2 - 26, size / 2 + 26, size / 2 + 26], outline=(214, 40, 40), width=3)
    box = Image.new("RGB", (size, size + 74), "black")
    box.paste(im, (0, 44))
    q = ImageDraw.Draw(box)
    q.text((10, 10), title, fill="white", font=ImageFont.load_default(21))
    q.text((10, size + 50), foot, fill=(190, 190, 190), font=ImageFont.load_default(15))
    return box


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    jobs = [(p, i, j) for p in PLATES for i in range(3) for j in range(3)]
    jobs.sort(key=lambda t: t[1:] != (1, 1))
    with ThreadPoolExecutor(5) as pool:
        ready = pool.submit(catalogue)
        got = list(pool.map(cutout, jobs))
        stars, blue = ready.result()
    result, panels = {}, []
    for plate, (camera, when, _) in PLATES.items():
        r, d, target = measure(plate, [t[1:] for t in got if t[0] == plate], stars, blue)
        result[plate] = dict(camera=camera, exposure_middle=when, **r)
        panels.append(panel(d, target, when, f"Plate {plate}, {camera}", plate.startswith("ai")))
    w, h = panels[0].size
    sheet = Image.new("RGB", (len(panels) * (w + 6) - 6, h), (0, 80, 200))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * (w + 6), 0))
    sheet.save("out/v1675her_1935.png")
    text = json.dumps(result, indent=1)
    with open("out/v1675her_1935.json", "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
