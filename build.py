"""Draw entry.png (1024x1024): the world's news of Thursday 3 December 2026.

Every word and number on the page comes from sources.csv; the map comes from
data/countries-110m.json (Natural Earth via world-atlas). Needs Pillow and the
Noto and Liberation fonts. Run: python build.py
"""

import csv
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, S = 1024, 2  # page size in logical px, supersampling factor
FONTS = "/usr/share/fonts/truetype/"
SERIF_B = FONTS + "noto/NotoSerif-Bold.ttf"
SANS_B = FONTS + "noto/NotoSans-Bold.ttf"
SANS = FONTS + "liberation/LiberationSans-Regular.ttf"
SANS_SB = FONTS + "liberation/LiberationSans-Bold.ttf"

INK, PAPER, CARD = (24, 26, 34), (246, 241, 230), (255, 253, 248)
NAVY, RED, GOLD, GREY = (20, 32, 56), (200, 38, 38), (250, 196, 64), (98, 96, 92)
RULE, LAND, SEA = (214, 206, 190), (214, 204, 182), (236, 232, 222)
STATUS = {"CONFIRMED": (32, 122, 72), "OFFICIAL": (34, 88, 160), "REPORTED": (204, 132, 20)}


class Pen:
    """ImageDraw in logical units: every coordinate is scaled by k and shifted by (ox, oy)."""

    def __init__(self, draw, k, ox=0.0, oy=0.0):
        self.d, self.k, self.ox, self.oy = draw, k, ox, oy

    def sub(self, x, y, k):
        return Pen(self.d, self.k * k, self.ox + x * self.k, self.oy + y * self.k)

    def _p(self, xy):
        flat = [v for p in xy for v in (p if isinstance(p, tuple) else (p,))]
        return [(self.ox + flat[i] * self.k, self.oy + flat[i + 1] * self.k) for i in range(0, len(flat), 2)]

    def _w(self, kw):
        if "width" in kw:
            kw["width"] = max(1, round(kw["width"] * self.k))
        return kw

    def rectangle(self, xy, **kw):
        self.d.rectangle(self._p(xy), **self._w(kw))

    def rounded_rectangle(self, xy, r, **kw):
        self.d.rounded_rectangle(self._p(xy), r * self.k, **self._w(kw))

    def ellipse(self, xy, **kw):
        self.d.ellipse(self._p(xy), **self._w(kw))

    def polygon(self, xy, **kw):
        self.d.polygon(self._p(xy), **self._w(kw))

    def line(self, xy, **kw):
        self.d.line(self._p(xy), **self._w(kw))

    def arc(self, xy, a0, a1, **kw):
        self.d.arc(self._p(xy), a0, a1, **self._w(kw))

    def pieslice(self, xy, a0, a1, **kw):
        self.d.pieslice(self._p(xy), a0, a1, **self._w(kw))

    def font(self, size, path):
        return ImageFont.truetype(path, round(size * self.k))

    def text(self, x, y, s, size, path, fill, anchor="la"):
        self.d.text(self._p([x, y])[0], s, font=self.font(size, path), fill=fill, anchor=anchor)

    def length(self, s, size, path):
        return self.d.textlength(s, font=self.font(size, path)) / self.k


def wrap(pen, text, size, path, width, max_lines):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if pen.length(trial, size, path) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    assert len(lines) <= max_lines and all(pen.length(l, size, path) <= width for l in lines), (text, lines)
    return lines


# ---- pictograms: each draws in an 84x84 box at (x, y) in colour c ----

def i_kyiv(d, x, y, c):
    d.rectangle([x + 8, y + 40, x + 76, y + 80], fill=c)
    d.rectangle([x + 8, y + 40, x + 76, y + 48], fill=INK)
    for k in range(3):
        d.rectangle([x + 18 + k * 20, y + 56, x + 30 + k * 20, y + 80], fill=PAPER)
    d.polygon([(x + 42, y + 2), (x + 50, y + 20), (x + 70, y + 14), (x + 58, y + 30), (x + 76, y + 40), (x + 40, y + 38), (x + 18, y + 40), (x + 30, y + 26), (x + 14, y + 14), (x + 34, y + 20)], fill=RED)


def i_heat(d, x, y, c):
    d.rounded_rectangle([x + 34, y + 4, x + 50, y + 56], 8, outline=INK, width=4)
    d.ellipse([x + 26, y + 46, x + 58, y + 78], fill=RED)
    d.rectangle([x + 38, y + 24, x + 46, y + 56], fill=RED)
    for k in range(3):
        d.arc([x + 4 + k * 4, y + 24 + k * 16, x + 24 + k * 4, y + 44 + k * 16], 200, 340, fill=c, width=4)


def i_tanker(d, x, y, c):
    d.polygon([(x + 2, y + 52), (x + 82, y + 52), (x + 70, y + 72), (x + 12, y + 72)], fill=c)
    d.rectangle([x + 50, y + 34, x + 68, y + 52], fill=INK)
    d.polygon([(x + 28, y + 52), (x + 38, y + 20), (x + 48, y + 52)], fill=RED)
    d.polygon([(x + 33, y + 52), (x + 38, y + 34), (x + 43, y + 52)], fill=GOLD)
    d.arc([x - 4, y + 66, x + 40, y + 84], 0, 180, fill=INK, width=3)
    d.arc([x + 40, y + 66, x + 88, y + 84], 0, 180, fill=INK, width=3)


def i_tower(d, x, y, c):
    d.rectangle([x + 40, y + 24, x + 70, y + 80], fill=c)
    for r in range(3):
        for k in range(2):
            d.rectangle([x + 46 + k * 14, y + 32 + r * 16, x + 54 + k * 14, y + 40 + r * 16], fill=PAPER)
    d.line([x + 2, y + 6, x + 36, y + 30], fill=RED, width=5)
    d.polygon([(x + 28, y + 22), (x + 44, y + 36), (x + 34, y + 38)], fill=RED)


def i_seats(d, x, y, c):
    d.pieslice([x + 4, y + 20, x + 80, y + 96], 180, 360, fill=c)
    d.pieslice([x + 24, y + 40, x + 60, y + 76], 180, 360, fill=PAPER)
    for k in range(5):
        d.ellipse([x + 12 + k * 14, y + 56 - (k % 3) * 4, x + 20 + k * 14, y + 64 - (k % 3) * 4], fill=INK)


def i_flood(d, x, y, c):
    d.polygon([(x + 2, y + 56), (x + 30, y + 10), (x + 52, y + 42), (x + 62, y + 28), (x + 82, y + 56)], fill=GREY)
    for k in range(3):
        d.arc([x - 6, y + 52 + k * 10, x + 90, y + 82 + k * 10], 200, 340, fill=c, width=5)


def i_shield(d, x, y, c):
    d.polygon([(x + 42, y + 2), (x + 78, y + 16), (x + 72, y + 54), (x + 42, y + 80), (x + 12, y + 54), (x + 6, y + 16)], fill=c)
    d.ellipse([x + 28, y + 24, x + 56, y + 52], outline=PAPER, width=5)
    d.ellipse([x + 38, y + 34, x + 46, y + 42], fill=PAPER)


def i_chip(d, x, y, c):
    d.rectangle([x + 20, y + 20, x + 64, y + 64], fill=c)
    d.rectangle([x + 30, y + 30, x + 54, y + 54], outline=PAPER, width=3)
    for k in range(4):
        p = 26 + k * 10
        d.rectangle([x + p, y + 8, x + p + 4, y + 20], fill=INK)
        d.rectangle([x + p, y + 64, x + p + 4, y + 76], fill=INK)
        d.rectangle([x + 8, y + p, x + 20, y + p + 4], fill=INK)
        d.rectangle([x + 64, y + p, x + 76, y + p + 4], fill=INK)


def i_lock(d, x, y, c):
    d.arc([x + 20, y + 2, x + 64, y + 46], 180, 360, fill=INK, width=7)
    d.rounded_rectangle([x + 10, y + 30, x + 74, y + 80], 8, fill=c)
    d.ellipse([x + 36, y + 44, x + 48, y + 56], fill=PAPER)
    d.rectangle([x + 40, y + 54, x + 44, y + 68], fill=PAPER)
    d.line([x + 60, y + 4, x + 52, y + 22, x + 64, y + 28, x + 54, y + 46], fill=RED, width=4)


def i_virus(d, x, y, c):
    for k in range(8):
        a = k * math.pi / 4
        px, py = 42 + 34 * math.cos(a), 42 + 34 * math.sin(a)
        d.line([x + 42, y + 42, x + px, y + py], fill=INK, width=4)
        d.ellipse([x + px - 6, y + py - 6, x + px + 6, y + py + 6], fill=RED)
    d.ellipse([x + 20, y + 20, x + 64, y + 64], fill=c)
    for dx, dy in ((30, 34), (46, 30), (38, 48), (52, 50)):
        d.ellipse([x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3], fill=PAPER)


def i_chart(d, x, y, c):
    for k, hgt in enumerate((60, 46, 34, 20)):
        d.rectangle([x + 8 + k * 18, y + 76 - hgt, x + 22 + k * 18, y + 76], fill=c if k < 3 else RED)
    d.line([x + 4, y + 80, x + 80, y + 80], fill=INK, width=3)


def i_probe(d, x, y, c):
    d.ellipse([x + 14, y + 14, x + 78, y + 78], fill=c)
    for k in range(3):
        d.arc([x + 14, y + 22 + k * 14, x + 78, y + 42 + k * 14], 10, 170, fill=PAPER, width=3)
    d.rectangle([x + 4, y + 34, x + 22, y + 44], fill=INK)
    d.rectangle([x - 2, y + 28, x + 6, y + 50], fill=(60, 90, 160))
    d.line([x + 22, y + 39, x + 34, y + 39], fill=INK, width=3)


def i_coin(d, x, y, c):
    d.ellipse([x + 8, y + 8, x + 76, y + 76], fill=GOLD, outline=INK, width=3)
    d.ellipse([x + 16, y + 16, x + 68, y + 68], outline=(190, 140, 30), width=3)
    d.rectangle([x + 34, y + 26, x + 40, y + 58], fill=INK)
    d.arc([x + 30, y + 26, x + 54, y + 42], 270, 90, fill=INK, width=5)
    d.arc([x + 30, y + 41, x + 56, y + 58], 270, 90, fill=INK, width=5)
    d.line([x + 76, y + 56, x + 90, y + 82], fill=RED, width=6)
    d.polygon([(x + 82, y + 86), (x + 96, y + 74), (x + 96, y + 90)], fill=RED)


def i_capitol(d, x, y, c):
    d.rectangle([x + 4, y + 64, x + 80, y + 80], fill=c)
    d.rectangle([x + 14, y + 44, x + 70, y + 64], fill=PAPER, outline=c, width=2)
    for k in range(6):
        d.rectangle([x + 18 + k * 9, y + 46, x + 21 + k * 9, y + 64], fill=c)
    d.pieslice([x + 24, y + 16, x + 60, y + 56], 180, 360, fill=c)
    d.rectangle([x + 40, y + 4, x + 44, y + 18], fill=c)


def i_tents(d, x, y, c):
    for k, (tx, ty) in enumerate(((4, 46), (30, 40), (56, 46))):
        d.polygon([(x + tx, y + ty + 30), (x + tx + 13, y + ty), (x + tx + 26, y + ty + 30)], fill=c if k != 1 else (230, 226, 214), outline=INK, width=2)
    d.rectangle([x, y + 76, x + 84, y + 84], fill=(90, 140, 190))
    for k in range(3):
        d.arc([x + 8 + k * 24, y + 4, x + 28 + k * 24, y + 24], 200, 340, fill=(60, 70, 90), width=3)


# number -> (panel sky, panel ground, [(icon, colour, x, y, scale)]) in 84-unit panel coords
ART = {
    1: ((246, 226, 196), (230, 200, 160), [(i_lock, (200, 96, 30), 70, 6, 0.95), (i_coin, None, 180, 8, 0.9)]),
    2: ((214, 222, 238), (176, 186, 206), [(i_capitol, (230, 232, 238), 60, 4, 1.0), (i_chip, (60, 64, 76), 180, 8, 0.9)]),
    3: ((216, 224, 232), (150, 156, 164), [(i_kyiv, (196, 168, 120), 120, 4, 1.0)]),
    4: ((222, 236, 244), (90, 140, 190), [(i_tanker, (40, 60, 90), 0, 0, 1.0)]),
    5: ((244, 228, 236), (214, 190, 204), [(i_virus, (136, 40, 84), 0, 0, 1.0)]),
    6: ((250, 236, 210), (226, 200, 150), [(i_tower, (160, 104, 36), 0, 0, 1.0)]),
    7: ((216, 236, 246), (120, 180, 210), [(i_heat, (30, 110, 160), 0, 0, 1.0)]),
    8: ((248, 234, 214), (232, 206, 168), [(i_seats, (200, 104, 24), 0, 0, 1.0)]),
    9: ((226, 240, 230), (190, 214, 196), [(i_chart, (36, 124, 76), 0, 0, 1.0)]),
    10: ((226, 232, 240), (180, 192, 206), [(i_flood, (40, 110, 160), 0, 0, 1.0)]),
    11: ((28, 34, 64), (44, 52, 90), [(i_probe, (176, 120, 70), 0, 0, 1.0)]),
    12: ((222, 230, 246), (190, 204, 230), [(i_shield, (32, 70, 150), 0, 0, 1.0)]),
    13: ((232, 236, 240), (214, 200, 170), [(i_tents, (196, 176, 136), 0, 0, 1.0)]),
}


def panel(pen, n, x, y, w, h):
    sky, ground, icons = ART[n]
    pen.rectangle([x, y, x + w, y + h], fill=sky)
    pen.rectangle([x, y + h * 0.78, x + w, y + h], fill=ground)
    k = (h - 6) / 84
    if len(icons) == 1:  # single icon, centred
        fn, col, _, _, sc = icons[0]
        fn(pen.sub(x + (w - 84 * k * sc) / 2, y + 3, k * sc), 0, 0, col)
    else:  # icon positions are given across a 324-wide hero panel
        for fn, col, ix, iy, sc in icons:
            fn(pen.sub(x + ix * w / 324, y + iy * h / 96, k * sc), 0, 0, col)


def badge(pen, cx, cy, r, n, size):
    pen.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=(255, 255, 255), width=1.5)
    pen.text(cx, cy + 0.5, str(n), size, SANS_B, (255, 255, 255), "mm")


def metric(pen, right, top, s, size):
    w = pen.length(s, size, SANS_B) + 12
    pen.rectangle([right - w, top, right, top + size + 9], fill=RED)
    pen.text(right - w / 2, top + (size + 9) / 2, s, size, SANS_B, (255, 255, 255), "mm")


def chip(pen, right, mid, status, size):
    w = pen.length(status, size, SANS_B) + 10
    pen.rounded_rectangle([right - w, mid - size * 0.85, right, mid + size * 0.85], 3, fill=STATUS[status])
    pen.text(right - w / 2, mid, status, size, SANS_B, (255, 255, 255), "mm")


def story_card(pen, r, x, y, w, h, big):
    n = int(r["Number"])
    ph, pad = (90, 12) if big else (56, 8)
    hs, hl, ds, dl = (20, 22, 12.5, 15) if big else (13.5, 16, 10.5, 12.5)
    pen.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    panel(pen, n, x, y, w, ph)
    badge(pen, x + pad + (5 if big else 3), y + pad + (5 if big else 3), 13 if big else 10, n, 13 if big else 10.5)
    metric(pen, x + w - pad + 2, y + (10 if big else 7), r["Metric"], 13 if big else 9.5)
    ty = y + ph + (8 if big else 6)
    pen.text(x + pad, ty, r["Tag"], 11.5 if big else 9.5, SANS_B, RED)
    ty += 14 if big else 12
    for line in wrap(pen, r["Headline"], hs, SERIF_B, w - 2 * pad, 2):
        pen.text(x + pad, ty, line, hs, SERIF_B, INK)
        ty += hl
    ty += 4 if big else 2
    for line in wrap(pen, r["Deck"], ds, SANS, w - 2 * pad, 2 if big else 3):
        pen.text(x + pad, ty, line, ds, SANS, (60, 60, 64))
        ty += dl
    fy = y + h - (14 if big else 11)
    assert ty <= fy - 7, (n, ty, fy)  # keep the deck clear of the source line
    pen.text(x + pad, fy, r["Source"], 10 if big else 8.5, SANS_SB, GREY, "lm")
    chip(pen, x + w - pad, fy, r["Status"], 9 if big else 7.5)


def load_world():
    topo = json.loads((HERE / "data" / "countries-110m.json").read_text())
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:  # quantized arcs are delta-encoded
        px = py = 0
        pts = []
        for dx, dy in arc:
            px, py = px + dx, py + dy
            pts.append((px * sx + tx, py * sy + ty))
        arcs.append(pts)

    def ring(ids):
        out = []
        for i in ids:
            pts = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(pts if not out else pts[1:])
        return out

    countries = []
    for g in topo["objects"]["countries"]["geometries"]:
        if g.get("id") == "010" or "arcs" not in g:  # skip Antarctica
            continue
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        countries.append((g.get("id"), [ring(rg) for poly in polys for rg in poly]))
    lons = [p[0] for _, rings in countries for rg in rings for p in rg]
    lats = [p[1] for _, rings in countries for rg in rings for p in rg]
    assert -180.01 <= min(lons) and max(lons) <= 180.01 and -60 <= min(lats) and max(lats) <= 84, "bad decode"
    assert len(countries) > 150
    return countries


# pins that would sit on top of a neighbour are drawn this far away (logical px)
NUDGE = {"4": (12, 9), "6": (-6, 12), "13": (-14, -3), "8": (-4, 13), "10": (8, -12)}
HIGHLIGHT = {"804", "180", "682", "356", "524", "840", "208", "364", "275", "376"}


def world_map(pen, rows, x, y, w, h):
    lat_top, lat_bot = 82.0, -58.0
    mh = w * (lat_top - lat_bot) / 360
    oy = y + (h - mh) / 2
    proj = lambda lon, lat: (x + (lon + 180) / 360 * w, oy + (lat_top - lat) / (lat_top - lat_bot) * mh)
    pen.rectangle([x, y, x + w, y + h], fill=SEA)
    for cid, rings in load_world():
        fill = (232, 150, 140) if cid in HIGHLIGHT else LAND
        for rg in rings:
            if max(p[0] for p in rg) - min(p[0] for p in rg) > 300:  # shortcut: drops rings that wrap the antimeridian (tiny islands only at 110m)
                continue
            pen.polygon([proj(*p) for p in rg], fill=fill, outline=(250, 248, 242), width=0.4)
    for r in rows:
        tx, ty = proj(float(r["Lon"]), float(r["Lat"]))
        dx, dy = NUDGE.get(r["Number"], (0, 0))
        px, py = tx + dx, ty + dy
        assert x + 6 <= px <= x + w - 6 and y + 6 <= py <= y + h - 6, r["Number"]
        if dx or dy:  # crowded pin: keep a dot and leader line at the true spot
            pen.line([tx, ty, px, py], fill=INK, width=0.8)
            pen.ellipse([tx - 1.8, ty - 1.8, tx + 1.8, ty + 1.8], fill=INK)
        pen.ellipse([px - 7.5, py - 7.5, px + 7.5, py + 7.5], fill=RED, outline=(255, 255, 255), width=1.2)
        pen.text(px, py + 0.3, r["Number"], 8.5, SANS_B, (255, 255, 255), "mm")


def main():
    rows = list(csv.DictReader(open(HERE / "sources.csv", encoding="utf-8")))
    by = lambda slot: [r for r in rows if r["Slot"] == slot]
    hero, cards, lst, nums, dates = by("hero"), by("card"), by("list"), by("number"), by("datecheck")
    assert (len(hero), len(cards), len(lst), len(nums)) == (3, 10, 14, 6)
    stories = {r["Number"] for r in hero + cards + lst}
    assert all(r["Number"] in stories for r in nums), "number strip must point at printed stories"

    im = Image.new("RGB", (W * S, W * S), PAPER)
    pen = Pen(ImageDraw.Draw(im), S)

    # masthead
    pen.rectangle([0, 0, W, 102], fill=NAVY)
    pen.text(16, 9, "THE WORLD IN ONE DAY", 12.5, SANS_B, GOLD)
    pen.text(W - 16, 9, f"{len(stories)} STORIES · SOURCES ON EVERY STORY · TIMES UTC", 11, SANS_B, (200, 206, 220), "ra")
    pen.text(14, 23, "Thursday 3 December 2026", 46, SERIF_B, (255, 255, 255))
    pen.text(16, 80, "Bitcoin sinks on an AI encryption alarm, Nvidia's Huang faces the Senate and a Russian missile hits a Kyiv mall.", 14.5, SANS, (226, 230, 238))
    pen.rectangle([0, 102, W, 106], fill=RED)

    # Thursday in numbers
    pen.text(16, 111, "THURSDAY IN NUMBERS", 10.5, SANS_B, RED)
    cw = (W - 32) / 6
    for i, r in enumerate(nums):
        cx = 16 + i * cw
        if i:
            pen.line([cx - 6, 126, cx - 6, 168], fill=RULE, width=1)
        pen.text(cx, 124, r["Headline"], 23, SANS_B, INK)
        pen.text(cx + pen.length(r["Headline"], 23, SANS_B) + 2, 126, r["Number"], 10, SANS_B, RED)
        for j, line in enumerate(wrap(pen, r["Deck"], 10.5, SANS, cw - 14, 2)):
            pen.text(cx, 152 + j * 12, line, 10.5, SANS, (70, 70, 74))
    pen.line([16, 180, W - 16, 180], fill=INK, width=1.2)

    # three lead stories, then ten cards
    hw = (W - 32 - 20) / 3
    for i, r in enumerate(hero):
        story_card(pen, r, 16 + i * (hw + 10), 186, hw, 216, True)
    sw = (W - 32 - 32) / 5
    for i, r in enumerate(cards):
        story_card(pen, r, 16 + (i % 5) * (sw + 8), 410 + (i // 5) * 170, sw, 165, False)

    # map and the numbered list
    top, bot = 752, 958
    pen.rectangle([16, top, 404, bot], fill=CARD, outline=RULE, width=1)
    pen.rectangle([16, top, 404, top + 20], fill=NAVY)
    pen.text(24, top + 10, "THE DAY ON THE MAP", 10.5, SANS_B, (255, 255, 255), "lm")
    world_map(pen, hero + cards, 20, top + 22, 380, bot - top - 38)
    pen.text(24, bot - 8, "Pins match stories 1-13. Pin 1 marks the US tech firms; 11 the flyby, off Africa.", 8.5, SANS, GREY, "lm")

    pen.rectangle([412, top, W - 16, bot], fill=CARD, outline=RULE, width=1)
    pen.rectangle([412, top, W - 16, top + 20], fill=NAVY)
    pen.text(420, top + 10, f"ALSO ON THURSDAY 3 DECEMBER · {len(lst)} MORE STORIES", 10.5, SANS_B, (255, 255, 255), "lm")
    colw, rh = (W - 16 - 412) / 2, (bot - top - 26) / 7
    for i, r in enumerate(lst):
        lx, ly = 420 + (i // 7) * colw, top + 26 + (i % 7) * rh
        pen.ellipse([lx, ly + 1, lx + 15, ly + 16], fill=RED)
        pen.text(lx + 7.5, ly + 8.7, r["Number"], 8.5, SANS_B, (255, 255, 255), "mm")
        head = f"{r['Tag']}: "
        pen.text(lx + 20, ly + 2, head, 10.5, SANS_B, RED)
        wrap(pen, r["Headline"], 10.5, SANS_SB, colw - 30 - pen.length(head, 10.5, SANS_B), 1)
        pen.text(lx + 20 + pen.length(head, 10.5, SANS_B), ly + 2, r["Headline"], 10.5, SANS_SB, INK)
        pen.ellipse([lx + 20, ly + 17.5, lx + 25, ly + 22.5], fill=STATUS[r["Status"]])
        pen.text(lx + 29, ly + 20, f"{r['Source']} · {r['Status'].lower()}", 8.5, SANS, GREY, "lm")
        if i % 7:
            pen.line([lx, ly - 2, lx + colw - 12, ly - 2], fill=(232, 226, 214), width=0.8)

    # date check and legend
    pen.rectangle([16, 964, W - 16, 990], fill=(252, 240, 200), outline=GOLD, width=1)
    pen.rectangle([16, 964, 222, 990], fill=RED)
    pen.text(119, 977, "DATE CHECK · NOT 3 DECEMBER", 10, SANS_B, (255, 255, 255), "mm")
    dx = 230
    for r in dates:
        pen.text(dx, 977, r["Tag"], 10, SANS_B, RED, "lm")
        dx += pen.length(r["Tag"], 10, SANS_B) + 4
        pen.text(dx, 977, r["Headline"], 10, SANS, INK, "lm")
        dx += pen.length(r["Headline"], 10, SANS) + 12
    assert dx <= W - 16, dx
    lx = 16
    for st, note in (("CONFIRMED", "several outlets or the body involved"), ("OFFICIAL", "an agency's own release or data"), ("REPORTED", "one side's claim or one outlet")):
        chip(pen, lx + pen.length(st, 8.5, SANS_B) + 10, 1006, st, 8.5)
        lx += pen.length(st, 8.5, SANS_B) + 14
        pen.text(lx, 1006, note, 9.5, SANS, INK, "lm")
        lx += pen.length(note, 9.5, SANS) + 16
    pen.text(W - 16, 1006, "Compiled 4 Dec from AP, Reuters, BBC and others · links in sources.csv", 9.5, SANS, GREY, "rm")

    out = im.resize((W, W), Image.LANCZOS)
    out.save(HERE / "entry.png", optimize=True)
    size = (HERE / "entry.png").stat().st_size
    assert out.size == (W, W) and size <= 1 << 20, size
    print("entry.png", out.size, size, "bytes")


if __name__ == "__main__":
    main()
