"""Draw entry.png (1024x1024) for 3 December 2026 from sources.csv.

Needs Pillow and the DejaVu fonts. Run: python build.py
Every printed headline comes from sources.csv, so the picture and its source list cannot drift apart.
"""

import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W = 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
INK, PAPER, RED, GREY = (24, 24, 28), (244, 239, 228), (196, 40, 40), (96, 92, 86)
STATUS_COL = {"CONFIRMED": (28, 120, 70), "OFFICIAL": (30, 90, 160), "REPORTED": (170, 100, 10)}


def font(size, path=FONT):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


# Pictograms: each draws in an 84x84 box at (x, y) in colour c.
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
    d.polygon([(x + 33, y + 52), (x + 38, y + 34), (x + 43, y + 52)], fill=(250, 190, 40))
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
        a = k * 0.7854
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


# rank -> (icon, accent colour); ranks 1-12 are the cards, the rest go in the strip
STYLE = {
    1: (i_lock, (190, 80, 20)), 2: (i_chip, (60, 60, 70)), 3: (i_kyiv, (150, 30, 30)),
    4: (i_tanker, (40, 60, 90)), 5: (i_virus, (130, 40, 80)), 6: (i_tower, (150, 90, 20)),
    7: (i_heat, (30, 110, 150)), 8: (i_seats, (190, 100, 20)), 9: (i_chart, (30, 120, 70)),
    10: (i_flood, (30, 110, 150)), 11: (i_probe, (80, 60, 140)), 12: (i_shield, (30, 70, 140)),
}


def card(d, row, icon, col, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 250, 244), outline=INK, width=2)
    d.rectangle([x, y, x + w, y + 28], fill=col)
    d.text((x + 8, y + 5), f"{row['Rank']}  {row['Tag']}", font=font(16), fill=(255, 255, 255))
    sub = row["Sub"]
    f = font(12)
    st = row["Status"]
    tw = d.textlength(st, font=f)
    d.rounded_rectangle([x + w - tw - 18, y + 5, x + w - 6, y + 23], 4, fill=STATUS_COL[st])
    d.text((x + w - tw - 12, y + 7), st, font=f, fill=(255, 255, 255))
    icon(d, x + 8, y + 40, col)
    hf = font(20, SERIF)
    lines = wrap(d, row["Printed headline"], hf, w - 110)
    assert len(lines) <= 4, row["Printed headline"]
    for k, line in enumerate(lines):
        d.text((x + 100, y + 36 + k * 24), line, font=hf, fill=INK)
    mf = font(21)
    assert d.textlength(row["Metric"], font=mf) <= w - 16, row["Metric"]
    d.text((x + 8, y + 136), row["Metric"], font=mf, fill=col)
    if sub:
        sl = wrap(d, sub, font(13), w - 16)
        assert len(sl) <= 2, sub
        for k, line in enumerate(sl):
            d.text((x + 8, y + 162 + k * 14), line, font=font(13), fill=GREY)


def main():
    rows = {int(r["Rank"]): r for r in csv.DictReader(open(HERE / "sources.csv", encoding="utf-8"))}
    strip = [n for n in sorted(rows) if n > len(STYLE)]
    assert len(strip) == 6, strip
    im = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 92], fill=INK)
    d.text((18, 8), "THE WORLD IN ONE DAY", font=font(46, SERIF), fill=(255, 255, 255))
    d.text((20, 62), "THURSDAY 3 DECEMBER 2026", font=font(24), fill=(255, 200, 70))
    d.text((520, 66), "News reported on 3 Dec 2026, any time zone", font=font(15), fill=(220, 215, 205))
    d.rectangle([0, 92, W, 97], fill=RED)
    cw, ch, gx, gy, x0, y0 = 324, 196, 10, 8, 16, 106
    for n, (icon, col) in enumerate(STYLE.values()):
        card(d, rows[n + 1], icon, col, x0 + (n % 3) * (cw + gx), y0 + (n // 3) * (ch + gy), cw, ch)
    ys = y0 + 4 * (ch + gy) - 2
    d.rectangle([16, ys, W - 16, W - 12], fill=INK)
    d.text((26, ys + 6), "ALSO 3 DEC", font=font(16), fill=(255, 200, 70))
    sf = font(14)
    for k, n in enumerate(strip):
        r = rows[n]
        cx, cy = 26 + (k % 2) * 490, ys + 28 + (k // 2) * 21
        d.text((cx, cy), f"{r['Tag']}: ", font=font(14), fill=(255, 200, 70))
        tx = cx + d.textlength(f"{r['Tag']}: ", font=font(14))
        text = r["Printed headline"]
        while d.textlength(text, font=sf) > 480 - (tx - cx):
            text = text[:-2].rstrip() + "…"
        d.text((tx, cy), text, font=sf, fill=(240, 236, 226))
    d.text((W - 400, ys + 8), "Sources: AP · Reuters · BBC · Guardian · Just Security", font=font(12), fill=(170, 165, 155))
    im.save(HERE / "entry.png", optimize=True)
    size = (HERE / "entry.png").stat().st_size
    assert im.size == (W, W) and size <= 1 << 20, size
    print("entry.png", im.size, size, "bytes")


if __name__ == "__main__":
    main()
