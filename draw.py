#!/usr/bin/env python3
"""news-image-20261125 — one-page newspaper of Wednesday 25 November 2026.

Built from scratch for the make.fun bounty "Sum up 25 November's world news
in one image". 38 stories, 10 regions, 3 leads + 10 cards + 25 numbered
briefs, a world map (pins 1-13), a UTC timeline, a day-in-numbers strip and a
DATE CHECK box. All scenes are drawn illustrations (no photos). No text
smaller than 10px anywhere on the page.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
PAPER = (245, 240, 230)
INK = (28, 23, 16)
INK_SOFT = (74, 66, 54)
GREY = (120, 112, 96)
NAVY = (24, 38, 58)
NAVY_BOX = (22, 36, 56)
NAVY_LT = (217, 226, 236)
RED = (140, 29, 24)
GOLD = (184, 138, 47)
GREEN = (40, 120, 60)
BLUE = (34, 64, 120)
ORANGE = (180, 60, 20)
WHITE = (252, 250, 245)
SEA = (168, 196, 214)
LAND = (96, 112, 94)
LAND_LINE = (210, 200, 170)
DC_FILL = (232, 238, 244)

TAG_COL = {
    "CONFIRMED": (40, 120, 60),
    "OFFICIAL": (34, 64, 120),
    "REPORTED": (180, 60, 20),
}

# ---------------------------------------------------------------- fonts
DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DJI = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"
PLAYFAIR = os.path.join(BASE, "fonts", "PlayfairDisplay.ttf")

_cache = {}


def _font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def sans(size):
    return _font(DJ, size)


def sans_b(size):
    return _font(DJB, size)


def sans_i(size):
    return _font(DJI, size)


def playfair(size):
    return _font(PLAYFAIR, size)


def tw(text, font):
    return font.getlength(text)


def wrap(text, font, width, max_lines):
    """Greedy word wrap; returns a list of lines (asserts the cap)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, f"wrap overflow {len(lines)} > {max_lines}: {text!r}"
    return lines


# ------------------------------------------------------- dense-band recorder
_dense = []  # (y, kind) rows holding <16px text, for the density budget


def note_dense(y0, y1, kind):
    _dense.append((y0, y1, kind))


def dense_row_count():
    """Merge <16px rows that touch (within 2px) into bands and count them."""
    rows = sorted({y for y0, y1, _ in _dense for y in range(y0, y1)})
    if not rows:
        return 0
    bands, start, prev = 1, rows[0], rows[0]
    for y in rows[1:]:
        if y - prev > 2:
            bands += 1
            start = y
        prev = y
    return bands


# ---------------------------------------------------------------- geometry
MX = 10
CW = 1004
TOP_H = 14
MAST_Y = 14
MAST_H = 80
MAST_SIZE = 72
REGION_Y = 94
REGION_H = 14
UTC_Y = 108
UTC_H = 22
NUM_Y = 130
NUM_H = 62
LEAD_Y = 192
LEAD_H = 202
LEAD_W = 230
LEAD_XS = [10, 250, 490]
LEAD_ART_H = 88
MAP_X = 730
MAP_W = 284
MAP_Y = 192
MAP_H = 170
CARD_Y1 = 394
CARD_H = 158
CARD_W = 194
CARD_XS = [10, 212, 414, 616, 818]
CARD_ART_H = 62
BRIEF_Y = 710
BRIEF_H = 211
BRIEF_COL1_X = 10
BRIEF_COL1_W = 510
BRIEF_COL2_X = 528
BRIEF_COL2_W = 486
DC_Y = 921
DC_H = 66
FOOT_Y = 987
FOOT_H = 24

# ---------------------------------------------------------------- content
MASTHEAD = "Wednesday 25 November 2026"

REGIONS = [
    ("GLOBAL", 2), ("MIDDLE EAST", 4), ("EUROPE", 7), ("EAST ASIA", 3),
    ("SE ASIA", 3), ("SOUTH ASIA", 3), ("AFRICA", 4), ("N. AMERICA", 4),
    ("LATIN AMERICA", 4), ("OCEANIA", 4),
]

UTC_POINTS = ["00:18", "03:56", "05:45", "15:00", "16:08", "16:46", "21:00"]

NUMBERS = [
    ("31", "killed in Cairo tanker blast", "Egyptian Health Ministry"),
    ("9,500 lb", "lead azide detonated in Iowa", "US Army"),
    ("\u20ac570m+", "fragrance cartel fines, EU + UK", "AFP / EU Commission"),
    ("36%", "Bangladesh garment wage rise", "Reuters"),
    ("20%", "China tariff rate proposed", "USTR"),
    ("\u22126.2%", "Kospi plunge on AI sell-off", "AP"),
]

# num, headline, deck, label, tag, scene, (lat, lon)
LEADS = [
    (1, "Pakistan's first in orbit",
     "Shenzhou-24 docks with Tiangong.",
     "JIUQUAN \u00b7 EAST ASIA \u00b7 SPACE", "CONFIRMED", "shenzhou",
     (40.96, 100.29)),
    (2, "Mines in the Strait",
     "IRGC claims tankers hit by mines.",
     "HORMUZ \u00b7 MIDDLE EAST \u00b7 WAR", "REPORTED", "hormuz",
     (26.50, 56.25)),
    (3, "Smoke over Ras Tanura",
     "Houthis claim strike; smoke seen.",
     "RAS TANURA \u00b7 MIDDLE EAST \u00b7 WAR", "REPORTED", "ratanura",
     (26.65, 50.05)),
]

# num, headline, deck, label, tag, scene, (lat, lon)
CARDS = [
    (4, "31 killed in Cairo blast", "Fire engulfs 27 vehicles.",
     "CAIRO \u00b7 AFRICA", "CONFIRMED", "cairo", (30.09, 31.10)),
    (5, "Pacific pact signed", "Australia named top partner.",
     "CANBERRA \u00b7 OCEANIA", "CONFIRMED", "canberra", (-35.28, 149.13)),
    (6, "\u20ac570m cartel fine", "Three perfume firms fined.",
     "BRUSSELS \u00b7 EUROPE", "OFFICIAL", "perfume", (50.85, 4.35)),
    (7, "Garment pay up 36%", "Pay rises to Tk17,000.",
     "DHAKA \u00b7 SOUTH ASIA", "CONFIRMED", "garment", (23.81, 90.41)),
    (8, "Hamas chief No. 2 killed", "Strike kills Abu al-Ouf.",
     "GAZA \u00b7 MIDDLE EAST", "CONFIRMED", "gaza", (31.50, 34.47)),
    (9, "Tariffs on 14 partners", "US proposes 20% on China.",
     "WASHINGTON \u00b7 GLOBAL", "OFFICIAL", "tariffs", (38.90, -77.04)),
    (10, "Blue Nile drones kill 19", "Damazin, Roseires hit.",
     "DAMAZIN \u00b7 AFRICA", "REPORTED", "bluenile", (11.77, 34.35)),
    (11, "Ramaphosa wins in court", "Farmgate report scrapped.",
     "CAPE TOWN \u00b7 AFRICA", "CONFIRMED", "court", (-33.92, 18.42)),
    (12, "Ukraine hits Samara", "Two Rosneft plants ablaze.",
     "SAMARA \u00b7 EUROPE", "CONFIRMED", "samara", (53.20, 50.15)),
    (13, "Army blows up 9,500 lb", "Last lead azide destroyed.",
     "IOWA \u00b7 N. AMERICA", "CONFIRMED", "iowa", (40.83, -91.26)),
]

# num, tag, text
BRIEFS = [
    (14, "CONFIRMED", "Greece grinds to halt in 24-hour general strike"),
    (15, "CONFIRMED", "China and Cambodia open largest Golden Dragon exercise yet"),
    (16, "CONFIRMED", "AI sell-off: Kospi plunges 6.2% as chip stocks crash"),
    (17, "CONFIRMED", "Six killed in Mississippi plane crash are identified"),
    (18, "CONFIRMED", "US: no evidence Beijing directed Alice Huang affair"),
    (19, "CONFIRMED", "Macy's postpones its 100th Thanksgiving parade to Saturday"),
    (20, "CONFIRMED", "Lille beat Bayern 2\u20131 to end unbeaten run"),
    (21, "OFFICIAL", "US proposes 10% duty on Brazilian jets, sugar"),
    (22, "OFFICIAL", "India approves \u20b920,000 crore industry and transport package"),
    (23, "CONFIRMED", "Congress sues Meta over takedowns of Gandhi posts"),
    (24, "CONFIRMED", "Trump says he has no Ukraine peace deadline"),
    (25, "CONFIRMED", "Korean speaker backs chip industry on Japan visit"),
    (26, "CONFIRMED", "72 orangutans rescued from West Kalimantan wildfire zone"),
    (27, "CONFIRMED", "Venezuela signs Siemens deal to rebuild power grid"),
    (28, "OFFICIAL", "34 nations urge Russia to stop chemical weapons use"),
    (29, "CONFIRMED", "Sudan rejects Ethiopia's offer to host peace talks"),
    (30, "CONFIRMED", "Israeli court urges prosecutors to drop Netanyahu case"),
    (31, "OFFICIAL", "Norway, Finland give \u20ac53.8m for Ukraine energy repairs"),
    (32, "CONFIRMED", "Fiji closes all schools as El Ni\u00f1o drought worsens"),
    (33, "CONFIRMED", "PNG condemns killing of five women over sorcery claims"),
    (34, "CONFIRMED", "South America advances joint 2035 Rugby World Cup bid"),
    (35, "CONFIRMED", "Japan targets No. 3 AI power after US, China"),
    (36, "CONFIRMED", "Eni and Repsol pledge $2bn for Venezuela ventures"),
    (37, "CONFIRMED", "Palace denies abuse in Duterte's arrest and transfer"),
    (38, "OFFICIAL", "Australia passes law forcing Big Tech to prevent harm"),
]

BRIEF_HEADER = "ALSO ON 25 NOVEMBER \u2014 STORIES 14\u201338"

DATE_CHECK = (
    "All stories on this page are Wednesday 25 November 2026's news. "
    "Not Wednesday: Huawei verdict (Mon); Eisenkot\u2013Lieberman pact, "
    "CIA\u2013ODNI breach, Lukashenko offer, WHO Cuba pledge, Mitsubishi "
    "ruling, Nahel killed, Cartagena siege, Libyan officers die "
    "(all Tue); Norway $7bn aid plan (Mon 24 Nov); Nvidia reinstatement "
    "(Mon 23 Nov); COP31 collapse, Brazil election (both Sun 22 Nov). "
    "Not yet: Spain election (Sun 29 Nov); Thanksgiving holiday, ASEAN+3 "
    "talks, Bashkortostan strike, India Netflix show (all Thu 26 Nov); "
    "Israel deadline (Sat 6 Dec)."
)

FOOTER_LINES = [
    "CONFIRMED = two or more independent sources \u00b7 OFFICIAL = announced by an institution \u00b7 REPORTED = a single-source claim, not yet confirmed",
    "Scenes are drawn illustrations, not photos \u00b7 Sources: Reuters \u00b7 AP \u00b7 Al Jazeera \u00b7 CNN \u00b7 WSJ \u00b7 Bloomberg \u00b7 Xinhua \u00b7 CMSA \u00b7 USTR \u00b7 AFP",
]


# ---------------------------------------------------------------- scene tools
def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky(d, x, y, w, h, top, bottom):
    """Vertical gradient sky, clipped to the box."""
    for i in range(h):
        d.line([(x, y + i), (x + w - 1, y + i)],
               fill=_lerp(top, bottom, i / max(1, h - 1)))


def sun(d, cx, cy, r, col=(240, 200, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def cloud(d, cx, cy, s, col=(250, 248, 240)):
    d.ellipse([cx - s, cy - s // 3, cx + s, cy + s // 3], fill=col)
    d.ellipse([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 4], fill=col)


def ground(d, x, y, w, h, col):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col)


def flame(d, cx, base, wdt, hgt):
    """A stylised flame: outer orange teardrop, inner yellow core."""
    d.polygon([(cx - wdt // 2, base), (cx - wdt // 4, base - hgt * 2 // 3),
               (cx, base - hgt), (cx + wdt // 4, base - hgt * 2 // 3),
               (cx + wdt // 2, base)], fill=(230, 120, 20))
    d.polygon([(cx - wdt // 4, base), (cx - wdt // 8, base - hgt // 2),
               (cx, base - hgt * 2 // 3), (cx + wdt // 8, base - hgt // 2),
               (cx + wdt // 4, base)], fill=(245, 200, 60))


def smoke(d, cx, base, r, col=(90, 88, 84)):
    d.ellipse([cx - r, base - r, cx + r, base + r], fill=col)
    d.ellipse([cx - r // 2, base - 2 * r, cx + r // 2, base], fill=col)


# ------------------------------------------------------------------- scenes
def scene_shenzhou(d, x, y, w, h):
    sky(d, x, y, w, h, (10, 16, 34), (30, 44, 74))
    for sx, sy in [(0.12, 0.15), (0.3, 0.08), (0.48, 0.2), (0.66, 0.1),
                   (0.85, 0.18), (0.22, 0.32), (0.78, 0.3), (0.55, 0.05)]:
        px, py = x + int(w * sx), y + int(h * sy)
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=WHITE)
    # Tiangong station: horizontal silver module with panel wings
    my = y + int(h * 0.42)
    d.rectangle([x + int(w * 0.3), my - 7, x + int(w * 0.82), my + 7],
                fill=(196, 198, 200), outline=(120, 124, 128))
    d.rectangle([x + int(w * 0.12), my - 3, x + int(w * 0.3), my + 3],
                fill=(40, 70, 150))
    d.rectangle([x + int(w * 0.82), my - 3, x + int(w * 0.97), my + 3],
                fill=(40, 70, 150))
    d.ellipse([x + int(w * 0.82), my - 7, x + int(w * 0.88), my + 7],
              fill=(220, 222, 224))
    # Pakistani flag on a mast at the station's left end
    fx = x + int(w * 0.2)
    d.line([(fx, my - 26), (fx, my)], fill=(200, 200, 200), width=2)
    d.rectangle([fx, my - 26, fx + 26, my - 12], fill=(20, 90, 50))
    d.ellipse([fx + 6, my - 23, fx + 18, my - 11], fill=WHITE)
    d.ellipse([fx + 9, my - 23, fx + 18, my - 11], fill=(20, 90, 50))
    # rocket rising below, flame at its tail
    rx = x + int(w * 0.55)
    d.rectangle([rx - 6, y + int(h * 0.62), rx + 6, y + int(h * 0.92)],
                fill=(232, 232, 230), outline=(150, 150, 150))
    d.polygon([(rx - 6, y + int(h * 0.62)), (rx + 6, y + int(h * 0.62)),
               (rx, y + int(h * 0.5))], fill=(200, 40, 30))
    flame(d, rx, y + int(h * 0.93), 12, 14)


def scene_hormuz(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 190, 220), (210, 225, 235))
    cloud(d, x + int(w * 0.2), y + int(h * 0.14), 16)
    cloud(d, x + int(w * 0.75), y + int(h * 0.1), 13)
    # cliffs on the left
    d.polygon([(x, y + int(h * 0.3)), (x + int(w * 0.22), y + int(h * 0.42)),
               (x + int(w * 0.22), y + h), (x, y + h)], fill=(120, 105, 85))
    d.polygon([(x + int(w * 0.22), y + int(h * 0.42)),
               (x + int(w * 0.3), y + int(h * 0.5)),
               (x + int(w * 0.3), y + h), (x + int(w * 0.22), y + h)],
              fill=(100, 88, 70))
    # sea
    sea_y = y + int(h * 0.62)
    d.rectangle([x, sea_y, x + w - 1, y + h - 1], fill=(40, 95, 140))
    for i in range(3):
        wy = sea_y + 8 + i * 12
        d.line([(x + 6, wy), (x + w - 6, wy)], fill=(120, 170, 205), width=2)
    # tanker with fire and smoke
    tx, ty = x + int(w * 0.42), sea_y - 14
    d.rectangle([tx, ty, tx + int(w * 0.5), ty + 16], fill=(150, 40, 30))
    d.rectangle([tx + int(w * 0.36), ty - 12, tx + int(w * 0.48), ty],
                fill=(230, 230, 225))
    d.rectangle([tx + int(w * 0.06), ty - 6, tx + int(w * 0.2), ty],
                fill=(200, 200, 195))
    flame(d, tx + int(w * 0.22), ty, 22, 26)
    smoke(d, tx + int(w * 0.3), ty - 20, 10)
    smoke(d, tx + int(w * 0.34), ty - 30, 8, (110, 108, 104))
    # mines drifting in the water
    for mx, my in [(0.3, 0.82), (0.68, 0.88), (0.85, 0.8)]:
        px, py = x + int(w * mx), y + int(h * my)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 30, 30))
        d.line([(px - 5, py), (px + 5, py)], fill=(30, 30, 30), width=1)
        d.line([(px, py - 5), (px, py + 5)], fill=(30, 30, 30), width=1)


def scene_ratanura(d, x, y, w, h):
    sky(d, x, y, w, h, (230, 160, 90), (250, 215, 160))
    sun(d, x + int(w * 0.8), y + int(h * 0.22), 12, (245, 210, 110))
    # refinery towers
    gy = y + int(h * 0.68)
    ground(d, x, gy, w, h - int(h * 0.68), (70, 62, 55))
    for tx, twd, th in [(0.06, 0.1, 0.3), (0.2, 0.08, 0.38),
                        (0.32, 0.12, 0.26), (0.62, 0.09, 0.34)]:
        px = x + int(w * tx)
        d.rectangle([px, gy - int(h * th), px + int(w * twd), gy],
                    fill=(150, 150, 148), outline=(110, 110, 108))
        d.rectangle([px + 2, gy - int(h * th) - 6, px + int(w * twd) - 2,
                     gy - int(h * th)], fill=(120, 120, 118))
    # smoke column over the tallest tower (kept inside the art box)
    sx = x + int(w * 0.24)
    smoke(d, sx, gy - int(h * 0.38) - 8, 9)
    smoke(d, sx + 6, gy - int(h * 0.38) - 16, 7, (110, 108, 104))
    smoke(d, sx - 4, gy - int(h * 0.38) - 22, 5, (130, 128, 124))
    # small flame at the tower base
    flame(d, sx, gy - 2, 14, 16)
    # tanker silhouette at the bottom right
    tx = x + int(w * 0.68)
    d.rectangle([tx, y + int(h * 0.86), tx + int(w * 0.28), y + h - 4],
                fill=(90, 30, 25))


def scene_cairo(d, x, y, w, h):
    sky(d, x, y, w, h, (190, 200, 210), (235, 230, 215))
    cloud(d, x + int(w * 0.75), y + int(h * 0.12), 14)
    # city blocks behind
    gy = y + int(h * 0.6)
    for bx, bw, bh in [(0.02, 0.16, 0.28), (0.2, 0.12, 0.36),
                       (0.68, 0.18, 0.3), (0.88, 0.1, 0.24)]:
        px = x + int(w * bx)
        d.rectangle([px, gy - int(h * bh), px + int(w * bw), gy],
                    fill=(170, 160, 140), outline=(140, 130, 115))
    ground(d, x, gy, w, h - int(h * 0.6), (90, 88, 84))
    d.rectangle([x, gy + int(h * 0.12), x + w - 1, gy + int(h * 0.16)],
                fill=(240, 235, 220))
    # overturned tanker (silver cylinder on its side)
    tx, ty = x + int(w * 0.18), gy + int(h * 0.18)
    d.rounded_rectangle([tx, ty, tx + int(w * 0.55), ty + int(h * 0.14)],
                        radius=8, fill=(190, 192, 194),
                        outline=(120, 122, 124))
    d.ellipse([tx + int(w * 0.55) - 8, ty, tx + int(w * 0.55) + 8,
               ty + int(h * 0.14)], fill=(160, 162, 164))
    # big fire + black smoke over the tanker
    flame(d, tx + int(w * 0.2), ty, 30, 30)
    flame(d, tx + int(w * 0.42), ty, 24, 24)
    smoke(d, tx + int(w * 0.3), ty - 24, 11, (50, 48, 46))
    smoke(d, tx + int(w * 0.36), ty - 36, 9, (70, 68, 66))
    # fire truck at the right
    fx = x + int(w * 0.78)
    d.rectangle([fx, ty + 2, fx + int(w * 0.16), ty + int(h * 0.12)],
                fill=(190, 40, 30))
    d.rectangle([fx + 4, ty - 8, fx + int(w * 0.08), ty + 2],
                fill=(200, 200, 195))


def scene_canberra(d, x, y, w, h):
    sky(d, x, y, w, h, (120, 175, 220), (215, 230, 240))
    cloud(d, x + int(w * 0.25), y + int(h * 0.12), 15)
    cloud(d, x + int(w * 0.7), y + int(h * 0.18), 12)
    gy = y + int(h * 0.68)
    ground(d, x, gy, w, h - int(h * 0.68), (110, 150, 90))
    # parliament-style low building
    d.rectangle([x + int(w * 0.3), gy - int(h * 0.22), x + int(w * 0.7), gy],
                fill=(225, 222, 215), outline=(180, 178, 170))
    d.polygon([(x + int(w * 0.3), gy - int(h * 0.22)),
               (x + int(w * 0.5), gy - int(h * 0.34)),
               (x + int(w * 0.7), gy - int(h * 0.22))],
              fill=(190, 188, 180))
    for i in range(5):
        cx = x + int(w * (0.35 + i * 0.075))
        d.rectangle([cx, gy - int(h * 0.16), cx + 5, gy - int(h * 0.04)],
                    fill=(90, 95, 100))
    # two flags: Australia (blue) and Solomons (blue-green with yellow band)
    for fx, flag in [(0.12, "aus"), (0.78, "sol")]:
        px = x + int(w * fx)
        d.line([(px, gy - int(h * 0.5)), (px, gy)], fill=(220, 220, 220),
               width=2)
        if flag == "aus":
            d.rectangle([px, gy - int(h * 0.5), px + 34, gy - int(h * 0.3)],
                        fill=(20, 40, 110))
            d.ellipse([px + 6, gy - int(h * 0.46), px + 12, gy - int(h * 0.4)],
                      fill=WHITE)
            d.ellipse([px + 22, gy - int(h * 0.48), px + 27, gy - int(h * 0.43)],
                      fill=WHITE)
        else:
            d.rectangle([px, gy - int(h * 0.5), px + 34, gy - int(h * 0.3)],
                        fill=(30, 90, 160))
            d.polygon([(px, gy - int(h * 0.3)), (px + 34, gy - int(h * 0.5)),
                       (px + 34, gy - int(h * 0.42)), (px, gy - int(h * 0.34))],
                      fill=(240, 210, 60))
            d.rectangle([px, gy - int(h * 0.42), px + 34, gy - int(h * 0.3)],
                        fill=(30, 120, 70))


def scene_perfume(d, x, y, w, h):
    sky(d, x, y, w, h, (240, 225, 200), (250, 244, 230))
    # shelf
    sy = y + int(h * 0.72)
    d.rectangle([x + 6, sy, x + w - 6, sy + 5], fill=(140, 105, 70))
    # three bottles: tall green, round amber, square blue
    bx = x + int(w * 0.12)
    d.rectangle([bx, sy - 38, bx + 18, sy], fill=(40, 110, 70))
    d.rectangle([bx + 6, sy - 44, bx + 12, sy - 38], fill=(200, 180, 120))
    bx = x + int(w * 0.4)
    d.ellipse([bx, sy - 32, bx + 26, sy], fill=(200, 140, 60))
    d.rectangle([bx + 10, sy - 38, bx + 16, sy - 32], fill=(90, 60, 30))
    bx = x + int(w * 0.68)
    d.rectangle([bx, sy - 34, bx + 24, sy], fill=(50, 90, 160))
    d.rectangle([bx + 9, sy - 40, bx + 15, sy - 34], fill=(30, 50, 90))
    # gavel resting on the right
    gx = x + int(w * 0.86)
    d.line([(gx, sy - 30), (gx + 12, sy - 6)], fill=(120, 85, 50), width=4)
    d.rectangle([gx - 4, sy - 34, gx + 16, sy - 26], fill=(90, 60, 35))
    # faint euro sign shape (no text): a gold circle with a bar
    d.ellipse([x + int(w * 0.5) - 8, y + int(h * 0.12),
               x + int(w * 0.5) + 8, y + int(h * 0.12) + 16],
              outline=(184, 138, 47), width=3)
    d.line([(x + int(w * 0.5) - 12, y + int(h * 0.12) + 6),
            (x + int(w * 0.5) + 12, y + int(h * 0.12) + 6)],
           fill=(184, 138, 47), width=2)
    d.line([(x + int(w * 0.5) - 12, y + int(h * 0.12) + 11),
            (x + int(w * 0.5) + 12, y + int(h * 0.12) + 11)],
           fill=(184, 138, 47), width=2)


def scene_garment(d, x, y, w, h):
    sky(d, x, y, w, h, (200, 220, 235), (240, 238, 225))
    cloud(d, x + int(w * 0.7), y + int(h * 0.12), 13)
    gy = y + int(h * 0.7)
    ground(d, x, gy, w, h - int(h * 0.7), (120, 115, 105))
    # factory block with rows of windows
    fx = x + int(w * 0.08)
    fw = int(w * 0.6)
    d.rectangle([fx, gy - int(h * 0.5), fx + fw, gy],
                fill=(180, 90, 60), outline=(140, 70, 45))
    d.rectangle([fx, gy - int(h * 0.5) - 6, fx + fw, gy - int(h * 0.5)],
                fill=(120, 60, 40))
    for r in range(2):
        for c in range(5):
            wx = fx + 8 + c * 22
            wy = gy - int(h * 0.42) + r * 20
            d.rectangle([wx, wy, wx + 13, wy + 11], fill=(250, 240, 200))
    # rolls of fabric stacked on the right
    for i, col in enumerate([(200, 60, 90), (60, 120, 180), (240, 200, 60),
                             (60, 150, 90)]):
        rx = x + int(w * 0.74)
        ry = gy - 8 - i * 10
        d.ellipse([rx, ry, rx + 34, ry + 10], fill=col)
    # sewing needle line: a diagonal thread
    d.line([(fx + 10, gy + 4), (x + w - 10, gy + 4)], fill=(220, 220, 215),
           width=1)


def scene_gaza(d, x, y, w, h):
    sky(d, x, y, w, h, (60, 70, 95), (150, 150, 160))
    sun(d, x + int(w * 0.82), y + int(h * 0.18), 10, (240, 210, 130))
    gy = y + int(h * 0.66)
    ground(d, x, gy, w, h - int(h * 0.66), (95, 88, 80))
    # apartment block, partly damaged
    bx = x + int(w * 0.1)
    bw = int(w * 0.55)
    d.rectangle([bx, gy - int(h * 0.4), bx + bw, gy],
                fill=(170, 165, 150), outline=(130, 125, 115))
    d.polygon([(bx + bw, gy - int(h * 0.4)), (bx + bw + 14, gy - int(h * 0.32)),
               (bx + bw, gy - int(h * 0.24))], fill=(120, 115, 105))
    for r in range(3):
        for c in range(4):
            wx = bx + 8 + c * 22
            wy = gy - int(h * 0.35) + r * 14
            d.rectangle([wx, wy, wx + 11, wy + 9], fill=(60, 62, 70))
    # one smoke puff just above the roof (inside the box)
    smoke(d, bx + bw - 6, gy - int(h * 0.4) - 8, 7, (80, 78, 76))
    # small red-cross flag on a pole at the right
    px = x + int(w * 0.8)
    d.line([(px, gy - int(h * 0.42)), (px, gy)], fill=(220, 220, 220),
           width=2)
    d.rectangle([px, gy - int(h * 0.42), px + 26, gy - int(h * 0.28)],
                fill=WHITE)
    d.rectangle([px + 11, gy - int(h * 0.4), px + 15, gy - int(h * 0.3)],
                fill=(190, 30, 25))
    d.rectangle([px + 5, gy - int(h * 0.37), px + 21, gy - int(h * 0.33)],
                fill=(190, 30, 25))


def scene_tariffs(d, x, y, w, h):
    sky(d, x, y, w, h, (140, 180, 215), (215, 228, 238))
    cloud(d, x + int(w * 0.2), y + int(h * 0.1), 14)
    # stacked shipping containers
    gy = y + int(h * 0.72)
    ground(d, x, gy, w, h - int(h * 0.72), (100, 105, 110))
    cols = [(190, 60, 40), (40, 100, 160), (200, 170, 60), (60, 140, 80)]
    for i, col in enumerate(cols):
        cx = x + int(w * (0.06 + i * 0.23))
        cw = int(w * 0.2)
        d.rectangle([cx, gy - 22, cx + cw, gy], fill=col, outline=(60, 60, 60))
        for k in range(1, 4):
            d.line([(cx + cw * k // 4, gy - 22), (cx + cw * k // 4, gy)],
                   fill=(60, 60, 60), width=1)
    # second row of two containers
    for i, col in enumerate([(40, 100, 160), (190, 60, 40)]):
        cx = x + int(w * (0.17 + i * 0.46))
        cw = int(w * 0.2)
        d.rectangle([cx, gy - 42, cx + cw, gy - 22], fill=col,
                    outline=(60, 60, 60))
    # cargo ship on the horizon at the top right
    sx = x + int(w * 0.62)
    d.rectangle([sx, y + int(h * 0.3), sx + int(w * 0.3), y + int(h * 0.38)],
                fill=(30, 45, 70))
    d.rectangle([sx + 6, y + int(h * 0.2), sx + 22, y + int(h * 0.3)],
                fill=(200, 200, 195))


def scene_bluenile(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 190, 225), (220, 232, 240))
    cloud(d, x + int(w * 0.75), y + int(h * 0.12), 12)
    # river (Blue Nile) across the lower half
    ry = y + int(h * 0.55)
    d.rectangle([x, ry, x + w - 1, y + h - 1], fill=(50, 110, 170))
    d.line([(x, ry + 10), (x + w - 1, ry + 10)], fill=(130, 180, 220),
           width=2)
    d.line([(x, ry + 26), (x + w - 1, ry + 26)], fill=(130, 180, 220),
           width=2)
    # far bank: low village + trees
    d.rectangle([x, ry - 10, x + w - 1, ry], fill=(120, 140, 90))
    for tx in (0.12, 0.3, 0.55, 0.8):
        px = x + int(w * tx)
        d.ellipse([px - 7, ry - 22, px + 7, ry - 8], fill=(60, 110, 60))
        d.rectangle([px - 1, ry - 10, px + 1, ry - 6], fill=(90, 70, 50))
    # three drones in the sky (small quadcopters)
    for dx, dy, s in [(0.2, 0.22, 7), (0.5, 0.14, 9), (0.78, 0.26, 6)]:
        px, py = x + int(w * dx), y + int(h * dy)
        d.rectangle([px - s, py - 3, px + s, py + 3], fill=(50, 50, 50))
        d.ellipse([px - s - 4, py - 5, px - s + 2, py + 1], fill=(120, 120, 120))
        d.ellipse([px + s - 2, py - 5, px + s + 4, py + 1], fill=(120, 120, 120))
        d.line([(px, py + 3), (px, py + 12)], fill=(50, 50, 50), width=1)


def scene_court(d, x, y, w, h):
    sky(d, x, y, w, h, (180, 200, 220), (235, 232, 222))
    cloud(d, x + int(w * 0.2), y + int(h * 0.1), 13)
    gy = y + int(h * 0.72)
    ground(d, x, gy, w, h - int(h * 0.72), (130, 125, 115))
    # courthouse: pediment + four columns
    bx, bw = x + int(w * 0.12), int(w * 0.76)
    d.polygon([(bx, gy - int(h * 0.42)), (bx + bw // 2, gy - int(h * 0.58)),
               (bx + bw, gy - int(h * 0.42))], fill=(200, 195, 185),
              outline=(160, 155, 145))
    d.rectangle([bx, gy - int(h * 0.42), bx + bw, gy - int(h * 0.36)],
                fill=(210, 205, 195))
    for i in range(4):
        cx = bx + 10 + i * (bw - 20) // 3
        d.rectangle([cx, gy - int(h * 0.36), cx + 9, gy], fill=(235, 232, 225),
                    outline=(180, 175, 165))
    d.rectangle([bx + bw // 2 - 14, gy - int(h * 0.3), bx + bw // 2 + 14, gy],
                fill=(70, 75, 85))
    # gavel on the steps
    gx = x + int(w * 0.78)
    d.line([(gx, gy + 2), (gx + 10, gy + 12)], fill=(120, 85, 50), width=3)
    d.rectangle([gx - 3, gy - 2, gx + 12, gy + 4], fill=(90, 60, 35))


def scene_samara(d, x, y, w, h):
    sky(d, x, y, w, h, (25, 30, 55), (70, 80, 110))
    # moon
    sun(d, x + int(w * 0.82), y + int(h * 0.16), 9, (235, 232, 215))
    gy = y + int(h * 0.7)
    ground(d, x, gy, w, h - int(h * 0.7), (45, 42, 40))
    # two refinery towers ablaze at night (kept inside the box)
    for tx, th in [(0.1, 0.3), (0.52, 0.26)]:
        px = x + int(w * tx)
        d.rectangle([px, gy - int(h * th), px + int(w * 0.22), gy],
                    fill=(120, 122, 126), outline=(90, 92, 96))
        d.rectangle([px + 3, gy - int(h * th) - 5, px + int(w * 0.22) - 3,
                     gy - int(h * th)], fill=(95, 97, 100))
        flame(d, px + int(w * 0.11), gy - int(h * th) - 2, 16, 14)
        smoke(d, px + int(w * 0.14), gy - int(h * th) - 12, 7, (60, 58, 56))
    # connecting pipes
    d.rectangle([x + int(w * 0.32), gy - 8, x + int(w * 0.52), gy - 4],
                fill=(100, 102, 106))
    # embers
    for ex, ey in [(0.2, 0.2), (0.4, 0.12), (0.65, 0.22), (0.85, 0.3)]:
        px, py = x + int(w * ex), y + int(h * ey)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(240, 150, 40))


def scene_iowa(d, x, y, w, h):
    sky(d, x, y, w, h, (200, 215, 230), (240, 238, 228))
    cloud(d, x + int(w * 0.15), y + int(h * 0.12), 13)
    cloud(d, x + int(w * 0.7), y + int(h * 0.08), 11)
    gy = y + int(h * 0.72)
    ground(d, x, gy, w, h - int(h * 0.72), (110, 105, 95))
    # industrial plant (low sheds)
    d.rectangle([x + int(w * 0.06), gy - int(h * 0.3), x + int(w * 0.4), gy],
                fill=(150, 150, 148), outline=(115, 115, 113))
    d.rectangle([x + int(w * 0.44), gy - int(h * 0.22), x + int(w * 0.7), gy],
                fill=(130, 130, 128), outline=(100, 100, 98))
    # blast cloud above the plant (kept inside the box)
    bx = x + int(w * 0.3)
    by = gy - int(h * 0.28)
    for ox, oy, r, col in [(-18, 4, 13, (240, 170, 60)),
                           (0, -4, 15, (245, 200, 90)),
                           (18, 4, 13, (240, 170, 60)),
                           (0, 8, 11, (230, 120, 40))]:
        d.ellipse([bx + ox - r, by + oy - r, bx + ox + r, by + oy + r],
                  fill=col)
    smoke(d, bx, by - 20, 8, (120, 118, 114))
    smoke(d, bx + 10, by - 14, 6, (140, 138, 134))
    # drums at the fence
    for i in range(3):
        dx = x + int(w * (0.76 + i * 0.07))
        d.rectangle([dx, gy - 14, dx + 10, gy], fill=(60, 90, 130),
                    outline=(40, 60, 90))


SCENES = {
    "shenzhou": scene_shenzhou, "hormuz": scene_hormuz,
    "ratanura": scene_ratanura, "cairo": scene_cairo,
    "canberra": scene_canberra, "perfume": scene_perfume,
    "garment": scene_garment, "gaza": scene_gaza,
    "tariffs": scene_tariffs, "bluenile": scene_bluenile,
    "court": scene_court, "samara": scene_samara, "iowa": scene_iowa,
}

# --------------------------------------------------------------------- map
# Simplified coastline polygons (lon, lat), drawn by me for this page.
LANDMASSES = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-60, 52), (-65, 45), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 26), (-105, 22),
     (-110, 24), (-115, 29), (-120, 34), (-125, 40), (-125, 49),
     (-130, 55), (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-30, 78),
     (-45, 80), (-58, 76), (-60, 70), (-55, 64), (-45, 60)],
    # South America
    [(-80, 9), (-75, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-68, -50), (-70, -54), (-73, -44), (-73, -32), (-72, -20),
     (-80, -12), (-81, -4), (-80, 9)],
    # Africa
    [(-17, 15), (-17, 21), (-10, 31), (0, 36), (10, 37), (20, 32),
     (32, 31), (35, 28), (40, 15), (44, 11), (51, 12), (48, 2),
     (40, -5), (40, -15), (35, -25), (28, -33), (20, -35), (15, -27),
     (12, -18), (9, -1), (-8, 4), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 56),
     (18, 56), (21, 59), (25, 60), (30, 62), (30, 70), (45, 68), (55, 69),
     (70, 72), (90, 75), (110, 74), (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (160, 60), (155, 52), (140, 45), (135, 43),
     (127, 40), (122, 38), (120, 32), (115, 22), (108, 18), (105, 9),
     (100, 8), (97, 16), (92, 21), (89, 22), (86, 20), (80, 13),
     (77, 8), (73, 16), (68, 22), (62, 25), (57, 26), (52, 27),
     (48, 29), (44, 29), (40, 36), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (12, 44), (8, 44), (3, 42), (0, 38),
     (-2, 37), (-6, 36), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (1, 51), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 42),
     (144, 44), (142, 45), (140, 40), (137, 37), (133, 35), (130, 31)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (135, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (153, -22), (146, -19), (142, -11), (136, -12), (132, -11),
     (126, -14), (122, -17), (114, -22)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -37),
     (172, -40), (168, -46), (167, -45)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (109, -3), (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (147, -6), (150, -10), (143, -8),
     (138, -8), (132, -4), (131, -1)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (48, -22), (45, -25), (43, -20),
     (44, -16)],
]


def _lonlat(lon, lat, x0, y0, w, h):
    px = x0 + (lon + 175.0) / 360.0 * w
    py = y0 + (75.0 - lat) / 130.0 * h
    return px, py


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SEA)
    for poly in LANDMASSES:
        pts = [_lonlat(lon, lat, x, y, w, h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # equator
    _, ey = _lonlat(0, 0, x, y, w, h)
    d.line([(x, ey), (x + w - 1, ey)], fill=(255, 255, 255), width=1)
    return _lonlat


def draw_pins(d, x, y, w, h, items):
    """items: list of (num, lat, lon). Returns displaced pin numbers."""
    used = []
    displaced = []
    f10 = sans_b(10)
    # try several offsets so a displaced pin stays over land, not the ocean
    tries = [(15, -8), (-15, -8), (15, 8), (-15, 8),
             (0, -16), (0, 16), (20, 0), (-20, 0)]
    # pass 1: positions + leader lines (dots at true spots)
    spots = []
    for num, lat, lon in items:
        px, py = _lonlat(lon, lat, x, y, w, h)
        ox, oy = px, py
        clash = any((px - ux) ** 2 + (py - uy) ** 2 < 14 ** 2
                    for ux, uy in used)
        moved = False
        if clash:
            for dx, dy in tries:
                nx, ny = ox + dx, oy + dy
                if not (x + 8 <= nx <= x + w - 8 and y + 8 <= ny <= y + h - 8):
                    continue
                if not any((nx - ux) ** 2 + (ny - uy) ** 2 < 14 ** 2
                           for ux, uy in used):
                    px, py = nx, ny
                    moved = True
                    break
            if not moved:
                px, py = ox + 15, oy - 8
            displaced.append(num)
            d.line([(ox, oy), (px, py)], fill=NAVY, width=1)
            d.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=NAVY)
        used.append((px, py))
        spots.append((num, px, py))
    # pass 2: circles + numbers on top, so no leader line cuts a digit
    for num, px, py in spots:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=NAVY,
                  outline=WHITE, width=1)
        t = str(num)
        twd = tw(t, f10)
        d.text((px - twd / 2, py - 5), t, font=f10, fill=WHITE)
        note_dense(int(py - 5), int(py + 5), "pin")
    return displaced


# ------------------------------------------------------------ layout pieces
_SIZES = set()


def _tracked(d, text, font, x, y, track, fill, stroke=0):
    adv = sum(font.getlength(c) for c in text) + track * max(0, len(text) - 1)
    cx = x
    for c in text:
        d.text((cx, y), c, font=font, fill=fill, stroke_width=stroke,
               stroke_fill=fill)
        cx += font.getlength(c) + track
    return adv


def draw_top_bar(d):
    d.rectangle([0, 0, W - 1, TOP_H - 1], fill=NAVY)
    f = sans_b(11)
    d.text((MX + 4, 2), "THE WORLD IN ONE DAY", font=f, fill=WHITE)
    r = "38 STORIES \u00b7 10 REGIONS \u00b7 ALL FROM THIS ONE DAY"
    d.text((MX + CW - 4 - tw(r, f), 2), r, font=f, fill=WHITE)
    note_dense(2, 13, "top")


def draw_masthead(d):
    f = playfair(MAST_SIZE)
    adv = sum(f.getlength(c) for c in MASTHEAD) + 1.0 * (len(MASTHEAD) - 1)
    assert adv <= CW, f"masthead advance {adv:.1f} > {CW}"
    x0 = MX + (CW - adv) / 2
    _tracked(d, MASTHEAD, f, x0, MAST_Y - 16, 1.0, INK, stroke=3)
    return adv


def draw_region_bar(d):
    d.rectangle([MX, REGION_Y, MX + CW - 1, REGION_Y + REGION_H - 1],
                fill=NAVY)
    f = sans_b(10)
    seg = CW / len(REGIONS)
    for i, (name, n) in enumerate(REGIONS):
        label = f"{name} {n}"
        assert tw(label, f) <= seg, f"region label overflow: {label}"
        cx = MX + seg * i + seg / 2
        d.text((cx - tw(label, f) / 2, REGION_Y + 2), label, font=f,
               fill=WHITE)
    note_dense(REGION_Y + 2, REGION_Y + 12, "region")


def draw_utc(d):
    f = sans_b(13)
    n = len(UTC_POINTS)
    inset = 24
    span = CW - 2 * inset
    pts = [MX + inset + span * i / (n - 1) for i in range(n)]
    rule_y = UTC_Y + 17
    d.line([(MX, rule_y), (MX + CW - 1, rule_y)], fill=NAVY, width=2)
    for px, hh in zip(pts, UTC_POINTS):
        d.text((px - tw(hh, f) / 2, UTC_Y + 1), hh, font=f, fill=INK)
        d.ellipse([px - 4, rule_y - 4, px + 4, rule_y + 4], fill=NAVY)
    note_dense(UTC_Y + 1, UTC_Y + 14, "utc")


def draw_numbers_strip(d):
    d.rectangle([MX, NUM_Y, MX + CW - 1, NUM_Y + NUM_H - 1], fill=NAVY_BOX)
    fh = sans_b(11)
    head = "THE DAY IN NUMBERS"
    d.text((MX + CW / 2 - tw(head, fh) / 2, NUM_Y + 2), head, font=fh,
           fill=GOLD)
    note_dense(NUM_Y + 2, NUM_Y + 13, "numhead")
    fv, fl, fs = sans_b(20), sans(10), sans(10)
    cell = CW / len(NUMBERS)
    for i, (val, lab, src) in enumerate(NUMBERS):
        cx = MX + cell * i + cell / 2
        assert tw(val, fv) <= cell, f"number value overflow: {val}"
        assert tw(lab, fl) <= cell - 6, f"number label overflow: {lab}"
        assert tw(src, fs) <= cell - 6, f"number source overflow: {src}"
        d.text((cx - tw(val, fv) / 2, NUM_Y + 15), val, font=fv, fill=WHITE)
        d.text((cx - tw(lab, fl) / 2, NUM_Y + 38), lab, font=fl,
               fill=NAVY_LT)
        d.text((cx - tw(src, fs) / 2, NUM_Y + 49), src, font=fs,
               fill=(170, 175, 185))
        if i:
            d.line([(MX + cell * i, NUM_Y + 17),
                    (MX + cell * i, NUM_Y + NUM_H - 4)],
                   fill=(60, 75, 100), width=1)
    note_dense(NUM_Y + 38, NUM_Y + 48, "numlab")
    note_dense(NUM_Y + 49, NUM_Y + 59, "numsrc")


def draw_label(d, x, y, num, text, width):
    d.ellipse([x, y, x + 14, y + 14], fill=NAVY)
    f10 = sans_b(10)
    t = str(num)
    d.text((x + 7 - tw(t, f10) / 2, y + 2), t, font=f10, fill=WHITE)
    assert tw(text, f10) <= width - 22, f"label overflow: {text}"
    d.text((x + 21, y + 2), text, font=f10, fill=INK)
    note_dense(y, y + 12, "label")


def draw_tag_chip(d, x, y, w, tag):
    f = sans_b(12)
    cw = tw(tag, f) + 10
    d.rectangle([x + w - cw, y, x + w - 1, y + 15], fill=TAG_COL[tag])
    d.text((x + w - cw + 5, y + 2), tag, font=f, fill=WHITE)
    note_dense(y, y + 14, "tagchip")


def draw_lead(d, x, y, item):
    num, head, deck, label, tag, scene_name, _pin = item
    SCENES[scene_name](d, x, y, LEAD_W, LEAD_ART_H)
    draw_tag_chip(d, x, y, LEAD_W, tag)
    fh = sans_b(32)
    lines = wrap(head, fh, LEAD_W, 2)
    for i, ln in enumerate(lines):
        d.text((x, y + LEAD_ART_H + 6 + i * 36), ln, font=fh, fill=INK)
    fd = sans(13)
    assert tw(deck, fd) <= LEAD_W, f"lead deck overflow: {deck}"
    dy = y + LEAD_ART_H + 6 + 72 + 4
    d.text((x, dy), deck, font=fd, fill=INK_SOFT)
    note_dense(dy, dy + 13, "deck")
    draw_label(d, x, y + LEAD_ART_H + 6 + 72 + 4 + 13 + 4, num, label, LEAD_W)


def draw_card(d, x, y, item):
    num, head, deck, label, tag, scene_name, _pin = item
    SCENES[scene_name](d, x, y, CARD_W, CARD_ART_H)
    draw_tag_chip(d, x, y, CARD_W, tag)
    fh = sans_b(24)
    lines = wrap(head, fh, CARD_W, 2)
    for i, ln in enumerate(lines):
        d.text((x, y + CARD_ART_H + 4 + i * 28), ln, font=fh, fill=INK)
    fd = sans(13)
    assert tw(deck, fd) <= CARD_W, f"card deck overflow: {deck}"
    dy = y + CARD_ART_H + 4 + 56 + 3
    d.text((x, dy), deck, font=fd, fill=INK_SOFT)
    note_dense(dy, dy + 13, "deck")
    draw_label(d, x, y + CARD_ART_H + 4 + 56 + 3 + 13 + 3, num, label,
               CARD_W)


def draw_briefs(d):
    fh = sans_b(13)
    d.text((MX, BRIEF_Y + 2), BRIEF_HEADER, font=fh, fill=NAVY)
    note_dense(BRIEF_Y + 2, BRIEF_Y + 15, "briefhead")
    fn, ft, fx = sans_b(13), sans_b(10), sans(13)
    pitch = 15
    for idx, (num, tag, text) in enumerate(BRIEFS):
        if idx < 13:
            bx, bw = BRIEF_COL1_X, BRIEF_COL1_W
        else:
            bx, bw = BRIEF_COL2_X, BRIEF_COL2_W
        row = idx % 13
        ry = BRIEF_Y + 18 + row * pitch
        ntxt = str(num)
        wtot = (tw(ntxt, fn) + 4 + tw(tag, ft) + 6 + tw(text, fx))
        assert wtot <= bw, f"brief {num} overflow {wtot:.1f} > {bw}"
        cx = bx
        d.text((cx, ry), ntxt, font=fn, fill=NAVY)
        cx += tw(ntxt, fn) + 4
        d.text((cx, ry + 2), tag, font=ft, fill=TAG_COL[tag])
        cx += tw(tag, ft) + 6
        d.text((cx, ry), text, font=fx, fill=INK)
        note_dense(ry, ry + 13, "brief")


def draw_date_check(d):
    d.rectangle([MX, DC_Y, MX + CW - 1, DC_Y + DC_H - 1], fill=DC_FILL,
                outline=NAVY, width=1)
    fb, ft = sans_b(13), sans(13)
    prefix = "DATE CHECK \u2014 "
    pw = tw(prefix, fb)
    width = CW - 16
    words = DATE_CHECK.split()
    lines, cur, curw = [], prefix, pw
    for w in words:
        sep = " " if cur != prefix else ""
        if curw + tw(sep + w, ft) <= width:
            cur += sep + w
            curw += tw(sep + w, ft)
        else:
            lines.append(cur)
            cur, curw = w, tw(w, ft)
    if cur:
        lines.append(cur)
    assert len(lines) <= 4, f"DATE CHECK {len(lines)} lines > 4"
    for i, ln in enumerate(lines):
        ly = DC_Y + 6 + i * 15
        if i == 0:
            d.text((MX + 8, ly), prefix, font=fb, fill=NAVY)
            d.text((MX + 8 + pw, ly), ln[len(prefix):], font=ft, fill=INK)
        else:
            d.text((MX + 8, ly), ln, font=ft, fill=INK)
        note_dense(ly, ly + 13, "datecheck")
    return len(lines)


def draw_footer(d):
    f = sans(12)
    for i, ln in enumerate(FOOTER_LINES):
        assert tw(ln, f) <= CW, f"footer overflow: {ln[:40]}"
        ly = FOOT_Y + 1 + i * 12
        d.text((MX + CW / 2 - tw(ln, f) / 2, ly), ln, font=f, fill=INK_SOFT)
        note_dense(ly, ly + 12, "footer")


# -------------------------------------------------------------------- main
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    draw_top_bar(d)
    mast_adv = draw_masthead(d)
    draw_region_bar(d)
    draw_utc(d)
    draw_numbers_strip(d)
    for item, x in zip(LEADS, LEAD_XS):
        draw_lead(d, x, LEAD_Y, item)
    # map beside the leads
    draw_map(d, MAP_X, MAP_Y, MAP_W, MAP_H)
    fcap = sans(10)
    cap = "WORLD MAP \u00b7 PINS 1\u201313"
    d.text((MAP_X + MAP_W / 2 - tw(cap, fcap) / 2, MAP_Y + MAP_H + 4),
           cap, font=fcap, fill=INK_SOFT)
    note_dense(MAP_Y + MAP_H + 4, MAP_Y + MAP_H + 14, "mapcap")
    pins = [(it[0], it[6][0], it[6][1]) for it in LEADS + CARDS]
    displaced = draw_pins(d, MAP_X, MAP_Y, MAP_W, MAP_H, pins)
    for i, item in enumerate(CARDS):
        row, col = divmod(i, 5)
        y = CARD_Y1 + row * CARD_H
        draw_card(d, CARD_XS[col], y, item)
    draw_briefs(d)
    dc_lines = draw_date_check(d)
    draw_footer(d)

    # ---- measurements
    grey = img.convert("L")
    px = grey.load()
    dark_rows = 0
    for yy in range(10, 200):
        dark = sum(1 for xx in range(W) if px[xx, yy] < 100)
        if dark / W > 0.30:
            dark_rows += 1
    # cap-band runs in y=40..70 (rows >30% dark, merged)
    runs, in_run = 0, False
    for yy in range(40, 71):
        dark = sum(1 for xx in range(W) if px[xx, yy] < 128)
        if dark / W > 0.30:
            if not in_run:
                runs += 1
                in_run = True
        else:
            in_run = False
    # ink bounds (any pixel != PAPER)
    rgb = img.load()
    last_ink = 0
    first_ink = H
    for yy in range(H - 1, -1, -1):
        if any(rgb[xx, yy] != PAPER for xx in range(W)):
            last_ink = yy
            break
    for yy in range(H):
        if any(rgb[xx, yy] != PAPER for xx in range(W)):
            first_ink = yy
            break
    bottom_margin = H - 1 - last_ink

    tags = [it[4] for it in LEADS + CARDS] + [b[1] for b in BRIEFS]
    counts = {t: tags.count(t) for t in ("CONFIRMED", "OFFICIAL", "REPORTED")}
    region_total = sum(n for _n, n in REGIONS)
    story_total = len(LEADS) + len(CARDS) + len(BRIEFS)
    illust = (3 * LEAD_W * LEAD_ART_H + 10 * CARD_W * CARD_ART_H) / (W * H) * 100
    dense = dense_row_count()
    sizes = sorted({s for (_p, s) in _cache.keys()})
    print(f"masthead_advance={mast_adv:.1f}")
    print(f"cap_band_runs={runs}")
    print(f"date_check_lines={dc_lines}")
    print(f"displaced_pins={displaced}")
    print(f"dense_rows={dense}")
    print(f"dense_top_band_y10_200={dark_rows}")
    print(f"illustration_pct={illust:.2f}")
    print(f"ink_first_y={first_ink} ink_last_y={last_ink} bottom_margin={bottom_margin}")
    print(f"stories={story_total} regions_total={region_total}")
    print(f"tags={counts}")
    print(f"font_sizes_used={sizes}")

    assert story_total == 38, story_total
    assert region_total == 38, region_total
    assert counts == {"CONFIRMED": 28, "OFFICIAL": 7, "REPORTED": 3}, counts
    assert dc_lines <= 4
    assert dense <= 80, f"dense {dense}"
    assert illust >= 17.2, f"illustration {illust:.2f}"
    assert bottom_margin <= 16, f"bottom margin {bottom_margin}"
    assert min(sizes) >= 10, f"font <10px: {sizes}"
    assert last_ink <= 1016, f"last ink {last_ink}"

    out = os.path.join(BASE, "entry.png")
    img.save(out)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
