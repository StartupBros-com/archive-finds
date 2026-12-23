#!/usr/bin/env python3
"""Rebuild the pictures and numbers for meteor dust clouds seen by weather satellites.

    pip install -r requirements.txt
    python rebuild.py                 # 27 March 2025: pictures, height, shadow (about a minute)
    python rebuild.py 2023-08-05      # second cloud
    python rebuild.py 2021-07-05      # third cloud, GOES-17 and Himawari-8
    python rebuild.py 2020-10-23      # the fireball itself, caught in one scan

Reads only small windows of the raw files in NOAA's public buckets (noaa-goes16, -17, -18, noaa-himawari8).
No account or key. Everything is written to ./out.
"""
import bz2
import datetime as dt
import json
import math
import os
import re
import struct
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import fsspec
import h5py
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
EQ, PO = 6378137.0, 6356752.31414  # GRS80, as in the GOES files
E2 = 1 - (PO / EQ) ** 2

# lat, lon, height (m) and energy are NASA CNEOS values, fetched again and compared at run time
EVENTS = {
    "2025-03-27": dict(time="16:05:23", lat=14.3, lon=-111.5, h=38100, kt=2.4, sats=(16, 18), before="15:50", after="16:10", later=("16:20", "16:30"), measure=("16:10", "16:20"), shadow=True),
    "2023-08-05": dict(time="19:54:49", lat=19.9, lon=-131.7, h=44000, kt=3.8, sats=(16, 18), before="19:50", after="20:00", later=("20:10",), measure=("20:00",), shadow=False),
    "2021-07-05": dict(time="03:46:22", lat=44.3, lon=-164.2, h=43400, kt=1.8, sats=(17,), before="03:40", after="03:50", later=("04:00",), measure=("03:50",), shadow=False),
    "2020-10-23": dict(time="20:51:38", lat=30.0, lon=-71.9, h=48000, kt=1.1, sats=(16,), before="20:40", after="20:50", later=("21:00",), shadow=False),
}


# ---------- geometry ----------
def ecef(lat, lon, h=0.0):
    la, lo = math.radians(lat), math.radians(lon)
    n = EQ / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([(n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo), (n * (1 - E2) + h) * math.sin(la)])


def geodetic(p):
    x, y, z = p
    r, la = math.hypot(x, y), math.atan2(z, math.hypot(x, y) * (1 - E2))
    for _ in range(8):
        n = EQ / math.sqrt(1 - E2 * math.sin(la) ** 2)
        h = r / math.cos(la) - n
        la = math.atan2(z, r * (1 - E2 * n / (n + h)))
    return math.degrees(la), math.degrees(math.atan2(y, x)), h


def axes(lon0):
    a = math.radians(lon0)
    return np.array([-math.cos(a), -math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])


def satellite(lon0, dist):
    a = math.radians(lon0)
    return np.array([dist * math.cos(a), dist * math.sin(a), 0])


def to_angles(p, lon0, dist):
    d = p - satellite(lon0, dist)
    ex, ey, ez = axes(lon0)
    return math.asin(d @ ey / np.linalg.norm(d)), math.atan2(d @ ez, d @ ex)


def to_ray(x, y, lon0, dist):
    ex, ey, ez = axes(lon0)
    d = math.cos(x) * math.cos(y) * ex + math.sin(x) * ey + math.cos(x) * math.sin(y) * ez
    return satellite(lon0, dist), d / np.linalg.norm(d)


def meet(r1, r2):
    """Closest approach of two lines of sight: midpoint and miss distance."""
    (p1, d1), (p2, d2) = r1, r2
    w, b = p1 - p2, d1 @ d2
    q1 = p1 + (b * (d2 @ w) - d1 @ w) / (1 - b * b) * d1
    q2 = p2 + (d2 @ w - b * (d1 @ w)) / (1 - b * b) * d2
    return (q1 + q2) / 2, float(np.linalg.norm(q1 - q2))


def sun(t):
    d = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    g = math.radians(357.529 + 0.98560028 * d)
    lam = math.radians(280.459 + 0.98564736 * d + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    e = math.radians(23.439 - 3.6e-7 * d)
    lon = math.atan2(math.cos(e) * math.sin(lam), math.cos(lam)) - math.radians((280.46061837 + 360.98564736629 * d) % 360)
    dec = math.asin(math.sin(e) * math.sin(lam))
    return np.array([math.cos(dec) * math.cos(lon), math.cos(dec) * math.sin(lon), math.sin(dec)])


def down_sun(p, s):
    """Follow the sunlight past point p to the sea surface."""
    k = np.array([1 / EQ, 1 / EQ, 1 / PO])
    P, D = p * k, -s * k
    a, b, c = D @ D, 2 * P @ D, P @ P - 1
    return p - s * ((-b - math.sqrt(b * b - 4 * a * c)) / (2 * a))


# ---------- data ----------
def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "meteor-rebuild/1"}), timeout=timeout).read()


def find_file(sat, band, t):
    pre = f"ABI-L2-CMIPF/{t:%Y}/{t.timetuple().tm_yday:03d}/{t:%H}/"
    keys = re.findall(r"<Key>(.*?)</Key>", get(f"https://noaa-goes{sat}.s3.amazonaws.com/?list-type=2&prefix={urllib.parse.quote(pre)}").decode())
    best = min((abs(dt.datetime.strptime(m[1], "%Y%j%H%M") - t), k) for k in keys if (m := re.search(rf"M\dC{band:02d}_G{sat}_s(\d{{11}})", k)))
    return f"https://noaa-goes{sat}.s3.amazonaws.com/{best[1]}"


def window(job):
    """(satellite, band, time, lat, lon, height, half-width in pixels) -> reflectance window with its viewing angles"""
    sat, band, t, lat, lon, h, half = job
    url = find_file(sat, band, t)
    num = lambda v: v[:].astype(float) * np.ravel(v.attrs["scale_factor"])[0] + np.ravel(v.attrs["add_offset"])[0]  # noqa: E731
    with fsspec.open(url, "rb", block_size=1 << 20, cache_type="blockcache").open() as f, h5py.File(f, "r") as ds:
        p = ds["goes_imager_projection"].attrs
        lon0 = float(np.ravel(p["longitude_of_projection_origin"])[0])
        dist = float(np.ravel(p["perspective_point_height"])[0]) + EQ
        x, y = num(ds["x"]), num(ds["y"])
        X, Y = to_angles(ecef(lat, lon, h), lon0, dist)
        i, j = int(np.argmin(abs(x - X))), int(np.argmin(abs(y - Y)))
        v = ds["CMI"]
        raw = v[j - half : j + half + 1, i - half : i + half + 1]
        a = (raw.astype(np.int64) & 0xFFFF).astype(float) * np.ravel(v.attrs["scale_factor"])[0] + np.ravel(v.attrs["add_offset"])[0]
        a[raw == np.ravel(v.attrs["_FillValue"])[0]] = np.nan
    return dict(a=a, x=x[i - half : i + half + 1], y=y[j - half : j + half + 1], lon0=lon0, dist=dist, url=url)


def himawari(day, hhmm, lat, lon, h, half=60):
    """Himawari-8 blue band (1 km). Header layout: Himawari Standard Data user's guide."""
    for seg in (1, 2, 3):
        url = f"https://noaa-himawari8.s3.amazonaws.com/AHI-L1b-FLDK/{day:%Y/%m/%d}/{hhmm}/HS_H08_{day:%Y%m%d}_{hhmm}_B01_FLDK_R10_S{seg:02d}10.DAT.bz2"
        b = bz2.decompress(get(url, 120))
        off, blk = 0, {}
        for _ in range(11):
            blk[b[off]] = off
            off += struct.unpack_from("<H", b, off + 1)[0]
        nc, nl = struct.unpack_from("<HH", b, blk[2] + 5)
        lon0, cfac, lfac, coff, loff, km = struct.unpack_from("<dIIffd", b, blk[3] + 3)
        first = struct.unpack_from("<H", b, blk[7] + 5)[0]
        d = ecef(lat, lon, h) - satellite(lon0, km * 1000)
        ex, ey, ez = axes(lon0)
        col = coff + math.degrees(math.atan2(d @ ey, d @ ex)) * cfac / 65536
        line = loff - math.degrees(math.asin(d @ ez / np.linalg.norm(d))) * lfac / 65536
        r, c = int(round(line)) - first, int(round(col))
        if half <= r < nl - half:
            img = np.frombuffer(b, "<u2", nc * nl, len(b) - 2 * nc * nl).reshape(nl, nc)
            return dict(a=img[r - half : r + half + 1, c - half : c + half + 1].astype(float), c0=c - half, l0=int(round(line)) - half, geo=(lon0, cfac, lfac, coff, loff, km * 1000), url=url)
    raise SystemExit("Himawari segment not found")


# ---------- measurement ----------
def cloud_centre(after, before, reach=18):
    """Brightest new blob near the CNEOS position in band 4 (1.37 micron: sees only what is above the moist air)."""
    d = after["a"] - before["a"]
    d = d - np.nanmedian(d)
    sd = np.nanstd(d[d < np.nanpercentile(d, 98)])  # not the median deviation: the band steps by 0.0006, as coarse as its noise
    c = len(d) // 2
    b = np.zeros_like(d)
    s = slice(c - reach, c + reach + 1)
    b[s, s] = np.nan_to_num(d[s, s])
    k = sum(np.roll(np.roll(b, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))
    pj, pi = np.unravel_index(np.argmax(k), k.shape)
    jj, ii = np.mgrid[0 : d.shape[0], 0 : d.shape[1]]
    m = (abs(jj - pj) <= 4) & (abs(ii - pi) <= 4) & (b > 5 * sd)
    w = b[m]
    return (w @ after["x"][ii[m]]) / w.sum(), (w @ after["y"][jj[m]]) / w.sum(), dict(pixels=int(m.sum()), peak_over_noise=round(float(w.max() / sd), 1))


def shadow_contrast(win):
    """Small disk minus surrounding ring, at the predicted spot (window centre) and at every other clear-sea spot."""
    a = win["a"]
    c = len(a) // 2
    jj, ii = np.mgrid[-18:19, -18:19]
    rr = np.hypot(ii, jj)
    disk, ring = rr <= 5, (rr >= 9) & (rr <= 18)
    sea = np.nanpercentile(a, 20)
    near, far = [], []
    for j in range(18, len(a) - 18, 2):
        for i in range(18, len(a) - 18, 2):
            w = a[j - 18 : j + 19, i - 18 : i + 19]
            if not np.nanpercentile(w[rr <= 18], 98) < sea + 0.02:
                continue
            v, r = float(np.median(w[disk]) - np.median(w[ring])), math.hypot(j - c, i - c)
            if r <= 14:
                near.append(v)
            elif r > 32:
                far.append(v)
    if not near or len(far) < 50:
        return dict(note="too little clear sea around the predicted spot")
    far = np.array(far)
    return dict(darkest_at_predicted_spot=round(min(near), 5), clear_sea_controls=len(far), controls_sd=round(float(far.std()), 5), darkest_control=round(float(far.min()), 5), controls_as_dark=int((far <= min(near)).sum()))


# ---------- pictures ----------
def font(size):
    for f in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def panel(a, lo, hi, label, zoom, foot):
    g = np.clip((np.nan_to_num(a) - lo) / (hi - lo), 0, 1) * 255
    im = Image.fromarray(g.astype("uint8")).resize((a.shape[1] * zoom, a.shape[0] * zoom), Image.BICUBIC).convert("RGB")
    out = Image.new("RGB", (im.width, im.height + 78), "black")
    out.paste(im, (0, 44))
    d = ImageDraw.Draw(out)
    d.text((10, 9), label, fill="white", font=font(21))
    d.text((10, im.height + 52), foot, fill=(190, 190, 190), font=font(14))
    return out


def side_by_side(ims, name):
    w = Image.new("RGB", (sum(i.width for i in ims) + 8 * (len(ims) - 1), ims[0].height), (0, 90, 200))
    x = 0
    for i in ims:
        w.paste(i, (x, 0))
        x += i.width + 8
    w.save(os.path.join(OUT, name))
    print("wrote", os.path.join("out", name))


def main(day):
    e = EVENTS[day]
    os.makedirs(OUT, exist_ok=True)
    T = lambda s: dt.datetime.strptime(f"{day} {s}", "%Y-%m-%d %H:%M")  # noqa: E731
    res = dict(event=day)
    rows = json.loads(get(f"https://ssd-api.jpl.nasa.gov/fireball.api?date-min={day}&date-max={(T('00:00') + dt.timedelta(days=1)):%Y-%m-%d}"))
    res["nasa_cneos"] = [dict(zip(rows["fields"], r)) for r in rows.get("data", []) if r[0].endswith(e["time"])]
    print("NASA CNEOS:", res["nasa_cneos"])
    lat, lon, h = e["lat"], e["lon"], e["h"]
    times = [e["before"], e["after"], *e["later"]]
    jobs = {(s, 4, t): (s, 4, T(t), lat, lon, h, 40) for s in e["sats"] for t in times}
    if day in ("2025-03-27", "2020-10-23"):
        jobs.update({(s, 2, t): (s, 2, T(t), lat, lon, h if day == "2020-10-23" else 0, 130) for s in e["sats"] for t in times})
    with ProcessPoolExecutor(4) as ex:
        W = dict(zip(jobs, ex.map(window, jobs.values())))
    res["files"] = sorted({w["url"] for w in W.values()})

    if day == "2020-10-23":
        side_by_side([panel(W[16, 2, t]["a"][60:200, 60:200], 0.0, 0.35, f"{day}  {t} UTC scan", 5, "NOAA GOES-16, visible light") for t in times], f"{day}_streak.png")
    else:
        rays = {}
        for t in e["measure"]:
            for s in e["sats"]:
                x, y, q = cloud_centre(W[s, 4, t], W[s, 4, e["before"]])
                rays[s, t] = to_ray(x, y, W[s, 4, t]["lon0"], W[s, 4, t]["dist"])
                res[f"cloud_goes{s}_{t}"] = q
        for s in e["sats"]:
            hi = 0.02 if day != "2025-03-27" else 0.03
            side_by_side([panel(W[s, 4, t]["a"], 0, hi, f"GOES-{s}  {t} UTC", 8, "1.37 micron band: only high material shows") for t in times[:3]], f"{day}_goes{s}_high_band.png")
        if len(e["sats"]) == 2:
            for t in e["measure"]:
                mid, miss = meet(rays[e["sats"][0], t], rays[e["sats"][1], t])
                la, lo, hh = geodetic(mid)
                away = np.linalg.norm(ecef(la, lo) - ecef(lat, lon)) / 1000
                res[f"position_{t}"] = dict(lat=round(la, 3), lon=round(lo, 3), height_km=round(hh / 1000, 1), lines_of_sight_miss_km=round(miss / 1000, 2), km_from_cneos=round(float(away), 1))
                if miss > 3000:
                    res[f"position_{t}"]["warning"] = "lines of sight do not meet: not the same object, do not use"
                if e["shadow"]:
                    sla, slo, _ = geodetic(down_sun(mid, sun(T(t) + dt.timedelta(minutes=4))))
                    res[f"position_{t}"].update(shadow_predicted_lat=round(sla, 3), shadow_predicted_lon=round(slo, 3))

    if e["shadow"]:
        spot = res[f"position_{e['after']}"]
        sj = {(s, t): (s, 2, T(t), spot["shadow_predicted_lat"], spot["shadow_predicted_lon"], 0, 90) for s in e["sats"] for t in (e["before"], e["after"])}
        with ProcessPoolExecutor(4) as ex:
            S = dict(zip(sj, ex.map(window, sj.values())))
        for (s, t), w in S.items():
            res[f"shadow_goes{s}_{t}"] = shadow_contrast(w)
        for s in e["sats"]:
            # centre the picture between the cloud and its shadow
            ims = []
            for t, note in ((e["before"], "before the blast"), (e["after"], "about 8 minutes after")):
                a = S[s, t]["a"]
                ims.append(panel(a[36:146, 40:180], 0.015, 0.09, f"27 Mar 2025  {t} UTC scan: {note}", 6, f"NOAA GOES-{s}, visible light, contrast raised. Grey is sea, white is cloud."))
            side_by_side(ims, f"{day}_goes{s}_before_after.png")

    if day == "2021-07-05":
        d0 = T("00:00")
        H = {t: himawari(d0, t.replace(":", ""), lat, lon, h) for t in times}
        res["files"] += [w["url"] for w in H.values()]
        lo_, hi_ = np.percentile(H[e["after"]]["a"], [1, 99])
        side_by_side([panel(H[t]["a"], lo_, hi_, f"5 Jul 2021  {t} UTC scan", 5, "JMA Himawari-8, blue light, contrast raised") for t in times], f"{day}_himawari.png")
        a, b = H[e["after"]], H[e["before"]]
        d = a["a"] - b["a"]
        d -= np.median(d)
        k = sum(np.roll(np.roll(d, i, 0), j, 1) for i in range(-2, 3) for j in range(-2, 3))
        k[:35], k[-35:], k[:, :35], k[:, -35:] = 0, 0, 0, 0
        pj, pi = np.unravel_index(np.argmin(k), k.shape)
        jj, ii = np.mgrid[0:121, 0:121]
        m = (abs(jj - pj) <= 5) & (abs(ii - pi) <= 5) & (d < 0.5 * np.percentile(d[pj - 3 : pj + 4, pi - 3 : pi + 4], 5))
        w = -d[m]
        lon0, cfac, lfac, coff, loff, dist = a["geo"]
        xa = math.radians((a["c0"] + (w @ ii[m]) / w.sum() - coff) * 65536 / cfac)
        ya = math.radians((loff - a["l0"] - (w @ jj[m]) / w.sum()) * 65536 / lfac)
        ex_, ey_, ez_ = axes(lon0)
        dirn = math.cos(ya) * math.cos(xa) * ex_ + math.cos(ya) * math.sin(xa) * ey_ + math.sin(ya) * ez_
        mid, miss = meet(rays[17, e["after"]], (satellite(lon0, dist), dirn / np.linalg.norm(dirn)))
        la, lo, hh = geodetic(mid)
        res["position_goes17_himawari8"] = dict(lat=round(la, 3), lon=round(lo, 3), height_km=round(hh / 1000, 1), lines_of_sight_miss_km=round(miss / 1000, 2))

    json.dump(res, open(os.path.join(OUT, f"{day}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "files"}, indent=1))


if __name__ == "__main__":
    day = sys.argv[1] if len(sys.argv) > 1 else "2025-03-27"
    if day not in EVENTS:
        sys.exit("known events: " + ", ".join(EVENTS))
    main(day)
