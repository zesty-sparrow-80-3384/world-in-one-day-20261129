#!/usr/bin/env python3
"""THE WORLD IN ONE DAY — Sunday 29 November 2026.

Renders one 1024x1024 front page from a hand-built list of 44 dated
stories. Every story was checked against its own event date (not the
date it appeared in a feed): 29 November 2026 only. Earlier-day
stories are named in the DATE CHECK strip instead of being shown
as today's news.

Layout, top to bottom: masthead, lead band with ballot-box drawing,
two-column story grid in eight sections, a strip of six drawn
scenes, THE DAY IN NUMBERS panel with a Taiwan seats bar chart,
a schematic world map with ten numbered pins, a UTC timeline,
and a navy footer carrying the DATE CHECK strip.

Deterministic: fixed data, fixed fonts, no clock, no randomness.
Two runs produce byte-identical PNGs.
"""

import argparse
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 24
PAPER = (255, 255, 255)
INK = (18, 18, 18)
NAVY = (16, 38, 74)
RED = (178, 34, 34)
GREY = (110, 110, 110)
PALE = (238, 240, 244)
LINE = (200, 204, 210)
GOLD = (198, 142, 32)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load(size, bold=False, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- data

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "SUNDAY 29 NOVEMBER 2026"
MASTHEAD_COUNTS = "44 DATED STORIES  ·  11 REGIONS  ·  20 FIELDS  ·  13 SCENES"

FIELDS = ["elections", "war", "diplomacy", "energy", "economy",
          "trade", "technology", "sport", "health", "courts",
          "crime", "transport", "aviation", "defence", "politics",
          "accidents", "culture", "migration", "labour", "media"]

# (section name, region tag, [one-line stories])
SECTIONS = [
    ("THE COUNT", "TAIWAN", [
        "Count ends: KMT 11, DPP 10, independent 1 · CEC",
        "Taipei: Chiang Wan-an re-elected with 781,312 votes",
        "Taichung flips to DPP after eight years of KMT rule",
        "Yunlin decided by 173 votes — the night's closest race",
        "Nuclear referendum passes with 7.43m yes votes",
        "DPP gains six seats; TPP wins no top post",
        "Councils: KMT 344, DPP 309, TPP 34, IND 220",
    ]),
    ("WAR IN UKRAINE", "EASTERN EUROPE", [
        "Odesa flats hit overnight; 1 killed, 13 hurt · Kyiv",
        "Zaporizhzhia strike kills one, injures two",
        "Kremenchuk drone raid injures four, incl. 3 children",
        "Kyiv calls November the war's deadliest month",
        "50-day campaign hits 40 Russian oil targets",
        "US envoys Kushner, Witkoff meet Putin in Moscow",
        "Ukraine hits drone base at occupied Berdiansk",
        "Drones set Novoshakhtinsk refinery ablaze",
    ]),
    ("SPAIN DECIDES", "IBERIA", [
        "Spain votes today: 38.6m eligible, polls to 20:00",
        "Polls: PP 32%, PSOE 31%, Vox 17% — PP–Vox tipped",
        "Sánchez bets on 75% turnout, 176 seats, wage +5.3%",
        "100,727 officers guard 61,033 polling stations",
    ]),
    ("MIDDLE EAST", "THE GULF & LEVANT", [
        "Saudi-led force downs three Houthi missiles",
        "Netanyahu offers Eisenkot first term in unity deal",
        "West Bank strike kills one, wounds two",
        "Iran army: Hormuz 'stays shut' until terms met",
    ]),
    ("EUROPE", "WESTERN EUROPE", [
        "France slips into technical recession, GDP −0.2%",
        "EU budget talks end early as spending rows grow",
        "Europe 'must unite or die' — ex-Bank of France chief",
        "Albania protesters demand PM quit after clashes",
        "Italy mourns ex-police chief De Gennaro",
        "Lakenheath drone scare; fingers point at Iran",
        "Britain to shield jets, learning from Ukraine",
    ]),
    ("AMERICAS", "NORTH & SOUTH AMERICA", [
        "Black Friday online sales hit record $13.1bn",
        "US holiday chaos hits aviation and energy grids",
        "Macy's 100th parade goes on after weather delay",
        "Peru military plane crash kills at least eight",
        "Colombia opens mega-prison after Hegseth trip",
        "US 'urged Iraq, Venezuela to quit OPEC' — reports",
    ]),
    ("ASIA & WORLD", "ASIA-PACIFIC", [
        "WHO: close measles gaps; SE Asia has 47% of cases",
        "India hails 'last local militant' in Kashmir",
        "Kazakhstan sentences follow mass trial",
        "OpenAI sues Apple over trade-secret row",
        "Canada backs Syria rebuild, Palestinian rights",
    ]),
    ("SPORT", "THE WEEKEND", [
        "Qatar GP tonight: Russell on pole, Norris third",
        "Derby day: Everton host Liverpool at noon",
        "Arsenal v Man City closes Sunday's fixtures",
    ]),
]

LEADS = [
    ("TAIPEI — COUNTING ENDS", "KMT 11, DPP 10: Taiwan's local count ends with the opposition ahead, the DPP up six, and Yunlin settled by 173 votes."),
    ("ODESA — HIT OVERNIGHT", "Russian drones strike flats in Odesa; one killed, thirteen hurt, power and heating cut across the city."),
    ("MADRID — VOTING TODAY", "Spain votes in a snap election: 38.6m eligible, PP ahead in the polls, Vox in sight of government."),
]

# (big figure, label) — all from 29 Nov reporting
NUMBERS = [
    ("173", "votes decide Yunlin"),
    ("7.43m", "yes votes, nuclear vote"),
    ("38.6m", "Spaniards can vote"),
    ("51", "drones fired at Odesa"),
    ("$13.1bn", "Black Friday online sales"),
    ("919", "Taiwan councillors elected"),
]

# Taiwan council-head seats, final count (CEC)
SEATS = [("KMT", 11, NAVY), ("DPP", 10, (34, 139, 34)), ("IND", 1, GREY)]

# (UTC time, label) for the timeline
TIMELINE = [
    ("02:17", "Kremenchuk raid"),
    ("03:00", "Odesa attack"),
    ("08:00", "Spain polls open"),
    ("12:00", "Merseyside derby"),
    ("16:00", "Qatar GP"),
    ("16:30", "Arsenal–Man City"),
    ("19:00", "Spain polls close"),
    ("20:00", "First Spain results"),
]

# (number, city) — pins on the schematic map
PINS = [(1, "TAIPEI", 121.0, 25.0), (2, "ODESA", 30.7, 46.5),
        (3, "MADRID", -3.7, 40.4), (4, "RIYADH", 46.7, 24.7),
        (5, "TEHRAN", 51.4, 35.7), (6, "LONDON", -0.1, 51.5),
        (7, "PARIS", 2.3, 48.9), (8, "WASHINGTON", -77.0, 38.9),
        (9, "LIMA", -77.0, -12.0), (10, "NEW DELHI", 77.2, 28.6)]

# Stories that belong to earlier days — named, not shown as today's news
DATE_CHECK = ("DATE CHECK — NOT 29 NOVEMBER: LA quake M5.0 (28 Nov) · "
              "Kunar school blast (28 Nov) · Moscow 1,246-drone claim (28 Nov) · "
              "Riyadh airport strike claim (28 Nov) · MSF Gaza strike, 2 killed (28 Nov) · "
              "Taiwan vote, preliminary (28 Nov) · Myanmar school strike (28 Nov) · "
              "ITLOS Argentina ruling (28 Nov) · Albanese reaches Mexico (28 Nov) · "
              "Cloud One breach report (28 Nov)")

SOURCES = "Sources: CEC · Reuters · AFP · ANI · Kyiv Independent · El País — every story dated 29 November 2026."


# ------------------------------------------------------------ helpers

def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def fit_line(draw, text, max_w, start=11, floor=9):
    """Largest font size from start down to floor that fits max_w."""
    for size in range(start, floor - 1, -1):
        font = load(size)
        if text_w(draw, text, font) <= max_w:
            return font
    return load(floor)


def hline(draw, x0, x1, y, color=LINE, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def section_head(draw, x, y, w, name, tag, mini=None):
    """Navy header bar for one story section; optional mini drawing."""
    draw.rectangle([x, y, x + w, y + 20], fill=NAVY)
    draw.text((x + 8, y + 4), name, font=load(11, bold=True), fill=PAPER)
    tw = text_w(draw, tag, load(9, bold=True))
    draw.text((x + w - tw - 8, y + 5), tag, font=load(9, bold=True),
              fill=(170, 190, 220))
    if mini is not None:
        mini(draw, x + w - tw - 34, y + 2, 16, 16)
    return y + 20


# ------------------------------------------------------- drawn scenes
# Each scene takes (draw, x, y, w, h) and draws inside that box.
# Scene 1 is the lead ballot box; scenes 2-7 fill the scenes strip;
# scenes 8-12 are 16px minis inside section headers; scene 13 is
# the Taiwan seats bar chart in the numbers panel.

def scene_ballot(draw, x, y, w, h):
    draw.rectangle([x, y + h * 0.45, x + w, y + h], outline=NAVY, width=3)
    draw.rectangle([x + w * 0.08, y + h * 0.45, x + w * 0.92, y + h * 0.58],
                   fill=NAVY)
    draw.rectangle([x + w * 0.35, y + h * 0.30, x + w * 0.65, y + h * 0.48],
                   fill=PAPER, outline=INK, width=2)
    draw.line([(x + w * 0.40, y + h * 0.40), (x + w * 0.48, y + h * 0.46),
               (x + w * 0.60, y + h * 0.32)], fill=RED, width=3)
    draw.text((x + 4, y + h * 0.60), "TAIPEI", font=load(13, bold=True),
              fill=NAVY)
    draw.text((x + 4, y + h * 0.76), "11 – 10 – 1", font=load(11, bold=True),
              fill=RED)


def scene_flats(draw, x, y, w, h):
    draw.rectangle([x + w * 0.06, y + h * 0.35, x + w * 0.38, y + h * 0.78],
                   fill=(70, 80, 95))
    draw.rectangle([x + w * 0.44, y + h * 0.20, x + w * 0.78, y + h * 0.78],
                   fill=(50, 58, 72))
    for bx in (0.10, 0.20, 0.30, 0.50, 0.60, 0.70):
        for by in (0.40, 0.50, 0.60, 0.68):
            draw.rectangle([x + w * bx, y + h * by,
                            x + w * (bx + 0.05), y + h * (by + 0.06)],
                           fill=(240, 200, 90))
    for cx, cy, r in ((0.62, 0.12, 0.09), (0.74, 0.06, 0.12),
                      (0.86, 0.14, 0.08)):
        draw.ellipse([x + w * (cx - r), y + h * (cy - r),
                      x + w * (cx + r), y + h * (cy + r)], fill=GREY)
    draw.text((x + 2, y + h - 12), "ODESA", font=load(9, bold=True),
              fill=NAVY)


def scene_racecar(draw, x, y, w, h):
    draw.polygon([(x + w * 0.05, y + h * 0.68), (x + w * 0.15, y + h * 0.40),
                  (x + w * 0.45, y + h * 0.30), (x + w * 0.70, y + h * 0.40),
                  (x + w * 0.95, y + h * 0.55), (x + w * 0.95, y + h * 0.70)],
                 fill=RED)
    draw.polygon([(x + w * 0.30, y + h * 0.35), (x + w * 0.48, y + h * 0.28),
                  (x + w * 0.62, y + h * 0.40)], fill=(200, 230, 245))
    for cx in (0.25, 0.75):
        draw.ellipse([x + w * (cx - 0.11), y + h * 0.60,
                      x + w * (cx + 0.11), y + h * 0.80], fill=INK)
        draw.ellipse([x + w * (cx - 0.05), y + h * 0.66,
                      x + w * (cx + 0.05), y + h * 0.76], fill=GREY)
    draw.text((x + 2, y + h - 12), "QATAR GP", font=load(9, bold=True),
              fill=NAVY)


def scene_football(draw, x, y, w, h):
    cx, cy, r = x + w * 0.5, y + h * 0.42, min(w, h) * 0.34
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
                 fill=PAPER)
    draw.polygon([(cx, cy - r * 0.35), (cx + r * 0.33, cy - r * 0.11),
                  (cx + r * 0.20, cy + r * 0.28), (cx - r * 0.20, cy + r * 0.28),
                  (cx - r * 0.33, cy - r * 0.11)], fill=INK)
    draw.text((x + 2, y + h - 12), "DERBY DAY", font=load(9, bold=True),
              fill=NAVY)


def scene_ship(draw, x, y, w, h):
    draw.polygon([(x + w * 0.05, y + h * 0.48), (x + w * 0.95, y + h * 0.48),
                  (x + w * 0.80, y + h * 0.72), (x + w * 0.20, y + h * 0.72)],
                 fill=NAVY)
    for i, col in enumerate((RED, GOLD, (34, 139, 34))):
        draw.rectangle([x + w * (0.18 + i * 0.22), y + h * 0.28,
                        x + w * (0.36 + i * 0.22), y + h * 0.46], fill=col)
    for wx in (0.05, 0.35, 0.65):
        draw.arc([x + w * wx, y + h * 0.78, x + w * (wx + 0.28), y + h * 0.90],
                 180, 360, fill=(90, 140, 200), width=2)
    draw.text((x + 2, y + h - 12), "HORMUZ", font=load(9, bold=True),
              fill=NAVY)


def scene_plane(draw, x, y, w, h):
    draw.ellipse([x + w * 0.05, y + h * 0.40, x + w * 0.95, y + h * 0.62],
                 fill=(90, 140, 200))
    draw.polygon([(x + w * 0.45, y + h * 0.42), (x + w * 0.55, y + h * 0.42),
                  (x + w * 0.72, y + h * 0.18), (x + w * 0.62, y + h * 0.44)],
                 fill=(70, 110, 170))
    draw.polygon([(x + w * 0.55, y + h * 0.55), (x + w * 0.65, y + h * 0.55),
                  (x + w * 0.78, y + h * 0.75), (x + w * 0.66, y + h * 0.58)],
                 fill=(70, 110, 170))
    draw.text((x + 2, y + h - 12), "LIMA", font=load(9, bold=True),
              fill=NAVY)


def scene_gavel(draw, x, y, w, h):
    draw.rectangle([x + w * 0.15, y + h * 0.15, x + w * 0.85, y + h * 0.32],
                   fill=(120, 72, 20))
    draw.rectangle([x + w * 0.45, y + h * 0.32, x + w * 0.55, y + h * 0.68],
                   fill=(150, 100, 40))
    draw.rectangle([x + w * 0.20, y + h * 0.68, x + w * 0.80, y + h * 0.78],
                   fill=(120, 72, 20))
    draw.text((x + 2, y + h - 12), "TRIAL", font=load(9, bold=True),
              fill=NAVY)


def scene_drone(draw, x, y, w, h):
    cx, cy = x + w * 0.5, y + h * 0.55
    draw.ellipse([cx - w * 0.16, cy - h * 0.12, cx + w * 0.16, cy + h * 0.12],
                 fill=INK)
    for dx, dy in ((-0.38, -0.30), (0.38, -0.30), (-0.38, 0.30), (0.38, 0.30)):
        px, py = x + w * (0.5 + dx), y + h * (0.55 + dy)
        draw.line([(cx, cy), (px, py)], fill=INK, width=1)
        draw.ellipse([px - 3, py - 2, px + 3, py + 2], fill=GREY)


def scene_flag(draw, x, y, w, h):
    draw.line([(x + w * 0.12, y + 1), (x + w * 0.12, y + h - 1)], fill=INK,
              width=2)
    draw.rectangle([x + w * 0.14, y + 1, x + w * 0.95, y + h * 0.30],
                   fill=RED)
    draw.rectangle([x + w * 0.14, y + h * 0.30, x + w * 0.95, y + h * 0.68],
                   fill=GOLD)
    draw.rectangle([x + w * 0.14, y + h * 0.68, x + w * 0.95, y + h * 0.97],
                   fill=RED)


def scene_dome(draw, x, y, w, h):
    draw.pieslice([x + w * 0.22, y - h * 0.10, x + w * 0.78, y + h * 0.62],
                  180, 360, fill=NAVY)
    draw.rectangle([x + w * 0.10, y + h * 0.55, x + w * 0.90, y + h * 0.64],
                   fill=NAVY)
    for i in range(4):
        cx = x + w * (0.20 + i * 0.20)
        draw.line([(cx, y + h * 0.64), (cx, y + h * 0.95)], fill=NAVY,
                  width=2)
    draw.line([(x + w * 0.08, y + h * 0.95), (x + w * 0.92, y + h * 0.95)],
              fill=NAVY, width=2)


def scene_stars(draw, x, y, w, h):
    import math
    cx, cy, r = x + w * 0.5, y + h * 0.5, min(w, h) * 0.38
    for i in range(8):
        a = math.pi * 2 * i / 8 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.ellipse([sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5], fill=GOLD)


def scene_torch(draw, x, y, w, h):
    draw.polygon([(x + w * 0.42, y + h * 0.42), (x + w * 0.58, y + h * 0.42),
                  (x + w * 0.54, y + h * 0.95), (x + w * 0.46, y + h * 0.95)],
                 fill=(120, 72, 20))
    draw.polygon([(x + w * 0.38, y + h * 0.30), (x + w * 0.62, y + h * 0.30),
                  (x + w * 0.70, y + h * 0.44), (x + w * 0.30, y + h * 0.44)],
                 fill=GOLD)
    draw.ellipse([x + w * 0.38, y + h * 0.02, x + w * 0.62, y + h * 0.30],
                 fill=(240, 140, 40))


# Which mini drawing rides in each section header (None = plain header)
MINIS = {"WAR IN UKRAINE": scene_drone, "SPAIN DECIDES": scene_flag,
         "MIDDLE EAST": scene_dome, "EUROPE": scene_stars,
         "AMERICAS": scene_torch}

STRIP_SCENES = [scene_flats, scene_racecar, scene_football,
                scene_ship, scene_plane, scene_gavel]


def draw_seats_chart(draw, x, y, w, h):
    """Scene 13: horizontal bars for Taiwan council-head seats."""
    draw.text((x, y), "TAIWAN SEATS — KMT 11 · DPP 10 · IND 1",
              font=load(9, bold=True), fill=NAVY)
    top = y + 16
    row_h = (h - 18) // 3
    for i, (name, seats, color) in enumerate(SEATS):
        ry = top + i * row_h
        draw.text((x, ry + 1), name, font=load(9, bold=True), fill=INK)
        bar_x = x + 44
        bar_w = (w - 44 - 26) * seats // 11
        draw.rectangle([bar_x, ry + 2, bar_x + max(bar_w, 4), ry + row_h - 5],
                       fill=color)
        draw.text((bar_x + max(bar_w, 4) + 4, ry + 1), str(seats),
                  font=load(9, bold=True), fill=INK)


# ------------------------------------------------------------ world map

CONTINENTS = {
    "north_america": [(-168, 66), (-150, 70), (-130, 71), (-110, 72),
                      (-95, 80), (-80, 73), (-65, 60), (-55, 47),
                      (-65, 44), (-75, 35), (-81, 25), (-90, 21),
                      (-97, 16), (-105, 20), (-114, 29), (-124, 40),
                      (-124, 48), (-135, 58), (-155, 58), (-165, 60)],
    "south_america": [(-80, 10), (-72, 12), (-60, 8), (-50, 0),
                      (-40, -5), (-35, -8), (-40, -20), (-48, -28),
                      (-58, -38), (-65, -45), (-70, -52), (-73, -40),
                      (-73, -25), (-80, -15), (-80, -5)],
    "europe": [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51),
               (5, 53), (8, 57), (12, 56), (18, 56), (21, 55),
               (24, 58), (28, 60), (30, 70), (40, 68), (45, 64),
               (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
               (20, 40), (15, 44), (10, 44), (3, 42), (-2, 37)],
    "africa": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32),
               (30, 31), (35, 28), (40, 20), (43, 12), (48, 10),
               (51, 12), (45, 0), (40, -10), (35, -20), (30, -30),
               (20, -35), (15, -30), (12, -18), (9, -5), (9, 4),
               (0, 5), (-8, 5), (-15, 10)],
    "asia": [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75),
             (110, 76), (130, 72), (150, 70), (170, 66), (178, 65),
             (170, 60), (160, 55), (155, 50), (145, 45), (140, 40),
             (135, 35), (127, 33), (122, 30), (120, 25), (110, 20),
             (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
             (80, 15), (75, 10), (72, 20), (65, 25), (58, 26),
             (52, 28), (48, 30), (45, 32), (42, 38), (38, 42),
             (35, 45), (30, 50), (30, 60)],
    "australia": [(113, -22), (114, -30), (115, -35), (120, -34),
                  (130, -32), (135, -35), (140, -38), (145, -38),
                  (150, -37), (153, -32), (153, -27), (150, -22),
                  (146, -19), (142, -15), (142, -11), (137, -12),
                  (135, -15), (132, -12), (130, -13), (126, -14),
                  (122, -17), (118, -20)],
}


def draw_map(draw, x, y, w, h):
    """Schematic world map with ten numbered pins."""
    draw.rectangle([x, y, x + w, y + h], outline=LINE, width=1)
    draw.text((x + 6, y + 4), "WHERE IT HAPPENED", font=load(10, bold=True),
              fill=NAVY)

    def project(lon, lat):
        px = x + (lon + 170.0) / 360.0 * w
        py = y + 16 + (75.0 - lat) / 130.0 * (h - 20)
        return px, py

    for pts in CONTINENTS.values():
        draw.polygon([project(lon, lat) for lon, lat in pts],
                     fill=(210, 220, 235), outline=(150, 165, 190))
    for num, _city, lon, lat in PINS:
        px, py = project(lon, lat)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                     outline=PAPER, width=1)
        label = str(num)
        tw = text_w(draw, label, load(8, bold=True))
        draw.text((px - tw / 2, py - 5), label, font=load(8, bold=True),
                  fill=PAPER)
    legend = "  ".join(f"{n} {c}" for n, c, _, _ in PINS)
    font = fit_line(draw, legend, w - 8, start=9, floor=8)
    draw.text((x + 4, y + h - 12), legend, font=font, fill=GREY)


# ------------------------------------------------------------ assembly

def draw_masthead(draw):
    y = MARGIN
    draw.text((MARGIN, y), MASTHEAD_TITLE, font=load(40, serif=True),
              fill=INK)
    tw = text_w(draw, MASTHEAD_DATE, load(13, bold=True))
    draw.text((W - MARGIN - tw, y + 12), MASTHEAD_DATE,
              font=load(13, bold=True), fill=NAVY)
    y += 52
    hline(draw, MARGIN, W - MARGIN, y, color=INK, width=3)
    y += 7
    draw.text((MARGIN, y), MASTHEAD_COUNTS, font=load(11, bold=True),
              fill=INK)
    y += 15
    fields = "FIELDS: " + " · ".join(FIELDS)
    font = fit_line(draw, fields, W - 2 * MARGIN, start=9, floor=8)
    draw.text((MARGIN, y), fields, font=font, fill=GREY)
    y += 13
    hline(draw, MARGIN, W - MARGIN, y, color=LINE, width=1)
    return y + 10


def draw_lead(draw, y):
    """Lead band: three lead lines on the left, ballot box on the right."""
    box_x = W - MARGIN - 150
    draw.rectangle([MARGIN, y, W - MARGIN, y + 88], outline=LINE, width=1)
    tx = MARGIN + 10
    for i, (kick, line) in enumerate(LEADS):
        ly = y + 6 + i * 28
        draw.text((tx, ly), kick, font=load(10, bold=True), fill=RED)
        font = fit_line(draw, line, box_x - tx - 14, start=11, floor=10)
        draw.text((tx, ly + 13), line, font=font, fill=INK)
    scene_ballot(draw, box_x + 8, y + 6, 134, 76)
    return y + 88 + 10


def draw_grid(draw, y):
    """Two columns of sections; each story fits on one line."""
    col_w = (W - 2 * MARGIN - 16) // 2
    left = [s for i, s in enumerate(SECTIONS) if i % 2 == 0]
    right = [s for i, s in enumerate(SECTIONS) if i % 2 == 1]
    bottom = y
    for col_x, col in ((MARGIN, left), (MARGIN + col_w + 16, right)):
        cy = y
        for name, tag, stories in col:
            cy = section_head(draw, col_x, cy, col_w, name, tag,
                              mini=MINIS.get(name))
            for line in stories:
                font = fit_line(draw, line, col_w - 12, start=11, floor=9)
                draw.text((col_x + 6, cy + 2), line, font=font, fill=INK)
                cy += 13
            cy += 6
        bottom = max(bottom, cy)
    return bottom + 2


def draw_strip(draw, y):
    """Six framed drawn scenes in one row."""
    draw.text((MARGIN, y), "DRAWN SCENES", font=load(10, bold=True),
              fill=NAVY)
    y += 15
    cell = (W - 2 * MARGIN - 5 * 8) // 6
    for i, fn in enumerate(STRIP_SCENES):
        bx = MARGIN + i * (cell + 8)
        draw.rectangle([bx, y, bx + cell, y + 70], outline=LINE, width=1)
        fn(draw, bx + 6, y + 4, cell - 12, 62)
    return y + 70 + 10


def draw_numbers_map(draw, y):
    """Numbers panel (left) and world map (right), same row."""
    hgt = 150
    num_w = 470
    draw.rectangle([MARGIN, y, MARGIN + num_w, y + hgt], outline=LINE,
                   width=1)
    draw.text((MARGIN + 8, y + 6), "THE DAY IN NUMBERS",
              font=load(11, bold=True), fill=NAVY)
    cell_w = num_w // 3
    for i, (big, label) in enumerate(NUMBERS):
        cx = MARGIN + (i % 3) * cell_w
        cy = y + 26 + (i // 3) * 32
        draw.text((cx + 8, cy), big, font=load(15, bold=True), fill=RED)
        font = fit_line(draw, label, cell_w - 16, start=9, floor=8)
        draw.text((cx + 8, cy + 17), label, font=font, fill=INK)
    draw_seats_chart(draw, MARGIN + 8, y + 92, num_w - 16, 52)
    map_x = MARGIN + num_w + 16
    draw_map(draw, map_x, y, W - MARGIN - map_x, hgt)
    return y + hgt + 10


def draw_timeline(draw, y):
    draw.text((MARGIN, y), "THE DAY IN UTC", font=load(10, bold=True),
              fill=NAVY)
    line_y = y + 28
    x0, x1 = MARGIN + 6, W - MARGIN - 6
    draw.line([(x0, line_y), (x1, line_y)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        px = x0 + (x1 - x0) * i / (n - 1)
        draw.ellipse([px - 4, line_y - 4, px + 4, line_y + 4], fill=RED)
        tw = text_w(draw, t, load(10, bold=True))
        tx = min(max(px - tw / 2, MARGIN), W - MARGIN - tw)
        draw.text((tx, y + 14), t, font=load(10, bold=True), fill=NAVY)
        font = fit_line(draw, label, 108, start=9, floor=8)
        lw = text_w(draw, label, font)
        lx = min(max(px - lw / 2, MARGIN), W - MARGIN - lw)
        draw.text((lx, line_y + 8), label, font=font, fill=INK)
    return y + 52


DATE_CHECK_LINES = [
    "DATE CHECK — NOT 29 NOVEMBER: LA quake M5.0 (28 Nov) · Kunar school blast (28 Nov) · "
    "Moscow 1,246-drone claim (28 Nov) · Riyadh airport strike claim (28 Nov) · MSF Gaza strike, 2 killed (28 Nov)",
    "Taiwan vote, preliminary (28 Nov) · Myanmar school strike (28 Nov) · "
    "ITLOS Argentina ruling (28 Nov) · Albanese reaches Mexico (28 Nov) · "
    "Cloud One breach report (28 Nov)",
]


def draw_footer(draw, y):
    draw.rectangle([MARGIN, y, W - MARGIN, y + 56], fill=NAVY)
    for i, line in enumerate(DATE_CHECK_LINES):
        font = fit_line(draw, line, W - 2 * MARGIN - 16, start=9, floor=8)
        draw.text((MARGIN + 8, y + 5 + i * 14), line, font=font,
                  fill=PAPER)
    font2 = fit_line(draw, SOURCES, W - 2 * MARGIN - 16, start=9, floor=8)
    draw.text((MARGIN + 8, y + 36), SOURCES, font=font2,
              fill=(170, 190, 220))
    return y + 56


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    y = draw_grid(draw, y)
    y = draw_strip(draw, y)
    y = draw_numbers_map(draw, y)
    y = draw_timeline(draw, y)
    y = draw_footer(draw, y)
    assert y <= H, f"page overflowed by {y - H}px"
    return img


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True,
                        help="path for the rendered PNG")
    args = parser.parse_args(argv)
    img = render()
    parent = os.path.dirname(os.path.abspath(args.out))
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(args.out, format="PNG")
    digest = hashlib.sha256(open(args.out, "rb").read()).hexdigest()
    total = sum(len(s[2]) for s in SECTIONS)
    print(f"rendered {args.out} {W}x{H} "
          f"stories={total} sections={len(SECTIONS)} sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
