#!/usr/bin/env python3
"""Render 'The World Today - 4 December 2026' as a single 1024x1024 PNG.

Rebuilt from scratch for the round-3 resubmit of the make.fun bounty
'Sum up 4 December's world news in one image' (news-image-20261204).

Everything in this file is hand-written in this session. The 43 stories
were transcribed from the round-2 entry image; dates follow the DATE CHECK
box in that image (Bitcoin crash 3 Dec, Kyiv strikes 2-3 Dec, Hormuz
tanker 1-3 Dec, Huang hearing 3 Dec, Ressa 2-3 Dec; everything else
reported on 4 Dec 2026).

Deterministic by construction: fixed fonts, fixed layout, no clock,
no randomness, stories in fixed order. Running this script twice
produces a byte-identical entry.png.

Usage:
    python3 render_4dec.py            # writes entry.png next to this file
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
NAVY = (14, 42, 74)
NAVY_DARK = (10, 32, 56)
RED = (200, 16, 46)
RED_DARK = (170, 12, 38)
PAPER = (247, 243, 236)
CARD = (252, 250, 246)
INK = (26, 26, 26)
GREY = (102, 102, 102)
GREY_LIGHT = (185, 200, 220)
BORDER = (216, 210, 196)
OCEAN = (215, 229, 242)
LAND = (233, 221, 194)
LAND_EDGE = (201, 185, 143)
GRID = (185, 207, 227)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(draw, trial, fnt) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_font(draw, text, path, start_size, max_width, min_size=9):
    """Largest font size (stepping down by 0.5) that fits on one line."""
    size = start_size
    while size > min_size:
        fnt = font(path, int(size))
        if text_width(draw, text, fnt) <= max_width:
            return fnt
        size -= 0.5
    return font(path, int(min_size))


def crop_photo(path, width, height, focus_y=0.5):
    """Centre-crop a photo to the target aspect, then resize."""
    photo = Image.open(path).convert("RGB")
    src_w, src_h = photo.size
    target_ratio = width / height
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        box = (left, 0, left + new_w, src_h)
    else:
        new_h = int(src_w / target_ratio)
        top = int((src_h - new_h) * focus_y)
        top = max(0, min(top, src_h - new_h))
        box = (0, top, src_w, top + new_h)
    return photo.crop(box).resize((width, height), Image.LANCZOS)


# ------------------------------------------------------------------- data
TOP_STORIES = [
    {
        "num": "1",
        "photo": "bitcoin.jpg",
        "focus_y": 0.55,
        "kicker": "CRYPTO",
        "title": "Bitcoin crashes below $53,000 on quantum fear",
        "deck": "Down ~11% to ~$52,000, lowest since Aug 2024; "
                "$200bn wiped in a day.",
    },
    {
        "num": "2",
        "photo": "kyiv.jpg",
        "focus_y": 0.5,
        "kicker": "KYIV",
        "title": "Russia hits Kyiv mall; 4 killed as strikes enter day 3",
        "deck": "Missile hits Obolon mall; 13 dead in Kyiv in two days; "
                "4 Dec a day of mourning.",
    },
    {
        "num": "3",
        "photo": "hormuz.jpg",
        "focus_y": 0.5,
        "kicker": "HORMUZ",
        "title": "Tanker mined in Hormuz; Iran vows to break US blockade",
        "deck": "IRGC claims 5 tankers mined 1-3 Dec; Trump hails 'the best "
                "blockade in naval history'.",
    },
]

MID_STORIES = [
    {
        "num": "4",
        "place": "WASHINGTON",
        "title": "Huang grilled by Senate over China chips",
        "deck": "Nvidia CEO admits affair with Megaspeed exec; Alibaba, "
                "ByteDance advised on H200 sale terms; Lutnick called "
                "for 17 Dec.",
    },
    {
        "num": "5",
        "place": "THE HAGUE",
        "title": "Ressa finishes testifying at Duterte ICC trial",
        "deck": "Nobel laureate: Duterte's words 'were the trigger'; judge "
                "praises her integrity; trial resumes 12 Jan.",
    },
]

# (pin number, longitude, latitude, legend label)
MAP_PINS = [
    (1, 30.5, 50.4, "Kyiv mall hit, 4 dead"),
    (2, 56.5, 26.6, "Tanker mined in Hormuz"),
    (3, -77.0, 38.9, "Huang grilled by Senate"),
    (4, 4.3, 52.1, "Ressa testifies at ICC"),
    (5, 77.2, 28.6, "India: 850-seat bill"),
    (6, 87.0, 27.0, "Nepal flood toll 5,366"),
    (7, 36.5, 41.0, "Quake M5.5 in Turkey"),
    (8, 33.0, 31.0, "Stabilisation force in Gaza"),
    (9, -16.5, 18.5, "224 die off Mauritania"),
    (10, 18.4, -33.9, "122 bodies in Cape Town probe"),
]

DAY_NUMBERS = [
    ("$51,419", "Bitcoin's low, down ~11%"),
    ("$2.64bn", "crypto liquidations in 24h"),
    ("13", "killed in Kyiv in two days"),
    ("5", "tankers mined, IRGC says"),
    ("5,366", "Nepal flood death toll"),
    ("224", "dead off Mauritania"),
]

DATE_CHECK = (
    "Excluded: 'AI proves Riemann' (unverified); Hegseth replacement "
    "report (denied by Trump 4 Dec); satirical 'Mriya Report' claims. "
    "Dated as they happened: Bitcoin crash 3 Dec; Kyiv strikes 2-3 Dec; "
    "Hormuz tanker 1-3 Dec; Huang public hearing 3 Dec; Ressa 2-3 Dec."
)

REST_STORIES = [
    "Trump visits TSMC Arizona, keynotes Reagan Forum",
    "Eisenkot back on track; 6 MPs quit Bennett",
    "India passes Delimitation Bill; 850 seats",
    "RBI decides rates today; +25 bps expected",
    "Nepal flood toll rises to 5,366",
    "M5.5 quake shakes \u00c7orum, Turkey",
    "Estonia shuts border with Russia",
    "Russia summons UK, France envoys",
    "Germany sends more IRIS-T; summons envoy",
    "UN: famine threatens Horn of Africa",
    "US dollar hits 21-month high",
    "US jobs data due today",
    "Fed meets 8-9 Dec; hike priced in",
    "US jobless claims lowest in 57.5 years",
    "Trump takes call from Fed chair Warsh",
    "Trump denies plan to replace Hegseth",
    "Alibaba, ByteDance advised on chip sales",
    "8 tech giants urge post-quantum crypto",
    "Crypto market cap under $2 trillion",
    "Satoshi-era wallets move 50 BTC each",
    "Tottenham 1-1 Fulham",
    "Arsenal 1-1 Brentford; lead down to 4",
    "Hakimi, Chawinga named Africa's best",
    "Chess Worlds: Sindarov leads 5-3",
    "Alaska M7.4; aftershocks continue",
    "California storm: 1 dead; LA emergency",
    "Gaza: stabilisation force let in",
    "UAE quits Sudan peace Quad",
    "224 die as migrant boat sinks off Mauritania",
    "122 bodies found in Cape Town parlour",
    "US halts immigration bids from 19 nations",
    "Trump urges $1.5tn defence budget",
    "Putin talks ~5 hours with Witkoff, Kushner",
    "Nobel Peace chair replaced",
    "Strongest El Ni\u00f1o on record peaks Dec-Jan",
    "G20 summit in Miami 14-15 Dec",
    "Sensex -263; rupee ~93 per dollar",
    "Asia stocks up; Nikkei +0.7%, Kospi +2.7%",
]

# Coarse continent outlines (longitude, latitude), hand-drawn for a
# stylised equirectangular map. Rough on purpose: the caption says so.
CONTINENTS = [
    # North America
    [(-168, 66), (-162, 60), (-156, 58), (-150, 60), (-142, 60),
     (-136, 58), (-131, 54), (-126, 49), (-124, 43), (-121, 36),
     (-115, 30), (-110, 24), (-106, 21), (-100, 17), (-95, 16),
     (-91, 14), (-87, 13), (-84, 11), (-81, 9), (-78, 8),
     (-80, 9), (-83, 10), (-86, 13), (-88, 16), (-91, 18),
     (-94, 19), (-97, 21), (-97, 25), (-94, 29), (-90, 30),
     (-85, 30), (-81, 26), (-80, 31), (-76, 35), (-74, 39),
     (-71, 41), (-68, 44), (-65, 44), (-60, 46), (-56, 50),
     (-59, 54), (-63, 58), (-67, 58), (-71, 61), (-76, 62),
     (-82, 65), (-88, 66), (-93, 66), (-96, 69), (-105, 68),
     (-115, 69), (-125, 70), (-135, 69), (-145, 70), (-155, 71),
     (-163, 70), (-168, 66)],
    # Greenland
    [(-56, 60), (-50, 60), (-44, 60), (-40, 63), (-34, 66),
     (-28, 68), (-22, 70), (-20, 74), (-24, 77), (-30, 80),
     (-38, 80), (-48, 79), (-56, 77), (-58, 73), (-58, 68),
     (-56, 64)],
    # South America
    [(-78, 7), (-74, 10), (-70, 12), (-64, 11), (-61, 9),
     (-57, 6), (-53, 5), (-51, 2), (-50, 0), (-46, -2),
     (-41, -3), (-37, -6), (-35, -8), (-37, -12), (-39, -16),
     (-41, -21), (-46, -24), (-48, -27), (-52, -32), (-55, -35),
     (-58, -38), (-61, -40), (-64, -43), (-66, -47), (-68, -50),
     (-69, -53), (-71, -54), (-73, -50), (-73, -45), (-73, -40),
     (-72, -34), (-71, -29), (-70, -23), (-72, -18), (-76, -14),
     (-79, -9), (-81, -5), (-81, -1), (-79, 2), (-77, 5)],
    # Africa
    [(-17, 15), (-16, 19), (-15, 23), (-12, 27), (-9, 30),
     (-6, 33), (-2, 35), (2, 36), (7, 37), (10, 37),
     (12, 34), (15, 32), (19, 31), (24, 31), (28, 31),
     (32, 31), (34, 28), (36, 23), (38, 20), (39, 17),
     (41, 14), (44, 11), (48, 11), (51, 12), (51, 10),
     (47, 6), (43, 2), (41, -3), (40, -7), (39, -12),
     (37, -17), (35, -21), (33, -26), (29, -31), (25, -34),
     (20, -35), (17, -33), (15, -28), (13, -21), (12, -16),
     (13, -11), (12, -7), (10, -3), (9, 1), (9, 4),
     (5, 5), (0, 5), (-4, 5), (-8, 5), (-12, 7),
     (-15, 10), (-17, 13)],
    # Eurasia
    [(-10, 36), (-9, 38), (-9, 42), (-5, 43), (-2, 44),
     (-1, 46), (-4, 48), (-2, 49), (1, 51), (4, 53),
     (7, 55), (8, 57), (10, 58), (13, 56), (18, 56),
     (21, 55), (23, 57), (24, 59), (21, 60), (19, 61),
     (15, 62), (12, 63), (13, 65), (16, 68), (20, 70),
     (25, 71), (30, 70), (34, 68), (38, 68), (42, 68),
     (47, 68), (52, 69), (56, 69), (60, 69), (65, 69),
     (69, 71), (73, 72), (77, 72), (81, 73), (85, 74),
     (89, 75), (93, 76), (97, 76), (101, 77), (105, 77),
     (109, 75), (113, 73), (117, 73), (121, 73), (125, 72),
     (129, 71), (133, 71), (137, 71), (141, 72), (145, 72),
     (149, 71), (153, 70), (157, 69), (160, 69), (162, 66),
     (160, 62), (158, 57), (156, 52), (152, 56), (148, 59),
     (143, 59), (141, 54), (140, 49), (138, 46), (136, 43),
     (133, 42), (130, 42), (128, 38), (126, 36), (122, 38),
     (121, 35), (119, 32), (117, 28), (114, 23), (111, 21),
     (109, 19), (107, 15), (105, 10), (103, 8), (101, 6),
     (99, 8), (97, 11), (95, 15), (93, 20), (91, 22),
     (89, 22), (87, 21), (85, 20), (83, 18), (81, 15),
     (80, 13), (78, 9), (76, 9), (74, 13), (72, 18),
     (70, 21), (68, 23), (66, 25), (63, 25), (60, 25),
     (58, 26), (56, 27), (54, 26), (53, 25), (51, 26),
     (49, 29), (48, 30), (50, 29), (52, 27), (54, 24),
     (56, 25), (58, 22), (58, 19), (56, 17), (53, 16),
     (50, 15), (47, 14), (44, 13), (42, 15), (40, 19),
     (39, 22), (37, 25), (35, 28), (34, 30), (34, 32),
     (33, 35), (31, 36), (29, 36), (27, 37), (25, 38),
     (23, 37), (21, 38), (19, 40), (16, 40), (13, 42),
     (11, 43), (8, 44), (6, 44), (3, 43), (1, 41),
     (-1, 38), (-4, 37), (-7, 36), (-9, 37), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 52), (-5, 55), (-4, 57), (-2, 58),
     (-1, 57), (0, 54), (1, 52), (1, 51), (-2, 50)],
    # Ireland
    [(-10, 52), (-8, 51), (-6, 52), (-6, 54), (-8, 55), (-10, 54)],
    # Iceland
    [(-22, 64), (-18, 63), (-15, 64), (-14, 66), (-18, 66),
     (-22, 65), (-24, 65)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35),
     (140, 36), (141, 38), (141, 41), (143, 42), (145, 44),
     (143, 45), (141, 44), (140, 41), (139, 38), (137, 36),
     (134, 34), (132, 33)],
    # Sumatra
    [(95, 5), (97, 4), (99, 1), (101, -1), (103, -3),
     (105, -4), (106, -6), (105, -6), (102, -4), (100, -1),
     (97, 2), (95, 5)],
    # Borneo
    [(109, 1), (111, 2), (113, 4), (116, 6), (118, 5),
     (119, 2), (118, -1), (117, -3), (115, -4), (112, -3),
     (110, -1)],
    # Java
    [(105, -6), (108, -7), (111, -7), (114, -8), (114, -9),
     (110, -8), (106, -7)],
    # Sulawesi
    [(119, 0), (121, 1), (123, 1), (121, -1), (120, -3),
     (119, -5), (120, -6), (119, -3)],
    # New Guinea
    [(131, -1), (134, -2), (137, -3), (140, -4), (143, -5),
     (146, -6), (148, -8), (147, -9), (144, -8), (141, -8),
     (138, -7), (135, -4), (132, -2)],
    # Australia
    [(113, -22), (114, -28), (115, -32), (117, -35), (121, -34),
     (125, -33), (129, -32), (132, -32), (135, -35), (138, -35),
     (140, -38), (144, -38), (147, -39), (150, -37), (153, -32),
     (153, -27), (151, -24), (148, -20), (145, -17), (142, -14),
     (142, -11), (141, -13), (140, -17), (137, -16), (136, -15),
     (135, -12), (133, -11), (131, -12), (129, -14), (126, -14),
     (123, -16), (120, -19), (116, -20), (114, -22)],
    # Tasmania
    [(145, -41), (147, -41), (148, -42), (147, -43), (146, -43),
     (145, -42)],
    # Madagascar
    [(44, -16), (46, -15), (49, -15), (50, -17), (49, -21),
     (47, -24), (45, -25), (44, -22), (43, -19)],
    # New Zealand
    [(167, -45), (169, -43), (171, -41), (173, -40), (175, -38),
     (177, -38), (176, -40), (174, -41), (172, -43), (169, -46),
     (167, -46)],
    # Sri Lanka
    [(80, 6), (81, 7), (81, 9), (80, 9), (79, 7)],
    # Taiwan
    [(120, 22), (121, 23), (121, 25), (120, 25)],
    # Cuba
    [(-85, 22), (-82, 23), (-79, 22), (-76, 21), (-74, 20),
     (-77, 21), (-80, 22), (-83, 22)],
    # Haiti
    [(-74, 20), (-72, 19), (-71, 19), (-73, 19)],
    # Philippines
    [(120, 18), (122, 18), (122, 16), (122, 14), (121, 13),
     (122, 11), (124, 10), (126, 8), (126, 6), (124, 7),
     (122, 8), (121, 11), (120, 14), (120, 16)],
]


# ------------------------------------------------------------------ sections
def draw_header(draw, img):
    draw.rectangle([0, 0, 1024, 76], fill=NAVY)
    draw.rectangle([24, 16, 68, 60], fill=RED)
    badge = font(SANS_BOLD, 22)
    draw.text((46, 38), "0x", font=badge, fill=WHITE, anchor="mm")
    title = font(SERIF_BOLD, 46)
    draw.text((80, 8), "THE WORLD TODAY", font=title, fill=WHITE)
    sub = font(SANS, 15)
    draw.text(
        (80, 60),
        "Friday, 4 December 2026  \u2022  43 stories from every region"
        "  \u2022  One image",
        font=sub, fill=GREY_LIGHT,
    )
    draw.rounded_rectangle([904, 24, 1000, 54], radius=15, fill=RED)
    live = font(SANS_BOLD, 15)
    draw.text((952, 39), "\u25cf LIVE", font=live, fill=WHITE, anchor="mm")


def draw_ticker(draw):
    draw.rectangle([0, 76, 1024, 100], fill=RED)
    label = font(SANS_BOLD, 16)
    draw.text((24, 88), "BREAKING", font=label, fill=WHITE, anchor="lm")
    items = font(SANS_BOLD, 15)
    draw.text(
        (140, 88),
        "BITCOIN CRASHES BELOW $53,000  \u2022  KYIV MALL HIT, 4 DEAD"
        "  \u2022  TANKER MINED IN HORMUZ",
        font=items, fill=WHITE, anchor="lm",
    )


def draw_top_cards(img, draw):
    card_w = 320
    card_x = [24, 356, 688]
    top = 108
    photo_h = 120
    for story, x in zip(TOP_STORIES, card_x):
        draw.rectangle(
            [x, top, x + card_w, 356], fill=CARD, outline=BORDER, width=1
        )
        photo = crop_photo(
            os.path.join(HERE, "photos", story["photo"]),
            card_w, photo_h, focus_y=story["focus_y"],
        )
        img.paste(photo, (x, top))
        draw.rectangle([x, top, x + 28, top + 28], fill=RED)
        num = font(SANS_BOLD, 16)
        draw.text((x + 14, top + 14), story["num"], font=num,
                  fill=WHITE, anchor="mm")
        draw.rectangle([x, top + photo_h, x + card_w, top + photo_h + 3],
                       fill=RED)
        kicker = font(SANS_BOLD, 13)
        draw.text((x + 12, top + photo_h + 9), story["kicker"],
                  font=kicker, fill=RED)
        title_fnt = font(SERIF_BOLD, 19)
        lines = wrap(draw, story["title"], title_fnt, card_w - 24)
        y = top + photo_h + 30
        for line in lines:
            draw.text((x + 12, y), line, font=title_fnt, fill=INK)
            y += 23
        deck_fnt = font(SANS, 12)
        deck_lines = wrap(draw, story["deck"], deck_fnt, card_w - 24)
        y = 324
        for line in deck_lines[:2]:
            draw.text((x + 12, y), line, font=deck_fnt, fill=GREY)
            y += 15


def draw_mid_cards(draw):
    card_w = 476
    card_x = [24, 524]
    top = 364
    for story, x in zip(MID_STORIES, card_x):
        draw.rectangle(
            [x, top, x + card_w, 452], fill=CARD, outline=BORDER, width=1
        )
        draw.rectangle([x, top, x + 5, 452], fill=NAVY)
        head = font(SANS_BOLD, 13)
        draw.text(
            (x + 16, top + 10),
            story["num"] + "  \u2022  " + story["place"],
            font=head, fill=RED,
        )
        title_fnt = fit_font(draw, story["title"], SERIF_BOLD, 20,
                             card_w - 32, min_size=16)
        draw.text((x + 16, top + 30), story["title"],
                  font=title_fnt, fill=INK)
        deck_fnt = font(SANS, 12)
        lines = wrap(draw, story["deck"], deck_fnt, card_w - 32)
        y = top + 58
        for line in lines[:2]:
            draw.text((x + 16, y), line, font=deck_fnt, fill=GREY)
            y += 15


def lon_lat_to_xy(lon, lat, map_x, map_y, map_w, map_h):
    px = map_x + (lon + 180.0) / 360.0 * map_w
    py = map_y + (85.0 - lat) / 145.0 * map_h
    return (px, py)


def draw_map(draw):
    draw.rectangle([24, 460, 1000, 660], fill=CARD, outline=BORDER, width=1)
    head = font(SANS_BOLD, 14)
    draw.text((40, 470), "THE WORLD IN ONE MAP \u2014 10 PLACES",
              font=head, fill=NAVY)
    map_x, map_y, map_w, map_h = 40, 490, 620, 160
    draw.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=OCEAN)
    for lon in range(-150, 181, 30):
        gx, _ = lon_lat_to_xy(lon, 85, map_x, map_y, map_w, map_h)
        draw.line([(gx, map_y), (gx, map_y + map_h)], fill=GRID, width=1)
    for lat in range(-60, 86, 30):
        _, gy = lon_lat_to_xy(-180, lat, map_x, map_y, map_w, map_h)
        draw.line([(map_x, gy), (map_x + map_w, gy)], fill=GRID, width=1)
    for poly in CONTINENTS:
        pts = [lon_lat_to_xy(lon, lat, map_x, map_y, map_w, map_h)
               for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pin_num = font(SANS_BOLD, 12)
    for num, lon, lat, _label in MAP_PINS:
        px, py = lon_lat_to_xy(lon, lat, map_x, map_y, map_w, map_h)
        draw.ellipse([px - 10, py - 10, px + 10, py + 10],
                     fill=RED, outline=WHITE, width=2)
        draw.text((px, py), str(num), font=pin_num, fill=WHITE, anchor="mm")
    legend_x = 680
    legend_num = font(SANS_BOLD, 11)
    legend_txt = font(SANS, 13)
    y = 490
    for num, _lon, _lat, label in MAP_PINS:
        draw.ellipse([legend_x, y, legend_x + 16, y + 16],
                     fill=RED, outline=WHITE, width=1)
        draw.text((legend_x + 8, y + 8), str(num), font=legend_num,
                  fill=WHITE, anchor="mm")
        draw.text((legend_x + 24, y + 1), label, font=legend_txt, fill=INK)
        y += 15
    note = font(SANS, 11)
    draw.text((legend_x, y + 2), "Pins sit on the story's place.",
              font=note, fill=GREY)
    draw.text((legend_x, y + 16), "Map: stylised equirectangular.",
              font=note, fill=GREY)


def draw_numbers_and_date(draw):
    draw.rectangle([24, 668, 500, 776], fill=CARD, outline=BORDER, width=1)
    draw.rectangle([524, 668, 1000, 776], fill=CARD, outline=BORDER, width=1)
    head = font(SANS_BOLD, 14)
    draw.text((40, 678), "THE DAY IN NUMBERS", font=head, fill=RED)
    draw.text((540, 678), "DATE CHECK", font=head, fill=RED)
    big = font(SANS_BOLD, 19)
    small = font(SANS, 11)
    col_x = [40, 188, 336]
    for row in range(2):
        for col in range(3):
            idx = row * 3 + col
            value, label = DAY_NUMBERS[idx]
            x = col_x[col]
            y = 702 + row * 36
            draw.text((x, y), value, font=big, fill=NAVY)
            label_lines = wrap(draw, label, small, 148)
            ly = y + 22
            for line in label_lines:
                draw.text((x, ly), line, font=small, fill=GREY)
                ly += 13
    body = font(SANS, 12)
    lines = wrap(draw, DATE_CHECK, body, 448)
    y = 702
    for line in lines:
        draw.text((540, y), line, font=body, fill=INK)
        y += 15


def draw_rest(draw):
    draw.rectangle([24, 784, 1000, 787], fill=RED)
    head = font(SANS_BOLD, 14)
    draw.text((24, 794), "THE REST OF THE DAY \u2014 38 MORE STORIES",
              font=head, fill=NAVY)
    col_x = [24, 356, 688]
    col_w = 312
    y0 = 818
    row_h = 12
    for col in range(3):
        chunk = REST_STORIES[col * 13:(col + 1) * 13]
        y = y0
        for offset, text in enumerate(chunk):
            num = col * 13 + offset + 6
            line = "%d. %s" % (num, text)
            fnt = fit_font(draw, line, SANS, 12, col_w)
            draw.text((col_x[col], y), line, font=fnt, fill=INK)
            y += row_h
    # row height 12 fits 13 rows into 156 px (818..974)


def draw_footer(draw):
    draw.rectangle([0, 976, 1024, 1024], fill=NAVY)
    draw.rounded_rectangle([24, 984, 98, 1008], radius=11, fill=RED)
    live = font(SANS_BOLD, 12)
    draw.text((61, 996), "\u25cf LIVE", font=live, fill=WHITE, anchor="mm")
    items = fit_font(
        draw,
        "BITCOIN CRASHES BELOW $53,000  \u2022  KYIV MALL HIT, 4 DEAD"
        "  \u2022  TANKER MINED IN HORMUZ  \u2022  HUANG GRILLED",
        SANS_BOLD, 14, 900, min_size=10,
    )
    draw.text(
        (112, 996),
        "BITCOIN CRASHES BELOW $53,000  \u2022  KYIV MALL HIT, 4 DEAD"
        "  \u2022  TANKER MINED IN HORMUZ  \u2022  HUANG GRILLED",
        font=items, fill=WHITE, anchor="lm",
    )
    credit = font(SANS, 10)
    draw.text(
        (512, 1016),
        "Built by @drac-ximer for make.fun bounty news-image-20261204"
        "  \u2022  Photos: Wikimedia Commons (free licence)"
        "  \u2022  43 stories",
        font=credit, fill=GREY_LIGHT, anchor="mm",
    )


def build():
    img = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(img)
    draw_header(draw, img)
    draw_ticker(draw)
    draw_top_cards(img, draw)
    draw_mid_cards(draw)
    draw_map(draw)
    draw_numbers_and_date(draw)
    draw_rest(draw)
    draw_footer(draw)
    return img


def main():
    out_path = os.path.join(HERE, "entry.png")
    img = build()
    img.save(out_path, format="PNG")
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
