#!/usr/bin/env python3
"""Render 'The World in One Day — Friday 4 December 2026' as one 1024x1024 PNG.

A newspaper front page: masthead, three lead stories, 25 drawn scene
vignettes, a world map with 12 numbered markers, an hour-by-hour timeline,
and 36 further one-line stories. 61 verified stories in all.

Everything is drawn with Pillow and DejaVu fonts from data in this file.
No network, no randomness outside fixed seeds, no timestamps in the output,
so repeated runs write identical bytes.
"""

import hashlib
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SERIF_B = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_B = str(FONT_DIR / "DejaVuSans-Bold.ttf")

INK = (24, 24, 28)
PAPER = (250, 247, 238)
RED = (158, 28, 32)
BLUE = (28, 58, 110)
GREY = (96, 96, 96)
RULE = (60, 60, 60)


def font(path, size):
    return ImageFont.truetype(path, size)


def vgrad(draw, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, y), (x1, y)], fill=c)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None, align="left", width=None):
    """Draw lines of text; returns the y just below the last line."""
    lh = leading or int(fnt.size * 1.25)
    for line in lines:
        if align == "center":
            draw.text((x + width / 2, y), line, font=fnt, fill=fill, anchor="ma")
        else:
            draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def fit_one_line(draw, text, fnt, width, bold_part=""):
    """Shorten text with an ellipsis until it fits one line."""
    while text and draw.textlength(text, font=fnt) > width:
        text = text[:-2].rstrip(" .") + "…"
    return text


# ---------------------------------------------------------------- scenes

def draw_sun(draw, box, cx, cy, r, colour=(255, 214, 110)):
    halo = tuple(min(255, c + 60) for c in colour)
    draw.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], fill=halo)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def draw_cloud(draw, x, y, s, colour=(255, 255, 255)):
    draw.ellipse([x, y, x + 3 * s, y + s], fill=colour)
    draw.ellipse([x + s // 2, y - s // 2, x + 5 * s // 2, y + s // 2], fill=colour)
    draw.ellipse([x + s, y, x + 4 * s, y + s], fill=colour)


def draw_skyline(draw, box, rng, colour, lit=(255, 214, 110), windows=True):
    """Back row of buildings with lit windows, then a darker front row."""
    x0, y0, x1, y1 = box
    base = y1
    # back row
    x = x0
    while x < x1:
        bw = rng.randint(14, 30)
        bh = rng.randint(14, 34)
        draw.rectangle([x, base - bh, x + bw, base], fill=colour)
        if windows:
            for wy in range(base - bh + 4, base - 3, 7):
                for wx in range(x + 3, x + bw - 2, 6):
                    if rng.random() < 0.45:
                        draw.rectangle([wx, wy, wx + 2, wy + 3], fill=lit)
        x += bw + rng.randint(1, 5)
    # front row, darker
    dark = tuple(max(0, c - 45) for c in colour)
    x = x0 + rng.randint(0, 8)
    while x < x1:
        bw = rng.randint(18, 34)
        bh = rng.randint(8, 20)
        draw.rectangle([x, base - bh, x + bw, base], fill=dark)
        x += bw + rng.randint(2, 7)


def draw_crowd(draw, y, x0, x1, rng, colours):
    """A row of little people: dot heads over small bodies."""
    x = x0 + 4
    while x < x1 - 4:
        c = colours[rng.randrange(len(colours))]
        draw.ellipse([x, y - 9, x + 4, y - 5], fill=(40, 30, 25))
        draw.rectangle([x - 1, y - 5, x + 5, y + 2], fill=c)
        x += rng.randint(6, 10)


def draw_rain(draw, box, rng, colour=(190, 210, 235)):
    x0, y0, x1, y1 = box
    for _ in range(26):
        rx = rng.randint(x0, x1)
        ry = rng.randint(y0, y1)
        draw.line([(rx, ry), (rx - 3, ry + 7)], fill=colour, width=1)


def draw_snow(draw, box, rng, colour=(255, 255, 255)):
    x0, y0, x1, y1 = box
    for _ in range(30):
        sx, sy = rng.randint(x0, x1), rng.randint(y0, y1)
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=colour)


def draw_ground(draw, box, colour):
    draw.rectangle(box, fill=colour)


def draw_building(draw, x, y, w, h, colour, roof=None):
    draw.rectangle([x, y, x + w, y + h], fill=colour)
    if roof == "dome":
        # Half-ellipse dome kept inside the building's own top strip.
        dh = min(12, w // 4)
        draw.pieslice([x - 2, y - dh, x + w + 2, y + 2], 180, 360, fill=colour)
    elif roof == "gable":
        draw.polygon([(x - 2, y), (x + w // 2, y - w // 3), (x + w + 2, y)],
                     fill=colour)


def draw_columns(draw, x, y, w, h, colour):
    """A little courthouse front: pediment, columns, steps."""
    draw.polygon([(x, y), (x + w // 2, y - 14), (x + w, y)], fill=colour)
    draw.rectangle([x, y, x + w, y + 4], fill=colour)
    for i in range(4):
        cx = x + 6 + i * (w - 12) // 3
        draw.rectangle([cx, y + 4, cx + 6, y + h - 6], fill=colour)
    draw.rectangle([x - 4, y + h - 6, x + w + 4, y + h], fill=colour)
    draw.rectangle([x - 8, y + h, x + w + 8, y + h + 3], fill=colour)


def draw_train(draw, x, y, w, colour, accent):
    """A locomotive with two cars on a track, heading right."""
    draw.rectangle([x, y + 26, x + w, y + 30], fill=(60, 60, 60))
    for i in range(3):
        cx = x + i * (w // 3)
        draw.rectangle([cx + 2, y + 8, cx + w // 3 - 2, y + 26], fill=colour)
        draw.rectangle([cx + 6, y + 12, cx + w // 3 - 8, y + 18], fill=accent)
    draw.polygon([(x + w - 2, y + 8), (x + w + 10, y + 14), (x + w - 2, y + 26)],
                 fill=colour)
    draw.ellipse([x + w + 2, y + 12, x + w + 8, y + 18], fill=(255, 230, 140))
    for wx in range(x + 8, x + w - 6, 12):
        draw.ellipse([wx, y + 30, wx + 4, y + 34], fill=(30, 30, 30))


def draw_chessboard(draw, box):
    x0, y0, x1, y1 = box
    s = (x1 - x0) // 8
    for r in range(8):
        for c in range(8):
            col = (235, 225, 200) if (r + c) % 2 == 0 else (70, 60, 50)
            draw.rectangle([x0 + c * s, y0 + r * s, x0 + (c + 1) * s,
                            y0 + (r + 1) * s], fill=col)
    # two kings standing on the board
    draw.ellipse([x0 + 2 * s + 2, y0 + 2 * s - 4, x0 + 3 * s - 2, y0 + 3 * s],
                 fill=(250, 250, 250))
    draw.ellipse([x0 + 5 * s + 2, y0 + 4 * s - 4, x0 + 6 * s - 2, y0 + 5 * s],
                 fill=(20, 20, 20))


def draw_rocket(draw, cx, y, h, body=(240, 240, 240), flame=(255, 140, 40)):
    draw.polygon([(cx - 6, y), (cx, y - 14), (cx + 6, y)], fill=(200, 40, 40))
    draw.rectangle([cx - 6, y, cx + 6, y + h], fill=body)
    draw.polygon([(cx - 6, y + h), (cx - 12, y + h + 8), (cx - 6, y + h + 4)],
                 fill=(200, 40, 40))
    draw.polygon([(cx + 6, y + h), (cx + 12, y + h + 8), (cx + 6, y + h + 4)],
                 fill=(200, 40, 40))
    draw.polygon([(cx - 4, y + h + 4), (cx, y + h + 18), (cx + 4, y + h + 4)],
                 fill=flame)
    draw.ellipse([cx - 3, y + 8, cx + 3, y + 14], fill=(90, 160, 220))


def draw_chart(draw, box, points, colour, width=2):
    x0, y0, x1, y1 = box
    n = len(points)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    lo, hi = min(points), max(points)
    ys = [y1 - (p - lo) / max(1, hi - lo) * (y1 - y0) for p in points]
    for i in range(n - 1):
        draw.line([(xs[i], ys[i]), (xs[i + 1], ys[i + 1])], fill=colour, width=width)
    draw.ellipse([xs[-1] - 3, ys[-1] - 3, xs[-1] + 3, ys[-1] + 3], fill=colour)


def draw_flag(draw, x, y, w, h, stripes):
    for i, c in enumerate(stripes):
        draw.rectangle([x, y + i * h // len(stripes), x + w,
                        y + (i + 1) * h // len(stripes)], fill=c)
    draw.line([(x, y), (x, y + h + 14)], fill=(80, 70, 60), width=2)


def draw_placard(draw, x, y, rng):
    draw.line([(x + 8, y + 12), (x + 8, y + 34)], fill=(90, 70, 50), width=2)
    draw.rectangle([x, y, x + 22, y + 14], fill=(245, 240, 225),
                   outline=(40, 40, 40))
    draw.line([(x + 4, y + 5), (x + 18, y + 5)], fill=RED, width=2)
    draw.line([(x + 4, y + 9), (x + 15, y + 9)], fill=(40, 40, 40), width=1)


# ---------------------------------------------------------------- data

LEADS = [
    ("WASHINGTON", "Senate grills Nvidia chief over smuggled chips",
     "Jensen Huang admits Nvidia-powered computers were smuggled into "
     "China — and faces a rare bipartisan pile-on over his affair."),
    ("KYIV", "Mall strike kills four as Kyiv buries its dead",
     "Russia's strike on a Kyiv shopping mall kills four; the capital "
     "declares 4 December a day of mourning after days of attacks."),
    ("BEIJING", "Kim heads home after his first state visit",
     "Kim Jong Un crosses back into North Korea at dawn after his "
     "1–3 Dec state visit to China — talks with Xi, a 21-gun salute."),
]

# 25 scenes: (kind, caption) — caption is the story the picture tells.
SCENES = [
    ("senate", "Senate grills Nvidia chief Huang"),
    ("kyiv", "Kyiv mourns four killed in mall strike"),
    ("train", "Kim's train rolls home from Beijing"),
    ("gaza", "Israel approves limited Gaza force"),
    ("nato", "Rubio: Russia 'not serious' on peace"),
    ("delhi", "Delhi passes three landmark bills"),
    ("elnino", "Strongest El Niño since records began"),
    ("bitcoin", "Bitcoin sinks below $51,000"),
    ("arizona", "Trump at TSMC fab groundbreaking"),
    ("chess", "Gukesh trails Sindarov 3–5 in Geneva"),
    ("boxing", "Four Indians reach Boxing Cup finals"),
    ("quake_tr", "Magnitude 5.5 quake hits Çorum"),
    ("quad", "UAE quits the Quad group on Sudan"),
    ("horn", "UN seeks $2.8bn for Horn of Africa"),
    ("myanmar", "Bus crash in Myanmar kills 24"),
    ("quake_mx", "Magnitude 6.8 quake rattles Mexico"),
    ("rassvet", "Russia launches Rassvet satellites"),
    ("nepal", "Nepal flood toll jumps to 5,366"),
    ("woolworths", "Court: Woolworths misled shoppers"),
    ("billionaires", "World passes 3,000 billionaires"),
    ("papua", "62 killed in Indonesia's Papua riots"),
    ("yoon", "Yoon's jail term cut to 23 years"),
    ("lebanon", "Hezbollah calls 'day of rage' in Lebanon"),
    ("sarov", "Five dead in Sarov nuclear accident"),
    ("clipper", "Europa Clipper swings past Earth"),
]

# 36 further one-line stories for the news list.
NEWS = [
    ("Epstein bill", "Senate passes it unanimously"),
    ("Musk's $18bn pledge", "two SpaceX shares per US child"),
    ("China cars blocked", "US lawmakers move to bar them"),
    ("Lebanon war crimes", "UN report faults Israel"),
    ("Churches torched", "settlers burn West Bank churches"),
    ("Eisenkot's bid", "back on track to oust Netanyahu"),
    ("Ukraine hits back", "drones fly; Russia claims 918 down"),
    ("Berlin summons envoy", "over damaged Kyiv embassy"),
    ("Moscow summons envoys", "over fake Macron call"),
    ("Spain's far-right talks", "PP eyes January government"),
    ("Mercosur summit", "Uruguay hosts summit"),
    ("Kathmandu Vision 2040", "Nepal launches valley plan"),
    ("ADB's $350m", "schools package for Bangladesh"),
    ("Sweden–India ties", "Kristersson signals partnership"),
    ("Boat capsizes", "migrants lost off Mauritania"),
    ("Journalist killed", "Ecuador's Tomás Beltrán murdered"),
    ("Kenya court case", "case against IEBC chair approved"),
    ("Encryption alarm", "Big Tech urges post-quantum shift"),
    ("Wall St mixed", "Dow −0.2%, S&P +0.1%, Nasdaq +0.3%"),
    ("India PMI jumps", "56.6, fastest in five months"),
    ("StarHub sells stake", "S$330m Ensign sale to Temasek"),
    ("Jobs report due", "US November payrolls, 8:30am ET"),
    ("German missiles", "more sent to Ukraine"),
    ("CAT answer key", "2026 provisional key released"),
    ("Narang to lead IOA", "elected unopposed, vote 5 Dec"),
    ("Tanvi Sharma advances", "into Guwahati last 16"),
    ("Atiqa Mir wins", "first Asian in FIA Girls on Track"),
    ("Romania ships collide", "maize, oil tankers collide off coast"),
    ("Adani court win", "Mumbai slum bid upheld"),
    ("Villepin case dropped", "Napoleon gifts inquiry ends"),
    ("EU duties on China", "tyres, paper hit with tariffs"),
    ("Odisha fake liquor", "at least 15 dead"),
    ("OpenAI revenue miss", "SoftBank shares whipsaw 10%"),
    ("Asian shares rise", "bitcoin steadies near $52,358"),
    ("OECD lifts UK outlook", "growth better than expected"),
    ("Barker retires", "Olympic cycling champion bows out"),
]

TIMELINE = [
    ("01:00", "Kim crosses home at dawn (KCNA)"),
    ("04:48", "Odisha fake-liquor deaths reported"),
    ("05:15", "India's top court backs Adani bid"),
    ("05:43", "Papua riot toll reaches 62"),
    ("07:01", "Yoon's sentence cut to 23 years"),
    ("08:49", "Five dead at Sarov nuclear centre"),
    ("10:02", "OECD upgrades UK growth outlook"),
    ("11:31", "Two ships collide off Romania"),
    ("12:50", "EU imposes duties on China goods"),
    ("13:30", "US November jobs report due"),
    ("15:00", "Kyiv's day of mourning observed"),
    ("18:00", "Mercosur summit opens in Uruguay"),
]

# (number, place, lon, lat)
MARKERS = [
    (1, "Kyiv", 30.5, 50.4),
    (2, "Beijing", 116.4, 39.9),
    (3, "Gaza", 34.5, 31.5),
    (4, "Brussels", 4.4, 50.8),
    (5, "Delhi", 77.2, 28.6),
    (6, "Geneva", 6.1, 46.2),
    (7, "Çorum", 34.8, 40.5),
    (8, "Mexico City", -99.1, 19.4),
    (9, "Papua", 140.7, -2.5),
    (10, "Seoul", 127.0, 37.5),
    (11, "Beirut", 35.5, 33.9),
    (12, "Sarov", 43.3, 54.9),
]

# Rough continent outlines, equirectangular, lon/lat pairs (stylised).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
     (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    # South America
    [(-79, 9), (-62, 10), (-52, 5), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-73, -54), (-73, -44),
     (-70, -30), (-70, -18), (-77, -12), (-80, -4), (-79, 2)],
    # Africa
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31), (32, 31),
     (35, 28), (43, 12), (51, 11), (48, 1), (40, -10), (35, -18), (32, -26),
     (26, -34), (18, -35), (12, -18), (9, -1), (-8, 5)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (45, 68),
     (60, 69), (75, 73), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 66), (178, 65), (162, 60), (158, 52), (142, 50), (140, 40),
     (130, 35), (122, 31), (110, 20), (105, 10), (100, 8), (97, 15),
     (92, 21), (88, 22), (80, 15), (76, 8), (72, 20), (66, 25), (60, 25),
     (55, 26), (50, 29), (44, 29), (36, 36), (30, 36), (22, 36), (18, 40),
     (12, 44), (3, 43), (-2, 37)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (132, -32), (136, -35),
     (140, -38), (146, -39), (150, -37), (153, -27), (153, -20), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (114, -22)],
]


# ---------------------------------------------------------------- scene composer

# (sky top, sky bottom, ground) palettes per scene kind.
PALETTES = {
    "senate": ((38, 58, 110), (120, 140, 185), (70, 60, 55)),
    "kyiv": ((70, 78, 96), (150, 155, 170), (52, 52, 58)),
    "train": ((250, 170, 90), (250, 215, 160), (90, 75, 60)),
    "gaza": ((235, 200, 130), (245, 225, 170), (190, 160, 110)),
    "nato": ((30, 60, 120), (90, 120, 180), (80, 80, 85)),
    "delhi": ((255, 190, 90), (255, 225, 170), (120, 90, 60)),
    "elnino": ((255, 140, 60), (255, 200, 110), (20, 90, 140)),
    "bitcoin": ((20, 22, 40), (60, 60, 90), (30, 30, 40)),
    "arizona": ((255, 180, 100), (250, 220, 170), (180, 130, 80)),
    "chess": ((60, 70, 90), (130, 140, 160), (90, 80, 70)),
    "boxing": ((60, 30, 40), (140, 70, 70), (90, 60, 50)),
    "quake_tr": ((120, 110, 95), (190, 175, 150), (100, 85, 65)),
    "quad": ((240, 200, 120), (250, 230, 180), (170, 140, 90)),
    "horn": ((250, 200, 120), (250, 230, 180), (170, 140, 80)),
    "myanmar": ((60, 110, 70), (140, 180, 130), (80, 70, 55)),
    "quake_mx": ((90, 90, 110), (170, 160, 170), (100, 85, 70)),
    "rassvet": ((10, 15, 45), (50, 70, 130), (30, 35, 50)),
    "nepal": ((80, 120, 160), (160, 190, 210), (30, 90, 120)),
    "woolworths": ((40, 120, 70), (140, 200, 160), (110, 100, 80)),
    "billionaires": ((25, 35, 70), (90, 100, 160), (50, 45, 60)),
    "papua": ((80, 70, 70), (160, 130, 120), (70, 60, 55)),
    "yoon": ((50, 60, 90), (130, 140, 170), (80, 75, 70)),
    "lebanon": ((200, 90, 60), (240, 170, 120), (90, 75, 60)),
    "sarov": ((90, 100, 110), (170, 175, 180), (70, 75, 80)),
    "clipper": ((5, 8, 30), (25, 45, 90), (15, 20, 35)),
}


def draw_scene(draw, box, kind, seed):
    """One layered vignette: gradient sky, sun/moon, clouds, subject,
    ground, weather, crowd — richer than a flat pictogram."""
    rng = random.Random(1000 + seed)
    x0, y0, x1, y1 = box
    sky_t, sky_b, ground = PALETTES[kind]
    vgrad(draw, (x0, y0, x1, y1), sky_t, sky_b)
    gy = y0 + int((y1 - y0) * 0.68)
    mid = (x0 + x1) // 2
    if kind in ("train", "delhi", "elnino", "arizona", "horn", "quad"):
        draw_sun(draw, box, x1 - 26, y0 + 14, 8)
    elif kind in ("rassvet", "clipper", "bitcoin", "billionaires"):
        for _ in range(14):
            sx, sy = rng.randint(x0 + 2, x1 - 2), rng.randint(y0 + 2, gy - 4)
            draw.ellipse([sx, sy, sx + 1, sy + 1], fill=(255, 255, 255))
    elif kind == "kyiv":
        draw_sun(draw, box, x0 + 24, y0 + 12, 7, colour=(220, 220, 220))
    if kind not in ("rassvet", "clipper", "bitcoin"):
        draw_cloud(draw, x0 + 12 + rng.randint(0, 30), y0 + 8, 7)
        draw_cloud(draw, x0 + 90 + rng.randint(0, 40), y0 + 16, 6)
    draw.rectangle([x0, gy, x1, y1], fill=ground)

    if kind == "senate":
        draw_columns(draw, mid - 55, y0 + 16, 110, 24, (235, 230, 220))
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(40, 60, 120), (120, 40, 40), (60, 60, 60)])
    elif kind == "kyiv":
        draw_skyline(draw, (x0, gy - 26, x1, gy), rng, (70, 70, 85))
        for fx in (mid - 40, mid + 20):
            draw.polygon([(fx, gy - 8), (fx + 4, gy - 20), (fx + 8, gy - 8)],
                         fill=(255, 150, 40))
            draw.ellipse([fx + 1, gy - 24, fx + 7, gy - 18], fill=(255, 200, 90))
        draw_snow(draw, (x0, y0, x1, gy), rng)
    elif kind == "train":
        draw.rectangle([x0, gy - 18, x1, gy], fill=(120, 95, 70))
        draw_train(draw, x0 + 18, gy - 30, 130, (30, 90, 150), (255, 230, 140))
        draw_cloud(draw, x0 + 130, y0 + 6, 6)
    elif kind == "gaza":
        for tx in (x0 + 20, x0 + 80, x0 + 140):
            draw.polygon([(tx, gy - 16), (tx + 22, gy - 16), (tx + 11, gy - 30)],
                         fill=(245, 240, 225))
        draw_flag(draw, x1 - 34, y0 + 8, 18, 12,
                  [(0, 120, 200), (255, 255, 255), (0, 120, 200)])
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(200, 200, 200), (120, 140, 160), (90, 110, 130)])
    elif kind == "nato":
        draw_building(draw, mid - 50, y0 + 18, 100, 32, (200, 200, 210),
                      roof="gable")
        for fx in range(5):
            draw_flag(draw, x0 + 14 + fx * 34, y0 + 30, 14, 9,
                      [(0, 60, 160), (255, 255, 255), (0, 60, 160)])
    elif kind == "delhi":
        draw_building(draw, mid - 55, y0 + 16, 110, 34, (200, 150, 90),
                      roof="dome")
        for wx in range(mid - 48, mid + 50, 12):
            draw.rectangle([wx, y0 + 30, wx + 5, y0 + 38], fill=(255, 230, 150))
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(200, 120, 40), (40, 120, 80), (160, 60, 60)])
    elif kind == "elnino":
        for wy in range(gy - 6, y1 - 2, 6):
            draw.arc([x0 + 4, wy - 4, x1 - 4, wy + 8], 0, 180,
                     fill=(255, 255, 255), width=2)
        draw_sun(draw, box, mid, y0 + 16, 9, colour=(255, 120, 40))
        draw.polygon([(x0 + 30, gy), (x0 + 60, gy - 12), (x0 + 90, gy)],
                     fill=(20, 70, 110))
    elif kind == "bitcoin":
        draw_chart(draw, (x0 + 10, y0 + 10, x1 - 10, gy - 4),
                   [90, 84, 88, 70, 74, 55, 60, 38, 30], (255, 90, 70))
        draw.ellipse([mid - 14, gy + 4, mid + 14, y1 - 4], fill=(255, 190, 60))
        draw.text((mid, gy + 9), "₿", font=font(SANS_B, 16), fill=(120, 70, 0),
                  anchor="ma")
    elif kind == "arizona":
        draw_building(draw, mid - 60, y0 + 20, 120, 30, (210, 210, 215))
        for wx in range(mid - 54, mid + 56, 10):
            draw.rectangle([wx, y0 + 28, wx + 5, y0 + 36], fill=(90, 180, 230))
        draw.polygon([(x0 + 10, gy), (x0 + 40, gy - 14), (x0 + 70, gy)],
                     fill=(190, 140, 90))
        draw.polygon([(x1 - 70, gy), (x1 - 40, gy - 12), (x1 - 10, gy)],
                     fill=(170, 120, 80))
    elif kind == "chess":
        draw_chessboard(draw, (mid - 24, y0 + 6, mid + 24, y0 + 54))
    elif kind == "boxing":
        draw.rectangle([x0 + 20, gy - 22, x1 - 20, gy - 4], fill=(200, 60, 60))
        for ry in (gy - 20, gy - 14, gy - 8):
            draw.line([(x0 + 20, ry), (x1 - 20, ry)], fill=(255, 255, 255), width=1)
        draw.ellipse([mid - 30, gy - 34, mid - 22, gy - 26], fill=(40, 30, 25))
        draw.ellipse([mid + 22, gy - 34, mid + 30, gy - 26], fill=(40, 30, 25))
        draw_crowd(draw, y1 - 4, x0 + 8, x1 - 8, rng,
                   [(200, 200, 200), (180, 60, 60), (60, 60, 180)])
    elif kind in ("quake_tr", "quake_mx"):
        draw_skyline(draw, (x0, gy - 24, x1, gy), rng, (120, 105, 90))
        draw.line([(x0 + 30, gy), (x0 + 60, gy - 16), (x0 + 90, gy + 2),
                   (x0 + 130, gy - 12), (x1 - 20, gy)], fill=(60, 45, 30), width=2)
        draw.line([(mid, y0 + 8), (mid + 8, y0 + 22), (mid - 4, y0 + 34)],
                  fill=(255, 220, 80), width=2)
        if kind == "quake_mx":
            draw_building(draw, x0 + 130, gy - 26, 30, 26, (150, 120, 90),
                          roof="gable")
    elif kind == "quad":
        for fx in range(4):
            cols = [(0, 120, 80), (200, 40, 40), (0, 60, 160), (220, 180, 40)][fx]
            draw_flag(draw, x0 + 16 + fx * 44, y0 + 16, 20, 13, [cols, cols])
        draw.line([(x0 + 16, y0 + 44), (x0 + 36, y0 + 44)], fill=RED, width=2)
    elif kind == "horn":
        draw.rectangle([x0, gy - 4, x1, gy], fill=(200, 170, 110))
        for tx in (x0 + 30, x0 + 100):
            draw.polygon([(tx, gy - 12), (tx + 26, gy - 12), (tx + 13, gy - 28)],
                         fill=(240, 235, 220))
        draw.ellipse([x1 - 30, y0 + 8, x1 - 14, y0 + 24], fill=(255, 240, 200))
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(180, 140, 90), (120, 90, 60), (200, 170, 120)])
    elif kind == "myanmar":
        draw.rectangle([x0, gy - 20, x1, gy], fill=(90, 80, 60))
        draw.line([(x0, gy - 20), (x1, gy - 2)], fill=(50, 50, 50), width=3)
        draw.rectangle([mid - 26, gy - 34, mid + 10, gy - 20], fill=(200, 60, 50))
        draw.rectangle([mid - 20, gy - 30, mid - 4, gy - 24], fill=(180, 220, 240))
        draw.ellipse([mid - 20, gy - 18, mid - 12, gy - 10], fill=(30, 30, 30))
        draw.ellipse([mid + 2, gy - 18, mid + 10, gy - 10], fill=(30, 30, 30))
    elif kind == "rassvet":
        draw_rocket(draw, mid - 30, y0 + 12, 22)
        draw_rocket(draw, mid + 30, y0 + 20, 18)
        draw.ellipse([mid - 3, gy - 10, mid + 3, gy - 4], fill=(150, 200, 240))
        draw.arc([mid - 24, gy - 16, mid + 24, gy + 6], 180, 360,
                 fill=(200, 220, 240), width=1)
    elif kind == "nepal":
        for wy in range(gy - 4, y1 - 2, 6):
            draw.arc([x0 + 4, wy - 4, x1 - 4, wy + 8], 0, 180,
                     fill=(255, 255, 255), width=2)
        draw_building(draw, x0 + 20, gy - 24, 34, 24, (150, 110, 80),
                      roof="gable")
        draw_building(draw, x1 - 56, gy - 20, 30, 20, (140, 100, 75),
                      roof="gable")
        draw_rain(draw, (x0, y0, x1, gy), rng)
    elif kind == "woolworths":
        draw_building(draw, mid - 70, y0 + 16, 140, 34, (40, 140, 80))
        draw.rectangle([mid - 70, y0 + 16, mid + 70, y0 + 24], fill=(255, 255, 255))
        draw.text((mid, y0 + 17), "MARKET", font=font(SANS_B, 8),
                  fill=(40, 120, 70), anchor="ma")
        for wx in range(mid - 62, mid + 64, 12):
            draw.rectangle([wx, y0 + 30, wx + 6, y0 + 42], fill=(200, 240, 210))
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(40, 140, 80), (200, 80, 80), (80, 80, 200)])
    elif kind == "billionaires":
        draw_skyline(draw, (x0, gy - 26, x1, gy), rng, (60, 65, 100))
        for cx in (x0 + 30, x0 + 80, x0 + 130, x1 - 30):
            draw.ellipse([cx, y0 + 8 + rng.randint(0, 8), cx + 12, y0 + 20 + rng.randint(0, 8)],
                         fill=(255, 200, 60), outline=(180, 130, 20))
            draw.text((cx + 6, y0 + 10), "$", font=font(SANS_B, 9),
                      fill=(140, 95, 0), anchor="ma")
    elif kind == "papua":
        draw_skyline(draw, (x0, gy - 22, x1, gy), rng, (90, 75, 70))
        for sx in (mid - 50, mid - 5, mid + 35):
            draw.ellipse([sx, y0 + 10, sx + 26, y0 + 34], fill=(120, 110, 105))
            draw.ellipse([sx + 6, y0 + 4, sx + 20, y0 + 18], fill=(140, 130, 125))
        draw_crowd(draw, y1 - 4, x0 + 10, x1 - 10, rng,
                   [(60, 60, 60), (140, 40, 40), (200, 140, 60)])
    elif kind == "yoon":
        draw_columns(draw, mid - 50, y0 + 16, 100, 24, (220, 220, 225))
        draw.line([(mid - 24, y0 + 12), (mid + 24, y0 + 12)], fill=(80, 70, 50), width=2)
        draw.line([(mid, y0 + 12), (mid, y0 + 20)], fill=(80, 70, 50), width=2)
        draw.polygon([(mid - 24, y0 + 12), (mid - 18, y0 + 20), (mid - 30, y0 + 20)],
                     fill=(220, 180, 60))
        draw.polygon([(mid + 24, y0 + 12), (mid + 18, y0 + 20), (mid + 30, y0 + 20)],
                     fill=(220, 180, 60))
    elif kind == "lebanon":
        for px in (x0 + 14, x0 + 60, x0 + 106, x0 + 152):
            draw_placard(draw, px, y0 + 14, rng)
        draw_crowd(draw, y1 - 4, x0 + 8, x1 - 8, rng,
                   [(200, 60, 60), (240, 220, 180), (60, 120, 60)])
    elif kind == "sarov":
        draw_building(draw, mid - 55, y0 + 16, 50, 34, (180, 185, 190),
                      roof="dome")
        draw_building(draw, mid + 10, y0 + 26, 44, 24, (160, 165, 170))
        draw.rectangle([mid + 58, y0 + 10, mid + 64, y0 + 50], fill=(150, 155, 160))
        draw.ellipse([mid - 12, gy - 14, mid + 12, gy + 6], fill=(255, 200, 40))
        draw.text((mid, gy - 12), "!", font=font(SANS_B, 14), fill=(120, 40, 0),
                  anchor="ma")
    elif kind == "clipper":
        draw.ellipse([x0 + 12, y0 + 14, x0 + 52, y0 + 54], fill=(70, 130, 200))
        draw.arc([x0 + 12, y0 + 14, x0 + 52, y0 + 54], 0, 360,
                 fill=(150, 200, 240), width=1)
        draw.ellipse([x0 + 22, y0 + 24, x0 + 34, y0 + 32], fill=(40, 100, 160))
        draw.ellipse([x0 + 34, y0 + 36, x0 + 44, y0 + 44], fill=(40, 100, 160))
        draw.rectangle([x1 - 60, y0 + 12, x1 - 44, y0 + 20], fill=(200, 200, 210))
        draw.rectangle([x1 - 68, y0 + 14, x1 - 60, y0 + 18], fill=(150, 160, 200))
        draw.rectangle([x1 - 44, y0 + 14, x1 - 36, y0 + 18], fill=(150, 160, 200))
    draw.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(90, 85, 75), width=1)


# ---------------------------------------------------------------- map

def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=(214, 228, 240),
                   outline=(90, 85, 75))
    lon0, lon1, lat0, lat1 = -170, 190, 75, -55

    def px(lon, lat):
        return (x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0),
                y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0))

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(196, 178, 138), outline=(120, 105, 75))
    f_small = font(SANS_B, 9)
    # Leader offsets (dx, dy in px) for markers that would collide.
    OFFSETS = {4: (-18, -12), 6: (-22, 10), 1: (14, -14), 12: (20, -16),
               7: (26, 14), 3: (-2, 22), 11: (30, -8), 10: (14, 10)}
    for num, name, lon, lat in MARKERS:
        mx, my = px(lon, lat)
        dx, dy = OFFSETS.get(num, (0, 0))
        if (dx, dy) != (0, 0):
            draw.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=RED)
            draw.line([(mx, my), (mx + dx, my + dy)], fill=RED, width=1)
            mx, my = mx + dx, my + dy
        draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=RED,
                     outline=(255, 255, 255))
        draw.text((mx, my), str(num), font=f_small, fill=(255, 255, 255),
                  anchor="mm")


def draw_legend(draw, x, y, width):
    """Marker numbers and names in 4 columns x 3 rows."""
    f = font(SANS, 10)
    col_w = width // 4
    for i, (num, name, _lon, _lat) in enumerate(MARKERS):
        cx = x + (i % 4) * col_w
        cy = y + (i // 4) * 13
        draw.ellipse([cx, cy, cx + 10, cy + 10], fill=RED)
        draw.text((cx + 5, cy + 5), str(num), font=font(SANS_B, 7),
                  fill=(255, 255, 255), anchor="mm")
        draw.text((cx + 14, cy), name, font=f, fill=INK)


# ---------------------------------------------------------------- page

def section_header(draw, x, y, width, text):
    f = font(SANS_B, 13)
    draw.line([(x, y + 8), (x + width, y + 8)], fill=RULE, width=1)
    tw = draw.textlength(text, font=f)
    draw.rectangle([x + (width - tw) / 2 - 10, y, x + (width - tw) / 2 + tw + 10,
                    y + 16], fill=PAPER)
    draw.text((x + width / 2, y), text, font=f, fill=INK, anchor="ma")
    return y + 18


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- masthead
    draw.line([(MARGIN, 8), (W - MARGIN, 8)], fill=INK, width=2)
    draw.text((W / 2, 14), "THE WORLD IN ONE DAY", font=font(SERIF_B, 56),
              fill=INK, anchor="ma")
    draw.text((W / 2, 72), "FRIDAY  ·  4 DECEMBER 2026",
              font=font(SERIF_B, 19), fill=RED, anchor="ma")
    draw.text((W / 2, 94),
              "61 verified stories  ·  25 scenes  ·  12 places on the map  ·  one day, one page",
              font=font(SANS, 11), fill=GREY, anchor="ma")
    draw.line([(MARGIN, 112), (W - MARGIN, 112)], fill=INK, width=2)
    draw.line([(MARGIN, 115), (W - MARGIN, 115)], fill=INK, width=1)

    # ---- three leads
    col_w = (CW - 24) // 3
    for i, (kicker, head, summ) in enumerate(LEADS):
        x = MARGIN + i * (col_w + 12)
        y = 124
        draw.text((x, y), kicker, font=font(SANS_B, 11), fill=RED)
        y += 16
        y = text_block(draw, x, y, wrap(draw, head, font(SERIF_B, 19), col_w),
                       font(SERIF_B, 19), leading=22)
        y += 2
        text_block(draw, x, y, wrap(draw, summ, font(SANS, 11), col_w),
                   font(SANS, 11), leading=14)
        if i < 2:
            draw.line([(x + col_w + 6, 124), (x + col_w + 6, 226)],
                      fill=(200, 195, 185), width=1)

    # ---- scenes
    y = section_header(draw, MARGIN, 232, CW, "THE DAY IN PICTURES — 25 SCENES")
    cell_w = CW // 5
    cell_h = 76
    cap_f = font(SANS, 9)
    for i, (kind, caption) in enumerate(SCENES):
        r, c = divmod(i, 5)
        x = MARGIN + c * cell_w
        cy = y + r * cell_h
        draw_scene(draw, (x + 2, cy, x + cell_w - 2, cy + 56), kind, i)
        cap_lines = wrap(draw, caption, cap_f, cell_w - 6)
        text_block(draw, x + 2, cy + 57, cap_lines[:2], cap_f, leading=9)

    # ---- map + timeline
    map_x0, map_x1 = MARGIN, 640
    tl_x0, tl_x1 = 652, W - MARGIN
    y = 636
    draw.text((map_x0, y), "THE WORLD — 12 MARKERS", font=font(SANS_B, 13), fill=INK)
    draw.text((tl_x0, y), "THE DAY, HOUR BY HOUR", font=font(SANS_B, 13), fill=INK)
    draw.line([(map_x0, y + 17), (map_x1, y + 17)], fill=RULE, width=1)
    draw.line([(tl_x0, y + 17), (tl_x1, y + 17)], fill=RULE, width=1)
    draw_map(draw, (map_x0, y + 22, map_x1, y + 116))
    draw_legend(draw, map_x0, y + 122, map_x1 - map_x0)
    tf = font(SANS, 10)
    tf_b = font(SANS_B, 10)
    ty = y + 22
    for time, event in TIMELINE:
        draw.text((tl_x0, ty), time, font=tf_b, fill=RED)
        draw.text((tl_x0 + 44, ty), fit_one_line(draw, event, tf, tl_x1 - tl_x0 - 44),
                  font=tf, fill=INK)
        ty += 12
        draw.line([(tl_x0, ty - 2), (tl_x1, ty - 2)], fill=(225, 220, 210), width=1)

    # ---- the day's news
    # 10px DejaVu has a 13px line box (ascent 10 + descent 3), so a 13px
    # pitch left zero gap and every row bled into the next. 12 rows per
    # column at a 14px pitch leaves a clear 1px gap, and the last row
    # (top 984, bottom 997) clears the footer rule at 1008.
    y = section_header(draw, MARGIN, 812, CW, "THE DAY'S NEWS — 36 MORE STORIES")
    col_w = (CW - 24) // 3
    nf = font(SANS, 10)
    nfb = font(SANS_B, 10)
    NEWS_ROWS, NEWS_PITCH = 12, 14
    for i, (lead, rest) in enumerate(NEWS):
        col, row = divmod(i, NEWS_ROWS)
        x = MARGIN + col * (col_w + 12)
        ly = y + row * NEWS_PITCH
        lead_txt = lead + " — "
        rest_txt = rest
        # Fit by the widths actually drawn: bold lead + regular rest.
        # (The old code drew the bold lead on top of the regular line,
        # doubling the lead glyphs and smearing every row.)
        while (draw.textlength(lead_txt, font=nfb)
               + draw.textlength(rest_txt, font=nf) > col_w and rest_txt):
            rest_txt = rest_txt[:-2].rstrip(" .") + "…"
        while draw.textlength(lead_txt, font=nfb) > col_w and len(lead_txt) > 1:
            lead_txt = lead_txt[:-2].rstrip(" .") + "…"
        draw.text((x, ly), lead_txt, font=nfb, fill=INK)
        if rest_txt:
            draw.text((x + draw.textlength(lead_txt, font=nfb), ly),
                      rest_txt, font=nf, fill=INK)

    # ---- footer
    draw.line([(MARGIN, 1008), (W - MARGIN, 1008)], fill=RULE, width=1)
    draw.text((W / 2, 1012),
              "Every story verified against reporting dated 4 December 2026 — sources in SOURCES.md  ·  drawn with Python PIL, no AI imagery",
              font=font(SANS, 9), fill=GREY, anchor="ma")
    return img


def main():
    out = Path(__file__).resolve().parent / "entry.png"
    img = render()
    img.save(out, format="PNG")
    data = out.read_bytes()
    print(f"wrote {out} {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
