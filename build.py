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
WHITE = (255, 255, 255)
STATUS = {"CONFIRMED": (32, 122, 72), "OFFICIAL": (34, 88, 160), "REPORTED": (204, 132, 20)}


class Pen:
    """ImageDraw in logical units: every coordinate is scaled by k and shifted by (ox, oy)."""

    def __init__(self, draw, k, ox=0.0, oy=0.0):
        self.d, self.k, self.ox, self.oy = draw, k, ox, oy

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


# ---- drawing helpers for the scenes ----

def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(p, x, y, w, h, top, bottom, steps=28):
    for i in range(steps):
        p.rectangle([x, y + h * i / steps, x + w, y + h * (i + 1) / steps + 0.5], fill=mix(top, bottom, i / (steps - 1)))


def star(p, cx, cy, r, fill, points=5):
    pts = []
    for i in range(points * 2):
        a = -math.pi / 2 + i * math.pi / points
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    p.polygon(pts, fill=fill)


def smoke(p, x, y, n, step, size, col):
    for i in range(n):
        s = size * (1 + i * 0.35)
        p.ellipse([x - i * step - s, y - i * step * 0.9 - s * 0.8, x - i * step + s, y - i * step * 0.9 + s * 0.8], fill=mix(col, (150, 150, 156), i / n))


def fire(p, cx, base, w, h):
    p.polygon([(cx - w, base), (cx - w * 0.6, base - h * 0.6), (cx - w * 0.3, base - h * 0.3), (cx, base - h), (cx + w * 0.3, base - h * 0.4), (cx + w * 0.6, base - h * 0.7), (cx + w, base)], fill=(232, 88, 30))
    p.polygon([(cx - w * 0.6, base), (cx - w * 0.2, base - h * 0.55), (cx + w * 0.15, base - h * 0.35), (cx + w * 0.5, base)], fill=(252, 200, 60))


def tanker(p, x, y, s):
    p.polygon([(x, y), (x + 80 * s, y), (x + 70 * s, y + 16 * s), (x + 8 * s, y + 16 * s)], fill=(44, 62, 96))
    p.rectangle([x + 4 * s, y - 3 * s, x + 76 * s, y], fill=(150, 40, 40))
    p.rectangle([x + 56 * s, y - 16 * s, x + 72 * s, y - 3 * s], fill=(236, 236, 230))
    p.rectangle([x + 62 * s, y - 24 * s, x + 66 * s, y - 16 * s], fill=INK)


def virus(p, cx, cy, r, col):
    for k in range(10):
        a = k * math.pi / 5
        ex, ey = cx + r * 1.45 * math.cos(a), cy + r * 1.45 * math.sin(a)
        p.line([cx, cy, ex, ey], fill=mix(col, INK, 0.4), width=r * 0.12)
        p.ellipse([ex - r * 0.2, ey - r * 0.2, ex + r * 0.2, ey + r * 0.2], fill=RED)
    p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for dx, dy in ((-0.35, -0.2), (0.25, -0.35), (0.05, 0.3), (0.45, 0.25), (-0.4, 0.35)):
        p.ellipse([cx + dx * r - r * 0.12, cy + dy * r - r * 0.12, cx + dx * r + r * 0.12, cy + dy * r + r * 0.12], fill=mix(col, WHITE, 0.45))


def flag_pole(p, x, y, h, draw_flag):
    p.line([x, y, x, y + h], fill=(70, 70, 74), width=1.4)
    draw_flag(x + 0.7, y)


# ---- one scene per story, drawn into the panel box (x, y, w, h) ----

def s_kyiv(p, x, y, w, h):
    grad(p, x, y, w, h, (84, 92, 122), (226, 160, 126))
    for i, (bx, bh) in enumerate(((0.02, 0.42), (0.1, 0.55), (0.82, 0.5), (0.9, 0.62), (0.96, 0.4))):
        p.rectangle([x + bx * w, y + h * (1 - bh), x + (bx + 0.07) * w, y + h], fill=(98, 104, 128))
    smoke(p, x + w * 0.52, y + h * 0.42, 6, h * 0.1, h * 0.12, (62, 62, 70))
    mx0, mx1, my = x + w * 0.24, x + w * 0.78, y + h * 0.48
    p.rectangle([mx0, my, mx1, y + h * 0.88], fill=(232, 226, 214))
    for i in range(9):
        wx = mx0 + 8 + i * (mx1 - mx0 - 16) / 9
        p.rectangle([wx, my + h * 0.1, wx + (mx1 - mx0) / 12, my + h * 0.24], fill=(108, 150, 190))
    p.rectangle([mx0, y + h * 0.72, mx1, y + h * 0.88], fill=(196, 190, 178))
    p.polygon([(x + w * 0.44, my), (x + w * 0.5, my + h * 0.16), (x + w * 0.58, my + h * 0.08), (x + w * 0.62, my)], fill=(60, 50, 50))
    fire(p, x + w * 0.53, my + h * 0.02, w * 0.07, h * 0.3)
    p.rectangle([x, y + h * 0.88, x + w, y + h], fill=(70, 70, 78))
    p.rectangle([x + w * 0.06, y + h * 0.74, x + w * 0.17, y + h * 0.88], fill=(190, 34, 34))
    p.rectangle([x + w * 0.13, y + h * 0.68, x + w * 0.17, y + h * 0.76], fill=(190, 34, 34))
    for wx in (0.08, 0.15):
        p.ellipse([x + w * wx - 4, y + h * 0.84, x + w * wx + 4, y + h * 0.84 + 8], fill=INK)


def s_crypto(p, x, y, w, h):
    grad(p, x, y, w, h, (16, 26, 58), (40, 64, 112))
    for i in range(26):
        for j in range(5):
            if (i * 7 + j * 3) % 5:
                p.text(x + 6 + i * w / 26, y + 6 + j * h / 5.2, "01"[(i + j) % 2], 7, SANS_B, (64, 92, 148))
    pts = [(x + w * (0.08 + 0.84 * t), y + h * (0.2 + 0.55 * t + 0.08 * math.sin(t * 19))) for t in [i / 14 for i in range(15)]]
    p.line(pts, fill=(236, 70, 60), width=3)
    ex, ey = pts[-1]
    p.polygon([(ex + 8, ey + 6), (ex - 6, ey + 6), (ex + 4, ey - 8)], fill=(236, 70, 60))
    lx, ly = x + w * 0.18, y + h * 0.28
    p.arc([lx, ly - h * 0.18, lx + h * 0.42, ly + h * 0.24], 180, 320, fill=(200, 206, 220), width=5)
    p.rounded_rectangle([lx - h * 0.06, ly + h * 0.02, lx + h * 0.48, ly + h * 0.6], 6, fill=(226, 172, 60))
    p.line([lx + h * 0.3, ly + h * 0.02, lx + h * 0.18, ly + h * 0.24, lx + h * 0.28, ly + h * 0.36, lx + h * 0.16, ly + h * 0.6], fill=(120, 60, 20), width=2.5)
    cx, cy, r = x + w * 0.6, y + h * 0.58, h * 0.26
    p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(170, 120, 20), width=2)
    p.text(cx, cy + 1, "B", r * 1.2, SANS_B, (120, 80, 10), "mm")  # bitcoin sign: a B with two strokes
    for dx in (-r * 0.14, r * 0.1):
        p.line([cx + dx, cy - r * 0.78, cx + dx, cy + r * 0.78], fill=(120, 80, 10), width=r * 0.09)


def s_hearing(p, x, y, w, h):
    grad(p, x, y, w, h, (196, 150, 104), (150, 106, 68))
    for i in range(1, 12):
        p.line([x + i * w / 12, y, x + i * w / 12, y + h * 0.5], fill=(170, 124, 82), width=1)
    fx, fy = x + w * 0.86, y + h * 0.08
    for i in range(7):
        p.rectangle([fx, fy + i * 4, fx + 30, fy + i * 4 + 2], fill=(190, 40, 40))
    p.rectangle([fx, fy, fx + 13, fy + 12], fill=(40, 60, 120))
    p.rectangle([x, y + h * 0.42, x + w, y + h * 0.6], fill=(70, 44, 28))
    for i in range(9):
        hx = x + w * (0.1 + i * 0.09)
        p.ellipse([hx - 5, y + h * 0.27, hx + 5, y + h * 0.27 + 10], fill=(60, 44, 36))
        p.rounded_rectangle([hx - 8, y + h * 0.27 + 10, hx + 8, y + h * 0.43], 3, fill=(40, 44, 56))
    p.rectangle([x, y + h * 0.78, x + w, y + h], fill=(52, 34, 22))
    cx = x + w * 0.5
    p.ellipse([cx - 13, y + h * 0.5, cx + 13, y + h * 0.5 + 26], fill=(28, 28, 30))
    p.rounded_rectangle([cx - 30, y + h * 0.5 + 22, cx + 30, y + h * 0.9], 8, fill=(30, 30, 34))
    for mx in (cx - 44, cx + 44):
        p.line([mx, y + h * 0.78, mx, y + h * 0.62], fill=(30, 30, 30), width=2)
        p.ellipse([mx - 4, y + h * 0.58, mx + 4, y + h * 0.64], fill=(30, 30, 30))
    px = x + w * 0.66
    p.rectangle([px, y + h * 0.66, px + 34, y + h * 0.78], fill=(236, 232, 220))
    p.rectangle([px + 12, y + h * 0.68, px + 22, y + h * 0.76], fill=(90, 160, 60))


def s_hormuz(p, x, y, w, h):
    grad(p, x, y, w, h * 0.45, (224, 236, 244), (200, 222, 236))
    grad(p, x, y + h * 0.45, w, h * 0.55, (70, 128, 176), (40, 84, 130))
    p.polygon([(x, y + h * 0.45), (x + w * 0.1, y + h * 0.2), (x + w * 0.24, y + h * 0.32), (x + w * 0.34, y + h * 0.45)], fill=(176, 150, 112))
    p.polygon([(x + w * 0.7, y + h * 0.45), (x + w * 0.84, y + h * 0.26), (x + w, y + h * 0.3), (x + w, y + h * 0.45)], fill=(160, 136, 100))
    smoke(p, x + w * 0.5, y + h * 0.3, 4, h * 0.08, h * 0.08, (54, 54, 60))
    tanker(p, x + w * 0.3, y + h * 0.56, h / 70)
    fire(p, x + w * 0.5, y + h * 0.55, w * 0.05, h * 0.3)
    mx, my, r = x + w * 0.16, y + h * 0.8, h * 0.07
    for k in range(8):
        a = k * math.pi / 4
        p.line([mx, my, mx + r * 1.6 * math.cos(a), my + r * 1.6 * math.sin(a)], fill=INK, width=1.2)
    p.ellipse([mx - r, my - r, mx + r, my + r], fill=(40, 40, 44))


def s_ebola(p, x, y, w, h):
    grad(p, x, y, w, h, (248, 232, 238), (226, 200, 214))
    virus(p, x + w * 0.3, y + h * 0.48, h * 0.26, (140, 40, 88))
    virus(p, x + w * 0.12, y + h * 0.2, h * 0.08, (170, 70, 110))
    tx = x + w * 0.58
    p.polygon([(tx, y + h * 0.92), (tx + w * 0.17, y + h * 0.3), (tx + w * 0.34, y + h * 0.92)], fill=(238, 236, 228), outline=(150, 146, 136), width=1)
    p.rectangle([tx + w * 0.155, y + h * 0.5, tx + w * 0.185, y + h * 0.78], fill=RED)
    p.rectangle([tx + w * 0.125, y + h * 0.6, tx + w * 0.215, y + h * 0.68], fill=RED)
    p.rectangle([x, y + h * 0.92, x + w, y + h], fill=(190, 160, 120))


def s_riyadh(p, x, y, w, h):
    grad(p, x, y, w, h, (20, 26, 52), (90, 70, 96))
    for i in range(14):
        p.ellipse([x + (i * 37 % 97) / 97 * w, y + (i * 23 % 41) / 41 * h * 0.5, x + (i * 37 % 97) / 97 * w + 1.4, y + (i * 23 % 41) / 41 * h * 0.5 + 1.4], fill=(220, 220, 240))
    tx = x + w * 0.56
    p.polygon([(tx - w * 0.07, y + h), (tx - w * 0.035, y + h * 0.12), (tx + w * 0.035, y + h * 0.12), (tx + w * 0.07, y + h)], fill=(180, 186, 200))
    p.ellipse([tx - w * 0.024, y + h * 0.18, tx + w * 0.024, y + h * 0.34], fill=(40, 40, 70))
    for i in range(6):
        p.rectangle([tx - w * 0.04, y + h * (0.42 + i * 0.09), tx + w * 0.04, y + h * (0.42 + i * 0.09) + 2], fill=(240, 220, 150))
    p.line([x + w * 0.04, y + h * 0.06, tx - w * 0.1, y + h * 0.3], fill=(240, 160, 80), width=2.2)
    star(p, tx - w * 0.1, y + h * 0.32, h * 0.16, (252, 210, 90), 8)
    for i in range(5):
        p.ellipse([tx - w * 0.14 + i * 5, y + h * (0.5 + i * 0.08), tx - w * 0.14 + i * 5 + 2.5, y + h * (0.5 + i * 0.08) + 2.5], fill=(250, 170, 80))
    p.rectangle([x, y + h * 0.9, x + w, y + h], fill=(50, 44, 56))


def s_elnino(p, x, y, w, h):
    grad(p, x, y, w, h * 0.55, (250, 214, 150), (250, 186, 120))
    grad(p, x, y + h * 0.55, w, h * 0.45, (60, 120, 170), (30, 80, 130))
    p.ellipse([x + w * 0.06, y + h * 0.08, x + w * 0.06 + h * 0.4, y + h * 0.48], fill=(252, 220, 80))
    gx, gy, r = x + w * 0.66, y + h * 0.52, h * 0.42
    p.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(56, 120, 184), outline=WHITE, width=1.5)
    p.ellipse([gx - r * 0.75, gy - r * 0.22, gx + r * 0.45, gy + r * 0.3], fill=(224, 70, 50))
    p.ellipse([gx - r * 0.5, gy - r * 0.1, gx + r * 0.15, gy + r * 0.16], fill=(250, 170, 60))
    for k in range(3):
        p.arc([x + w * 0.04 + k * w * 0.1, y + h * 0.7, x + w * 0.16 + k * w * 0.1, y + h * 0.86], 200, 340, fill=WHITE, width=1.5)


def s_india(p, x, y, w, h):
    grad(p, x, y, w, h, (252, 236, 210), (244, 214, 170))
    cx = x + w * 0.3
    p.ellipse([cx - w * 0.22, y + h * 0.62, cx + w * 0.22, y + h * 0.92], fill=(200, 140, 90))
    p.rectangle([cx - w * 0.22, y + h * 0.48, cx + w * 0.22, y + h * 0.77], fill=(226, 176, 120))
    for i in range(10):
        px = cx - w * 0.2 + i * w * 0.044
        p.rectangle([px, y + h * 0.5, px + 3, y + h * 0.76], fill=(170, 110, 60))
    p.pieslice([cx - w * 0.08, y + h * 0.2, cx + w * 0.08, y + h * 0.62], 180, 360, fill=(196, 132, 80))
    p.rectangle([cx - 1, y + h * 0.06, cx + 1, y + h * 0.22], fill=INK)
    p.polygon([(cx + 1, y + h * 0.06), (cx + 13, y + h * 0.1), (cx + 1, y + h * 0.14)], fill=(240, 140, 40))
    hx, hy = x + w * 0.76, y + h * 0.9
    for ring in range(4):
        r = h * (0.26 + ring * 0.13)
        n = 7 + ring * 3
        for i in range(n):
            a = math.pi + math.pi * (i + 0.5) / n
            px, py = hx + r * 1.2 * math.cos(a), hy + r * math.sin(a)
            p.ellipse([px - 2.6, py - 2.6, px + 2.6, py + 2.6], fill=(200, 90, 30) if i % 3 else (60, 60, 70))


def s_jobs(p, x, y, w, h):
    grad(p, x, y, w, h, (232, 244, 236), (206, 228, 212))
    for i, v in enumerate((0.78, 0.7, 0.64, 0.55, 0.5, 0.42, 0.3)):
        bx = x + w * (0.08 + i * 0.1)
        p.rectangle([bx, y + h * (0.92 - v), bx + w * 0.07, y + h * 0.92], fill=(36, 124, 76) if i < 6 else RED)
    p.line([x + w * 0.04, y + h * 0.92, x + w * 0.8, y + h * 0.92], fill=INK, width=1.5)
    bx, by = x + w * 0.82, y + h * 0.42
    p.rounded_rectangle([bx, by, bx + w * 0.14, by + h * 0.4], 3, fill=(96, 64, 36))
    p.arc([bx + w * 0.035, by - h * 0.12, bx + w * 0.105, by + h * 0.08], 180, 360, fill=(96, 64, 36), width=2)


def s_nepal(p, x, y, w, h):
    grad(p, x, y, w, h, (210, 226, 240), (236, 240, 244))
    for px, ph, pw in ((0.2, 0.86, 0.22), (0.46, 0.96, 0.26), (0.74, 0.8, 0.22)):
        top = (x + w * px, y + h * (1 - ph))
        p.polygon([(top[0] - w * pw, y + h * 0.72), top, (top[0] + w * pw, y + h * 0.72)], fill=(110, 116, 128))
        p.polygon([(top[0] - w * pw * 0.32, y + h * (1 - ph * 0.72)), top, (top[0] + w * pw * 0.32, y + h * (1 - ph * 0.72))], fill=WHITE)
    grad(p, x, y + h * 0.66, w, h * 0.34, (150, 120, 80), (110, 86, 56))
    hx, hy = x + w * 0.68, y + h * 0.62
    p.polygon([(hx, hy + 10), (hx + 18, hy + 6), (hx + 20, hy + 20), (hx + 2, hy + 24)], fill=(232, 220, 200))
    p.polygon([(hx - 2, hy + 10), (hx + 9, hy - 2), (hx + 20, hy + 6)], fill=(170, 60, 50))
    for k in range(3):
        p.arc([x - 4 + k * w * 0.3, y + h * 0.8, x + w * 0.3 + k * w * 0.3, y + h * 0.96], 200, 340, fill=(220, 200, 160), width=1.5)


def s_eu(p, x, y, w, h):
    grad(p, x, y, w, h, (26, 58, 140), (16, 40, 100))
    cx, cy, r = x + w * 0.22, y + h * 0.5, h * 0.34
    for i in range(12):
        a = i * math.pi / 6
        star(p, cx + r * math.cos(a), cy + r * math.sin(a), h * 0.06, GOLD)
    px = x + w * 0.44
    p.rounded_rectangle([px, y + h * 0.16, px + w * 0.2, y + h * 0.86], 3, fill=(120, 30, 40))
    p.ellipse([px + w * 0.06, y + h * 0.34, px + w * 0.14, y + h * 0.58], outline=GOLD, width=1.5)
    p.rectangle([px + w * 0.04, y + h * 0.66, px + w * 0.16, y + h * 0.7], fill=GOLD)
    nx, ny, r = x + w * 0.82, y + h * 0.5, h * 0.3
    p.ellipse([nx - r, ny - r, nx + r, ny + r], fill=WHITE, outline=RED, width=4)
    p.line([nx - r * 0.7, ny + r * 0.7, nx + r * 0.7, ny - r * 0.7], fill=RED, width=4)


def s_kim(p, x, y, w, h):
    grad(p, x, y, w, h, (220, 230, 240), (200, 214, 226))

    def china(fx, fy):
        p.rectangle([fx, fy, fx + 26, fy + 17], fill=(222, 40, 30))
        star(p, fx + 6, fy + 5.5, 4, GOLD)

    def dprk(fx, fy):
        p.rectangle([fx, fy, fx + 26, fy + 17], fill=(30, 70, 160))
        p.rectangle([fx, fy + 3, fx + 26, fy + 14], fill=WHITE)
        p.rectangle([fx, fy + 4, fx + 26, fy + 13], fill=(220, 40, 40))
        p.ellipse([fx + 4, fy + 5, fx + 11, fy + 12], fill=WHITE)
        star(p, fx + 7.5, fy + 8.5, 3, (220, 40, 40))

    flag_pole(p, x + w * 0.2, y + h * 0.08, h * 0.6, china)
    flag_pole(p, x + w * 0.62, y + h * 0.08, h * 0.6, dprk)
    p.rectangle([x, y + h * 0.88, x + w, y + h * 0.92], fill=(90, 90, 96))
    tx = x + w * 0.04
    for i in range(4):
        cx = tx + i * w * 0.235
        p.rounded_rectangle([cx, y + h * 0.56, cx + w * 0.22, y + h * 0.86], 3, fill=(36, 84, 52))
        p.rectangle([cx, y + h * 0.66, cx + w * 0.22, y + h * 0.7], fill=(230, 196, 90))
        for j in range(3):
            p.rectangle([cx + w * (0.02 + j * 0.07), y + h * 0.59, cx + w * (0.06 + j * 0.07), y + h * 0.64], fill=(200, 220, 230))
        for wx in (0.04, 0.18):
            p.ellipse([cx + w * wx - 3, y + h * 0.84, cx + w * wx + 3, y + h * 0.92], fill=INK)


def s_clipper(p, x, y, w, h):
    grad(p, x, y, w, h, (8, 12, 34), (24, 34, 72))
    for i in range(22):
        sx, sy = x + (i * 53 % 101) / 101 * w, y + (i * 29 % 47) / 47 * h * 0.7
        p.ellipse([sx, sy, sx + 1.3, sy + 1.3], fill=(230, 230, 250))
    r = w * 0.7
    p.ellipse([x + w * 0.5 - r, y + h * 0.78, x + w * 0.5 + r, y + h * 0.78 + 2 * r], fill=(40, 110, 190))
    p.ellipse([x + w * 0.3, y + h * 0.82, x + w * 0.55, y + h * 1.05], fill=(80, 150, 90))
    jx, jy, jr = x + w * 0.88, y + h * 0.24, h * 0.13
    p.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=(210, 160, 110))
    p.rectangle([jx - jr, jy - 1, jx + jr, jy + 1.5], fill=(170, 110, 70))
    cx, cy = x + w * 0.45, y + h * 0.4
    p.rectangle([cx - w * 0.3, cy - 4, cx - w * 0.04, cy + 4], fill=(60, 90, 170), outline=(150, 170, 220), width=0.8)
    p.rectangle([cx + w * 0.04, cy - 4, cx + w * 0.3, cy + 4], fill=(60, 90, 170), outline=(150, 170, 220), width=0.8)
    p.rectangle([cx - w * 0.04, cy - 9, cx + w * 0.04, cy + 9], fill=(214, 200, 170))
    p.ellipse([cx - 6, cy - 16, cx + 6, cy - 6], fill=(230, 230, 236))


SCENES = {1: s_kyiv, 2: s_crypto, 3: s_hearing, 4: s_hormuz, 5: s_ebola, 6: s_riyadh, 7: s_elnino,
          8: s_india, 9: s_jobs, 10: s_nepal, 11: s_eu, 12: s_kim, 13: s_clipper}


def badge(pen, cx, cy, r, n, size):
    pen.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=WHITE, width=1.5)
    pen.text(cx, cy + 0.5, str(n), size, SANS_B, WHITE, "mm")


def metric(pen, right, top, s, size):
    w = pen.length(s, size, SANS_B) + 12
    pen.rectangle([right - w, top, right, top + size + 9], fill=RED)
    pen.text(right - w / 2, top + (size + 9) / 2, s, size, SANS_B, WHITE, "mm")


def chip(pen, right, mid, status, size):
    w = pen.length(status, size, SANS_B) + 10
    pen.rounded_rectangle([right - w, mid - size * 0.85, right, mid + size * 0.85], 3, fill=STATUS[status])
    pen.text(right - w / 2, mid, status, size, SANS_B, WHITE, "mm")


def story_card(pen, r, x, y, w, h, big):
    n = int(r["Number"])
    ph, pad = (112, 12) if big else (68, 8)
    hs, hl, ds, dl = (19.5, 22, 12, 14.5) if big else (13.5, 15.5, 10.5, 12.3)
    pen.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    # draw the scene on its own tile so nothing spills outside the panel
    tile = Image.new("RGB", (round(w * pen.k), round(ph * pen.k)), PAPER)
    SCENES[n](Pen(ImageDraw.Draw(tile), pen.k), 0, 0, w, ph)
    pen.image.paste(tile, (round(pen.ox + x * pen.k), round(pen.oy + y * pen.k)))
    badge(pen, x + pad + (5 if big else 3), y + pad + (5 if big else 3), 13 if big else 10, n, 13 if big else 10.5)
    metric(pen, x + w - pad + 2, y + (10 if big else 7), r["Metric"], 13 if big else 9.5)
    ty = y + ph + (8 if big else 6)
    pen.text(x + pad, ty, r["Tag"], 11.5 if big else 9.5, SANS_B, RED)
    ty += 14 if big else 11
    for line in wrap(pen, r["Headline"], hs, SERIF_B, w - 2 * pad, 2):
        pen.text(x + pad, ty, line, hs, SERIF_B, INK)
        ty += hl
    ty += 3 if big else 2
    for line in wrap(pen, r["Deck"], ds, SANS, w - 2 * pad, 2):
        pen.text(x + pad, ty, line, ds, SANS, (60, 60, 64))
        ty += dl
    if big:
        lead = "WHY IT MATTERS: "
        wrap(pen, r["Why"], 10.5, SANS, w - 2 * pad - pen.length(lead, 10, SANS_B), 1)
        pen.text(x + pad, ty + 2, lead, 10, SANS_B, NAVY)
        pen.text(x + pad + pen.length(lead, 10, SANS_B), ty + 2, r["Why"], 10.5, SANS, (60, 60, 64))
        ty += 15
    fy = y + h - (14 if big else 11)
    assert ty <= fy - 6, (n, ty, fy)  # keep the text clear of the source line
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
NUDGE = {"4": (12, 9), "6": (-6, 12), "8": (-4, 13), "10": (8, -12), "11": (-10, -6)}
HIGHLIGHT = {"804", "180", "682", "356", "524", "840", "364", "156", "408"}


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
        pen.ellipse([px - 7.5, py - 7.5, px + 7.5, py + 7.5], fill=RED, outline=WHITE, width=1.2)
        pen.text(px, py + 0.3, r["Number"], 8.5, SANS_B, WHITE, "mm")


def main():
    rows = list(csv.DictReader(open(HERE / "sources.csv", encoding="utf-8")))
    by = lambda slot: [r for r in rows if r["Slot"] == slot]
    hero, cards, lst, nums, dates = by("hero"), by("card"), by("list"), by("number"), by("datecheck")
    assert (len(hero), len(cards), len(lst), len(nums)) == (3, 10, 16, 6)
    stories = {r["Number"] for r in hero + cards + lst}
    assert all(r["Number"] in stories for r in nums), "number strip must point at printed stories"

    im = Image.new("RGB", (W * S, W * S), PAPER)
    pen = Pen(ImageDraw.Draw(im), S)
    pen.image = im

    # masthead
    pen.rectangle([0, 0, W, 90], fill=NAVY)
    pen.text(16, 7, "THE WORLD IN ONE DAY", 12, SANS_B, GOLD)
    pen.text(W - 16, 7, f"{len(stories)} STORIES · 13 DRAWN SCENES · SOURCES ON EVERY STORY · TIMES UTC", 10.5, SANS_B, (200, 206, 220), "ra")
    pen.text(14, 17, "Thursday 3 December 2026", 40, SERIF_B, WHITE)
    deck = "Russian missile kills four at a Kyiv mall · Bitcoin hits a two-year low on an AI encryption alarm · Nvidia's Huang grilled by senators"
    assert pen.length(deck, 13.5, SANS) <= W - 32
    pen.text(16, 69, deck, 13.5, SANS, (226, 230, 238))
    pen.rectangle([0, 90, W, 94], fill=RED)

    # Thursday in numbers: stacked label, then six figures
    pen.text(16, 108, "THURSDAY", 11, SANS_B, RED)
    pen.text(16, 122, "IN NUMBERS", 11, SANS_B, RED)
    cw = (W - 32 - 86) / 6
    for i, r in enumerate(nums):
        cx = 102 + i * cw
        pen.line([cx - 7, 100, cx - 7, 152], fill=RULE, width=1)
        pen.text(cx, 97, r["Headline"], 23, SANS_B, INK)
        pen.text(cx + pen.length(r["Headline"], 23, SANS_B) + 2, 100, r["Number"], 10, SANS_B, RED)
        for j, line in enumerate(wrap(pen, r["Deck"], 10.5, SANS, cw - 12, 2)):
            pen.text(cx, 127 + j * 12, line, 10.5, SANS, (70, 70, 74))
    pen.line([16, 158, W - 16, 158], fill=INK, width=1.2)

    # three lead stories, then ten cards
    hw = (W - 32 - 20) / 3
    for i, r in enumerate(hero):
        story_card(pen, r, 16 + i * (hw + 10), 163, hw, 250, True)
    sw = (W - 32 - 32) / 5
    for i, r in enumerate(cards):
        story_card(pen, r, 16 + (i % 5) * (sw + 8), 419 + (i // 5) * 170, sw, 164, False)

    # map and the numbered list
    top, bot = 759, 958
    pen.rectangle([16, top, 404, bot], fill=CARD, outline=RULE, width=1)
    pen.rectangle([16, top, 404, top + 20], fill=NAVY)
    pen.text(24, top + 10, "THE DAY ON THE MAP", 10.5, SANS_B, WHITE, "lm")
    pen.text(396, top + 10, "PINS 1-13", 9.5, SANS_B, (200, 206, 220), "rm")
    world_map(pen, hero + cards, 20, top + 22, 380, bot - top - 38)
    pen.text(24, bot - 8, "Pins match stories 1-13. Pin 2 marks the US tech firms; 13 the flyby, off Africa.", 8.5, SANS, GREY, "lm")

    pen.rectangle([412, top, W - 16, bot], fill=CARD, outline=RULE, width=1)
    pen.rectangle([412, top, W - 16, top + 20], fill=NAVY)
    pen.text(420, top + 10, "ALSO ON THURSDAY 3 DECEMBER", 10.5, SANS_B, WHITE, "lm")
    pen.text(W - 24, top + 10, f"{len(lst)} MORE STORIES · ALL SOURCED", 9.5, SANS_B, (200, 206, 220), "rm")
    per = len(lst) // 2
    colw, rh = (W - 16 - 412) / 2, (bot - top - 26) / per
    for i, r in enumerate(lst):  # one line each: number, tag, headline, then the source flush right
        lx, ly = 420 + (i // per) * colw, top + 25 + (i % per) * rh
        mid, right = ly + rh / 2 - 1.5, lx + colw - 14
        if i % per:
            pen.line([lx, ly - 1, right, ly - 1], fill=(232, 226, 214), width=0.8)
        pen.ellipse([lx, mid - 7, lx + 14, mid + 7], fill=RED)
        pen.text(lx + 7, mid + 0.3, r["Number"], 8, SANS_B, WHITE, "mm")
        src = r["Source"].split(" · ")[0].upper()
        sw_ = pen.length(src, 8, SANS_B)
        pen.text(right, mid, src, 8, SANS_B, GREY, "rm")
        pen.ellipse([right - sw_ - 8, mid - 2.5, right - sw_ - 3, mid + 2.5], fill=STATUS[r["Status"]])
        head = f"{r['Tag']}  "
        pen.text(lx + 19, mid, head, 10, SANS_B, RED, "lm")
        hx = lx + 19 + pen.length(head, 10, SANS_B)
        wrap(pen, r["Headline"], 11, SANS, right - sw_ - 14 - hx, 1)
        pen.text(hx, mid, r["Headline"], 11, SANS, INK, "lm")

    # date check and legend
    pen.rectangle([16, 964, W - 16, 990], fill=(252, 240, 200), outline=GOLD, width=1)
    pen.rectangle([16, 964, 206, 990], fill=RED)
    pen.text(111, 977, "DATE CHECK · NOT 3 DEC", 10, SANS_B, WHITE, "mm")
    dx = 214
    for r in dates:
        pen.text(dx, 977, r["Tag"], 10, SANS_B, RED, "lm")
        dx += pen.length(r["Tag"], 10, SANS_B) + 4
        pen.text(dx, 977, r["Headline"], 10, SANS, INK, "lm")
        dx += pen.length(r["Headline"], 10, SANS) + 11
    assert dx <= W - 16, dx
    lx = 16
    for st, note in (("CONFIRMED", "2+ outlets or the body involved"), ("OFFICIAL", "an agency's own release"), ("REPORTED", "one side's claim")):
        chip(pen, lx + pen.length(st, 8.5, SANS_B) + 10, 1006, st, 8.5)
        lx += pen.length(st, 8.5, SANS_B) + 14
        pen.text(lx, 1006, note, 9.5, SANS, INK, "lm")
        lx += pen.length(note, 9.5, SANS) + 14
    claim = f"All {len(stories)} stories happened or broke on Thursday 3 December 2026 (any time zone)."
    assert lx + 8 + pen.length(claim, 9.5, SANS_SB) <= W - 16
    pen.text(W - 16, 1006, claim, 9.5, SANS_SB, NAVY, "rm")

    out = im.resize((W, W), Image.LANCZOS)
    out.save(HERE / "entry.png", optimize=True)
    size = (HERE / "entry.png").stat().st_size
    assert out.size == (W, W) and size <= 1 << 20, size
    print("entry.png", out.size, size, "bytes")


if __name__ == "__main__":
    main()
