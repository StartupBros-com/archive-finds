"""Old reports of volcanic activity in Tonga, 1914 to 1939, checked against their sources.

Fetches seven of the printed reports and looks for key phrases in each, lists every Tongan
eruption that the Smithsonian's public database starts between 1910 and 1940, works out two
dates, and draws the map.

    pip install -r requirements.txt
    python check_reports.py

Writes out/map.png, out/handbook_1944_p29.png and out/reports.json. No account or key is needed.
The Sydney Sun article of 14 July 1938 is not fetched: Trove opens it in a browser only.
"""

import html
import json
import math
import os
import re
import urllib.parse
import urllib.request
from datetime import date, timedelta

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image

NZ = "https://api.digitalnz.org/records/{}.json?fields=title,landing_url,fulltext"
BOOK = "https://archive.org/download/in.ernet.dli.2015.275462/"
SMITHSONIAN = "https://webservices.volcano.si.edu/geoserver/GVP-VOTW/ows?"

REPORTS = [
    # what it is, where a person can read it, what the script fetches, the words to look for
    ("Northern Advocate, 1 March 1915",
     "https://paperspast.natlib.govt.nz/newspapers/NA19150301.2.23.37", NZ.format(26997466),
     ["fonua ley", "is in active eruption", "three hundred feet high"]),
    ("Poverty Bay Herald, 4 March 1915",
     "https://paperspast.natlib.govt.nz/newspapers/PBH19150304.2.7", NZ.format(16365877),
     ["at the end of december an eruption broke out", "it was still in eruption",
      "lava was being thrown about 300ft in the air"]),
    ("Colonist, 17 July 1915",
     "https://paperspast.natlib.govt.nz/newspapers/TC19150717.2.20", NZ.format(26615439),
     ["fanua lai", "steamer atua", "still active and emitting columns of smoke"]),
    ("Poverty Bay Herald, 14 September 1917",
     "https://paperspast.natlib.govt.nz/newspapers/PBH19170914.2.32", NZ.format(16682516),
     ["a drop of water entering", "strong smell of sulphur and wet ashes",
      "the samples obtained were not waterworn and still brittle"]),
    ("New Zealand Journal of Science and Technology, November 1921, page 210",
     "https://archive.org/details/newzealandj1419181922well/page/n1465",
     "https://archive.org/download/newzealandj1419181922well/newzealandj1419181922well_djvu.txt",
     ["after the earthquake of the 26th june 1917",
      "a large pumice field was observed in the open sea near the tongan islands"]),
    ("Pacific Islands Monthly, 15 January 1940, page 45",
     "https://pacificislandsmonthly.com/articles/1940-01-15-nla.obj-315332835/089-ten-days-on-wild.html",
     "https://pacificislandsmonthly.com/articles/1940-01-15-nla.obj-315332835/089-ten-days-on-wild.html",
     ["late in the afternoon of november 18", "the crater was active no landing was made"]),
    ("Pacific Islands, volume 3, UK Naval Intelligence Division, 1944, page 29",
     "https://archive.org/details/in.ernet.dli.2015.275462/page/n49",
     BOOK + "2015.275462.Pacific-Islands_djvu.txt",
     ["fonualei was again active", "it was in violent eruption"]),
]

# From the log of the Janet, 19 August 1917, in degrees south and west.
FIELD = (17.5, 18.0, 174 + 50 / 60, 175 + 20 / 60)  # north, south, east and west edges
SIGHT = (17.8, 175 + 10 / 60)  # 8.30 am
NOON = (18.0, 174 + 56 / 60)

FONUALEI, SYDNEY = (-18.023, -174.317), (-33.86, 151.2)


def get(url, name):
    os.makedirs("data", exist_ok=True)
    path = "data/" + name
    if not os.path.exists(path):
        ask = urllib.request.Request(url, headers={"User-Agent": "archive-check/1.0"})
        with urllib.request.urlopen(ask, timeout=120) as reply:
            body = reply.read()
        with open(path, "wb") as file:
            file.write(body)
    with open(path, "rb") as file:
        return file.read()


def plain(text):
    """Lower-case words only, so that scanning marks and line breaks do not matter."""
    text = text.lower()
    text = re.sub(r"(\w)[-\u00ad\u00ac]\s+(?=\w)", r"\1", text)  # words split at a line end
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def check_reports():
    rows = []
    for number, (name, read, fetch, words) in enumerate(REPORTS):
        text = get(fetch, f"report{number}").decode("utf-8", "replace")
        if fetch.startswith("https://api.digitalnz.org"):
            text = json.loads(text)["record"]["fulltext"]
        if fetch.endswith(".html"):
            text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        text = plain(text)
        found = {w: f" {w} " in f" {text} " for w in words}
        rows.append({"report": name, "read it at": read, "words found": found})
    return rows


def smithsonian(layer, name):
    query = urllib.parse.urlencode({
        "service": "WFS", "version": "1.0.0", "request": "GetFeature",
        "typeName": "GVP-VOTW:Smithsonian_VOTW_Holocene_" + layer,
        "outputFormat": "application/json",
        "CQL_FILTER": "Volcano_Number>=243000 AND Volcano_Number<244000",
    })
    return [f["properties"] for f in json.loads(get(SMITHSONIAN + query, name))["features"]]


def listed_eruptions(volcanoes):
    tongan = {v["Volcano_Number"] for v in volcanoes if v["Country"] == "Tonga"}
    rows = [e for e in smithsonian("Eruptions", "eruptions.json")
            if e["Volcano_Number"] in tongan and 1910 <= e["StartDateYear"] <= 1940]
    rows.sort(key=lambda e: (e["StartDateYear"], e["StartDateMonth"] or 0, e["StartDateDay"] or 0))
    return [{"volcano": e["Volcano_Name"], "kind": e["Activity_Type"],
             "start": "-".join(str(e[k]) for k in ("StartDateYear", "StartDateMonth", "StartDateDay") if e[k]),
             "end": "-".join(str(e[k]) for k in ("EndDateYear", "EndDateMonth", "EndDateDay") if e[k]) or None}
            for e in rows]


def sea_miles(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    return math.degrees(math.acos(math.sin(lat1) * math.sin(lat2)
                                  + math.cos(lat1) * math.cos(lat2) * math.cos(lon1 - lon2))) * 60


def dates():
    left = date(1917, 8, 16)
    stopped = left + timedelta(days=(6 - left.weekday()) % 7)
    miles = sea_miles(FONUALEI, SYDNEY)
    passed = [date(1938, 7, 14) - timedelta(days=miles / knots / 24) for knots in (12, 14)]
    return {
        "Janet left Niuafo'ou": f"{left:%A} {left.day} {left:%B %Y}",
        "the Sunday after": f"{stopped:%A} {stopped.day} {stopped:%B %Y}",
        "Fonualei to Sydney, sea miles in a straight line": round(miles),
        "City of Hankow off Fonualei at 12 and 14 knots": [str(d) for d in passed],
    }


def draw_map(volcanoes):
    ink, grey, blue = "#191919", "#666666", "#257de0"
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.set_xlim(-177.0, -172.6)
    ax.set_ylim(-19.5, -15.35)
    ax.set_aspect(1 / math.cos(math.radians(17.5)))
    ax.set_facecolor("#f4f8fb")

    def label(text, lat, lon, dx, dy, **style):
        style = {"color": ink, "va": "center", "ha": "left" if dx > 0 else "right" if dx < 0 else "center", **style}
        ax.annotate(text, (lon, lat), xytext=(dx, dy), textcoords="offset points", zorder=6, **style)

    south, north, east, west = -FIELD[1], -FIELD[0], -FIELD[2], -FIELD[3]
    ax.add_patch(Rectangle((west, south), east - west, north - south, facecolor=blue, alpha=0.25, zorder=2))
    ax.add_patch(Rectangle((west, south), east - west, north - south, fill=False, edgecolor=blue, lw=1.5, zorder=3))
    label("Floating rock,\n19 August 1917", (north + south) / 2, west, -10, 0, weight="bold")

    shown = {"Niuafo'ou": "Niuafo'ou", "Fonualei": "Fonualei", "Tofua Arc at 18.3°S": "undersea volcano at 18.3°S",
             "Late": "Late", "Home Reef": "Home Reef", "Lateiki": "Lateiki"}
    places = {v["Volcano_Name"]: (v["Latitude"], v["Longitude"]) for v in volcanoes}
    for name, text in shown.items():
        lat, lon = places[name]
        main = name == "Fonualei"
        ax.scatter([lon], [lat], marker="^", s=130 if main else 60, color=ink if main else "#8a8a86", zorder=5)
        label(text, lat, lon, 10, 0, color=ink if main else grey, weight="bold" if main else "normal")

    vavau = (-18.65, -173.98)
    route = [places["Niuafo'ou"], (-SIGHT[0], -SIGHT[1]), (-NOON[0], -NOON[1]), vavau]
    ax.plot([p[1] for p in route], [p[0] for p in route], ls=(0, (4, 3)), lw=1.4, color=grey, zorder=4)
    ax.scatter([p[1] for p in route[1:3]], [p[0] for p in route[1:3]], s=36, color=blue, edgecolor="white", zorder=5)
    label("8.30 am", *route[1], 4, 9, fontsize=8.5)
    label("noon", *route[2], -6, -9, fontsize=8.5)
    ax.scatter([vavau[1]], [vavau[0]], marker="s", s=40, color=grey, zorder=5)
    label("Vava'u", *vavau, 9, 0, color=grey)
    label("The Janet's voyage\n(straight lines between\nthe places in the log)", -16.45, -175.44, 12, 0, color=grey, fontsize=9.5)

    ax.plot([-176.8, -176.8 + 50 / (69.17 * math.cos(math.radians(19.3)))], [-19.32] * 2, color=ink, lw=2)
    ax.text(-176.8, -19.26, "50 miles", fontsize=9.5, color=ink)
    ax.set_xticks([-177, -176, -175, -174, -173], ["177°W", "176°W", "175°W", "174°W", "173°W"])
    ax.set_yticks([-19, -18, -17, -16], ["19°S", "18°S", "17°S", "16°S"])
    ax.tick_params(length=0, labelsize=9.5, labelcolor=grey)
    ax.grid(color="white", lw=1)
    ax.set_axisbelow(True)
    for side in ax.spines.values():
        side.set_color("#c9c9c5")
    fig.savefig("out/map.png", dpi=130, bbox_inches="tight", facecolor="white")


def draw_page():
    get(BOOK + "page/n49_w1400.jpg", "handbook.jpg")
    page = Image.open("data/handbook.jpg").convert("L")
    w, h = page.size
    page.crop((int(w * 0.035), int(h * 0.055), int(w * 0.835), int(h * 0.275))).save("out/handbook_1944_p29.png")


def main():
    os.makedirs("out", exist_ok=True)
    volcanoes = smithsonian("Volcanoes", "volcanoes.json")
    result = {"reports": check_reports(), "Smithsonian list, Tonga, 1910 to 1940": listed_eruptions(volcanoes),
              "dates": dates()}
    draw_map(volcanoes)
    draw_page()
    with open("out/reports.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=1, ensure_ascii=False)
    print(json.dumps(result, indent=1, ensure_ascii=False))
    missing = [r["report"] for r in result["reports"] if not all(r["words found"].values())]
    print("All the phrases were found." if not missing else f"NOT all found in: {missing}. "
          "An archive may have sent an error page: delete the data folder and run it again.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\nIf this is a bad download, delete the data folder and run it again.\n")
        raise
