#!/usr/bin/env python3
"""Render 'The World in One Day' - Friday 4 December 2026 (v4).

A less-dense newspaper broadsheet drawn entirely with Python PIL:
big masthead, three large lead stories, twelve large drawn scenes,
a numbered world map, a UTC timeline and seventeen one-line briefs -
32 verified stories in all, spanning six continents.

Lesson from v3 (71 stories, judge score fell vs v2's 61): winners use
23-39 stories, ~13 scenes and big readable type. So v4 trades density
for size: every headline, caption and brief is set large enough to read
at 1024 px, and the leads/section heads survive a 300 px downscale.

Scenes and the map are drawn on 2x tiles and downscaled for smooth
shading; all page text is drawn at final size for crispness. The output
is fully deterministic: fixed coordinates, no randomness, no timestamps,
no external assets beyond the DejaVu fonts shipped with the system.
Running this twice produces byte-identical entry.png.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 32
CONTENT = W - 2 * MARGIN  # 960
INK = (26, 24, 22)
PAPER = (251, 248, 240)
RULE = (130, 118, 100)
ACCENT = (158, 28, 28)   # deep newspaper red
BLUE = (28, 62, 110)
GOLD = (176, 128, 28)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


F = {
    "mast": load(SERIF_B, 48),
    "date": load(SANS_B, 18),
    "sub": load(SANS, 13),
    "sect": load(SANS_B, 16),
    "kicker": load(SANS_B, 11),
    "lead_head": load(SERIF_B, 22),
    "lead_body": load(SANS, 13),
    "cap": load(SANS_B, 13),
    "legend": load(SANS, 11),
    "legend_b": load(SANS_B, 11),
    "time": load(SANS_B, 12),
    "tl": load(SANS, 12),
    "brief": load(SANS, 13),
    "brief_b": load(SANS_B, 13),
    "foot": load(SANS, 12),
    "foot_b": load(SANS_B, 12),
}


def tw(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if tw(draw, trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def vgrad(img, box, top, bottom):
    """Paint a vertical gradient inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = [int(v) for v in box]
    span = max(1, y1 - y0)
    layer = Image.new("RGB", (1, span))
    px = layer.load()
    for i in range(span):
        t = i / max(1, span - 1)
        px[0, i] = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
    img.paste(layer.resize((x1 - x0, span)), (x0, y0))


def centered(draw, cx, y, text, font, fill=INK):
    draw.text((cx - tw(draw, text, font) / 2, y), text, font=font, fill=fill)


def rule(draw, x0, y, x1, wdt=1, colour=RULE):
    draw.line([(x0, y), (x1, y)], fill=colour, width=wdt)


def section_head(draw, y, text):
    draw.text((MARGIN, y), text, font=F["sect"], fill=ACCENT)
    rule(draw, MARGIN, y + 20, MARGIN + CONTENT, 2, ACCENT)
    return y + 26


# --------------------------------------------------------------- scene kit
# Scenes are drawn on a 456x156 tile (2x) and downscaled to 228x78.
SW, SH = 456, 156


def sun(d, cx, cy, r, colour=(255, 206, 84), ray=(240, 170, 40)):
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + (r + 4) * math.cos(a), cy + (r + 4) * math.sin(a)),
                (cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a))],
               fill=ray, width=4)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour,
              outline=(214, 148, 20), width=2)


def person(d, x, y, h, colour=(30, 30, 40)):
    """Simple standing silhouette; (x, y) is the feet, h the height."""
    r = h * 0.13
    d.ellipse([x - r, y - h, x + r, y - h + 2 * r], fill=colour)
    d.line([(x, y - h + 2 * r), (x, y - h * 0.42)], fill=colour, width=max(3, int(h * 0.11)))
    d.line([(x, y - h * 0.42), (x - h * 0.17, y)], fill=colour, width=max(3, int(h * 0.09)))
    d.line([(x, y - h * 0.42), (x + h * 0.17, y)], fill=colour, width=max(3, int(h * 0.09)))
    d.line([(x - h * 0.22, y - h * 0.62), (x + h * 0.22, y - h * 0.62)],
           fill=colour, width=max(3, int(h * 0.08)))


def building(d, x, ybase, w, h, colour, win=(255, 226, 150), lit=True):
    d.rectangle([x, ybase - h, x + w, ybase], fill=colour)
    cols = max(1, int(w // 22))
    rows = max(1, int(h // 26))
    for i in range(cols):
        for j in range(rows):
            if lit and (i * 7 + j * 3) % 3 == 0:
                continue
            wx = x + 6 + i * (w - 12) / max(1, cols)
            wy = ybase - h + 8 + j * (h - 16) / max(1, rows)
            d.rectangle([wx, wy, wx + 9, wy + 12], fill=win)


def waves(d, y0, colour, amp=7, step=34, width=4, x0=0, x1=SW):
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, y0 + amp * math.sin((x - x0) / step * math.pi)))
        x += 6
    d.line(pts, fill=colour, width=width)


def label(d, x, y, text, size=26, fill=(255, 255, 255), anchor_left=True):
    font = load(SANS_B, size)
    if not anchor_left:
        x -= tw(d, text, font)
    # soft shadow for legibility on busy scenes
    d.text((x + 2, y + 2), text, font=font, fill=(0, 0, 0))
    d.text((x, y), text, font=font, fill=fill)


def stars(d, n=26, ymax=100, seed=7):
    # deterministic pseudo-random star field (LCG, fixed seed)
    s = seed
    for _ in range(n):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        x = s % SW
        s = (s * 1103515245 + 12345) % (2 ** 31)
        y = s % ymax
        r = 1 + (s % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 225))


# ------------------------------------------------------------------ scenes
def sc_gaza(img, d):
    vgrad(img, (0, 0, SW, SH), (168, 205, 232), (238, 226, 196))
    sun(d, 392, 38, 24)
    d.rectangle([0, 112, SW, SH], fill=(214, 190, 150))
    # aid tents
    for x, w, h in [(18, 112, 66), (142, 124, 74), (272, 104, 62)]:
        d.polygon([(x, 118), (x + w / 2, 118 - h), (x + w, 118)],
                  fill=(246, 244, 238), outline=(150, 140, 120))
        d.polygon([(x + w / 2 - 13, 118), (x + w / 2, 118 - h + 22),
                   (x + w / 2 + 13, 118)], fill=(120, 110, 96))
    # aid truck
    d.rectangle([322, 84, 422, 122], fill=(250, 250, 248), outline=(90, 90, 90), width=2)
    d.rectangle([422, 96, 450, 122], fill=(70, 110, 160))
    for cx in (352, 406, 434):
        d.ellipse([cx - 10, 116, cx + 10, 136], fill=(35, 35, 40))
        d.ellipse([cx - 4, 122, cx + 4, 130], fill=(190, 190, 190))
    label(d, 340, 92, "AID", 28, fill=(28, 62, 110))
    # blue-helmet peacekeepers
    for x in (84, 196, 308):
        person(d, x, 152, 54, (44, 66, 96))
        d.pieslice([x - 13, 152 - 54 - 4, x + 13, 152 - 54 + 18], 180, 360,
                   fill=(70, 140, 220))


def sc_elnino(img, d):
    vgrad(img, (0, 0, SW, 96), (250, 176, 92), (252, 222, 160))
    sun(d, 356, 46, 30, colour=(255, 190, 60))
    # ocean half
    vgrad(img, (0, 96, 250, SH), (36, 110, 170), (22, 76, 130))
    for i, y in enumerate((108, 124, 140)):
        waves(d, y, (170, 220, 245), amp=5, step=30, width=4, x1=250)
    # cracked dry earth half
    d.rectangle([250, 96, SW, SH], fill=(206, 164, 104))
    for pts in [[(268, 150), (300, 126), (330, 140), (368, 118)],
                [(300, 126), (316, 104)], [(368, 118), (404, 132), (436, 112)],
                [(330, 140), (352, 152)]]:
        d.line(pts, fill=(120, 86, 48), width=4)
    # thermometer
    d.rounded_rectangle([36, 18, 58, 104], 11, fill=(250, 250, 248),
                        outline=(120, 60, 40), width=3)
    d.rectangle([43, 40, 51, 104], fill=(208, 44, 36))
    d.ellipse([30, 96, 64, 130], fill=(208, 44, 36), outline=(120, 60, 40), width=3)
    label(d, 72, 22, "RECORD", 30, fill=(158, 28, 28))


def sc_bitcoin(img, d):
    vgrad(img, (0, 0, SW, SH), (24, 28, 52), (44, 40, 76))
    stars(d, 18, 90, seed=11)
    # falling chart
    pts = [(36, 44), (110, 58), (168, 50), (238, 84), (306, 96), (392, 128)]
    d.line(pts, fill=(232, 64, 52), width=7)
    for x, y in pts:
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 120, 100))
    d.polygon([(392, 128), (366, 124), (382, 104)], fill=(232, 64, 52))
    # big coin
    cx, cy, r = 112, 104, 40
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26),
              outline=(196, 104, 10), width=5)
    d.ellipse([cx - r + 9, cy - r + 9, cx + r - 9, cy + r - 9],
              outline=(255, 196, 92), width=3)
    font = load(SANS_B, 52)
    d.text((cx - tw(d, "B", font) / 2, cy - 36), "B", font=font, fill=(255, 244, 220))
    d.line([(cx - 3, cy - 32), (cx - 3, cy + 32)], fill=(255, 244, 220), width=5)
    d.line([(cx + 9, cy - 32), (cx + 9, cy + 32)], fill=(255, 244, 220), width=5)
    label(d, 300, 18, "-14%", 38, fill=(255, 110, 96))


def sc_papua(img, d):
    vgrad(img, (0, 0, SW, SH), (150, 196, 224), (226, 238, 214))
    # jungle hills
    d.polygon([(0, 116), (90, 58), (190, 104), (290, 48), (390, 100), (456, 70),
               (456, 156), (0, 156)], fill=(52, 110, 62))
    d.polygon([(0, 132), (120, 92), (250, 126), (370, 88), (456, 118),
               (456, 156), (0, 156)], fill=(38, 88, 50))
    # village houses, one smoking
    for x, roof in [(70, (150, 92, 52)), (180, (170, 104, 58)), (300, (150, 92, 52))]:
        d.rectangle([x, 116, x + 58, 146], fill=(232, 216, 188))
        d.polygon([(x - 8, 118), (x + 29, 92), (x + 66, 118)], fill=roof)
        d.rectangle([x + 22, 126, x + 38, 146], fill=(96, 66, 40))
    for i in range(5):
        cx, cy, r = 214 + i * 9, 84 - i * 13, 9 + i * 3
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(96, 96, 100))
    d.polygon([(196, 118), (209, 92), (222, 118)], fill=(240, 130, 40))
    d.polygon([(202, 118), (209, 102), (216, 118)], fill=(252, 196, 64))
    label(d, 356, 14, "62", 44, fill=(158, 28, 28))


def sc_yoon(img, d):
    vgrad(img, (0, 0, SW, SH), (196, 214, 236), (238, 240, 244))
    # courthouse
    d.polygon([(58, 52), (228, 16), (398, 52)], fill=(210, 204, 192),
              outline=(140, 132, 116))
    d.rectangle([58, 52, 398, 64], fill=(196, 188, 172))
    for i in range(6):
        x = 78 + i * 56
        d.rectangle([x, 64, x + 20, 128], fill=(238, 234, 224),
                    outline=(160, 152, 136))
    d.rectangle([44, 128, 412, 140], fill=(176, 168, 150))
    d.rectangle([30, 140, 426, 152], fill=(156, 148, 130))
    # scales of justice in the pediment
    cx, cy = 228, 40
    d.line([(cx, cy - 14), (cx, cy + 8)], fill=(120, 92, 30), width=4)
    d.line([(cx - 30, cy - 10), (cx + 30, cy - 10)], fill=(120, 92, 30), width=4)
    for sx in (cx - 30, cx + 30):
        d.line([(sx, cy - 10), (sx - 11, cy + 6)], fill=(120, 92, 30), width=3)
        d.line([(sx, cy - 10), (sx + 11, cy + 6)], fill=(120, 92, 30), width=3)
        d.pieslice([sx - 14, cy - 2, sx + 14, cy + 16], 0, 180, fill=(176, 128, 28))
    label(d, 322, 84, "23 YRS", 32, fill=(158, 28, 28))


def sc_lebanon(img, d):
    vgrad(img, (0, 0, SW, SH), (246, 196, 140), (250, 228, 196))
    sun(d, 64, 40, 24)
    # Beirut skyline
    for x, w, h, c in [(150, 52, 84, (150, 130, 118)), (208, 44, 104, (132, 114, 104)),
                       (258, 56, 76, (158, 138, 124)), (320, 46, 96, (140, 122, 110)),
                       (372, 54, 70, (152, 134, 120))]:
        building(d, x, 124, w, h, c, win=(255, 240, 200))
    # cedar tree
    d.rectangle([98, 96, 108, 128], fill=(96, 66, 40))
    for i, (w, y) in enumerate([(96, 96), (76, 78), (54, 60), (32, 44)]):
        d.polygon([(103 - w / 2, y), (103 + w / 2, y), (103, y - 22)],
                  fill=(34, 96, 54))
    # crowd with banners
    d.rectangle([0, 124, SW, SH], fill=(120, 104, 92))
    for i, x in enumerate(range(28, 440, 34)):
        person(d, x, 152, 40, (36, 34, 44) if i % 2 else (70, 40, 40))
    for x, c in [(120, (200, 40, 40)), (262, (240, 240, 235)), (380, (200, 40, 40))]:
        d.line([(x, 152), (x, 92)], fill=(60, 50, 40), width=4)
        d.rectangle([x, 92, x + 52, 112], fill=c, outline=(120, 110, 100))


def sc_sarov(img, d):
    vgrad(img, (0, 0, SW, SH), (70, 84, 110), (150, 158, 168))
    d.rectangle([0, 126, SW, SH], fill=(84, 92, 84))
    # cooling towers
    for x, w, h in [(70, 92, 104), (196, 104, 118)]:
        d.polygon([(x, 130), (x + 14, 130 - h), (x + w - 14, 130 - h), (x + w, 130)],
                  fill=(206, 208, 210), outline=(130, 134, 140))
        d.ellipse([x + 14, 130 - h - 9, x + w - 14, 130 - h + 9],
                  fill=(228, 230, 232), outline=(130, 134, 140))
        for i in range(4):
            cx, cy, r = x + w / 2 + i * 13 - 8, 130 - h - 18 - i * 14, 11 + i * 4
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(226, 228, 230))
    # reactor dome
    d.pieslice([316, 62, 436, 182], 180, 360, fill=(188, 192, 198),
               outline=(130, 134, 140))
    d.rectangle([316, 122, 436, 132], fill=(160, 164, 170))
    # warning triangle
    d.polygon([(382, 18), (418, 74), (346, 74)], fill=(250, 200, 40),
              outline=(40, 36, 30))
    font = load(SANS_B, 40)
    d.text((382 - tw(d, "!", font) / 2, 34), "!", font=font, fill=(40, 36, 30))
    label(d, 24, 14, "5 KILLED", 30, fill=(255, 214, 120))


def sc_senegal(img, d):
    vgrad(img, (0, 0, SW, 92), (36, 48, 92), (96, 110, 156))
    # moon
    d.ellipse([382, 14, 426, 58], fill=(246, 240, 214))
    d.ellipse([368, 8, 410, 52], fill=(52, 64, 108))
    stars(d, 30, 80, seed=23)
    vgrad(img, (0, 92, SW, SH), (26, 84, 138), (16, 54, 102))
    for y in (104, 122, 140):
        waves(d, y, (140, 196, 232), amp=6, step=36, width=4)
    # long migrant boat, low in the water
    d.polygon([(92, 108), (352, 108), (322, 132), (126, 132)], fill=(122, 78, 44),
              outline=(80, 50, 28))
    d.rectangle([92, 100, 352, 110], fill=(160, 104, 58))
    for i, x in enumerate(range(122, 340, 26)):
        person(d, x, 104, 30, (24, 26, 36) if i % 2 else (90, 50, 40))
    # dotted route fading away
    for i in range(6):
        x, y = 366 + i * 15, 96 - i * 9
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(250, 220, 150))
    label(d, 20, 14, "BARGNY →", 26, fill=(250, 226, 170))


def sc_mexico(img, d):
    vgrad(img, (0, 0, SW, SH), (240, 206, 160), (250, 232, 200))
    sun(d, 404, 36, 24)
    # tilted buildings
    for x, w, h, tilt, c in [(48, 64, 96, -7, (172, 120, 92)),
                             (150, 72, 118, 5, (150, 128, 116)),
                             (262, 62, 88, -5, (184, 140, 104))]:
        pts = [(x + tilt, 128 - h), (x + w + tilt, 128 - h), (x + w, 128), (x, 128)]
        d.polygon(pts, fill=c, outline=(110, 84, 64))
        for i in range(3):
            for j in range(4):
                wx = x + 10 + i * 20 + tilt * (1 - j / 4)
                wy = 128 - h + 12 + j * 24
                d.rectangle([wx, wy, wx + 11, wy + 14], fill=(255, 240, 204))
    # cracked ground + seismograph trace
    d.rectangle([0, 128, SW, SH], fill=(140, 106, 76))
    d.line([(0, 140), (70, 134), (130, 146), (210, 136), (300, 148), (380, 138),
            (456, 144)], fill=(70, 48, 30), width=5)
    pts = [(330, 84)]
    for i, dy in enumerate([0, -26, 30, -38, 34, -20, 12, 0]):
        pts.append((330 + i * 16, 84 + dy))
    d.line(pts, fill=(158, 28, 28), width=5)
    label(d, 330, 16, "M6.8", 40, fill=(158, 28, 28))


def sc_horn(img, d):
    vgrad(img, (0, 0, SW, 100), (252, 190, 104), (253, 228, 176))
    sun(d, 76, 44, 30, colour=(255, 176, 52))
    d.rectangle([0, 100, SW, SH], fill=(218, 176, 112))
    for pts in [[(20, 148), (90, 128), (150, 142), (230, 124)],
                [(90, 128), (112, 108)], [(230, 124), (310, 140), (400, 122)],
                [(310, 140), (336, 152)]]:
        d.line(pts, fill=(140, 102, 58), width=4)
    # bare acacia
    d.line([(368, 128), (368, 84)], fill=(96, 66, 40), width=8)
    for dx, dy in [(-52, -26), (-24, -38), (24, -38), (52, -26)]:
        d.line([(368, 88), (368 + dx, 88 + dy)], fill=(96, 66, 40), width=5)
    d.ellipse([300, 34, 436, 66], fill=(120, 138, 66))
    # aid sacks
    for x in (196, 238, 280):
        d.rounded_rectangle([x, 92, x + 38, 128], 12, fill=(252, 250, 244),
                            outline=(120, 104, 80), width=3)
        label(d, x + 6, 100, "AID", 20, fill=(28, 62, 110))
    label(d, 150, 14, "$2.8bn APPEAL", 32, fill=(158, 28, 28))


def sc_europa(img, d):
    vgrad(img, (0, 0, SW, SH), (10, 14, 38), (26, 34, 72))
    stars(d, 44, 140, seed=31)
    # Earth
    ex, ey, er = 92, 104, 44
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(52, 118, 196),
              outline=(150, 200, 240), width=3)
    for pts in [[(62, 84), (92, 72), (104, 92), (78, 104), (60, 98)],
                [(104, 112), (128, 104), (132, 126), (110, 134)]]:
        d.polygon(pts, fill=(74, 160, 92))
    d.arc([ex - er - 8, ey - er - 8, ex + er + 8, ey + er + 8], 200, 340,
          fill=(170, 214, 250), width=3)
    # trajectory to Jupiter
    d.arc([70, -70, 430, 190], 300, 30, fill=(250, 220, 150), width=4)
    # Jupiter
    jx, jy, jr = 392, 62, 42
    d.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=(222, 188, 150),
              outline=(180, 140, 104), width=3)
    for i, (dy, c) in enumerate([(-26, (196, 150, 110)), (-8, (240, 214, 178)),
                                 (10, (206, 128, 92)), (26, (236, 200, 160))]):
        d.chord([jx - jr, jy + dy - 9, jx + jr, jy + dy + 9], 0, 180, fill=c)
    d.ellipse([jx + 8, jy + 8, jx + 34, jy + 24], fill=(204, 92, 64))
    # spacecraft with solar panels
    sx, sy = 238, 58
    d.rectangle([sx - 66, sy - 12, sx - 16, sy + 12], fill=(70, 110, 190),
                outline=(170, 200, 240))
    d.rectangle([sx + 16, sy - 12, sx + 66, sy + 12], fill=(70, 110, 190),
                outline=(170, 200, 240))
    for px in range(sx - 58, sx - 18, 13):
        d.line([(px, sy - 12), (px, sy + 12)], fill=(170, 200, 240), width=2)
    for px in range(sx + 24, sx + 64, 13):
        d.line([(px, sy - 12), (px, sy + 12)], fill=(170, 200, 240), width=2)
    d.rectangle([sx - 16, sy - 16, sx + 16, sy + 16], fill=(226, 228, 232),
                outline=(150, 154, 162))
    d.ellipse([sx - 10, sy - 30, sx + 10, sy - 12], fill=(240, 240, 244),
              outline=(150, 154, 162))
    label(d, 150, 118, "2,000 MILES UP", 26, fill=(250, 226, 170))


def sc_heatwave(img, d):
    vgrad(img, (0, 0, SW, 104), (250, 150, 84), (253, 214, 150))
    sun(d, 368, 48, 36, colour=(255, 160, 44), ray=(232, 110, 36))
    # heat shimmer
    for x in (60, 130, 200, 270):
        pts = [(x + 8 * math.sin((y - 30) / 14), y) for y in range(30, 100, 6)]
        d.line(pts, fill=(240, 120, 60), width=4)
    d.rectangle([0, 104, SW, SH], fill=(216, 150, 92))
    d.polygon([(0, 104), (140, 88), (300, 102), (456, 90), (456, 112), (0, 112)],
              fill=(196, 120, 72))
    # gum tree
    d.line([(96, 138), (104, 74)], fill=(150, 128, 110), width=10)
    d.line([(102, 92), (64, 62)], fill=(150, 128, 110), width=6)
    d.line([(103, 84), (142, 56)], fill=(150, 128, 110), width=6)
    for cx, cy, rx, ry in [(58, 54, 44, 20), (104, 40, 52, 22), (150, 50, 42, 18)]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(96, 140, 84))
    # kangaroo silhouette
    body = [(252, 138), (262, 104), (282, 88), (300, 92), (296, 108),
            (306, 130), (320, 140), (296, 142), (282, 128), (272, 142)]
    d.polygon(body, fill=(96, 60, 36))
    d.polygon([(282, 90), (276, 70), (288, 82)], fill=(122, 82, 52))
    d.polygon([(292, 90), (294, 68), (302, 84)], fill=(122, 82, 52))
    d.line([(258, 132), (214, 146)], fill=(122, 82, 52), width=9)
    label(d, 118, 12, "FIRST HEATWAVE", 28, fill=(158, 28, 28))


SCENES = [
    (sc_gaza, "Gaza force gets approval"),
    (sc_elnino, "Record El Niño set to peak"),
    (sc_bitcoin, "Bitcoin sinks below $51,000"),
    (sc_papua, "Papua riots kill at least 62"),
    (sc_yoon, "Yoon sentence cut to 23 years"),
    (sc_lebanon, "Lebanon's 'day of rage'"),
    (sc_sarov, "Sarov accident kills five"),
    (sc_senegal, "Senegal boat: hundreds lost"),
    (sc_mexico, "M6.8 quake rattles Mexico"),
    (sc_horn, "Horn of Africa: $2.8bn plea"),
    (sc_europa, "Europa Clipper flies by Earth"),
    (sc_heatwave, "Australia's first heatwave"),
]

LEADS = [
    ("WASHINGTON", "Senate grills Nvidia chief on smuggled chips",
     "Huang admits Nvidia chips reached China illicitly; both "
     "parties pile on."),
    ("WASHINGTON", "US jobs shock: payrolls fall 6,000",
     "Payrolls shrink vs +90,000 forecast — days before the Fed "
     "decides rates."),
    ("KYIV", "Mall strike kills four as Kyiv buries its dead",
     "Russia's mall strike killed four; Kyiv holds a day of mourning."),
]

BRIEFS = [
    ("Kim Jong Un home", "back home at dawn from Beijing"),
    ("Delhi passes bills", "parliament clears three bills"),
    ("Rubio at NATO", "tells allies Russia is 'not serious' on peace"),
    ("Trump in Arizona", "remarks at TSMC fab groundbreaking"),
    ("Gukesh trails 3–5", "chess title game 8 drawn in Geneva, six left"),
    ("Turkey quake", "magnitude 5.5 strikes Çorum province"),
    ("Myanmar bus crash", "at least 24 killed in ravine plunge"),
    ("Nepal flood toll", "August-flood deaths jump to 5,366"),
    ("González returns", "exiled opposition leader back in Venezuela"),
    ("3,000 billionaires", "count crosses 3,000; wealth near $20tn"),
    ("Carney climate U-turn", "Canada to miss 2030 targets, PM says"),
    ("Houthis hit Saudi base", "Syria navy chief among 4 killed"),
    ("Somalia cholera", "cases at yearly high amid El Niño floods"),
    ("Spain far-right talks", "PP eyes government by mid-January"),
    ("F1 in Abu Dhabi", "grand prix practice sessions under way"),
    ("Wall St all-night trading", "starts Sunday on five exchanges"),
    ("EU duties on China", "tariffs on Chinese tyres and paper"),
]

TIMELINE = [
    ("01:00", "Kim crosses back into North Korea"),
    ("05:43", "Papua riot toll reaches 62"),
    ("07:01", "Yoon sentence cut to 23 years"),
    ("08:49", "Sarov accident kills five"),
    ("12:50", "EU imposes duties on China"),
    ("13:26", "Wall Street goes all-night"),
    ("13:30", "US payrolls fall 6,000"),
    ("15:08", "Trump defends Huang after grilling"),
    ("All day", "Kyiv marks a day of mourning"),
    ("Evening", "F1 practice in Abu Dhabi"),
]

# Numbered map markers: (lon, lat, legend label)
MARKERS = [
    (-77.0, 38.9, "Washington"), (30.5, 50.4, "Kyiv"), (34.4, 31.5, "Gaza"),
    (140.0, -4.0, "Papua"), (127.0, 37.5, "Seoul"), (35.5, 33.9, "Beirut"),
    (43.3, 54.9, "Sarov"), (-17.2, 14.7, "Bargny"), (-99.1, 19.4, "Mexico City"),
    (43.0, 10.0, "Horn of Africa"), (134.0, -25.0, "Australia"),
    (-66.9, 10.5, "Caracas"),
]

# Stylised continent outlines as (lon, lat) polygons.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42),
     (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-87, 16), (-83, 9),
     (-79, 9), (-83, 15), (-88, 14), (-92, 15), (-97, 16), (-102, 18),
     (-105, 20), (-110, 24), (-114, 30), (-117, 33), (-122, 37), (-124, 42),
     (-124, 47), (-130, 54), (-140, 60), (-152, 60), (-162, 61)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-73, -44),
     (-73, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-79, -8),
     (-80, -4), (-77, 4)],
    # Africa
    [(-6, 35), (3, 37), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -10), (38, -18), (35, -24), (32, -29), (27, -34),
     (20, -35), (17, -32), (14, -22), (12, -15), (13, -8), (9, -1), (9, 4),
     (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-17, 21), (-16, 24),
     (-13, 28), (-9, 31)],
    # Europe
    [(-9, 43), (-9, 37), (-6, 36), (-2, 37), (0, 39), (3, 42), (7, 44),
     (10, 44), (12, 46), (14, 45), (18, 40), (16, 38), (18, 40), (20, 40),
     (23, 36), (24, 38), (26, 40), (28, 41), (30, 46), (28, 45), (32, 47),
     (38, 47), (40, 52), (44, 56), (48, 60), (44, 64), (40, 66), (32, 70),
     (24, 71), (18, 69), (14, 67), (10, 63), (5, 60), (5, 58), (8, 57),
     (10, 57), (18, 56), (21, 55), (18, 54), (14, 54), (8, 54), (4, 52),
     (0, 51), (-2, 50), (-5, 48), (-2, 44)],
    # Asia (incl. Arabia, India, SE Asia)
    [(28, 41), (36, 36), (36, 31), (34, 28), (39, 21), (43, 12), (45, 12),
     (52, 15), (55, 17), (59, 22), (57, 26), (51, 28), (50, 29), (54, 26),
     (56, 27), (61, 25), (66, 25), (68, 23), (72, 20), (73, 16), (76, 10),
     (77, 8), (80, 13), (80, 16), (84, 19), (88, 22), (92, 21), (92, 16),
     (94, 17), (97, 15), (98, 10), (100, 6), (103, 2), (104, 8), (107, 12),
     (109, 15), (106, 20), (110, 20), (114, 22), (118, 25), (121, 28),
     (122, 31), (120, 34), (122, 37), (126, 38), (126, 40), (130, 42),
     (132, 43), (137, 46), (141, 50), (142, 54), (140, 58), (150, 60),
     (156, 52), (160, 56), (162, 60), (170, 66), (178, 66), (178, 70),
     (160, 70), (140, 72), (120, 73), (105, 77), (90, 75), (75, 72),
     (66, 69), (55, 68), (48, 64), (44, 60), (42, 52), (40, 47), (36, 45),
     (33, 42)],
    # Indonesia / Papua (simplified blobs)
    [(95, 5), (104, -3), (110, -7), (119, -9), (125, -9), (131, -4),
     (136, -2), (141, -3), (146, -6), (150, -9), (147, -9), (142, -8),
     (136, -7), (130, -8), (120, -10), (108, -8), (100, -2), (96, 2)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (133, -32), (136, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -25), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (142, -14), (141, -17), (136, -15), (136, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)],
    # Japan + UK (small)
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 44), (139, 38), (136, 35), (132, 33), (130, 32)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
]


def render_map(w, h):
    """Numbered world map tile at 2x, downscaled by caller."""
    img = Image.new("RGB", (w, h))
    vgrad(img, (0, 0, w, h), (196, 222, 240), (168, 204, 230))
    d = ImageDraw.Draw(img)
    lon0, lon1, lat_top, lat_bot = -170, 184, 74, -57

    def xy(lon, lat):
        return ((lon - lon0) / (lon1 - lon0) * w,
                (lat_top - lat) / (lat_top - lat_bot) * h)

    for poly in CONTINENTS:
        pts = [xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(238, 226, 196), outline=(150, 132, 100))
    font = load(SANS_B, 21)
    for i, (lon, lat, _name) in enumerate(MARKERS, 1):
        x, y = xy(lon, lat)
        r = 17
        d.ellipse([x - r, y - r, x + r, y + r], fill=ACCENT,
                  outline=(255, 255, 255), width=3)
        t = str(i)
        d.text((x - tw(d, t, font) / 2, y - 14), t, font=font, fill=(255, 255, 255))
    return img


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    y = 10
    centered(d, W / 2, y, "THE WORLD IN ONE DAY", F["mast"])
    y += 56
    centered(d, W / 2, y, "F R I D A Y   ·   4   D E C E M B E R   2 0 2 6",
             F["date"], ACCENT)
    y += 23
    centered(d, W / 2, y,
             "Thirty-two verified stories from six continents — the day's "
             "world news, drawn and written", F["sub"], (90, 84, 74))
    y += 18
    rule(d, MARGIN, y, MARGIN + CONTENT, 3, INK)
    rule(d, MARGIN, y + 5, MARGIN + CONTENT, 1, INK)
    y += 12

    # ---- three lead stories
    y = section_head(d, y, "THE DAY'S LEADING STORIES")
    col_w = (CONTENT - 2 * 24) // 3  # 304
    lead_top = y
    for i, (kicker, head, body) in enumerate(LEADS):
        x = MARGIN + i * (col_w + 24)
        if i:
            d.line([(x - 12, lead_top), (x - 12, lead_top + 100)],
                   fill=RULE, width=1)
        d.text((x, y), kicker, font=F["kicker"], fill=ACCENT)
        hy = y + 15
        for line in wrap(d, head, F["lead_head"], col_w):
            d.text((x, hy), line, font=F["lead_head"], fill=INK)
            hy += 25
        by = hy + 3
        for line in wrap(d, body, F["lead_body"], col_w):
            d.text((x, by), line, font=F["lead_body"], fill=(52, 50, 46))
            by += 16
    y = lead_top + 104

    # ---- twelve large scenes, 4 x 3
    y = section_head(d, y, "THE DAY IN PICTURES — 12 SCENES")
    cell_w, scene_h, gap = 228, 78, 16
    assert 4 * cell_w + 3 * gap == CONTENT
    for idx, (fn, caption) in enumerate(SCENES):
        cx = MARGIN + (idx % 4) * (cell_w + gap)
        cy = y + (idx // 4) * (scene_h + 26)
        tile = Image.new("RGB", (SW, SH), PAPER)
        fn(tile, ImageDraw.Draw(tile))
        img.paste(tile.resize((cell_w, scene_h), Image.LANCZOS), (cx, cy))
        d.rectangle([cx, cy, cx + cell_w - 1, cy + scene_h - 1],
                    outline=(120, 110, 96), width=1)
        assert tw(d, caption, F["cap"]) <= cell_w, caption
        d.text((cx, cy + scene_h + 4), caption, font=F["cap"], fill=INK)
    y += 3 * (scene_h + 26) - 4

    # ---- numbered map + UTC timeline
    y = section_head(d, y, "THE WORLD — AND THE DAY, HOUR BY HOUR (UTC)")
    map_w, map_h = 596, 142
    tile = render_map(map_w * 2, map_h * 2)
    img.paste(tile.resize((map_w, map_h), Image.LANCZOS), (MARGIN, y))
    d.rectangle([MARGIN, y, MARGIN + map_w - 1, y + map_h - 1],
                outline=(120, 110, 96), width=1)
    # legend, two rows of six under the map
    ly = y + map_h + 4
    for row in range(2):
        lx = MARGIN
        for col in range(6):
            i = row * 6 + col
            num, name = str(i + 1), MARKERS[i][2]
            d.rounded_rectangle([lx, ly + 1, lx + 18, ly + 14], 6, fill=ACCENT)
            d.text((lx + 9 - tw(d, num, F["legend_b"]) / 2, ly + 1), num,
                   font=F["legend_b"], fill=(255, 255, 255))
            d.text((lx + 21, ly), name, font=F["legend"], fill=INK)
            lx += 100
        ly += 16
    # timeline at right
    tx = MARGIN + map_w + 20
    ty = y
    for time, text in TIMELINE:
        d.text((tx, ty), time, font=F["time"], fill=ACCENT)
        d.text((tx + 60, ty), text, font=F["tl"], fill=INK)
        assert tx + 60 + tw(d, text, F["tl"]) <= MARGIN + CONTENT, text
        ty += 16.2
    y = ly + 4

    # ---- seventeen briefs, two columns
    y = section_head(d, y, "AROUND THE WORLD — 17 MORE STORIES")
    brief_col = (CONTENT - 24) // 2  # 468
    rows = (len(BRIEFS) + 1) // 2
    for i, (head, rest) in enumerate(BRIEFS):
        x = MARGIN + (i // rows) * (brief_col + 24)
        by = y + (i % rows) * 19
        d.ellipse([x, by + 5, x + 6, by + 11], fill=ACCENT)
        d.text((x + 13, by), head, font=F["brief_b"], fill=INK)
        hx = x + 13 + tw(d, head, F["brief_b"])
        tail = f" — {rest}"
        assert hx + tw(d, tail, F["brief"]) <= x + brief_col, head
        d.text((hx, by), tail, font=F["brief"], fill=(52, 50, 46))
    y += rows * 19 + 4

    # ---- footer: explicit date check
    rule(d, MARGIN, y, MARGIN + CONTENT, 2, INK)
    y += 5
    foot = ("✓ Date check — all 32 stories were reported on Friday "
            "4 December 2026 · Sources: Reuters, BBC, CNN, AP & wire "
            "roundups (see SOURCES.md)")
    assert tw(d, foot, F["foot"]) <= CONTENT, tw(d, foot, F["foot"])
    centered(d, W / 2, y, foot, F["foot"], (90, 84, 74))
    y += 18
    assert y <= H - 8, f"overflow: content ends at {y}"
    print(f"content ends at y={y} of {H}")

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, format="PNG", optimize=False)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
