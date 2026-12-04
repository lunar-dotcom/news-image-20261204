#!/usr/bin/env python3
"""Render 'The World in One Day' - Friday 4 December 2026 (v3).

A newspaper front page drawn entirely with Python PIL: masthead, three
lead stories, thirty drawn scene vignettes, a world map with numbered
markers, an hour-by-hour timeline and a forty-item news list - 73 verified
stories in all. The output is fully deterministic: fixed random seeds,
no timestamps, no external assets beyond the DejaVu fonts shipped with
the system.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
INK = (24, 24, 28)
PAPER = (250, 247, 238)
RULE = (120, 110, 96)
ACCENT = (158, 28, 28)          # deep newspaper red
BLUE = (28, 62, 110)
GOLD = (176, 128, 28)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


F = {
    "mast": load(SERIF_B, 40),
    "mast_small": load(SERIF_B, 21),
    "date": load(SANS_B, 13),
    "sub": load(SANS, 11),
    "sect": load(SANS_B, 12),
    "kicker": load(SANS_B, 10),
    "lead_head": load(SERIF_B, 15),
    "lead_body": load(SANS, 10),
    "cap": load(SANS, 10),
    "cap_b": load(SANS_B, 10),
    "map_num": load(SANS_B, 9),
    "legend": load(SANS, 9),
    "time": load(SANS_B, 10),
    "tl": load(SANS, 10),
    "list": load(SANS, 10),
    "list_b": load(SANS_B, 10),
    "foot": load(SANS, 9),
}


def width(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, maxw):
    """Greedy word wrap; returns a list of lines that fit maxw."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if width(draw, trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def vgrad(img, box, top, bottom):
    """Paint a vertical gradient inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    layer = Image.new("RGB", (1, span))
    px = layer.load()
    for i in range(span):
        t = i / span
        px[0, i] = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
    img.paste(layer.resize((x1 - x0, span)), (x0, y0))


def block(draw, x, y, lines, font, fill=INK, leading=None, align="left", boxw=None):
    """Draw lines of text; returns the y just below the last line."""
    lead = leading if leading is not None else font.size + 3
    for line in lines:
        if align == "center" and boxw is not None:
            draw.text((x + (boxw - width(draw, line, font)) / 2, y), line,
                      font=font, fill=fill)
        else:
            draw.text((x, y), line, font=font, fill=fill)
        y += lead
    return y


def rule(draw, x0, y, x1, wdt=1, colour=RULE):
    draw.line([(x0, y), (x1, y)], fill=colour, width=wdt)


def section_head(draw, x, y, wdt, text, colour=ACCENT):
    draw.text((x, y), text, font=F["sect"], fill=colour)
    rule(draw, x, y + 17, x + wdt, 2, colour)
    return y + 24


# ------------------------------------------------------------------ pieces
def sun(draw, cx, cy, r, colour=(255, 206, 84)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour,
                 outline=(214, 148, 20), width=1)
    for k in range(8):
        import math
        a = k * math.pi / 4
        x0 = cx + int((r + 2) * math.cos(a))
        y0 = cy + int((r + 2) * math.sin(a))
        x1 = cx + int((r + 7) * math.cos(a))
        y1 = cy + int((r + 7) * math.sin(a))
        draw.line([(x0, y0), (x1, y1)], fill=(214, 148, 20), width=2)


def moon(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 236, 220))
    draw.ellipse([cx - r + 5, cy - r + 2, cx + r - 1, cy + r - 4],
                 fill=(205, 203, 188))


def cloud(draw, x, y, s, colour=(255, 255, 255)):
    draw.ellipse([x, y, x + int(1.6 * s), y + int(0.7 * s)], fill=colour)
    draw.ellipse([x + int(0.3 * s), y - int(0.35 * s),
                  x + int(1.3 * s), y + int(0.4 * s)], fill=colour)
    draw.ellipse([x + int(0.8 * s), y - int(0.2 * s),
                  x + int(1.9 * s), y + int(0.6 * s)], fill=colour)


def stars(draw, box, rng, n=14, colour=(255, 255, 255)):
    x0, y0, x1, y1 = box
    for _ in range(n):
        sx = rng.randint(x0 + 2, x1 - 3)
        sy = rng.randint(y0 + 2, y1 - 3)
        r = rng.choice([1, 1, 2])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=colour)


def ground(draw, box, colour):
    draw.rectangle(box, fill=colour)


def skyline(draw, box, rng, colour, lit=(255, 214, 110), windows=True):
    """A row of buildings with lit windows across the bottom of box."""
    x0, y0, x1, y1 = box
    x = x0
    while x < x1 - 8:
        bw = rng.randint(12, 24)
        bh = rng.randint(int((y1 - y0) * 0.35), int((y1 - y0) * 0.8))
        by = y1 - bh
        draw.rectangle([x, by, x + bw, y1], fill=colour)
        if rng.random() < 0.4:  # antenna
            draw.line([(x + bw // 2, by), (x + bw // 2, by - 5)],
                      fill=colour, width=1)
        if windows:
            for wy in range(by + 4, y1 - 4, 7):
                for wx in range(x + 3, x + bw - 3, 6):
                    if rng.random() < 0.45:
                        draw.rectangle([wx, wy, wx + 2, wy + 3], fill=lit)
        x += bw + rng.randint(1, 4)


def crowd(draw, y, x0, x1, rng, colours):
    for cx in range(x0, x1, 6):
        c = rng.choice(colours)
        draw.ellipse([cx, y, cx + 4, y + 4], fill=c)          # head
        draw.rectangle([cx, y + 4, cx + 4, y + 9], fill=c)    # body


def rain(draw, box, rng, colour=(170, 195, 225), n=16):
    x0, y0, x1, y1 = box
    for _ in range(n):
        rx = rng.randint(x0, x1)
        ry = rng.randint(y0, y1)
        draw.line([(rx, ry), (rx - 2, ry + 7)], fill=colour, width=1)


def waves(draw, box, colour, n=4):
    x0, y0, x1, y1 = box
    for i in range(n):
        wy = y0 + int((i + 0.5) * (y1 - y0) / n)
        for wx in range(x0, x1 - 6, 12):
            draw.arc([wx, wy - 3, wx + 12, wy + 3], 180, 360, fill=colour,
                     width=1)


def building(draw, x, y, w, h, colour, roof=None):
    draw.rectangle([x, y, x + w, y + h], fill=colour,
                   outline=(40, 40, 40), width=1)
    if roof == "dome":
        draw.pieslice([x - 2, y - w // 3, x + w + 2, y + w // 6], 180, 360,
                      fill=colour, outline=(40, 40, 40))
    elif roof == "tri":
        draw.polygon([(x - 2, y), (x + w + 2, y), (x + w // 2, y - w // 4)],
                     fill=colour, outline=(40, 40, 40))


def columns(draw, x, y, w, h, colour):
    n = 5
    gap = w // n
    for i in range(n):
        cx = x + i * gap + 3
        draw.rectangle([cx, y, cx + 6, y + h], fill=colour,
                       outline=(40, 40, 40), width=1)
    draw.rectangle([x, y - 5, x + w, y], fill=colour)
    draw.rectangle([x, y + h, x + w, y + h + 4], fill=colour)


def train(draw, x, y, w, body, accent):
    cw = w // 3
    for i in range(3):
        cx = x + i * cw
        draw.rectangle([cx + 1, y, cx + cw - 1, y + 16], fill=body,
                       outline=(40, 40, 40), width=1)
        draw.rectangle([cx + 4, y + 3, cx + cw - 5, y + 8], fill=(150, 200, 230))
    draw.rectangle([x, y + 13, x + w, y + 16], fill=accent)
    for wx in range(x + 2, x + w, 9):
        draw.ellipse([wx, y + 18, wx + 3, y + 21], fill=(40, 40, 40))


def chessboard(draw, box):
    x0, y0, x1, y1 = box
    s = (x1 - x0) // 8
    for r in range(8):
        for c in range(8):
            col = (238, 232, 214) if (r + c) % 2 == 0 else (52, 52, 58)
            draw.rectangle([x0 + c * s, y0 + r * s,
                            x0 + (c + 1) * s, y0 + (r + 1) * s], fill=col)
    # two kings facing off
    for kx, col in ((x0 + 3 * s + 3, (20, 20, 24)), (x0 + 4 * s + 3, (250, 250, 250))):
        ky = y0 + 3 * s + 2
        draw.ellipse([kx, ky, kx + s - 6, ky + s - 6], fill=col,
                     outline=(20, 20, 24), width=1)
        draw.rectangle([kx + 1, ky - 3, kx + s - 3, ky], fill=col)


def rocket(draw, cx, y, h):
    bw = 12
    draw.polygon([(cx - bw // 2, y + h * 0.45), (cx + bw // 2, y + h * 0.45),
                  (cx, y)], fill=(238, 238, 240), outline=(40, 40, 40))
    draw.rectangle([cx - bw // 2, y + h * 0.45, cx + bw // 2, y + h * 0.8],
                   fill=(238, 238, 240), outline=(40, 40, 40))
    draw.rectangle([cx - bw // 2, y + h * 0.55, cx + bw // 2, y + h * 0.62],
                   fill=(158, 28, 28))
    draw.polygon([(cx - bw // 2, y + h * 0.8), (cx - bw // 2 - 6, y + h * 0.95),
                  (cx - bw // 2, y + h * 0.9)], fill=(200, 60, 40))
    draw.polygon([(cx + bw // 2, y + h * 0.8), (cx + bw // 2 + 6, y + h * 0.95),
                  (cx + bw // 2, y + h * 0.9)], fill=(200, 60, 40))
    draw.polygon([(cx - 4, y + h * 0.8), (cx + 4, y + h * 0.8),
                  (cx, y + h)], fill=(255, 170, 40))


def chart(draw, box, points, colour, width=2):
    x0, y0, x1, y1 = box
    xs = [x0 + int(i * (x1 - x0) / (len(points) - 1)) for i in range(len(points))]
    lo, hi = min(points), max(points)
    span = max(1, hi - lo)
    ys = [y1 - int((p - lo) * (y1 - y0) / span) for p in points]
    draw.line(list(zip(xs, ys)), fill=colour, width=width, joint="curve")
    for px, py in zip(xs, ys):
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=colour)


def flag(draw, x, y, w, h, stripes):
    n = len(stripes)
    for i, col in enumerate(stripes):
        draw.rectangle([x, y + i * h // n, x + w, y + (i + 1) * h // n],
                       fill=col)
    draw.rectangle([x, y, x + w, y + h], outline=(40, 40, 40), width=1)


def placard(draw, x, y, rng):
    draw.rectangle([x, y, x + 16, y + 11], fill=(255, 255, 255),
                   outline=(40, 40, 40), width=1)
    draw.line([(x + 8, y + 11), (x + 8, y + 20)], fill=(90, 70, 40), width=2)
    draw.line([(x + 3, y + 4), (x + 13, y + 4)], fill=ACCENT, width=2)
    draw.line([(x + 3, y + 8), (x + 13, y + 8)], fill=INK, width=1)

# ------------------------------------------------------------------ scenes
# Each kind paints a small vignette inside box; the caller adds the label.
# Palettes: (sky top, sky bottom, ground).

PALETTES = {
    "senate": ((70, 84, 110), (150, 158, 172), (96, 74, 54)),
    "kyiv": ((38, 44, 66), (120, 78, 70), (52, 48, 52)),
    "train": ((140, 180, 215), (215, 225, 235), (110, 125, 95)),
    "gaza": ((200, 185, 140), (240, 225, 190), (170, 150, 110)),
    "nato": ((60, 78, 110), (140, 150, 170), (120, 96, 70)),
    "parliament": ((150, 185, 220), (220, 230, 240), (110, 125, 105)),
    "elnino": ((30, 90, 140), (90, 160, 200), (20, 70, 120)),
    "bitcoin": ((24, 28, 40), (70, 60, 90), (40, 40, 48)),
    "fab": ((160, 190, 220), (220, 225, 230), (140, 140, 150)),
    "chess": ((90, 70, 90), (170, 150, 160), (70, 55, 60)),
    "boxing": ((60, 60, 80), (150, 140, 160), (90, 70, 60)),
    "quake_tr": ((200, 190, 170), (235, 225, 205), (150, 130, 100)),
    "quad": ((120, 160, 200), (200, 215, 230), (120, 130, 110)),
    "horn": ((230, 200, 130), (245, 225, 170), (190, 160, 100)),
    "bus": ((150, 190, 220), (215, 230, 240), (120, 135, 110)),
    "quake_mx": ((210, 180, 140), (240, 220, 190), (160, 135, 95)),
    "rocket": ((12, 16, 36), (40, 50, 90), (24, 28, 44)),
    "flood": ((120, 150, 180), (190, 205, 220), (60, 110, 150)),
    "court": ((150, 175, 205), (215, 225, 235), (130, 135, 120)),
    "billionaires": ((40, 50, 80), (120, 110, 140), (60, 55, 70)),
    "papua": ((180, 140, 100), (225, 195, 150), (120, 100, 70)),
    "yoon": ((140, 160, 190), (205, 215, 230), (120, 125, 115)),
    "lebanon": ((200, 170, 120), (240, 220, 180), (140, 120, 85)),
    "sarov": ((90, 100, 115), (170, 165, 150), (100, 95, 85)),
    "clipper": ((8, 12, 30), (30, 42, 80), (16, 20, 36)),
    "trading": ((16, 22, 44), (60, 70, 110), (30, 32, 44)),
    "boat": ((90, 130, 170), (170, 200, 225), (30, 80, 120)),
    "heatwave": ((250, 190, 90), (250, 220, 150), (200, 160, 90)),
    "wrapped": ((40, 20, 70), (110, 60, 140), (30, 18, 50)),
    "f1": ((60, 90, 140), (160, 190, 220), (80, 80, 85)),
}


def draw_scene(img, draw, box, kind, seed):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    top, bottom, gnd = PALETTES[kind]
    vgrad(img, box, top, bottom)
    gy = y0 + int(h * 0.72)
    ground(draw, (x0, gy, x1, y1), gnd)

    if kind == "senate":
        # hearing room: flags, long desk, microphones, seated figure
        flag(draw, x0 + 8, y0 + 5, 14, 9, [(158, 28, 28), (255, 255, 255), (28, 62, 110)])
        flag(draw, x0 + 26, y0 + 5, 14, 9, [(28, 62, 110), (255, 255, 255), (158, 28, 28)])
        draw.rectangle([x0 + 6, gy - 12, x1 - 6, gy - 2], fill=(70, 52, 38))
        for mx in (x0 + 22, x0 + w // 2, x1 - 26):
            draw.line([(mx, gy - 12), (mx, gy - 20)], fill=(30, 30, 30), width=2)
            draw.ellipse([mx - 3, gy - 23, mx + 3, gy - 17], fill=(30, 30, 30))
        draw.ellipse([x0 + w // 2 - 7, gy - 30, x0 + w // 2 + 7, gy - 16], fill=(210, 180, 150))
        draw.rectangle([x0 + w // 2 - 12, gy - 16, x0 + w // 2 + 12, gy - 12], fill=(40, 40, 48))

    elif kind == "kyiv":
        moon(draw, x0 + w - 16, y0 + 12, 7)
        stars(draw, (x0, y0, x1, gy), rng, 10)
        skyline(draw, (x0, y0 + 8, x1, gy), rng, (30, 32, 44),
                lit=(255, 190, 90))
        # damaged tower with smoke, candle of remembrance
        draw.polygon([(x0 + 18, gy), (x0 + 18, gy - 26), (x0 + 30, gy - 34),
                      (x0 + 42, gy - 26), (x0 + 42, gy)], fill=(44, 40, 44))
        cloud(draw, x0 + 22, y0 + 2, 7, colour=(120, 110, 110))
        draw.rectangle([x0 + w - 30, gy - 10, x0 + w - 24, gy], fill=(240, 235, 220))
        draw.ellipse([x0 + w - 29, gy - 15, x0 + w - 25, gy - 10], fill=(255, 190, 60))
        crowd(draw, gy + 4, x0 + 6, x1 - 6, rng,
              [(40, 40, 44), (90, 40, 40), (60, 60, 70)])

    elif kind == "train":
        cloud(draw, x0 + 8, y0 + 6, 10)
        cloud(draw, x0 + w - 42, y0 + 12, 8)
        draw.polygon([(x0, gy), (x0 + 30, y0 + 14), (x0 + 52, gy)], fill=(90, 110, 90))
        draw.polygon([(x0 + 40, gy), (x0 + 78, y0 + 8), (x0 + 108, gy)], fill=(80, 100, 85))
        draw.polygon([(x0 + 96, gy), (x0 + 128, y0 + 18), (x0 + 150, gy)], fill=(90, 110, 90))
        train(draw, x0 + 8, gy - 24, w - 16, (30, 90, 40), (200, 170, 40))
        draw.line([(x0, gy + 2), (x1, gy + 2)], fill=(60, 60, 60), width=2)

    elif kind == "gaza":
        sun(draw, x0 + w - 18, y0 + 12, 8)
        for tx in (x0 + 10, x0 + 44, x0 + 78, x0 + 108):
            draw.polygon([(tx, gy - 14), (tx + 12, gy - 26), (tx + 24, gy - 14)],
                         fill=(235, 225, 200), outline=(120, 100, 70))
            draw.line([(tx + 12, gy - 26), (tx + 12, gy - 32)], fill=(90, 70, 40), width=1)
        draw.rectangle([x0 + w // 2 - 22, gy - 12, x0 + w // 2 + 22, gy - 2],
                       fill=(200, 210, 220), outline=(60, 60, 60))
        draw.text((x0 + w // 2 - 14, gy - 11), "AID", font=F["legend"], fill=INK)
        crowd(draw, gy + 3, x0 + 8, x1 - 8, rng,
              [(200, 190, 170), (120, 110, 90), (160, 140, 110)])

    elif kind == "nato":
        for i, stripes in enumerate([[(28, 62, 110), (255, 255, 255), (158, 28, 28)],
                                     [(255, 255, 255), (158, 28, 28), (255, 255, 255)],
                                     [(0, 90, 60), (255, 255, 255), (0, 90, 60)]]):
            flag(draw, x0 + 10 + i * 52, y0 + 6, 16, 10, stripes)
        draw.ellipse([x0 + 14, gy - 16, x1 - 14, gy + 2], fill=(90, 66, 44))
        draw.ellipse([x0 + 22, gy - 20, x1 - 22, gy - 10], fill=(130, 96, 62))
        for sx in range(x0 + 20, x1 - 16, 18):
            draw.ellipse([sx, gy - 26, sx + 6, gy - 20], fill=(210, 180, 150))
        draw.rectangle([x0 + w // 2 - 14, y0 + 20, x0 + w // 2 + 14, gy - 6],
                       fill=(40, 60, 100))
        draw.text((x0 + w // 2 - 10, y0 + 23), "NATO", font=F["legend"], fill=(255, 255, 255))

    elif kind == "parliament":
        sun(draw, x0 + w - 16, y0 + 11, 7)
        draw.line([(x0 + 10, y0 + 14), (x0 + 10, gy - 26)], fill=(60, 60, 60), width=1)
        flag(draw, x0 + 10, y0 + 6, 14, 9,
             [(255, 140, 40), (255, 255, 255), (0, 120, 60)])
        draw.rectangle([x0 + 26, gy - 26, x1 - 26, gy], fill=(200, 190, 170),
                       outline=(40, 40, 40), width=1)
        draw.polygon([(x0 + 26, gy - 26), (x0 + w // 2, gy - 36),
                      (x1 - 26, gy - 26)], fill=(215, 205, 185),
                     outline=(40, 40, 40))
        columns(draw, x0 + 34, gy - 22, w - 68, 18, (225, 218, 200))
        crowd(draw, gy + 3, x0 + 6, x1 - 6, rng, [(60, 60, 70), (120, 60, 40)])

    elif kind == "elnino":
        sun(draw, x0 + w - 18, y0 + 12, 9)
        waves(draw, (x0, gy - 12, x1, gy + 2), (220, 235, 245), 3)
        draw.rectangle([x0 + 10, y0 + 8, x0 + 22, gy - 4], fill=(235, 235, 230),
                       outline=(40, 40, 40))
        draw.rectangle([x0 + 14, gy - 18, x0 + 18, gy - 6], fill=(220, 60, 40))
        draw.ellipse([x0 + 12, gy - 22, x0 + 20, gy - 14], fill=(220, 60, 40))
        draw.text((x0 + 26, y0 + 10), "+2.1°C", font=F["cap_b"], fill=(255, 255, 255))
        for fx in range(x0 + 30, x1 - 10, 16):
            draw.arc([fx, gy - 6, fx + 12, gy + 6], 0, 180, fill=(255, 255, 255), width=2)

    elif kind == "bitcoin":
        chart(draw, (x0 + 8, y0 + 8, x1 - 8, gy - 6), [92, 88, 90, 74, 60, 48, 38],
              (240, 80, 60), 2)
        draw.ellipse([x0 + w // 2 - 15, gy - 22, x0 + w // 2 + 15, gy + 8],
                     fill=(247, 147, 26), outline=(180, 100, 10), width=2)
        draw.text((x0 + w // 2 - 7, gy - 16), "₿", font=F["lead_head"], fill=(255, 255, 255))
        draw.text((x0 + 8, gy - 4), "−14%", font=F["cap_b"], fill=(255, 120, 100))

    elif kind == "fab":
        building(draw, x0 + 10, gy - 30, 44, 30, (190, 195, 205))
        building(draw, x0 + 62, gy - 22, 34, 22, (170, 175, 185))
        draw.rectangle([x0 + 104, gy - 38, x0 + 108, gy], fill=(150, 150, 160))
        draw.rectangle([x0 + 112, gy - 30, x0 + 116, gy], fill=(150, 150, 160))
        cloud(draw, x0 + 96, y0 + 2, 8, colour=(235, 235, 235))
        draw.ellipse([x0 + w // 2 - 12, y0 + 8, x0 + w // 2 + 12, y0 + 32],
                     fill=(60, 90, 140), outline=(200, 220, 240), width=1)
        draw.line([(x0 + w // 2 - 8, y0 + 20), (x0 + w // 2 + 8, y0 + 20)],
                  fill=(200, 220, 240), width=1)
        draw.line([(x0 + w // 2, y0 + 12), (x0 + w // 2, y0 + 28)],
                  fill=(200, 220, 240), width=1)
        for wx in range(x0 + 14, x0 + 50, 8):
            draw.rectangle([wx, gy - 26, wx + 4, gy - 20], fill=(255, 214, 110))

    elif kind == "chess":
        chessboard(draw, (x0 + w // 2 - 24, y0 + 2, x0 + w // 2 + 24, y0 + 50))
        draw.rectangle([x0 + 6, gy - 4, x0 + 40, gy], fill=(240, 240, 235))
        draw.text((x0 + 8, gy - 4), "3–5", font=F["cap_b"], fill=INK)
        draw.ellipse([x1 - 26, gy - 12, x1 - 14, gy], fill=(210, 180, 150))
        draw.rectangle([x1 - 28, gy - 12, x1 - 12, gy - 2], fill=(40, 40, 48))

    elif kind == "boxing":
        draw.rectangle([x0 + 14, gy - 26, x1 - 14, gy - 4], fill=(200, 200, 210),
                       outline=(40, 40, 40))
        for px in (x0 + 14, x1 - 14):
            draw.line([(px, gy - 26), (px, gy - 4)], fill=(158, 28, 28), width=3)
        draw.line([(x0 + 14, gy - 26), (x1 - 14, gy - 26)], fill=(158, 28, 28), width=2)
        draw.ellipse([x0 + w // 2 - 18, gy - 22, x0 + w // 2 - 8, gy - 12], fill=(210, 180, 150))
        draw.ellipse([x0 + w // 2 + 8, gy - 22, x0 + w // 2 + 18, gy - 12], fill=(160, 120, 100))
        draw.rectangle([x0 + w // 2 - 20, gy - 12, x0 + w // 2 - 6, gy - 4], fill=(28, 62, 110))
        draw.rectangle([x0 + w // 2 + 6, gy - 12, x0 + w // 2 + 20, gy - 4], fill=(158, 28, 28))
        crowd(draw, gy + 4, x0 + 6, x1 - 6, rng, [(40, 40, 44), (120, 90, 60), (80, 80, 90)])

    elif kind == "quake_tr":
        building(draw, x0 + 12, gy - 28, 26, 28, (200, 190, 175))
        draw.polygon([(x0 + 46, gy), (x0 + 46, gy - 24), (x0 + 52, gy - 30),
                      (x0 + 74, gy - 24), (x0 + 74, gy)], fill=(190, 180, 165))
        draw.line([(x0 + 80, gy), (x0 + 92, gy - 8), (x0 + 104, gy + 2),
                   (x0 + 116, gy - 6), (x0 + 128, gy)], fill=(60, 50, 40), width=2)
        draw.rectangle([x0 + w - 34, y0 + 6, x0 + w - 8, y0 + 26], fill=(255, 255, 255),
                       outline=(40, 40, 40))
        draw.line([(x0 + w - 32, y0 + 16), (x0 + w - 24, y0 + 10), (x0 + w - 18, y0 + 20),
                   (x0 + w - 12, y0 + 12)], fill=(220, 60, 40), width=2)
        draw.text((x0 + 8, y0 + 6), "M5.5", font=F["cap_b"], fill=(158, 28, 28))

    elif kind == "quad":
        for i, stripes in enumerate([[(0, 120, 60), (255, 255, 255), (255, 140, 40)],
                                     [(158, 28, 28), (255, 255, 255), (28, 62, 110)],
                                     [(200, 170, 40), (255, 255, 255), (0, 90, 60)]]):
            flag(draw, x0 + 10 + i * 46, y0 + 8, 18, 11, stripes)
        draw.rectangle([x0 + w - 40, y0 + 8, x0 + w - 22, y0 + 19], fill=(240, 240, 235),
                       outline=(40, 40, 40))
        draw.line([(x0 + w - 38, y0 + 10), (x0 + w - 24, y0 + 17)], fill=(158, 28, 28), width=2)
        draw.line([(x0 + w - 24, y0 + 10), (x0 + w - 38, y0 + 17)], fill=(158, 28, 28), width=2)
        draw.ellipse([x0 + 16, gy - 14, x1 - 16, gy + 2], fill=(90, 66, 44))
        for sx in range(x0 + 26, x1 - 20, 26):
            draw.ellipse([sx, gy - 22, sx + 7, gy - 14], fill=(210, 180, 150))
        draw.rectangle([x0 + w - 34, gy - 22, x0 + w - 27, gy - 14],
                       fill=(200, 200, 200), outline=(40, 40, 40))  # empty chair

    elif kind == "horn":
        sun(draw, x0 + w - 18, y0 + 12, 10, colour=(255, 180, 60))
        for cx in range(x0 + 6, x1 - 20, 22):
            draw.line([(cx, gy), (cx + 4, gy - 14), (cx + 8, gy)], fill=(120, 100, 60), width=1)
        for sx in (x0 + 12, x0 + 52, x0 + 96):
            draw.rectangle([sx, gy - 10, sx + 18, gy], fill=(220, 205, 170),
                           outline=(120, 100, 60))
            draw.text((sx + 3, gy - 9), "AID", font=F["legend"], fill=INK)
        draw.line([(x0, gy + 4), (x1, gy + 4)], fill=(140, 110, 60), width=1)

    elif kind == "bus":
        cloud(draw, x0 + 10, y0 + 6, 9)
        draw.polygon([(x0, gy), (x0 + 40, y0 + 10), (x0 + 80, gy)], fill=(100, 120, 95))
        draw.polygon([(x0 + 70, gy), (x0 + 120, y0 + 16), (x0 + 150, gy)], fill=(90, 110, 88))
        draw.line([(x0 + 8, gy - 6), (x1 - 8, gy - 2)], fill=(60, 55, 50), width=3)
        draw.rectangle([x0 + 16, gy - 22, x0 + 52, gy - 6], fill=(200, 170, 40),
                       outline=(40, 40, 40))
        for wx in range(x0 + 20, x0 + 50, 8):
            draw.rectangle([wx, gy - 19, wx + 5, gy - 13], fill=(150, 200, 230))
        draw.ellipse([x0 + 22, gy - 5, x0 + 26, gy - 1], fill=(40, 40, 40))
        draw.ellipse([x0 + 44, gy - 5, x0 + 48, gy - 1], fill=(40, 40, 40))

    elif kind == "quake_mx":
        skyline(draw, (x0, y0 + 10, x1, gy), rng, (120, 100, 80), lit=(255, 220, 130))
        draw.line([(x0 + 8, gy - 4), (x0 + 30, gy + 2), (x0 + 52, gy - 6),
                   (x0 + 74, gy + 2), (x0 + 96, gy - 4), (x1 - 8, gy)], fill=(60, 50, 40), width=2)
        draw.rectangle([x0 + 8, y0 + 6, x0 + 44, y0 + 24], fill=(255, 255, 255),
                       outline=(40, 40, 40))
        draw.line([(x0 + 10, y0 + 15), (x0 + 18, y0 + 15), (x0 + 22, y0 + 9),
                   (x0 + 26, y0 + 21), (x0 + 30, y0 + 12), (x0 + 42, y0 + 15)],
                  fill=(220, 60, 40), width=2)
        draw.text((x0 + 50, y0 + 8), "M6.8", font=F["cap_b"], fill=(158, 28, 28))

    elif kind == "rocket":
        stars(draw, (x0, y0, x1, gy), rng, 16)
        moon(draw, x0 + 16, y0 + 12, 7)
        rocket(draw, x0 + w // 2 + 18, y0 + 4, int(h * 0.62))
        # satellite: Rassvet constellation
        draw.rectangle([x0 + 12, y0 + 26, x0 + 30, y0 + 34], fill=(200, 205, 215),
                       outline=(40, 40, 40))
        draw.line([(x0 + 6, y0 + 30), (x0 + 12, y0 + 30)], fill=(80, 100, 160), width=3)
        draw.line([(x0 + 30, y0 + 30), (x0 + 36, y0 + 30)], fill=(80, 100, 160), width=3)
        draw.ellipse([x0 + w - 30, y0 + 40, x0 + w - 22, y0 + 48], fill=(200, 205, 215),
                     outline=(40, 40, 40))
        draw.line([(x0, gy + 6), (x1, gy + 6)], fill=(120, 120, 140), width=1)

    elif kind == "flood":
        cloud(draw, x0 + 8, y0 + 4, 10, colour=(200, 200, 205))
        rain(draw, (x0, y0 + 2, x1, gy - 6), rng, n=18)
        draw.rectangle([x0 + 12, gy - 18, x0 + 44, gy - 2], fill=(190, 170, 140),
                       outline=(60, 50, 40))
        building(draw, x0 + 12, gy - 30, 32, 14, (200, 180, 150))
        draw.rectangle([x0 + 60, gy - 12, x0 + 104, gy - 2], fill=(200, 90, 40),
                       outline=(40, 40, 40))
        draw.ellipse([x0 + 64, gy - 18, x0 + 70, gy - 12], fill=(210, 180, 150))
        draw.ellipse([x0 + 92, gy - 18, x0 + 98, gy - 12], fill=(160, 120, 100))
        waves(draw, (x0, gy + 2, x1, y1 - 2), (210, 225, 235), 2)

    elif kind == "court":
        draw.rectangle([x0 + 10, gy - 26, x0 + 62, gy - 2], fill=(150, 160, 170),
                       outline=(40, 40, 40))
        draw.text((x0 + 14, gy - 22), "WOOLWORTHS", font=F["legend"], fill=(255, 255, 255))
        # scales of justice
        cx = x0 + w - 30
        draw.line([(cx, y0 + 8), (cx, gy - 8)], fill=(120, 100, 40), width=2)
        draw.line([(cx - 14, y0 + 12), (cx + 14, y0 + 12)], fill=(120, 100, 40), width=2)
        draw.polygon([(cx - 16, y0 + 20), (cx - 10, y0 + 20), (cx - 13, y0 + 14)],
                     fill=(180, 150, 60))
        draw.polygon([(cx + 10, y0 + 20), (cx + 16, y0 + 20), (cx + 13, y0 + 14)],
                     fill=(180, 150, 60))
        draw.rectangle([cx - 8, gy - 8, cx + 8, gy - 2], fill=(120, 100, 40))

    elif kind == "billionaires":
        skyline(draw, (x0, y0 + 6, x1, gy), rng, (52, 52, 66), lit=(255, 214, 110))
        draw.ellipse([x0 + w // 2 - 13, y0 + 2, x0 + w // 2 + 13, y0 + 28],
                     fill=(247, 200, 60), outline=(180, 130, 20), width=2)
        draw.text((x0 + w // 2 - 4, y0 + 6), "$", font=F["lead_head"], fill=(120, 80, 10))
        draw.text((x0 + 8, gy - 2), "3,000", font=F["cap_b"], fill=(255, 220, 130))
        draw.text((x1 - 44, gy - 2), "$20tn", font=F["cap_b"], fill=(255, 220, 130))

    elif kind == "papua":
        draw.polygon([(x0 + 8, gy), (x0 + 14, gy - 30), (x0 + 20, gy)], fill=(90, 110, 70))
        draw.polygon([(x0 + 22, gy), (x0 + 30, gy - 38), (x0 + 38, gy)], fill=(80, 100, 65))
        cloud(draw, x0 + w - 52, y0 + 8, 10, colour=(90, 85, 80))
        crowd(draw, gy - 2, x0 + 44, x1 - 6, rng,
              [(40, 40, 44), (140, 40, 40), (60, 60, 70), (180, 140, 60)])
        for px in (x0 + 60, x0 + 96, x0 + 128):
            placard(draw, px, gy - 26, rng)
        draw.text((x0 + 8, y0 + 6), "62", font=F["lead_head"], fill=(158, 28, 28))

    elif kind == "yoon":
        draw.rectangle([x0 + 30, gy - 28, x1 - 30, gy], fill=(205, 200, 190),
                       outline=(40, 40, 40), width=1)
        draw.polygon([(x0 + 30, gy - 28), (x0 + w // 2, gy - 36),
                      (x1 - 30, gy - 28)], fill=(220, 215, 205),
                     outline=(40, 40, 40))
        columns(draw, x0 + 38, gy - 24, w - 76, 20, (230, 225, 215))
        # gavel
        draw.line([(x0 + 14, gy - 10), (x0 + 30, gy - 22)], fill=(90, 60, 30), width=3)
        draw.rectangle([x0 + 26, gy - 28, x0 + 38, gy - 20], fill=(120, 80, 40),
                       outline=(40, 40, 40))
        draw.ellipse([x0 + w - 30, gy - 12, x0 + w - 12, gy - 2], fill=(180, 150, 60),
                     outline=(40, 40, 40))
        draw.text((x0 + w - 28, gy - 10), "23y", font=F["legend"], fill=INK)

    elif kind == "lebanon":
        draw.polygon([(x0 + 10, gy), (x0 + 20, gy - 34), (x0 + 30, gy)], fill=(200, 190, 170))
        draw.ellipse([x0 + 14, gy - 36, x0 + 26, gy - 28], fill=(210, 200, 180),
                     outline=(60, 50, 40))
        crowd(draw, gy - 2, x0 + 36, x1 - 6, rng,
              [(40, 40, 44), (140, 40, 40), (60, 90, 60), (180, 140, 60)])
        for px in (x0 + 52, x0 + 88, x0 + 122):
            placard(draw, px, gy - 28, rng)
        flag(draw, x0 + w - 26, y0 + 6, 16, 10,
             [(158, 28, 28), (255, 255, 255), (158, 28, 28)])

    elif kind == "sarov":
        cloud(draw, x0 + w - 56, y0 + 4, 10, colour=(110, 105, 100))
        building(draw, x0 + 14, gy - 30, 40, 30, (150, 150, 155))
        building(draw, x0 + 62, gy - 20, 30, 20, (140, 140, 145))
        draw.rectangle([x0 + 100, gy - 40, x0 + 106, gy], fill=(130, 130, 135))
        # warning triangle
        tx, ty = x0 + w // 2 - 4, y0 + 6
        draw.polygon([(tx, ty + 16), (tx + 10, ty), (tx + 20, ty + 16)],
                     fill=(255, 200, 40), outline=(40, 40, 40))
        draw.text((tx + 8, ty + 5), "!", font=F["cap_b"], fill=INK)
        draw.text((x0 + 8, gy - 2), "5 killed", font=F["cap_b"], fill=(255, 220, 130))

    elif kind == "clipper":
        stars(draw, (x0, y0, x1, y1), rng, 18)
        # Earth, lower left corner, fully inside the frame
        draw.ellipse([x0 + 4, gy - 6, x0 + 24, gy + 14], fill=(50, 110, 190))
        draw.ellipse([x0 + 8, gy + 2, x0 + 20, gy + 10], fill=(70, 150, 90))
        # Clipper spacecraft with long solar wings
        cx, cy = x0 + w // 2 + 14, y0 + 22
        draw.rectangle([cx - 5, cy - 4, cx + 5, cy + 4], fill=(220, 225, 235),
                       outline=(40, 40, 40))
        draw.rectangle([cx - 34, cy - 3, cx - 5, cy + 3], fill=(40, 70, 160))
        draw.rectangle([cx + 5, cy - 3, cx + 34, cy + 3], fill=(40, 70, 160))
        draw.line([(cx - 34, cy), (cx - 40, cy + 12)], fill=(255, 220, 120), width=2)
        draw.line([(cx - 34, cy), (cx - 28, cy + 14)], fill=(255, 220, 120), width=1)
        draw.text((x0 + w - 52, y1 - 12), "2,000 mi up", font=F["legend"],
                  fill=(220, 225, 240))

    elif kind == "wrapped":
        # vinyl disc with music notes
        cx, cy = x0 + w // 2 - 8, gy - 18
        draw.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(20, 18, 24),
                     outline=(200, 200, 210), width=1)
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=(90, 85, 100), width=1)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(30, 200, 120))
        for nx, ny, s in ((x0 + w - 26, y0 + 10, 1), (x0 + 12, y0 + 8, 1),
                          (x0 + w - 14, gy - 12, 0)):
            r = 3 + s
            draw.ellipse([nx, ny, nx + r + 2, ny + r], fill=(255, 255, 255))
            draw.line([(nx + r + 1, ny), (nx + r + 1, ny - 12)], fill=(255, 255, 255), width=2)
            draw.line([(nx + r + 1, ny - 12), (nx + r + 6, ny - 9)], fill=(255, 255, 255), width=2)
        draw.text((x0 + w - 44, gy - 2), "2026", font=F["cap_b"], fill=(255, 255, 255))

    elif kind == "trading":
        stars(draw, (x0, y0, x1, gy), rng, 12)
        moon(draw, x0 + 16, y0 + 12, 7)
        building(draw, x0 + 30, gy - 34, w - 60, 34, (70, 80, 110))
        columns(draw, x0 + 38, gy - 26, w - 76, 22, (100, 110, 140))
        # clock showing night trading
        draw.ellipse([x0 + w // 2 - 9, y0 + 4, x0 + w // 2 + 9, y0 + 22],
                     fill=(240, 240, 235), outline=(40, 40, 40))
        draw.line([(x0 + w // 2, y0 + 13), (x0 + w // 2, y0 + 7)], fill=INK, width=1)
        draw.line([(x0 + w // 2, y0 + 13), (x0 + w // 2 + 5, y0 + 13)], fill=INK, width=1)
        # candlesticks along the base
        for i, (cy0, cy1) in enumerate([(gy - 16, gy - 8), (gy - 12, gy - 4),
                                        (gy - 20, gy - 10), (gy - 14, gy - 6)]):
            cx = x0 + 12 + i * 10
            col = (80, 200, 120) if i % 2 == 0 else (240, 80, 60)
            draw.rectangle([cx, cy0, cx + 5, cy1], fill=col)
        draw.text((x0 + w - 46, gy - 2), "24-hour", font=F["legend"], fill=(200, 210, 235))

    elif kind == "boat":
        waves(draw, (x0, y0 + 26, x1, y1 - 4), (200, 220, 235), 4)
        # small crowded boat on a swell
        bx, by = x0 + w // 2 - 26, gy - 16
        draw.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 10), (bx + 8, by + 10)],
                     fill=(120, 80, 50), outline=(40, 40, 40))
        for hx in range(bx + 6, bx + 48, 8):
            draw.ellipse([hx, by - 7, hx + 5, by - 2], fill=(210, 180, 150))
        draw.line([(bx + 26, by), (bx + 26, by - 16)], fill=(60, 50, 40), width=1)
        draw.polygon([(bx + 26, by - 16), (bx + 40, by - 4), (bx + 26, by - 4)],
                     fill=(240, 235, 220))
        cloud(draw, x0 + 8, y0 + 4, 9, colour=(200, 205, 215))
        draw.text((x0 + 8, y0 + 4), "Bargny →", font=F["legend"], fill=(235, 240, 245))

    elif kind == "heatwave":
        sun(draw, x0 + w // 2, y0 + 16, 12, colour=(255, 150, 40))
        draw.rectangle([x0 + 10, y0 + 8, x0 + 20, gy - 6], fill=(245, 245, 240),
                       outline=(40, 40, 40))
        draw.rectangle([x0 + 13, gy - 20, x0 + 17, gy - 8], fill=(220, 60, 40))
        draw.ellipse([x0 + 12, gy - 24, x0 + 18, gy - 18], fill=(220, 60, 40))
        draw.text((x0 + 24, y0 + 10), "46°C", font=F["cap_b"], fill=(158, 28, 28))
        # cracked dry earth
        for cx in range(x0 + 30, x1 - 10, 26):
            draw.line([(cx, gy), (cx + 8, gy + 6), (cx + 4, gy + 12)],
                      fill=(140, 100, 50), width=1)
        draw.line([(x0 + 8, gy + 8), (x0 + 40, gy + 2), (x0 + 70, gy + 10),
                   (x1 - 8, gy + 4)], fill=(150, 110, 60), width=2)

    elif kind == "f1":
        # floodlit circuit at dusk, race car and chequered flag
        draw.rectangle([x0, gy - 2, x1, gy + 2], fill=(60, 60, 66))
        draw.line([(x0, gy + 6), (x1, gy + 6)], fill=(240, 240, 240), width=1)
        for lx in (x0 + 16, x0 + w // 2, x1 - 20):
            draw.line([(lx, y0 + 4), (lx, gy - 4)], fill=(120, 120, 130), width=1)
            draw.ellipse([lx - 3, y0 + 4, lx + 3, y0 + 10], fill=(255, 240, 180))
        # car
        cx, cy = x0 + w // 2 - 24, gy - 16
        draw.polygon([(cx, cy + 8), (cx + 10, cy + 8), (cx + 14, cy),
                      (cx + 34, cy), (cx + 40, cy + 8), (cx + 48, cy + 8)],
                     fill=(200, 30, 30), outline=(40, 40, 40))
        draw.rectangle([cx + 16, cy - 4, cx + 28, cy], fill=(200, 30, 30))
        draw.ellipse([cx + 8, cy + 6, cx + 16, cy + 14], fill=(30, 30, 30))
        draw.ellipse([cx + 34, cy + 6, cx + 42, cy + 14], fill=(30, 30, 30))
        # chequered flag
        fx, fy = x1 - 26, y0 + 8
        draw.line([(fx, fy), (fx, fy + 18)], fill=(60, 60, 60), width=1)
        for r in range(3):
            for c in range(3):
                col = (20, 20, 20) if (r + c) % 2 == 0 else (250, 250, 250)
                draw.rectangle([fx + 1 + c * 5, fy + r * 5, fx + 6 + c * 5, fy + 5 + r * 5],
                               fill=col)
        draw.text((x0 + 8, y0 + 6), "ABU DHABI", font=F["cap_b"], fill=(255, 255, 255))

    draw.rectangle(box, outline=(90, 84, 74), width=1)

# ------------------------------------------------------------------ data
LEADS = [
    ("WASHINGTON", "Senate grills Nvidia chief over smuggled chips",
     "Jensen Huang admits AI chips reached China illicitly as senators from "
     "both parties pile on — and question his credibility."),
    ("WASHINGTON", "US jobs shock: payrolls fall 6,000",
     "November jobs unexpectedly shrink against forecasts of +90,000 — the "
     "surprise drop lands days before the Fed decides on rates."),
    ("KYIV", "Mall strike kills four as Kyiv buries its dead",
     "Russia's strike on a Kyiv shopping mall kills four; the capital marks "
     "4 December a day of mourning after days of deadly attacks."),
]

# (kind, caption) — 30 scenes, caption is the story the picture tells.
SCENES = [
    ("senate", "Senate grills Nvidia chief"),
    ("kyiv", "Kyiv mourns mall victims"),
    ("train", "Kim's train heads home"),
    ("gaza", "Gaza stabilisation force"),
    ("nato", "Rubio: Russia 'not serious'"),
    ("parliament", "Delhi passes three bills"),
    ("elnino", "Record El Niño peaks"),
    ("bitcoin", "Bitcoin sinks below $51,000"),
    ("fab", "Trump at TSMC fab, Arizona"),
    ("chess", "Gukesh trails 3–5 in Geneva"),
    ("boxing", "Four Indians in boxing finals"),
    ("quake_tr", "Quake shakes Çorum, Turkey"),
    ("quad", "UAE quits Sudan Quad"),
    ("horn", "Horn of Africa: $2.8bn plea"),
    ("bus", "Myanmar bus crash kills 24"),
    ("quake_mx", "M6.8 quake rattles Mexico"),
    ("rocket", "Russia launches Rassvet sats"),
    ("flood", "Nepal flood toll hits 5,366"),
    ("court", "Woolworths misled shoppers"),
    ("billionaires", "World passes 3,000 billionaires"),
    ("papua", "Papua riots kill at least 62"),
    ("yoon", "Yoon's sentence cut to 23 years"),
    ("lebanon", "Lebanon's 'day of rage'"),
    ("sarov", "Blast kills five at Sarov"),
    ("clipper", "Europa Clipper swings by Earth"),
    ("trading", "Wall St to trade all night"),
    ("boat", "Senegal boat: hundreds missing"),
    ("heatwave", "Australia's first heatwave"),
    ("wrapped", "Spotify Wrapped 2026 lands"),
    ("f1", "F1: Abu Dhabi GP practice"),
]

# 40 further one-line stories: (bold lead-in, rest of line).
NEWS_LIST = [
    ("Epstein bill", "passes the US Senate unanimously"),
    ("Musk pledges", "$18bn of SpaceX shares for US children"),
    ("US moves", "closer to blocking Chinese carmakers"),
    ("UN report", "finds Israel likely committed war crimes"),
    ("Settlers torch", "churches in the occupied West Bank"),
    ("Eisenkot", "back on track in bid to oust Netanyahu"),
    ("Kyiv hits back", "with hundreds of drones overnight"),
    ("Berlin summons", "Russian envoy over damaged embassy"),
    ("Moscow summons", "French, British envoys over fake call"),
    ("Spain's PP", "opens talks with the far right"),
    ("Carney drops", "Canada's 2030 climate target"),
    ("India's RBI", "raises repo rate to 6% on inflation"),
    ("Alstom wins", "£1.7bn rail fleet deal in Derby"),    ("Gaza floods", "drown a boy, displace thousands"),
    ("González returns", "to Venezuela from exile"),
    ("Abby Choi case", "ex-husband, in-laws guilty of murder"),
    ("Houthis strike", "Saudi base; Syria's navy chief killed"),
    ("Two US soldiers", "killed in Jordan vehicle rollover"),
    ("Judge blocks", "Trump's 250-foot arch at Arlington"),
    ("Somalia cholera", "cases hit this year's high, WHO says"),
    ("White House", "meets AI accord signers on controls"),
    ("Israel strikes", "armed suspects in southern Syria"),
    ("Anthropic joins", "Nasdaq-100 in fast-track listing"),
    ("WBBL", "Scorchers win Challenger in Super Over"),
    ("Spurs 1–1 Fulham", "Bergvall rescues a point"),
    ("Juventus 2–1 Sassuolo", "reach Coppa Italia quarter-finals"),
    ("Botswana Star", "diamond to tour before auction"),
    ("New York", "to ban fast e-bikes after fatal crashes"),
    ("Encryption alarm", "as Big Tech warns on post-quantum risk"),
    ("Wall St mixed", "Dow −0.2%, S&P +0.1%, Nasdaq +0.3%"),
    ("India PMI jumps", "to 56.6, fastest growth in five months"),
    ("Romania ships collide", "corn carrier breached off the coast"),
    ("Adani wins", "top-court backing for Mumbai slum plan"),
    ("Villepin case", "dropped for lack of evidence"),
    ("EU duties", "hit Chinese tyres and thermal paper"),
    ("Odisha fake liquor", "kills at least 15"),
    ("OpenAI revenue", "lags internal targets, WSJ reports"),
    ("Asian shares rise", "as bitcoin extends its fall"),
    ("OECD lifts", "UK growth outlook"),
    ("Barker retires", "Olympic champion cyclist bows out"),
]

# (number, place, lon, lat) — marker positions on the map.
MARKERS = [
    (1, "Kyiv", 30.5, 50.4),
    (2, "Beijing", 116.4, 39.9),
    (3, "Gaza", 34.5, 31.5),
    (4, "Brussels", 4.4, 50.8),
    (5, "Delhi", 77.2, 28.6),
    (6, "Geneva", 6.1, 46.2),
    (7, "Çorum", 34.8, 40.5),
    (8, "Mexico City", -99.1, 19.4),
    (9, "Papua", 138.0, -4.5),
    (10, "Seoul", 127.0, 37.5),
    (11, "Beirut", 35.5, 33.9),
    (12, "Sarov", 43.3, 54.9),
    (13, "Bargny", -17.2, 14.7),
    (14, "Caracas", -66.9, 10.5),
]

# (time UTC, event) — approximate, from publication times of the reports.
TIMELINE = [
    ("01:00", "Kim crosses back into North Korea"),
    ("04:48", "Odisha fake-liquor deaths reported"),
    ("05:15", "Adani wins top-court ruling"),
    ("05:43", "Papua toll reaches 62"),
    ("07:01", "Yoon's sentence cut to 23 years"),
    ("08:49", "Blast kills five at Sarov"),
    ("10:02", "OECD lifts UK growth outlook"),
    ("11:31", "Ships collide off Romania"),
    ("12:50", "EU imposes duties on China"),
    ("13:26", "Wall St announces all-night trading"),
    ("13:30", "US jobs: payrolls fall 6,000"),
    ("15:08", "Trump defends Huang after grilling"),
    ("All day", "Kyiv marks a day of mourning"),
    ("Evening", "F1 practice opens in Abu Dhabi"),
]

# Rough continent outlines (lon, lat), a stylised equirectangular sketch.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -41), (-70, -50), (-73, -40), (-70, -20), (-77, -12),
     (-80, -5)],
    [(-17, 15), (-10, 31), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70),
     (40, 68), (44, 66), (40, 60), (38, 55), (35, 50), (30, 46), (28, 44),
     (23, 40), (19, 42), (12, 44), (8, 44), (3, 42), (0, 38)],
    [(32, 70), (45, 68), (60, 69), (75, 73), (90, 75), (110, 74), (130, 72),
     (150, 70), (162, 66), (170, 66), (178, 65), (170, 60), (162, 56),
     (158, 52), (150, 59), (142, 55), (140, 45), (135, 43), (130, 35),
     (127, 35), (122, 38), (120, 32), (110, 22), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 13), (75, 8), (70, 20), (60, 25),
     (55, 26), (50, 29), (48, 30), (43, 12), (40, 15), (35, 29), (36, 36),
     (32, 42), (35, 46), (30, 46)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -11), (136, -12), (132, -12), (126, -14), (122, -17),
     (117, -20)],
]


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    fx = (lon + 180.0) / 360.0
    fy = (84.0 - lat) / 144.0
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def draw_map(img, draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(168, 200, 224))
    # faint graticule
    for lon in range(-150, 181, 30):
        gx, _ = lonlat_to_xy(lon, 0, box)
        draw.line([(gx, y0), (gx, y1)], fill=(140, 175, 205), width=1)
    for lat in (-30, 0, 30, 60):
        _, gy = lonlat_to_xy(0, lat, box)
        draw.line([(x0, gy), (x1, gy)], fill=(140, 175, 205), width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, box) for lon, lat in poly]
        draw.polygon(pts, fill=(226, 216, 190), outline=(120, 108, 88))
    # markers
    for num, place, lon, lat in MARKERS:
        mx, my = lonlat_to_xy(lon, lat, box)
        draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=ACCENT,
                     outline=(255, 255, 255), width=1)
        tw = width(draw, str(num), F["map_num"])
        draw.text((mx - tw / 2, my - 5), str(num), font=F["map_num"],
                  fill=(255, 255, 255))
    draw.rectangle(box, outline=(90, 84, 74), width=1)
    # legend: two rows of seven, under the map inside the same box height
    ly = y1 - 30
    rule(draw, x0 + 4, ly - 4, x1 - 4, 1, (150, 140, 125))
    per = 7
    colw = (x1 - x0 - 8) / per
    for i, (num, place, _lon, _lat) in enumerate(MARKERS):
        lx = x0 + 4 + (i % per) * colw
        lyy = ly + (i // per) * 13
        draw.ellipse([lx, lyy + 1, lx + 8, lyy + 9], fill=ACCENT)
        tw = width(draw, str(num), F["map_num"])
        draw.text((lx + 4 - tw / 2, lyy + 1), str(num), font=F["map_num"],
                  fill=(255, 255, 255))
        draw.text((lx + 11, lyy), place, font=F["legend"], fill=INK)


def draw_timeline(draw, x, y, wdt):
    for time, event in TIMELINE:
        draw.text((x, y), time, font=F["time"], fill=ACCENT)
        tx = x + 52
        lines = wrap(draw, event, F["tl"], wdt - 52)
        block(draw, tx, y, lines[:1], F["tl"], leading=10.5)
        y += 10.5
    return y

# ------------------------------------------------------------------ page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    y = 6

    # ---- masthead
    title = "THE WORLD IN ONE DAY"
    tw = width(draw, title, F["mast"])
    draw.text(((W - tw) / 2, y), title, font=F["mast"], fill=INK)
    y += 48
    date = "FRIDAY · 4 DECEMBER 2026"
    dw = width(draw, date, F["date"])
    draw.text(((W - dw) / 2, y), date, font=F["date"], fill=ACCENT)
    y += 17
    sub = "Seventy-one verified stories from six continents — the day's world news, drawn and written"
    sw = width(draw, sub, F["sub"])
    draw.text(((W - sw) / 2, y), sub, font=F["sub"], fill=(70, 66, 60))
    y += 15
    rule(draw, x0, y, x1, 2, INK)
    y += 7

    # ---- three lead stories
    y = section_head(draw, x0, y, x1 - x0, "THE DAY'S LEADING STORIES")
    colw = (x1 - x0 - 2 * 16) // 3
    max_cy = y
    for i, (kicker, head, body) in enumerate(LEADS):
        cx = x0 + i * (colw + 16)
        rule(draw, cx, y, cx + colw, 2, ACCENT)
        cy = y + 6
        draw.text((cx, cy), kicker, font=F["kicker"], fill=ACCENT)
        cy += 14
        hlines = wrap(draw, head, F["lead_head"], colw)
        assert len(hlines) <= 2, f"lead headline too long: {head}"
        cy = block(draw, cx, cy, hlines, F["lead_head"], leading=19)
        blines = wrap(draw, body, F["lead_body"], colw)
        assert len(blines) <= 3, f"lead body too long: {body}"
        cy = block(draw, cx, cy + 2, blines, F["lead_body"], leading=13)
        max_cy = max(max_cy, cy)
    y = max_cy + 6

    # ---- the day in pictures: 30 scenes, 6 x 5
    y = section_head(draw, x0, y, x1 - x0, "THE DAY IN PICTURES — 30 SCENES")
    gap = 5
    cellw = (x1 - x0 - 5 * gap) // 6
    scene_h, cap_lead = 50, 11
    cellh = scene_h + 2 * cap_lead + 4
    for row in range(5):
        for col in range(6):
            idx = row * 6 + col
            kind, caption = SCENES[idx]
            sx = x0 + col * (cellw + gap)
            sy = y + row * (cellh + gap)
            box = (sx, sy, sx + cellw, sy + scene_h)
            draw_scene(img, draw, box, kind, seed=1000 + idx)
            clines = wrap(draw, caption, F["cap"], cellw)
            assert len(clines) <= 2, f"caption too long: {caption}"
            block(draw, sx, sy + scene_h + 3, clines, F["cap"], leading=cap_lead)
    y += 5 * cellh + 4 * gap + 8

    # ---- map + timeline
    y = section_head(draw, x0, y, x1 - x0, "THE WORLD — AND THE DAY, HOUR BY HOUR")
    map_w = 620
    map_box = (x0, y, x0 + map_w, y + 146)
    draw_map(img, draw, map_box)
    tl_x = x0 + map_w + 16
    tl_w = x1 - tl_x
    draw_timeline(draw, tl_x, y + 2, tl_w)
    y += 146 + 8

    # ---- the day's news: 40 one-liners in three columns
    y = section_head(draw, x0, y, x1 - x0, "THE DAY'S NEWS — 40 MORE STORIES")
    cols = [[], [], []]
    for i, item in enumerate(NEWS_LIST):
        cols[i % 3].append(item)
    colw = (x1 - x0 - 2 * 14) // 3
    for ci, items in enumerate(cols):
        cx = x0 + ci * (colw + 14)
        cy = y
        for bold, rest in items:
            line = f"• {bold} — {rest}"
            if width(draw, line, F["list"]) > colw:
                # shrink the tail rather than wrap: keep one line per story
                while width(draw, line + "…", F["list"]) > colw and len(rest) > 8:
                    rest = rest[:-1]
                    line = f"• {bold} — {rest}…"
            bw = width(draw, f"• {bold}", F["list_b"])
            draw.text((cx, cy), f"• {bold}", font=F["list_b"], fill=INK)
            draw.text((cx + bw, cy), f" — {rest}", font=F["list"], fill=INK)
            cy += 10.5
    y += 14 * 10.5 + 4

    # ---- footer
    foot = "Sources: Reuters · BBC · CNN · AP · The Guardian · WSJ · wire roundups of 4 December 2026 — full dossier in SOURCES.md"
    fw = width(draw, foot, F["foot"])
    draw.text(((W - fw) / 2, y), foot, font=F["foot"], fill=(90, 86, 78))
    y += 12
    assert y <= H, f"page overflow: y={y}"
    return img


def main():
    out = Path(__file__).resolve().parent / "entry.png"
    img = render()
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
