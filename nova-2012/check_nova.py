"""V5592 Sagittarii (Nova Sagittarii 2012 No. 4) in the STEREO spacecraft's wide-angle cameras.

Reads a small strip from each picture in NASA's public STEREO archive, lines the pictures up on the sky,
subtracts the days before the eruption, and measures the brightness at the nova's place.

    pip install -r requirements.txt
    python check_nova.py

Writes out/v5592sgr_2012.png and out/v5592sgr_2012.json. No account or key is needed.
"""

import datetime as dt
import http.client
import json
import os
import re
import ssl
import threading
import warnings
from concurrent.futures import ThreadPoolExecutor

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage

warnings.filterwarnings("ignore")

RA, DEC = 275.11358, -27.74064  # the nova, from CBET 3166
HOST = "stereo-ssc.nascom.nasa.gov"
FOLDER = "/data/ins_data/secchi_hi/L2/{}/img/hi_2/{}/"
DAYS = [dt.date(2012, 6, 25) + dt.timedelta(k) for k in range(17)]
HOURS = (0, 6, 12, 18)
FIRST_REPORT = 7.496  # July 2012, UT: the earliest detection in the discovery notice, CBET 3166
FIRST_GROUND = 7.200  # a MASTER camera in Argentina, found in its pictures afterwards: vsnet-alert 14750
LAST_MISS = -1.983  # 28.017 June, fainter than about magnitude 14: CBET 3177
HALF = 75  # half-width of the picture, arcmin
RADIUS = 9  # arcmin. One camera pixel is 4.3 arcmin.

axis = np.arange(-HALF, HALF + 1.0)
X, Y = np.meshgrid(-axis, axis)  # east to the left, north up
local = threading.local()


def get(path, first=None, last=None):
    """Reuse one connection per thread. The archive takes many seconds to open each new one."""
    for turn in range(6):
        try:
            if getattr(local, "c", None) is None:
                local.c = http.client.HTTPSConnection(HOST, timeout=150, context=ssl.create_default_context())
            head = {"User-Agent": "nova-check/1.0"}
            if first is not None:
                head["Range"] = f"bytes={first}-{last}"
            local.c.request("GET", path, headers=head)
            r = local.c.getresponse()
            body = r.read()
            if r.status in (200, 206):
                return body[first : last + 1] if first is not None and r.status == 200 else body
            if r.status == 404:
                return b""
            raise OSError(r.status)
        except Exception:
            local.c = None
            if turn == 5:
                raise


def sky(x, y):
    """Arcmin on a flat picture centred on the nova, to right ascension and declination."""
    x, y, r0, d0 = np.radians(x / 60), np.radians(y / 60), np.radians(RA), np.radians(DEC)
    down = np.cos(d0) - y * np.sin(d0)
    dec = np.degrees(np.arctan((np.sin(d0) + y * np.cos(d0)) / np.hypot(x, down)))
    return np.degrees(r0 + np.arctan2(x, down)), dec


def names(job):
    craft, day = job
    page = get(FOLDER.format(craft, day.strftime("%Y%m%d"))).decode("latin1")
    found = sorted(set(re.findall(r"\d{8}_\d{6}_24h2[AB]_br11\.fts", page)))
    pick = {min(found, key=lambda n: abs(int(n[9:11]) - h)) for h in HOURS} if found else set()
    return [(craft, FOLDER.format(craft, day.strftime("%Y%m%d")) + n, n) for n in sorted(pick)]


def picture(job):
    craft, path, name = job
    keep = f"data/{craft}_{name}.npz"
    if not os.path.exists(keep):
        raw = get(path, 0, 57599)
        blocks = next(k for k in range(1, 21) if re.search(rb"END {77}", raw[(k - 1) * 2880 : k * 2880]))
        head = fits.Header.fromstring(raw[: blocks * 2880].decode("latin1"))
        wide, tall = head["NAXIS1"], head["NAXIS2"]
        px, py = WCS(head, key="A").all_world2pix(*sky(X, Y), 0, quiet=True)
        if not (px.min() > 3 and px.max() < wide - 4 and py.min() > 3 and py.max() < tall - 4):
            return None
        lo, hi = int(py.min()) - 3, int(py.max()) + 5
        size = abs(head["BITPIX"]) // 8
        start = blocks * 2880
        rows = get(path, start + lo * wide * size, start + hi * wide * size - 1)
        kind = {-32: ">f4", -64: ">f8"}[head["BITPIX"]]
        strip = np.frombuffer(rows, kind).reshape(hi - lo, wide).astype(float)
        cut = ndimage.map_coordinates(np.nan_to_num(strip), [py - lo, px], order=3)
        when = dt.datetime.fromisoformat(head["DATE-OBS"][:19]) - dt.datetime(2012, 7, 1)
        np.savez(keep, cut=cut.astype("f4"), day=1 + when.total_seconds() / 86400)
    z = np.load(keep)
    return craft, float(z["day"]), z["cut"].astype(float)


def flux(d, x=0.0, y=0.0):
    r = np.hypot(X - x, Y - y)
    return float(np.sum(d[r <= RADIUS] - np.median(d[(r > 17) & (r < 34)])) / 4.33**2)


def measure(day, cuts):
    june = day < 1
    before = np.median(cuts[june], 0)
    diff = cuts - before
    curve = np.array([flux(d) for d in diff])
    noise = float(curve[june].std())
    level = curve[june].mean() + 5 * noise
    above = curve > level
    start = next(k for k in range(len(day)) if above[k:][day[k:] < 10].all() and day[k] > 1)
    bright = (day >= 4) & (day < 6)
    report = (day >= 7) & (day < 8)
    # The same measurement at places without a bright star, 25 to 40 arcmin from the nova.
    rng, spots = np.random.default_rng(5), []
    local_peak = ndimage.maximum_filter(before - ndimage.median_filter(before, 41), 25)
    cap = np.percentile(local_peak, 60)
    after = np.median(cuts[bright], 0) - before
    while len(spots) < 300:
        a, r = rng.uniform(0, 2 * np.pi), rng.uniform(25, 40)
        x, y = r * np.cos(a), r * np.sin(a)
        if local_peak[int(round(y)) + HALF, HALF - int(round(x))] < cap:
            spots.append(flux(after, x, y))
    here = flux(after)
    r = np.hypot(X, Y)
    w = np.where(r <= 10, np.clip(after - np.median(after[(r > 17) & (r < 34)]), 0, None), 0)
    text = dict(
        pictures=len(day),
        june_scatter=round(noise, 2),
        last_picture_with_nothing_july=round(float(day[start - 1]), 2),
        first_picture_with_the_nova_july=round(float(day[start]), 2),
        brightest_picture_july=round(float(day[curve.argmax()]), 2),
        strength_4_to_6_july=round(here, 1),
        strength_7_july=round(float(np.median(curve[report])), 1),
        strongest_of_300_other_places=round(max(spots), 1),
        offset_from_nova_arcmin=round(float(np.hypot((w * X).sum(), (w * Y).sum()) / w.sum()), 1),
    )
    return text, curve


def draw(data, result):
    fig = plt.figure(figsize=(14, 12.2), facecolor="#0b1218")
    ink, dim, hot = "#eef3f5", "#9fb0ba", "#ff5a4f"
    day, cuts = data["a"]
    near = np.s_[HALF - 33 : HALF + 34, HALF - 33 : HALF + 34]
    shots = [np.median(cuts[(day >= a) & (day < b)], 0)[near] for a, b in ((0, 1.6), (4, 6))]
    lo, hi = np.percentile(shots[0], [2, 98.5])
    words = ("30 June and 1 July 2012: nothing there", "4 and 5 July 2012: a new star")
    for k, (shot, title) in enumerate(zip(shots, words)):
        a = fig.add_axes([0.045 + 0.47 * k, 0.405, 0.44, 0.505])
        a.imshow(np.clip((shot - lo) / (hi - lo), 0, 1) ** 0.8, origin="lower", cmap="gray", interpolation="bicubic")
        a.add_patch(plt.Circle((33, 33), 5.5, fill=False, color=hot, lw=2.5))
        a.set_axis_off()
        a.set_title(title, color=ink, fontsize=20, loc="left", pad=10)
    fig.text(0.045, 0.955, "NASA's STEREO-A saw this nova days before the first report from Earth", color=ink, fontsize=22, weight="bold")
    a = fig.add_axes([0.075, 0.065, 0.88, 0.265], facecolor="#0b1218")
    for craft, colour in (("a", "#ffd166"), ("b", "#6ec6ff")):
        t, c = data[craft][0], result[craft][1]
        a.plot(t, c / c[(t >= 4) & (t < 6)].mean() * 100, ".-", color=colour, lw=2, ms=7, label=f"STEREO-{craft.upper()}")
    a.axvline(FIRST_REPORT, color=hot, lw=2)
    a.text(FIRST_REPORT + 0.12, 122, "first report from Earth", color=hot, fontsize=15, va="top")
    ticks = list(range(-5, 12, 2))
    a.set_xticks(ticks, [f"{30 + t} June" if t < 1 else f"{t} July" for t in ticks])
    a.set_xlim(-5.2, 11.2)
    a.set_ylim(-12, 128)
    a.set_yticks([0], ["nothing"])
    a.tick_params(colors=dim, labelsize=13)
    for s in a.spines.values():
        s.set_color("#33444f")
    a.legend(loc="upper left", fontsize=14, labelcolor=ink, facecolor="#0b1218", edgecolor="#33444f")
    a.set_title("Brightness at the circled place, from both spacecraft (scaled to match)", color=ink, fontsize=17, loc="left")
    fig.savefig("out/v5592sgr_2012.png", dpi=100, facecolor=fig.get_facecolor())


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    with ThreadPoolExecutor(10) as pool:
        jobs = sum(pool.map(names, [(c, d) for d in DAYS for c in "ab"]), [])
        shots = [s for s in pool.map(picture, jobs) if s]
    data, result = {}, {}
    for craft in "ab":
        mine = sorted((s for s in shots if s[0] == craft), key=lambda s: s[1])
        data[craft] = np.array([s[1] for s in mine]), np.array([s[2] for s in mine])
        result[craft] = measure(*data[craft])
    draw(data, result)
    out = {f"STEREO-{c.upper()}": result[c][0] for c in "ab"}
    out["ground"] = dict(last_miss_july=LAST_MISS, first_picture_july=FIRST_GROUND, first_report_july=FIRST_REPORT)
    text = json.dumps(out, indent=1)
    with open("out/v5592sgr_2012.json", "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
