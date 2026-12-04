#!/usr/bin/env python3
"""Render "The World in One Day" -- Friday 4 December 2026.

Draws a 1024x1024 newspaper front page with PIL: a masthead, three lead
stories with large drawn scenes, a gallery of 17 more drawn scenes (20 in
all), a world map with 10 numbered markers, 50 one-line stories, and an
hour-by-hour timeline. Every story was verified against reporting of
4 December 2026 (see SOURCES.md). No network, no AI image generator:
all pictures are shapes, gradients and text drawn in code.
"""

import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 32, 42)
NAVY = (31, 58, 95)
TEAL = (23, 96, 92)
GOLD = (176, 132, 40)
GREY = (110, 108, 100)
RULE = (60, 58, 52)

F_SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
F_SERIF_R = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
F_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
F_SANS_SB = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def vgrad(im, stops):
    """Paint a vertical gradient over the whole image.

    stops: list of (position 0..1, colour), sorted by position.
    """
    d = ImageDraw.Draw(im)
    w, h = im.size
    for y in range(h):
        t = y / max(1, h - 1)
        col = stops[-1][1]
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
                col = lerp(c0, c1, f)
                break
        d.line([(0, y), (w, y)], fill=col)


def sky(im, top, bottom):
    vgrad(im, [(0.0, top), (1.0, bottom)])


def sun(d, cx, cy, r, col=(250, 205, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              fill=(252, 222, 140))


def stars(d, w, h, n, seed=7):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(2, w - 2)
        y = rnd.uniform(2, h * 0.55)
        r = rnd.choice([1, 1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))


def cloud(d, x, y, s, col=(245, 245, 245)):
    d.ellipse([x, y, x + 3.4 * s, y + 1.6 * s], fill=col)
    d.ellipse([x + 0.6 * s, y - 0.7 * s, x + 2.6 * s, y + 1.0 * s], fill=col)
    d.ellipse([x + 1.6 * s, y - 0.4 * s, x + 3.2 * s, y + 1.2 * s], fill=col)


def smoke(d, x, y, s, col=(96, 96, 100)):
    d.ellipse([x, y, x + 2.6 * s, y + 1.5 * s], fill=col)
    d.ellipse([x + 0.5 * s, y - 0.8 * s, x + 2.2 * s, y + 0.9 * s], fill=col)
    d.ellipse([x + 1.2 * s, y - 1.4 * s, x + 3.0 * s, y + 0.4 * s], fill=col)


def building(d, x, y, w, h, col, win=(252, 214, 110)):
    d.rectangle([x, y, x + w, y + h], fill=col)
    cols = max(2, int(w // 9))
    rows = max(2, int(h // 11))
    for i in range(cols):
        for j in range(rows):
            if (i * 7 + j * 3) % 4 != 0:
                wx = x + 3 + i * (w - 6) / cols
                wy = y + 4 + j * (h - 8) / rows
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def waves(d, x0, y0, x1, y1, col, amp=3, step=14):
    x = x0
    while x < x1:
        d.arc([x, y0 - amp, x + step, y0 + amp], 180, 360, fill=col, width=2)
        x += step


def frame(im, col=(70, 66, 58), width=2):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], outline=col, width=width)
    return im


def new_scene(w, h):
    return Image.new("RGB", (w, h), PAPER)


# ---------------------------------------------------------------- lead scenes

def sc_capitol(w, h):
    """Huang grilled in the Senate: US Capitol, dome, flag, hearing room."""
    im = new_scene(w, h)
    sky(im, (168, 205, 235), (232, 240, 244))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.86, h * 0.22, h * 0.11)
    cloud(d, w * 0.06, h * 0.10, h * 0.05)
    cloud(d, w * 0.62, h * 0.06, h * 0.04)
    # wings
    d.rectangle([w * 0.04, h * 0.55, w * 0.30, h * 0.78], fill=(236, 232, 222))
    d.rectangle([w * 0.70, h * 0.55, w * 0.96, h * 0.78], fill=(236, 232, 222))
    for i in range(4):
        d.rectangle([w * (0.09 + i * 0.055), h * 0.60, w * (0.115 + i * 0.055),
                     h * 0.74], fill=(190, 186, 172))
        d.rectangle([w * (0.75 + i * 0.055), h * 0.60, w * (0.775 + i * 0.055),
                     h * 0.74], fill=(190, 186, 172))
    # central block + dome
    d.rectangle([w * 0.30, h * 0.50, w * 0.70, h * 0.78], fill=(244, 240, 230))
    d.rectangle([w * 0.36, h * 0.58, w * 0.64, h * 0.78], fill=(222, 216, 202))
    for i in range(6):
        x = w * (0.375 + i * 0.043)
        d.rectangle([x, h * 0.58, x + w * 0.018, h * 0.78], fill=(250, 246, 236))
    d.pieslice([w * 0.40, h * 0.16, w * 0.60, h * 0.56], 180, 360,
               fill=(250, 246, 236))
    d.rectangle([w * 0.485, h * 0.10, w * 0.515, h * 0.18], fill=(250, 246, 236))
    d.ellipse([w * 0.485, h * 0.07, w * 0.515, h * 0.11], fill=GOLD)
    # flag
    d.line([(w * 0.12, h * 0.30), (w * 0.12, h * 0.55)], fill=INK, width=2)
    d.polygon([(w * 0.12, h * 0.30), (w * 0.19, h * 0.33), (w * 0.12, h * 0.36)],
              fill=(200, 30, 40))
    # steps and lawn
    d.rectangle([0, h * 0.78, w, h * 0.84], fill=(210, 206, 194))
    d.rectangle([0, h * 0.84, w, h], fill=(96, 140, 84))
    for i in range(9):
        d.ellipse([w * (0.06 + i * 0.10), h * 0.88, w * (0.075 + i * 0.10),
                   h * 0.93], fill=(40, 60, 90))
    return frame(im)


def sc_kyiv(w, h):
    """Kyiv mourns: dusk skyline, smoke over a shopping centre, candles."""
    im = new_scene(w, h)
    sky(im, (52, 58, 96), (214, 128, 74))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.80, h * 0.26, h * 0.12, col=(250, 160, 90))
    cloud(d, w * 0.06, h * 0.10, h * 0.05, (255, 200, 160))
    # far skyline
    for bx, bw, bh in [(0.02, 0.10, 0.30), (0.13, 0.07, 0.42),
                       (0.21, 0.09, 0.26), (0.55, 0.08, 0.38),
                       (0.64, 0.10, 0.30), (0.86, 0.09, 0.44)]:
        building(d, w * bx, h * 0.62 - h * bh, w * bw, h * bh, (52, 58, 92))
    # near skyline, lit windows
    for bx, bw, bh in [(0.30, 0.12, 0.50), (0.44, 0.09, 0.62), (0.74, 0.11, 0.52)]:
        building(d, w * bx, h * 0.66 - h * bh, w * bw, h * bh, (30, 34, 62))
    # smoke rising from the struck mall, right side
    smoke(d, w * 0.70, h * 0.18, h * 0.06, (70, 70, 78))
    smoke(d, w * 0.76, h * 0.06, h * 0.05, (110, 110, 118))
    # flames at the mall roofline
    for fx, fh in [(0.72, 0.10), (0.78, 0.14), (0.84, 0.09)]:
        d.polygon([(w * fx, h * 0.62), (w * (fx + 0.02), h * (0.62 - fh)),
                   (w * (fx + 0.04), h * 0.62)], fill=(240, 120, 40))
    # street with candles
    d.rectangle([0, h * 0.66, w, h], fill=(52, 52, 60))
    for i in range(7):
        cx = w * (0.08 + i * 0.13)
        d.rectangle([cx, h * 0.82, cx + 4, h * 0.92], fill=(240, 230, 200))
        d.ellipse([cx - 1, h * 0.78, cx + 5, h * 0.83], fill=(250, 200, 60))
    return frame(im)


def sc_train(w, h):
    """Kim heads home: armoured train crossing a river at dawn, Beijing sky."""
    im = new_scene(w, h)
    sky(im, (38, 52, 96), (214, 128, 74))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.78, h * 0.30, h * 0.13)
    cloud(d, w * 0.08, h * 0.12, h * 0.05, (255, 214, 170))
    cloud(d, w * 0.55, h * 0.07, h * 0.04, (255, 200, 160))
    # far skyline
    for bx, bw, bh in [(0.02, 0.10, 0.30), (0.13, 0.07, 0.42),
                       (0.21, 0.09, 0.26), (0.55, 0.08, 0.38),
                       (0.64, 0.10, 0.30), (0.86, 0.09, 0.44)]:
        building(d, w * bx, h * 0.62 - h * bh, w * bw, h * bh, (52, 58, 92))
    # near skyline with lit windows
    for bx, bw, bh in [(0.30, 0.12, 0.50), (0.44, 0.09, 0.62), (0.74, 0.11, 0.52)]:
        building(d, w * bx, h * 0.66 - h * bh, w * bw, h * bh, (30, 34, 62))
    # red flag on tallest tower
    d.line([(w * 0.485, h * 0.04), (w * 0.485, h * 0.14)], fill=INK, width=2)
    d.polygon([(w * 0.485, h * 0.04), (w * 0.545, h * 0.065), (w * 0.485, h * 0.09)],
              fill=(200, 30, 40))
    # river
    d.rectangle([0, h * 0.66, w, h], fill=(52, 88, 128))
    for i in range(6):
        d.line([(w * (0.05 + 0.15 * i), h * (0.72 + 0.04 * (i % 3))),
                (w * (0.16 + 0.15 * i), h * (0.72 + 0.04 * (i % 3)))],
               fill=(140, 190, 220), width=2)
    # train crossing a bridge
    d.rectangle([0, h * 0.60, w, h * 0.63], fill=(40, 40, 44))
    for i in range(5):
        x = w * (0.06 + i * 0.18)
        d.rectangle([x, h * 0.50, x + w * 0.15, h * 0.60], fill=(34, 120, 70))
        d.rectangle([x + 3, h * 0.52, x + w * 0.15 - 3, h * 0.55],
                    fill=(252, 214, 110))
    d.polygon([(w * 0.02, h * 0.50), (w * 0.06, h * 0.50), (w * 0.06, h * 0.60),
               (w * 0.02, h * 0.60)], fill=(200, 30, 40))
    return frame(im)


# ---------------------------------------------------------------- gallery scenes

def sc_gaza(w, h):
    """Gaza force: tents on the coast, sea, a flag, aid crates."""
    im = new_scene(w, h)
    sky(im, (150, 200, 235), (225, 238, 245))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.84, h * 0.20, h * 0.12)
    cloud(d, w * 0.08, h * 0.08, h * 0.05)
    # sea
    d.rectangle([0, h * 0.58, w, h], fill=(70, 130, 180))
    waves(d, 0, h * 0.66, w, h * 0.66, (190, 225, 240))
    waves(d, 0, h * 0.82, w, h * 0.82, (190, 225, 240))
    # sand strip with tents
    d.rectangle([0, h * 0.44, w, h * 0.58], fill=(222, 200, 150))
    for i, tx in enumerate([0.06, 0.30, 0.54, 0.76]):
        x = w * tx
        d.polygon([(x, h * 0.56), (x + w * 0.08, h * 0.44),
                   (x + w * 0.16, h * 0.56)], fill=(240, 240, 232))
        d.line([(x + w * 0.08, h * 0.44), (x + w * 0.08, h * 0.56)],
               fill=(150, 140, 120), width=1)
    # flag pole with blue-white flag
    d.line([(w * 0.46, h * 0.30), (w * 0.46, h * 0.56)], fill=INK, width=2)
    d.rectangle([w * 0.46, h * 0.30, w * 0.56, h * 0.38], fill=(250, 250, 250))
    d.rectangle([w * 0.46, h * 0.30, w * 0.56, h * 0.325], fill=(30, 90, 180))
    # aid crates
    for cx in (0.10, 0.22):
        d.rectangle([w * cx, h * 0.50, w * (cx + 0.08), h * 0.56],
                    fill=(176, 132, 40))
    return frame(im)


def sc_nato(w, h):
    """Rubio at NATO: headquarters block, ring of allied flags."""
    im = new_scene(w, h)
    sky(im, (170, 205, 235), (230, 238, 244))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.08, h * 0.08, h * 0.05)
    cloud(d, w * 0.60, h * 0.06, h * 0.04)
    # HQ block
    d.rectangle([w * 0.18, h * 0.34, w * 0.82, h * 0.72], fill=(210, 214, 220))
    d.rectangle([w * 0.18, h * 0.34, w * 0.82, h * 0.40], fill=(31, 58, 95))
    for i in range(8):
        d.rectangle([w * (0.22 + i * 0.075), h * 0.46, w * (0.26 + i * 0.075),
                     h * 0.66], fill=(150, 180, 205))
    # NATO compass star on the roof band
    cx, cy = w * 0.50, h * 0.37
    d.polygon([(cx, cy - 8), (cx + 3, cy), (cx, cy + 8), (cx - 3, cy)],
              fill=(255, 255, 255))
    # flag poles in front
    flag_cols = [(200, 30, 40), (30, 90, 180), (255, 255, 255), (250, 205, 90),
                 (34, 120, 70)]
    for i, fc in enumerate(flag_cols):
        fx = w * (0.14 + i * 0.17)
        d.line([(fx, h * 0.72), (fx, h * 0.92)], fill=INK, width=2)
        d.rectangle([fx, h * 0.72, fx + w * 0.10, h * 0.78], fill=fc,
                    outline=INK)
    d.rectangle([0, h * 0.92, w, h], fill=(96, 140, 84))
    return frame(im)


def sc_parliament(w, h):
    """India's Parliament: sandstone block, colonnade, dome, tricolour."""
    im = new_scene(w, h)
    sky(im, (250, 196, 120), (250, 232, 200))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.84, h * 0.24, h * 0.12)
    cloud(d, w * 0.05, h * 0.08, h * 0.05, (255, 246, 220))
    # main block
    d.rectangle([w * 0.10, h * 0.52, w * 0.90, h * 0.80], fill=(214, 178, 132))
    d.rectangle([w * 0.10, h * 0.52, w * 0.90, h * 0.56], fill=(188, 148, 104))
    # colonnade
    for i in range(9):
        x = w * (0.14 + i * 0.082)
        d.rectangle([x, h * 0.58, x + w * 0.03, h * 0.80], fill=(244, 228, 196))
        d.rectangle([x - 2, h * 0.56, x + w * 0.03 + 2, h * 0.59],
                    fill=(244, 228, 196))
    # central dome
    d.pieslice([w * 0.40, h * 0.18, w * 0.60, h * 0.58], 180, 360,
               fill=(168, 52, 44))
    d.rectangle([w * 0.485, h * 0.12, w * 0.515, h * 0.20], fill=(168, 52, 44))
    d.ellipse([w * 0.488, h * 0.09, w * 0.512, h * 0.13], fill=GOLD)
    # Indian flag
    d.line([(w * 0.50, h * 0.02), (w * 0.50, h * 0.12)], fill=INK, width=2)
    d.rectangle([w * 0.50, h * 0.02, w * 0.58, h * 0.045], fill=(255, 153, 51))
    d.rectangle([w * 0.50, h * 0.045, w * 0.58, h * 0.07], fill=(255, 255, 255))
    d.rectangle([w * 0.50, h * 0.07, w * 0.58, h * 0.095], fill=(19, 136, 8))
    # lawn, path, trees
    d.rectangle([0, h * 0.80, w, h], fill=(96, 150, 80))
    d.polygon([(w * 0.46, h * 0.80), (w * 0.54, h * 0.80), (w * 0.60, h),
               (w * 0.40, h)], fill=(222, 208, 180))
    for cx in (0.06, 0.94):
        d.ellipse([w * (cx - 0.05), h * 0.68, w * (cx + 0.05), h * 0.82],
                  fill=(46, 110, 52))
        d.rectangle([w * cx - 2, h * 0.80, w * cx + 2, h * 0.92], fill=(90, 60, 30))
    return frame(im)


def sc_elnino(w, h):
    """Record El Nino: blazing sun over a warming Pacific, waves, thermometer."""
    im = new_scene(w, h)
    sky(im, (250, 170, 90), (250, 220, 160))
    d = ImageDraw.Draw(im)
    # big sun with rays
    cx, cy, r = w * 0.30, h * 0.32, h * 0.20
    for k in range(12):
        ang = k * math.pi / 6
        d.line([(cx + math.cos(ang) * (r + 4), cy + math.sin(ang) * (r + 4)),
                (cx + math.cos(ang) * (r + 16), cy + math.sin(ang) * (r + 16))],
               fill=(230, 120, 30), width=3)
    sun(d, cx, cy, r, col=(250, 140, 50))
    # ocean
    d.rectangle([0, h * 0.60, w, h], fill=(40, 110, 170))
    waves(d, 0, h * 0.68, w, h * 0.68, (150, 205, 235))
    waves(d, 0, h * 0.80, w, h * 0.80, (150, 205, 235))
    waves(d, 0, h * 0.92, w, h * 0.92, (120, 185, 220))
    # thermometer, mercury high
    tx = w * 0.78
    d.rectangle([tx, h * 0.12, tx + 10, h * 0.78], fill=(250, 250, 250),
                outline=INK)
    d.rectangle([tx + 2, h * 0.16, tx + 8, h * 0.74], fill=(220, 60, 50))
    d.ellipse([tx - 6, h * 0.72, tx + 16, h * 0.92], fill=(220, 60, 50),
              outline=INK)
    # rising heat arrows
    for ax in (0.52, 0.62):
        d.line([(w * ax, h * 0.52), (w * ax, h * 0.36)], fill=(200, 40, 40),
               width=3)
        d.polygon([(w * ax - 5, h * 0.38), (w * ax + 5, h * 0.38),
                   (w * ax, h * 0.30)], fill=(200, 40, 40))
    return frame(im)


def sc_bitcoin(w, h):
    """Bitcoin sinks: falling candlestick chart, gold coin, red arrow."""
    im = new_scene(w, h)
    sky(im, (24, 30, 44), (52, 62, 92))
    d = ImageDraw.Draw(im)
    stars(d, w, h, 14, seed=9)
    # chart panel
    d.rectangle([w * 0.06, h * 0.10, w * 0.94, h * 0.88], fill=(250, 248, 240))
    d.rectangle([w * 0.06, h * 0.10, w * 0.94, h * 0.88], outline=INK)
    for gy in (0.28, 0.46, 0.64):
        d.line([(w * 0.06, h * gy), (w * 0.94, h * gy)], fill=(220, 218, 208))
    # candlesticks falling left to right
    tops = [0.22, 0.30, 0.34, 0.44, 0.50, 0.58, 0.66]
    for i, t in enumerate(tops):
        x = w * (0.13 + i * 0.115)
        col = (200, 40, 44) if i >= 3 else (34, 140, 70)
        d.line([(x + 5, h * (t - 0.05)), (x + 5, h * (t + 0.16))], fill=col,
               width=2)
        d.rectangle([x, h * t, x + 10, h * (t + 0.11)], fill=col)
    # big red down arrow
    d.line([(w * 0.16, h * 0.20), (w * 0.84, h * 0.78)], fill=(200, 30, 40),
           width=4)
    d.polygon([(w * 0.84, h * 0.78), (w * 0.70, h * 0.74), (w * 0.82, h * 0.62)],
              fill=(200, 30, 40))
    # coin
    cx, cy, r = w * 0.82, h * 0.22, h * 0.13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26),
              outline=(180, 100, 10), width=2)
    d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6],
              outline=(255, 220, 150), width=2)
    return frame(im)


def sc_chipfab(w, h):
    """Trump at TSMC: desert fab, clean-room block, silicon chip."""
    im = new_scene(w, h)
    sky(im, (250, 200, 130), (250, 235, 205))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.82, h * 0.20, h * 0.12)
    cloud(d, w * 0.06, h * 0.08, h * 0.05, (255, 246, 220))
    # desert ground and cacti
    d.rectangle([0, h * 0.72, w, h], fill=(214, 170, 110))
    for cx in (0.08, 0.92):
        d.rectangle([w * cx, h * 0.60, w * cx + 5, h * 0.78], fill=(60, 130, 70))
        d.rectangle([w * cx - 8, h * 0.66, w * cx, h * 0.70], fill=(60, 130, 70))
    # fab building
    d.rectangle([w * 0.16, h * 0.36, w * 0.84, h * 0.72], fill=(236, 238, 242))
    d.rectangle([w * 0.16, h * 0.36, w * 0.84, h * 0.42], fill=(31, 58, 95))
    for i in range(6):
        d.rectangle([w * (0.20 + i * 0.105), h * 0.48, w * (0.26 + i * 0.105),
                     h * 0.66], fill=(120, 170, 210))
    # chimney stacks with steam
    for sx in (0.24, 0.76):
        d.rectangle([w * sx, h * 0.22, w * (sx + 0.05), h * 0.36],
                    fill=(200, 200, 196))
        smoke(d, w * (sx + 0.01), h * 0.12, h * 0.03, (245, 245, 245))
    # silicon chip in the foreground
    cx, cy = w * 0.50, h * 0.86
    d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(20, 24, 40),
                outline=GOLD, width=2)
    for px in (-22, 22):
        for py in (-8, 0, 8):
            d.line([(cx + px, cy + py), (cx + px + (6 if px < 0 else -6),
                     cy + py)], fill=GOLD, width=2)
    return frame(im)


def sc_chess(w, h):
    """Gukesh draws Game 8: chessboard, king and queen, clock."""
    im = new_scene(w, h)
    sky(im, (120, 90, 70), (210, 180, 140))
    d = ImageDraw.Draw(im)
    # board
    bx0, by0, bs = w * 0.10, h * 0.12, w * 0.62
    sq = bs / 8
    for r in range(8):
        for c in range(8):
            col = (240, 225, 195) if (r + c) % 2 == 0 else (90, 60, 40)
            d.rectangle([bx0 + c * sq, by0 + r * sq, bx0 + (c + 1) * sq,
                         by0 + (r + 1) * sq], fill=col)
    d.rectangle([bx0, by0, bx0 + bs, by0 + bs], outline=INK, width=2)
    # white king (crown) and black queen (coronet) as pieces
    def piece(px, py, col, crown):
        d.ellipse([px - 9, py - 2, px + 9, py + 12], fill=col, outline=INK)
        d.rectangle([px - 7, py - 8, px + 7, py - 1], fill=col, outline=INK)
        if crown:
            d.polygon([(px - 7, py - 8), (px - 4, py - 16), (px, py - 10),
                       (px + 4, py - 16), (px + 7, py - 8)], fill=col,
                      outline=INK)
        else:
            d.ellipse([px - 3, py - 14, px + 3, py - 8], fill=col, outline=INK)
    piece(bx0 + 4.5 * sq, by0 + 6.5 * sq, (250, 250, 245), True)
    piece(bx0 + 3.5 * sq, by0 + 1.5 * sq, (30, 30, 30), False)
    # pawns
    for px, py, col in [(bx0 + 1.5 * sq, by0 + 5.5 * sq, (250, 250, 245)),
                        (bx0 + 6.5 * sq, by0 + 2.5 * sq, (30, 30, 30))]:
        d.ellipse([px - 5, py - 2, px + 5, py + 8], fill=col, outline=INK)
        d.ellipse([px - 3, py - 8, px + 3, py - 2], fill=col, outline=INK)
    # clock on the right
    d.rectangle([w * 0.78, h * 0.30, w * 0.94, h * 0.58], fill=(40, 40, 44))
    d.rectangle([w * 0.80, h * 0.33, w * 0.86, h * 0.44], fill=(250, 250, 245))
    d.rectangle([w * 0.88, h * 0.33, w * 0.92, h * 0.44], fill=(200, 40, 40))
    d.text((w * 0.80, h * 0.48), "3-5", font=font(F_SANS_B, 11),
           fill=(255, 255, 255))
    return frame(im)


def sc_boxing(w, h):
    """World Boxing Cup finals: ring, ropes, gloves, lights."""
    im = new_scene(w, h)
    sky(im, (40, 44, 70), (90, 100, 140))
    d = ImageDraw.Draw(im)
    stars(d, w, h, 10, seed=4)
    # arena crowd dots
    rnd = random.Random(6)
    for _ in range(60):
        x = rnd.uniform(w * 0.05, w * 0.95)
        y = rnd.uniform(h * 0.06, h * 0.26)
        d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5],
                  fill=rnd.choice([(220, 60, 60), (60, 90, 200),
                                   (240, 200, 60), (240, 240, 240)]))
    # ring canvas
    d.polygon([(w * 0.10, h * 0.78), (w * 0.90, h * 0.78), (w * 0.98, h * 0.95),
               (w * 0.02, h * 0.95)], fill=(220, 220, 214))
    # corner posts and ropes
    for px, py in [(0.10, 0.78), (0.90, 0.78), (0.02, 0.95), (0.98, 0.95)]:
        d.rectangle([w * px - 3, h * py - 26, w * px + 3, h * py], fill=RED)
    for ry in (0.60, 0.68, 0.76):
        d.line([(w * 0.10, h * ry), (w * 0.90, h * ry)], fill=RED, width=2)
        d.line([(w * 0.02, h * (ry + 0.17)), (w * 0.10, h * ry)], fill=RED,
               width=2)
        d.line([(w * 0.98, h * (ry + 0.17)), (w * 0.90, h * ry)], fill=RED,
               width=2)
    # two gloves facing off
    for gx, col in [(0.38, (200, 40, 44)), (0.58, (30, 90, 180))]:
        d.ellipse([w * gx, h * 0.44, w * (gx + 0.14), h * 0.62], fill=col,
                  outline=INK, width=2)
        d.rectangle([w * (gx + 0.04), h * 0.60, w * (gx + 0.10), h * 0.70],
                    fill=col, outline=INK)
    # spotlights
    for sx in (0.15, 0.85):
        d.polygon([(w * sx, h * 0.02), (w * (sx - 0.06), h * 0.10),
                   (w * (sx + 0.06), h * 0.10)], fill=(250, 240, 180))
    return frame(im)


def sc_quake_tr(w, h):
    """Turkey quake: cracked ground, shaking houses, seismograph trace."""
    im = new_scene(w, h)
    sky(im, (200, 190, 170), (240, 232, 214))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.10, h * 0.08, h * 0.05, (235, 230, 220))
    # hills
    d.polygon([(0, h * 0.55), (w * 0.30, h * 0.38), (w * 0.60, h * 0.55),
               (w, h * 0.48), (w, h * 0.62), (0, h * 0.62)],
              fill=(150, 130, 100))
    # ground with a jagged crack
    d.rectangle([0, h * 0.62, w, h], fill=(190, 160, 120))
    crack = [(w * 0.48, h * 0.62), (w * 0.52, h * 0.70), (w * 0.46, h * 0.78),
             (w * 0.52, h * 0.86), (w * 0.47, h * 0.94), (w * 0.50, h)]
    d.line(crack, fill=(60, 40, 30), width=3)
    # leaning houses
    for hx, tilt in [(0.14, -4), (0.30, 3)]:
        d.rectangle([w * hx, h * 0.48, w * (hx + 0.12), h * 0.62],
                    fill=(220, 200, 170))
        d.polygon([(w * hx, h * 0.48), (w * (hx + 0.06), h * 0.40),
                   (w * (hx + 0.12), h * 0.48)], fill=(168, 52, 44))
        d.rectangle([w * (hx + 0.04), h * 0.54, w * (hx + 0.08), h * 0.62],
                    fill=(60, 60, 60))
    # seismograph strip
    d.rectangle([w * 0.62, h * 0.70, w * 0.96, h * 0.92], fill=(250, 250, 245),
                outline=INK)
    pts = []
    for i in range(40):
        x = w * (0.63 + i * 0.008)
        amp = 2 if i < 12 else (14 if 12 <= i < 24 else 4)
        y = h * 0.81 + math.sin(i * 1.7) * amp
        pts.append((x, y))
    d.line(pts, fill=(200, 30, 40), width=2)
    return frame(im)


def sc_sudan(w, h):
    """UAE quits the Sudan Quad: desert dunes, a camel, a lone flag."""
    im = new_scene(w, h)
    sky(im, (250, 200, 130), (252, 232, 190))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.80, h * 0.22, h * 0.13)
    cloud(d, w * 0.08, h * 0.10, h * 0.05, (255, 246, 220))
    # dunes
    d.polygon([(0, h * 0.62), (w * 0.35, h * 0.48), (w * 0.70, h * 0.62),
               (w, h * 0.52), (w, h), (0, h)], fill=(232, 190, 120))
    d.polygon([(0, h * 0.78), (w * 0.40, h * 0.66), (w, h * 0.78), (w, h),
               (0, h)], fill=(214, 168, 96))
    # camel silhouette
    cx, cy = w * 0.42, h * 0.62
    d.ellipse([cx - 14, cy - 16, cx + 14, cy + 2], fill=(120, 80, 40))
    d.ellipse([cx - 8, cy - 26, cx + 8, cy - 12], fill=(120, 80, 40))
    d.line([(cx + 10, cy - 22), (cx + 22, cy - 30)], fill=(120, 80, 40),
           width=4)
    d.ellipse([cx + 18, cy - 36, cx + 28, cy - 26], fill=(120, 80, 40))
    for lx in (-10, 10):
        d.line([(cx + lx, cy), (cx + lx, cy + 18)], fill=(120, 80, 40),
               width=3)
    # flag planted in the sand
    d.line([(w * 0.78, h * 0.50), (w * 0.78, h * 0.72)], fill=INK, width=2)
    d.rectangle([w * 0.78, h * 0.50, w * 0.88, h * 0.56], fill=(0, 122, 61))
    d.rectangle([w * 0.78, h * 0.53, w * 0.88, h * 0.56], fill=(255, 255, 255))
    return frame(im)


def sc_hunger(w, h):
    """UN seeks $2.8bn for the Horn: grain sacks, aid truck, dry field."""
    im = new_scene(w, h)
    sky(im, (240, 210, 150), (250, 238, 210))
    d = ImageDraw.Draw(im)
    sun(d, w * 0.16, h * 0.20, h * 0.12)
    # dry field
    d.rectangle([0, h * 0.55, w, h], fill=(206, 170, 100))
    for i in range(24):
        x = w * (0.03 + (i % 8) * 0.12)
        y = h * (0.60 + (i // 8) * 0.12)
        d.line([(x, y), (x + 4, y - 10)], fill=(150, 110, 50), width=2)
    # aid truck
    d.rectangle([w * 0.30, h * 0.58, w * 0.72, h * 0.80], fill=(250, 250, 245),
                outline=INK, width=2)
    d.rectangle([w * 0.72, h * 0.64, w * 0.86, h * 0.80], fill=(30, 90, 180),
                outline=INK, width=2)
    d.rectangle([w * 0.74, h * 0.66, w * 0.80, h * 0.72], fill=(180, 220, 240))
    d.text((w * 0.36, h * 0.64), "UN AID", font=font(F_SANS_B, 11),
           fill=(30, 90, 180))
    for wx in (0.38, 0.64, 0.80):
        d.ellipse([w * wx - 7, h * 0.78, w * wx + 7, h * 0.92], fill=(30, 30, 30))
    # grain sacks
    for sx in (0.08, 0.20):
        d.ellipse([w * sx, h * 0.76, w * (sx + 0.10), h * 0.92],
                  fill=(222, 196, 130), outline=(150, 120, 70))
    return frame(im)


def sc_bus(w, h):
    """Myanmar bus crash: mountain road, ravine, bus on a cliff bend."""
    im = new_scene(w, h)
    sky(im, (170, 200, 225), (230, 238, 244))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.10, h * 0.08, h * 0.05)
    cloud(d, w * 0.60, h * 0.06, h * 0.04)
    # mountains
    d.polygon([(0, h * 0.60), (w * 0.25, h * 0.28), (w * 0.50, h * 0.60)],
              fill=(110, 140, 110))
    d.polygon([(w * 0.30, h * 0.60), (w * 0.60, h * 0.22), (w * 0.95, h * 0.60)],
              fill=(80, 115, 85))
    d.polygon([(w * 0.52, h * 0.34), (w * 0.60, h * 0.22), (w * 0.68, h * 0.34)],
              fill=(250, 250, 250))
    # road winding down
    d.polygon([(0, h * 0.72), (w, h * 0.62), (w, h * 0.72), (0, h * 0.82)],
              fill=(90, 90, 95))
    d.line([(0, h * 0.77), (w, h * 0.67)], fill=(250, 220, 80), width=2)
    # bus tilted on the bend
    bx, by = w * 0.42, h * 0.60
    d.rectangle([bx, by, bx + w * 0.24, by + h * 0.14], fill=(240, 180, 40),
                outline=INK, width=2)
    for i in range(4):
        d.rectangle([bx + 6 + i * 14, by + 4, bx + 16 + i * 14, by + 12],
                    fill=(180, 220, 240))
    d.ellipse([bx + 8, by + h * 0.14 - 4, bx + 18, by + h * 0.14 + 6],
              fill=(30, 30, 30))
    d.ellipse([bx + w * 0.24 - 18, by + h * 0.14 - 4, bx + w * 0.24 - 8,
               by + h * 0.14 + 6], fill=(30, 30, 30))
    # ravine below
    d.polygon([(0, h), (w, h), (w, h * 0.86), (w * 0.60, h * 0.94),
               (w * 0.30, h * 0.88)], fill=(60, 70, 60))
    return frame(im)


def sc_quake_mx(w, h):
    """Mexico quake: shaking city towers, cracked street, siren light."""
    im = new_scene(w, h)
    sky(im, (200, 170, 150), (240, 220, 200))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.08, h * 0.08, h * 0.05, (240, 235, 225))
    # tilting towers
    for bx, bw, bh, tilt in [(0.06, 0.16, 0.42, -3), (0.26, 0.14, 0.52, 2),
                             (0.44, 0.18, 0.38, -2), (0.66, 0.14, 0.48, 3),
                             (0.84, 0.12, 0.34, -3)]:
        building(d, w * bx + tilt, h * 0.66 - h * bh, w * bw, h * bh,
                 (120, 110, 100), win=(255, 230, 150))
    # street with crack
    d.rectangle([0, h * 0.66, w, h], fill=(150, 145, 135))
    d.line([(w * 0.55, h * 0.66), (w * 0.50, h * 0.80), (w * 0.58, h * 0.90),
            (w * 0.52, h)], fill=(50, 45, 40), width=3)
    # siren light
    d.ellipse([w * 0.80, h * 0.76, w * 0.92, h * 0.90], fill=(220, 40, 40))
    d.ellipse([w * 0.83, h * 0.79, w * 0.89, h * 0.87], fill=(250, 120, 120))
    # shaking lines
    for sy in (0.30, 0.38, 0.46):
        d.line([(w * 0.04, h * sy), (w * 0.10, h * sy)], fill=(200, 40, 40),
               width=2)
    return frame(im)


def sc_satellites(w, h):
    """Russia's Rassvet: Soyuz rocket, satellite constellation, stars."""
    im = new_scene(w, h)
    sky(im, (8, 12, 34), (30, 48, 96))
    d = ImageDraw.Draw(im)
    stars(d, w, h, 26, seed=3)
    # Earth curve
    d.ellipse([-w * 0.25, h * 0.78, w * 1.25, h * 1.55], fill=(46, 110, 190))
    d.ellipse([w * 0.10, h * 0.82, w * 0.42, h * 1.05], fill=(70, 150, 90))
    d.ellipse([w * 0.62, h * 0.88, w * 0.86, h * 1.08], fill=(70, 150, 90))
    d.arc([-w * 0.25, h * 0.78, w * 1.25, h * 1.55], 200, 340,
          fill=(160, 210, 240), width=3)
    # rocket
    cx, cy = w * 0.50, h * 0.38
    d.polygon([(cx - w * 0.055, cy + h * 0.16), (cx - w * 0.055, cy - h * 0.06),
               (cx, cy - h * 0.20), (cx + w * 0.055, cy - h * 0.06),
               (cx + w * 0.055, cy + h * 0.16)], fill=(240, 240, 238))
    d.polygon([(cx - w * 0.055, cy - h * 0.06), (cx, cy - h * 0.20),
               (cx + w * 0.055, cy - h * 0.06)], fill=(200, 40, 44))
    d.ellipse([cx - w * 0.025, cy - h * 0.02, cx + w * 0.025, cy + h * 0.06],
              fill=(120, 190, 230), outline=NAVY, width=2)
    d.polygon([(cx - w * 0.055, cy + h * 0.16), (cx - w * 0.10, cy + h * 0.24),
               (cx - w * 0.03, cy + h * 0.16)], fill=(200, 40, 44))
    d.polygon([(cx + w * 0.055, cy + h * 0.16), (cx + w * 0.10, cy + h * 0.24),
               (cx + w * 0.03, cy + h * 0.16)], fill=(200, 40, 44))
    # plume
    d.polygon([(cx - w * 0.035, cy + h * 0.16), (cx + w * 0.035, cy + h * 0.16),
               (cx, cy + h * 0.42)], fill=(250, 180, 60))
    d.polygon([(cx - w * 0.018, cy + h * 0.16), (cx + w * 0.018, cy + h * 0.16),
               (cx, cy + h * 0.32)], fill=(252, 232, 120))
    # satellite constellation
    for sx, sy in [(0.14, 0.14), (0.30, 0.08), (0.82, 0.12), (0.90, 0.30),
                   (0.68, 0.06)]:
        px, py = w * sx, h * sy
        d.rectangle([px - 5, py - 3, px + 5, py + 3], fill=(220, 220, 210),
                    outline=INK)
        d.rectangle([px - 14, py - 1, px - 5, py + 1], fill=(40, 90, 180))
        d.rectangle([px + 5, py - 1, px + 14, py + 1], fill=(40, 90, 180))
    # orbit arcs
    d.arc([w * 0.04, -h * 0.10, w * 0.96, h * 0.42], 200, 340,
          fill=(180, 200, 230), width=1)
    return frame(im)


def sc_flood(w, h):
    """Nepal floods: Himalayan peaks, flooded valley, rooftops in water."""
    im = new_scene(w, h)
    sky(im, (140, 180, 220), (215, 230, 240))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.10, h * 0.08, h * 0.05)
    cloud(d, w * 0.62, h * 0.06, h * 0.04)
    # Himalayan peaks
    d.polygon([(0, h * 0.52), (w * 0.20, h * 0.18), (w * 0.42, h * 0.52)],
              fill=(120, 130, 150))
    d.polygon([(w * 0.12, h * 0.30), (w * 0.20, h * 0.18), (w * 0.28, h * 0.30)],
              fill=(250, 250, 250))
    d.polygon([(w * 0.34, h * 0.52), (w * 0.58, h * 0.14), (w * 0.84, h * 0.52)],
              fill=(95, 108, 130))
    d.polygon([(w * 0.50, h * 0.28), (w * 0.58, h * 0.14), (w * 0.66, h * 0.28)],
              fill=(250, 250, 250))
    d.polygon([(w * 0.72, h * 0.52), (w * 0.90, h * 0.26), (w, h * 0.52)],
              fill=(120, 130, 150))
    # flooded valley
    d.rectangle([0, h * 0.52, w, h], fill=(70, 120, 160))
    waves(d, 0, h * 0.62, w, h * 0.62, (180, 215, 235))
    waves(d, 0, h * 0.78, w, h * 0.78, (180, 215, 235))
    waves(d, 0, h * 0.92, w, h * 0.92, (150, 200, 225))
    # rooftops poking out of the water
    for rx, rw in [(0.10, 0.16), (0.42, 0.14), (0.70, 0.18)]:
        d.polygon([(w * rx, h * 0.62), (w * (rx + rw / 2), h * 0.52),
                   (w * (rx + rw), h * 0.62)], fill=(168, 52, 44))
        d.rectangle([w * rx, h * 0.62, w * (rx + rw), h * 0.68],
                    fill=(220, 200, 170))
    # rescue boat
    bx, by = w * 0.55, h * 0.74
    d.polygon([(bx, by), (bx + w * 0.16, by), (bx + w * 0.13, by + 8),
               (bx + w * 0.03, by + 8)], fill=(220, 60, 40))
    d.ellipse([bx + w * 0.07, by - 8, bx + w * 0.09, by], fill=(250, 200, 60))
    return frame(im)


def sc_supermarket(w, h):
    """Woolworths ruling: supermarket front, shelves, price tags."""
    im = new_scene(w, h)
    sky(im, (200, 225, 240), (240, 244, 248))
    d = ImageDraw.Draw(im)
    cloud(d, w * 0.08, h * 0.06, h * 0.04)
    # storefront
    d.rectangle([w * 0.06, h * 0.22, w * 0.94, h * 0.78], fill=(250, 250, 245),
                outline=INK, width=2)
    d.rectangle([w * 0.06, h * 0.22, w * 0.94, h * 0.34], fill=(34, 120, 70))
    d.text((w * 0.12, h * 0.24), "SUPERMARKET", font=font(F_SANS_B, 12),
           fill=(255, 255, 255))
    # shelves with goods
    for row in (0.42, 0.56):
        d.line([(w * 0.10, h * row), (w * 0.90, h * row)], fill=(150, 140, 120),
               width=2)
        for i in range(7):
            gx = w * (0.12 + i * 0.115)
            col = [(220, 60, 60), (60, 90, 200), (240, 200, 60),
                   (60, 160, 90)][i % 4]
            d.rectangle([gx, h * (row - 0.09), gx + 10, h * row], fill=col)
    # price tags, one slashed
    d.rectangle([w * 0.14, h * 0.64, w * 0.34, h * 0.74], fill=(255, 240, 180),
                outline=INK)
    d.text((w * 0.17, h * 0.66), "$9.99", font=font(F_SANS_B, 11), fill=INK)
    d.line([(w * 0.15, h * 0.73), (w * 0.33, h * 0.65)], fill=(200, 30, 40),
           width=2)
    d.rectangle([w * 0.62, h * 0.64, w * 0.86, h * 0.74], fill=(255, 240, 180),
                outline=INK)
    d.text((w * 0.65, h * 0.66), "SALE", font=font(F_SANS_B, 11), fill=RED)
    # pavement and trolley
    d.rectangle([0, h * 0.78, w, h], fill=(190, 186, 176))
    d.rectangle([w * 0.44, h * 0.82, w * 0.58, h * 0.90], fill=(180, 180, 175),
                outline=INK)
    d.ellipse([w * 0.46, h * 0.90, w * 0.49, h * 0.95], fill=(30, 30, 30))
    d.ellipse([w * 0.53, h * 0.90, w * 0.56, h * 0.95], fill=(30, 30, 30))
    return frame(im)


def sc_billionaires(w, h):
    """3,000 billionaires: towers of gold, coins, city skyline."""
    im = new_scene(w, h)
    sky(im, (30, 40, 70), (90, 100, 150))
    d = ImageDraw.Draw(im)
    stars(d, w, h, 16, seed=12)
    # night skyline
    for bx, bw, bh in [(0.02, 0.12, 0.40), (0.16, 0.10, 0.55),
                       (0.28, 0.14, 0.34), (0.44, 0.10, 0.62),
                       (0.56, 0.12, 0.44), (0.70, 0.10, 0.56),
                       (0.82, 0.12, 0.38)]:
        building(d, w * bx, h * 0.72 - h * bh, w * bw, h * bh, (24, 28, 48))
    # gold coin stacks
    for sx, n in [(0.18, 5), (0.50, 7), (0.80, 4)]:
        for i in range(n):
            y = h * 0.92 - i * 7
            d.ellipse([w * sx - 14, y - 6, w * sx + 14, y + 2],
                      fill=(247, 200, 60), outline=(180, 130, 20))
    # rising arrow
    d.line([(w * 0.10, h * 0.30), (w * 0.88, h * 0.10)], fill=(120, 220, 120),
           width=3)
    d.polygon([(w * 0.88, h * 0.10), (w * 0.76, h * 0.08), (w * 0.86, h * 0.20)],
              fill=(120, 220, 120))
    return frame(im)


# ---------------------------------------------------------------- content

LEADS = [
    ("WASHINGTON \u2014 CHIPS & SPY ROW",
     "Senate grills Nvidia chief over smuggled chips",
     "Huang admits computers with Nvidia chips were smuggled to China; "
     "senators of both parties attack his credibility.",
     sc_capitol),
    ("KYIV \u2014 DAY OF MOURNING",
     "Mall strike kills four as Kyiv buries its dead",
     "A Russian strike hits a Kyiv shopping centre; the capital declares "
     "4 December a day of mourning.",
     sc_kyiv),
    ("BEIJING \u2014 PYONGYANG",
     "Kim heads home after his first state visit",
     "Kim returns to North Korea at dawn after talks with Xi, a 21-gun "
     "salute and tea at Zhongnanhai.",
     sc_train),
]

GALLERY = [
    ("GAZA FORCE", "Israel approves foreign troops", sc_gaza),
    ("RUBIO AT NATO", "Russia \u2018not serious\u2019 on peace", sc_nato),
    ("DELHI PASSES BILLS", "Women\u2019s seats, new boundaries", sc_parliament),
    ("RECORD EL NINO", "Strongest ever, peaking now", sc_elnino),
    ("BITCOIN SINKS", "Below $51,000, two-year low", sc_bitcoin),
    ("TRUMP IN ARIZONA", "TSMC fab groundbreaking", sc_chipfab),
    ("GUKESH TRAILS 3-5", "Game 8 drawn in Geneva", sc_chess),
    ("BOXING FINALS", "Four Indians in title bouts", sc_boxing),
    ("TURKEY QUAKE", "Magnitude 5.5 in Corum", sc_quake_tr),
    ("UAE LEAVES QUAD", "Sudan peace group splits", sc_sudan),
    ("HORN OF AFRICA", "UN seeks $2.8bn to fight hunger", sc_hunger),
    ("MYANMAR CRASH", "Bus kills 24 in ravine plunge", sc_bus),
    ("MEXICO QUAKE", "Magnitude 6.8 felt in capital", sc_quake_mx),
    ("RASSVET LAUNCH", "Russia\u2019s Starlink rival in orbit", sc_satellites),
    ("NEPAL FLOODS", "Death toll reaches 5,366", sc_flood),
    ("WOOLWORTHS RULING", "Court: shoppers were misled", sc_supermarket),
    ("3,000 BILLIONAIRES", "Wealth nears $20 trillion", sc_billionaires),
]

# 50 one-line stories: (bold head, rest). Each must fit one 317 px column.
STORIES = [
    ("EPSTEIN BILL PASSES", "Senate votes unanimously; Trump signing uncertain"),
    ("SCHUMER RE-ELECTED", "Senate Democrats keep Schumer as their leader"),
    ("SHUTDOWN DEAL NEAR", "Senators see path to avert Dec 11 funding lapse"),
    ("VANCE\u2019S 2028 PITCH", "Vice-president lays out early White House bid"),
    ("300TH JUDGE", "Trump secures his 300th judicial appointment"),
    ("MUSK\u2019S $18BN PLEDGE", "Two SpaceX shares for every American child"),
    ("CHINA CARS BLOCKED", "US moves to shut out Chinese automakers"),
    ("GAZA FORCE APPROVED", "Israel backs international troops; 3 states join"),
    ("500 US TROOPS TO GAZA", "Deployment planned within the next 60 days"),
    ("LEBANON WAR CRIMES", "UN: Israel likely committed crimes in Lebanon"),
    ("CHURCHES TORCHED", "Settlers set fire to two West Bank churches"),
    ("EISENKOT\u2019S BID", "Ex-general back on track to challenge Netanyahu"),
    ("RUBIO WARNS NATO", "Russia \u2018not serious\u2019 about a Ukraine peace deal"),
    ("KYIV MOURNS", "Capital marks a day of mourning after the strikes"),
    ("UKRAINE HITS BACK", "Hundreds of drones fired at Russia overnight"),
    ("BERLIN SUMMONS ENVOY", "Berlin protests over damaged Kyiv embassy"),
    ("MOSCOW SUMMONS ENVOYS", "France, Britain called in over fake transcript"),
    ("SPAIN\u2019S FAR-RIGHT TALKS", "PP opens talks, eyes govt by mid-January"),
    ("MERCOSUR SUMMIT", "Uruguay hosts the bloc\u2019s leaders in Montevideo"),
    ("KING PHILIPPE IN BEIRUT", "Belgium\u2019s king meets Lebanon\u2019s president, PM"),
    ("EU JUSTICE COUNCIL", "Ministers meet in Brussels on justice affairs"),
    ("NEPAL FLOOD TOLL 5,366", "3,915 missing from August floods now dead"),
    ("KATHMANDU VISION 2040", "Nepal launches long-term plan for the valley"),
    ("ADB\u2019S $350M FOR SCHOOLS", "Education package approved for Bangladesh"),
    ("SWEDEN\u2013INDIA TIES", "Kristersson signals deeper strategic partnership"),
    ("UAE QUITS SUDAN QUAD", "Emirates leaves the group over peace approach"),
    ("UN SEEKS $2.8BN", "Horn of Africa famine risk drives hunger appeal"),
    ("TURKEY SHAKEN", "Magnitude 5.5 quake strikes Corum province"),
    ("MEXICO QUAKE 6.8", "Southern Mexico tremor felt in the capital"),
    ("MYANMAR BUS CRASH", "At least 24 killed, students among the dead"),
    ("BOAT CAPSIZES", "Migrant boat goes down off Mauritania\u2019s coast"),
    ("JOURNALIST KILLED", "Rights body condemns murder of Tomas Beltran"),
    ("KENYA COURT CASE", "High Court lets case against IEBC chair proceed"),
    ("BITCOIN BELOW $51,000", "Lowest in two years as encryption fears spread"),
    ("ENCRYPTION ALARM", "Big Tech, NSA urge post-quantum cryptography"),
    ("WALL ST MIXED", "S&P +0.06%, Nasdaq +0.34%, Dow -0.20%"),
    ("INDIA PMI JUMPS", "Private-sector growth fastest in five months"),
    ("STARHUB SELLS STAKE", "Temasek unit buys Ensign share for $255m"),
    ("WOOLWORTHS MISLED", "Court: discounts built on inflated prices"),
    ("3,000 BILLIONAIRES", "Combined wealth nears $20 trillion"),
    ("JOBS REPORT DUE", "US November payrolls out at 8:30am ET today"),
    ("RECORD EL NINO", "Strongest on record to peak in Dec-Jan, UN says"),
    ("RUSSIA\u2019S STARLINK RIVAL", "Rassvet satellites launched from Plesetsk"),
    ("GERMAN MISSILES", "Berlin sends more missiles to Ukraine"),
    ("CAT ANSWER KEY", "CAT 2026 provisional key released in India"),
    ("GUKESH TRAILS 3-5", "Game 8 draw leaves champion in deep trouble"),
    ("INDIA\u2019S BOXING FINALS", "Four boxers reach title bouts in Tashkent"),
    ("NARANG TO LEAD IOA", "Olympic medallist set to be elected president"),
    ("TANVI SHARMA ADVANCES", "Reaches Guwahati Masters pre-quarter-finals"),
    ("ATIQA MIR WINS", "First Asian to win FIA Junior Rising Stars"),
]

TIMELINE = [
    (1.0, "Kim returns home at dawn", "01:00"),
    (3.0, "Woolworths ruling in Sydney", "03:00"),
    (5.0, "StarHub\u2019s $255m sale", "05:00"),
    (7.0, "Quake shakes Turkey\u2019s Corum", "07:00"),
    (9.0, "Kyiv marks a day of mourning", "09:00"),
    (10.0, "India passes women\u2019s bills", "10:00"),
    (11.0, "EU justice ministers meet", "11:00"),
    (13.5, "US jobs report due 8:30 ET", "13:30"),
    (17.0, "Gukesh draws Game 8", "17:00"),
    (20.0, "Mercosur summit in Montevideo", "20:00"),
]

MARKERS = [
    (1, "Washington", -77, 39), (2, "Kyiv", 30, 50),
    (3, "Gaza", 34, 31), (4, "London", 0, 51),
    (5, "Berlin", 13, 52), (6, "Ankara", 33, 39),
    (7, "Delhi", 77, 28), (8, "Beijing", 116, 40),
    (9, "Mexico City", -99, 19), (10, "Canberra", 149, -35),
]

CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-115, 70), (-100, 69), (-90, 68),
     (-82, 66), (-76, 62), (-65, 60), (-60, 55), (-55, 47), (-60, 44),
     (-70, 42), (-76, 36), (-80, 31), (-81, 26), (-84, 30), (-90, 21),
     (-95, 17), (-100, 16), (-105, 20), (-110, 24), (-117, 32), (-124, 40),
     (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)],
    [(-79, 9), (-72, 11), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-41, -23), (-48, -28), (-55, -35), (-62, -41),
     (-66, -47), (-68, -52), (-70, -54), (-73, -50), (-73, -40), (-72, -30),
     (-72, -20), (-78, -10), (-81, -4), (-80, 2)],
    [(-17, 15), (-15, 20), (-10, 28), (-5, 35), (0, 36), (8, 37), (12, 34),
     (20, 32), (25, 32), (30, 31), (33, 28), (37, 22), (40, 15), (44, 11),
     (51, 11), (48, 5), (42, -2), (40, -10), (36, -18), (32, -26),
     (28, -33), (20, -35), (17, -32), (14, -25), (12, -17), (10, -8),
     (9, -1), (9, 4), (4, 6), (-8, 4), (-13, 8), (-17, 12)],
    [(-10, 36), (-2, 43), (5, 44), (12, 45), (19, 45), (24, 40), (28, 38),
     (30, 36), (36, 36), (40, 30), (48, 28), (55, 26), (60, 25), (66, 25),
     (72, 20), (78, 15), (80, 10), (82, 14), (88, 22), (92, 16), (97, 12),
     (100, 8), (103, 3), (105, 10), (108, 14), (110, 20), (115, 23),
     (120, 30), (122, 35), (127, 35), (130, 38), (135, 43), (140, 46),
     (142, 50), (148, 55), (155, 60), (162, 58), (170, 60), (178, 65),
     (170, 66), (160, 62), (150, 60), (142, 55), (135, 50), (128, 45),
     (122, 40), (116, 35), (110, 28), (104, 20), (98, 12), (92, 18),
     (86, 20), (80, 18), (76, 12), (72, 20), (66, 25), (60, 25), (54, 26),
     (50, 29), (44, 29), (40, 36), (35, 36), (30, 36), (25, 38), (20, 40),
     (15, 44), (10, 44), (5, 43), (0, 38), (-5, 36)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (137, -35), (142, -38),
     (147, -39), (150, -37), (153, -27), (150, -22), (146, -19), (142, -11),
     (136, -12), (132, -12), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-1, 57), (0, 58), (-2, 57), (-5, 52)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 41), (138, 37), (134, 34), (131, 32)],
]

REGIONS = [("Americas", 14), ("Europe", 11), ("Middle East", 5),
           ("Africa", 4), ("Asia", 14), ("Oceania", 1), ("Global", 4)]
FIELDS = [("Politics & Power", 15), ("War & Conflict", 12),
          ("Markets & Money", 11), ("Disasters & Aid", 7),
          ("Sport & Culture", 8)]


# ---------------------------------------------------------------- helpers

def wrap(text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_map(d, x0, y0, mw, mh):
    """Schematic world map, equirectangular, lon -170..190, lat 75..-55."""
    d.rectangle([x0, y0, x0 + mw, y0 + mh], fill=(206, 226, 238))
    d.rectangle([x0, y0, x0 + mw, y0 + mh], outline=(150, 160, 170))
    for poly in CONTINENTS:
        pts = [(x0 + (lon + 170) / 360 * mw, y0 + (75 - lat) / 130 * mh)
               for lon, lat in poly]
        d.polygon(pts, fill=(216, 196, 150), outline=(150, 130, 100))
    for num, name, lon, lat in MARKERS:
        x = x0 + (lon + 170) / 360 * mw
        y = y0 + (75 - lat) / 130 * mh
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        tf = font(F_SANS_B, 9)
        tw = tf.getlength(str(num))
        d.text((x - tw / 2, y - 6), str(num), font=tf, fill=(255, 255, 255))


def section_head(d, x, y, text, width):
    f = font(F_SANS_B, 14)
    d.text((x, y), text, font=f, fill=NAVY)
    d.line([(x, y + 20), (x + width, y + 20)], fill=RULE, width=2)
    return y + 26


def check_widths(col_w):
    """Fail loudly if any one-line story would overflow its column."""
    hf = font(F_SANS_B, 9)
    bf = font(F_SANS, 9)
    bad = []
    for head, rest in STORIES:
        total = hf.getlength(head) + 3 + bf.getlength(rest)
        if total > col_w:
            bad.append((head, round(total), col_w))
    if bad:
        for head, total, cw in bad:
            print(f"OVERFLOW: {head!r} {total}px > {cw}px", file=sys.stderr)
        raise SystemExit("story line overflow")


# ---------------------------------------------------------------- build

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX  # 976

    # ---- masthead
    y = 8
    tf = font(F_SERIF, 48)
    title = "THE WORLD IN ONE DAY"
    d.text(((W - tf.getlength(title)) / 2, y), title, font=tf, fill=INK)
    y += 56
    df = font(F_SANS_B, 20)
    date = "FRIDAY \u00b7 4 DECEMBER 2026"
    d.text(((W - df.getlength(date)) / 2, y), date, font=df, fill=RED)
    y += 24
    sf = font(F_SANS, 11)
    sub = ("53 verified stories  \u00b7  20 drawn scenes  \u00b7  a world map  "
           "\u00b7  the day, hour by hour")
    d.text(((W - sf.getlength(sub)) / 2, y), sub, font=sf, fill=GREY)
    y += 17
    d.line([(MX, y), (W - MX, y)], fill=INK, width=3)
    y += 5
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    y += 7

    # ---- leads: three large scenes + text
    lead_w = (CW - 2 * 14) // 3
    lead_h = 80
    ly = y
    for i, (kick, head, body, fn) in enumerate(LEADS):
        x = MX + i * (lead_w + 14)
        scene = fn(lead_w, lead_h)
        img.paste(scene, (x, ly))
        ty = ly + lead_h + 5
        kf = font(F_SANS_B, 11)
        d.text((x, ty), kick, font=kf, fill=RED)
        ty += 13
        hf = font(F_SANS_B, 15)
        for ln in wrap(head, hf, lead_w)[:2]:
            d.text((x, ty), ln, font=hf, fill=INK)
            ty += 17
        ty += 2
        bf = font(F_SANS, 11)
        for ln in wrap(body, bf, lead_w)[:2]:
            d.text((x, ty), ln, font=bf, fill=(40, 40, 40))
            ty += 13
    y = ly + lead_h + 5 + 13 + 34 + 2 + 26 + 4

    # ---- gallery header
    y = section_head(d, MX, y, "THE DAY IN PICTURES \u2014 20 DRAWN SCENES", CW)

    # ---- gallery: 17 scenes, 6 cols x 3 rows
    cols, gap = 6, 8
    cell_w = (CW - (cols - 1) * gap) // cols
    scene_h, label_h = 56, 24
    row_h = scene_h + label_h
    gy = y
    for idx, (name, detail, fn) in enumerate(GALLERY):
        r, c = divmod(idx, cols)
        x = MX + c * (cell_w + gap)
        yy = gy + r * (row_h + 5)
        img.paste(fn(cell_w, scene_h), (x, yy))
        nf = font(F_SANS_B, 10)
        df2 = font(F_SANS, 9)
        d.text((x, yy + scene_h + 3), name, font=nf, fill=INK)
        d.text((x, yy + scene_h + 14), detail, font=df2, fill=GREY)
    y = gy + 3 * row_h + 2 * 5 + 4

    # ---- map row
    y = section_head(d, MX, y, "THE WORLD \u2014 WHERE IT HAPPENED", CW)
    map_w, map_h = 630, 60
    draw_map(d, MX, y, map_w, map_h)
    lf = font(F_SANS, 9)
    d.text((MX, y + map_h + 4),
           "1 Washington   2 Kyiv   3 Gaza   4 London   5 Berlin",
           font=lf, fill=GREY)
    d.text((MX, y + map_h + 14),
           "6 Ankara   7 Delhi   8 Beijing   9 Mexico City   10 Canberra",
           font=lf, fill=GREY)
    # right panel: tallies
    px = MX + map_w + 16
    pw = W - MX - px
    pf = font(F_SANS_B, 11)
    d.text((px, y), "BY REGION", font=pf, fill=NAVY)
    d.text((px + pw // 2, y), "BY FIELD", font=pf, fill=NAVY)
    rf = font(F_SANS, 10)
    for i, (name, n) in enumerate(REGIONS):
        d.text((px, y + 16 + i * 12), f"\u25aa {name} \u2014 {n}", font=rf,
               fill=INK)
    for i, (name, n) in enumerate(FIELDS):
        d.text((px + pw // 2, y + 16 + i * 12), f"\u25aa {name} \u2014 {n}",
               font=rf, fill=INK)
    y += map_h + 28

    # ---- story list: 50 items, 3 columns
    y = section_head(d, MX, y, "THE DAY\u2019S NEWS \u2014 50 STORIES", CW)
    col_w = (CW - 2 * 12) // 3
    check_widths(col_w)
    per_col = [17, 17, 16]
    hf = font(F_SANS_B, 9)
    bf = font(F_SANS, 9)
    line_h = 11
    sy = y
    pos = 0
    for ci, count in enumerate(per_col):
        x = MX + ci * (col_w + 12)
        for j in range(count):
            head, rest = STORIES[pos]
            pos += 1
            yy = sy + j * line_h
            d.text((x, yy), head, font=hf, fill=INK)
            hw = hf.getlength(head)
            d.text((x + hw + 3, yy), rest, font=bf, fill=(48, 48, 48))
    y = sy + 17 * line_h + 5

    # ---- timeline
    y = section_head(d, MX, y,
                     "THE DAY, HOUR BY HOUR  (UTC \u2014 \u201c~\u201d = "
                     "approximate time)", CW)
    tx0, tx1 = MX + 10, W - MX - 10
    tl_y = y + 60
    d.line([(tx0, tl_y), (tx1, tl_y)], fill=NAVY, width=3)
    lf = font(F_SANS, 9)
    tf2 = font(F_SANS_B, 10)
    # labels on three alternating heights so neighbours never collide
    heights = [tl_y - 24, tl_y - 40, tl_y - 56]
    for i, (hour, label, tstr) in enumerate(TIMELINE):
        x = tx0 + (hour / 24) * (tx1 - tx0)
        d.ellipse([x - 4, tl_y - 4, x + 4, tl_y + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
        lx = x
        lw = lf.getlength(label)
        d.text((min(max(lx - lw / 2, MX), W - MX - lw), heights[i % 3]), label,
               font=lf, fill=INK)
        # leader line from label down to the dot
        d.line([(lx, heights[i % 3] + 11), (x, tl_y - 5)], fill=(150, 150, 144),
               width=1)
        # times alternate at two depths so close times never collide
        ty2 = tl_y + 8 if i % 2 == 0 else tl_y + 20
        tw = tf2.getlength(tstr)
        d.text((min(max(x - tw / 2, MX), W - MX - tw), ty2), tstr,
               font=tf2, fill=RED)
    y = tl_y + 34

    # ---- footer
    ff = font(F_SANS, 9)
    foot = ("Sources: Reuters, CNN, AP, BBC, WSJ, The Hindu, wire roundups of "
            "4 Dec 2026 \u2014 see SOURCES.md")
    d.text(((W - ff.getlength(foot)) / 2, y), foot, font=ff, fill=GREY)
    y += 10
    assert y <= H, f"layout overflow: y={y}"
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    assert len(STORIES) == 50, f"stories: {len(STORIES)}"
    assert len(GALLERY) == 17, f"gallery: {len(GALLERY)}"
    assert len(TIMELINE) == 10, f"timeline: {len(TIMELINE)}"
    assert len(MARKERS) == 10, f"markers: {len(MARKERS)}"
    assert sum(n for _, n in REGIONS) == 53, "region tally"
    assert sum(n for _, n in FIELDS) == 53, "field tally"
    build().save(out, "PNG", optimize=True)
    print(f"wrote {out}")
