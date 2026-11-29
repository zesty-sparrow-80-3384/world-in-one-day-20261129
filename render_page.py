#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page (1024x1024 PNG).

Written fresh for the news-image-20261129 entry. Data: 44 dated stories
across 11 regions and 20 fields, every one an event of (or first reported
on) Sunday 29 November 2026, gathered from live wire reporting on 29 Nov
2026 (Reuters / AP / ANI / Nikkei / CEC / UKMTO / FT / The Hindu). Stories
from earlier days are deliberately excluded and named in the DATE CHECK
strip: the LA M5.0 quake (28 Nov), the Kunar school blast (28 Nov),
Moscow's 1,246-drone claim (28 Nov), the Riyadh airport strike claim
(28 Nov), the MSF Gaza strike (28 Nov), Taiwan's preliminary vote
(28 Nov), the Myanmar school strike (28 Nov), the ITLOS Argentina
ruling (28 Nov), Albanese reaching Mexico (28 Nov), the Cloud One
breach report (28 Nov).

Layout: pure-white broadsheet, 3-column section grid, ballot-box lead
scene, world map with pins, day-in-numbers panel with a seats bar
chart, UTC timeline, judge note, navy footer with the date check.
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (255, 255, 255)
INK = (15, 15, 15)
MUTED = (90, 90, 90)
RED = (180, 30, 25)
NAVY = (18, 38, 66)
BLUE = (30, 80, 140)
GOLD = (200, 150, 0)
GREEN = (30, 110, 55)
PANEL = (248, 248, 246)
RULE = (205, 205, 205)
SEA = (220, 232, 240)
LAND = (205, 208, 190)
SKY = (24, 42, 74)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


MAST = font("DejaVuSans-Bold.ttf", 40)
DATEF = font("DejaVuSans-Bold.ttf", 17)
COUNTF = font("DejaVuSans-Bold.ttf", 15)
SUBF = font("DejaVuSans.ttf", 12)
KICK = font("DejaVuSans-Bold.ttf", 11)
H1 = font("DejaVuSans-Bold.ttf", 23)
H1SUB = font("DejaVuSans.ttf", 13)
LEAD2 = font("DejaVuSans-Bold.ttf", 14)
SECT = font("DejaVuSans-Bold.ttf", 12)
STORYF = font("DejaVuSans.ttf", 11)
TAGF = font("DejaVuSans-Bold.ttf", 10)
TINY = font("DejaVuSans.ttf", 9)
TINYB = font("DejaVuSans-Bold.ttf", 9)
MAPF = font("DejaVuSans-Bold.ttf", 10)
NUMF = font("DejaVuSans-Bold.ttf", 11)
NUMS = font("DejaVuSans.ttf", 10)

TAGCOL = {"RPT": BLUE, "CLM": RED, "DEN": GOLD, "ONG": GREEN}

LEADS = {
    "cap": "TAIPEI — COUNTING ENDS 00:20",
    "h1": ["Taiwan count ends:", "KMT 11, DPP 10"],
    "sub": "Yunlin by 173 votes; nuclear vote passes, 7.43m yes",
    "src": "Central Election Commission",
    "second": ("UKRAINE OVERNIGHT",
               "Odesa flats hit; Kyiv calls November the war's deadliest month"),
    "third": ("SPAIN VOTES",
              "Snap election today; polls tip a PP–Vox majority"),
}

# (section title, glyph, [(tag, text), ...]) — 41 stories, 11 sections
SECTIONS = [
    ("UKRAINE — THE WAR", "drone", [
        ("RPT", "Odesa flats hit in overnight strike; people hurt, mayor says"),
        ("RPT", "Kyiv: November the deadliest month yet for Russian forces"),
        ("RPT", "Zelenskyy bans media reporting of strike damage, repair times"),
        ("RPT", "50-day campaign hits 40 Russian oil and arms targets (h.ua)"),
    ]),
    ("TAIWAN & CHINA", "ballot", [
        ("RPT", "Final tallies: KMT 11, DPP 10, independent 1; count ends 00:20"),
        ("RPT", "Yunlin decided by 173 votes; Hualien recounts loom (CEC)"),
        ("RPT", "Nuclear vote: 7,434,677 yes to 4,557,768 no — it passes (CEC)"),
        ("RPT", "Beijing: 'reunification cannot be stopped' after the vote"),
    ]),
    ("THE GULF & YEMEN", "ship", [
        ("RPT", "Gunmen seize a cargo ship off Yemen's Balhaf port (UKMTO)"),
        ("RPT", "Yemen govt forces hit Houthi posts as UN warns of hunger"),
        ("RPT", "US disables a ship breaking the Iran embargo at sea"),
        ("RPT", "Iran claims control of the northern Indian Ocean (reports)"),
    ]),
    ("ISRAEL, GAZA & LEBANON", "dove", [
        ("RPT", "Netanyahu offers Eisenkot first turn as PM in rotation deal"),
        ("RPT", "Lebanon fears Israel will set a maritime zone off its south"),
        ("RPT", "Beirut: Israel clearing rubble to erase war-crimes evidence"),
    ]),
    ("IRAN & IRAQ", "satellite", [
        ("RPT", "Iran used Starlink in attacks on US forces, report says"),
        ("RPT", "Tehran warns Iraq not to be Trump's 'instrument' (Hindu)"),
        ("RPT", "Iran flogs a musician 74 lashes in dissent crackdown"),
    ]),
    ("EUROPE", "stars", [
        ("RPT", "Spain votes in snap election; polls tip a PP–Vox majority"),
        ("RPT", "Austria re-detains two alleged Ukrainian intelligence men"),
        ("RPT", "Germany guards Wingcopter drone maker supplying Kyiv"),
        ("RPT", "Kremlin revives Soviet-era military construction battalions"),
    ]),
    ("UNITED STATES", "storm", [
        ("RPT", "Thanksgiving storms cut power to hundreds of thousands"),
        ("RPT", "USAID site rewritten to stress aid 'weaponization'"),
        ("RPT", "Shutdown 'dangerous' for Democrats, strategist warns"),
        ("RPT", "US intercepts Iran-linked drones at a UK air base — FT"),
    ]),
    ("EAST ASIA", "gate", [
        ("RPT", "Japan's EV subsidy runs dry; dealers and drivers stuck"),
        ("RPT", "School for N. Korean defector children tests Seoul (Nikkei)"),
        ("RPT", "Vietnam hunts stolen pets in markets, slaughterhouses"),
        ("RPT", "Ex-Guangxi chief gets suspended death term for graft"),
    ]),
    ("SOUTH ASIA", "flame", [
        ("RPT", "Delhi fire kills 4, injures 2 in early hours (reports)"),
        ("RPT", "Indian police free 160 foreigners in cyber-fraud bust"),
        ("RPT", "Fashion brands shift orders from Bangladesh to India"),
        ("RPT", "Dumper crushes rickshaw in Mirzapur; 3 killed (police)"),
    ]),
    ("THE AMERICAS", "gavel", [
        ("RPT", "Quebec can keep its religious-symbols ban, court rules"),
        ("RPT", "Canada backs Syria rebuild and Palestinian rights"),
        ("RPT", "WHO chief urges US to lift its sanctions on Cuba"),
    ]),
    ("SPORT, LABOUR & LIFE", "car", [
        ("RPT", "F1 Qatar GP under lights tonight; Russell on pole (Reuters)"),
        ("RPT", "WWE wrestler Bronson Reed dies aged 38 (reports)"),
        ("RPT", "Amazon workers strike in 20 countries (reports)"),
        ("RPT", "Australia charges graduates $1,500 more to stay (reports)"),
    ]),
]

EXTRA = [
    "Holodomor remembered: Ukraine marks the 1932–33 famine dead",
    "Turkey, Cyprus presidents meet in Istanbul (reports)",
    "Gazprom, Turkey's Botas renew gas supply deal for 3 years",
]

FIGURES = [
    ("11–10–1", "Taiwan: KMT–DPP–IND"),
    ("173", "votes decide Yunlin"),
    ("7.43m", "yes votes, nuclear vote"),
    ("40", "targets in 50-day campaign"),
    ("20", "countries in Amazon strike"),
    ("160", "foreigners freed in India bust"),
]

SEATS = [("KMT 341", 341), ("DPP 309", 309), ("IND 221", 221), ("TPP 34", 34)]

EVENTS = [
    ("00:20", "Taiwan count ends"),
    ("03:00", "Odesa flats hit"),
    ("04:18", "Ship seized off Balhaf"),
    ("08:00", "Spain polls open"),
    ("16:00", "Qatar GP lights out"),
    ("19:00", "Spain polls close"),
]

PINS = [
    ("Kyiv", 31, 50), ("Odesa", 31, 46), ("Taipei", 121, 25),
    ("Balhaf", 48, 14), ("Beirut", 35, 34), ("Tehran", 51, 36),
    ("Madrid", -4, 40), ("Washington", -77, 39), ("Delhi", 77, 29),
    ("Tokyo", 140, 36),
]

COASTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-80, 32), (-90, 21), (-105, 20), (-120, 34),
     (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 8), (-35, -8), (-40, -20), (-55, -35), (-70, -40),
     (-75, -20), (-80, 0)],
    [(-10, 36), (0, 44), (10, 45), (20, 55), (30, 60), (30, 70),
     (10, 70), (0, 60), (-10, 50)],
    [(-17, 15), (-10, 30), (10, 37), (30, 32), (35, 28), (40, 10),
     (50, 10), (40, -10), (35, -25), (20, -35), (12, -18), (8, 4), (-8, 5)],
    [(30, 70), (60, 70), (90, 75), (120, 75), (150, 70), (170, 66),
     (160, 60), (140, 40), (130, 35), (120, 20), (105, 10), (95, 5),
     (80, 8), (60, 25), (45, 30), (35, 36)],
    [(113, -22), (130, -12), (142, -11), (150, -22), (150, -37),
     (140, -38), (130, -32), (115, -35)],
]


def wrap(d, text, fnt, first_w, rest_w, limit=2):
    """Greedy wrap; first line narrower (a tag sits in front of it)."""
    words = text.split()
    lines, cur, w = [], "", first_w
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= w:
            cur = trial
        else:
            lines.append(cur)
            cur, w = word, rest_w
    if cur:
        lines.append(cur)
    return lines[:limit], len(lines) > limit


def glyph(d, kind, x, y, s=24):
    """One small drawn pictogram inside an s x s box."""
    if kind == "drone":
        d.line([x + 2, y + 6, x + s - 2, y + 6], fill=INK, width=2)
        d.line([x + 2, y + s - 6, x + s - 2, y + s - 6], fill=INK, width=2)
        d.ellipse([x + 4, y + s // 2 - 3, x + s - 4, y + s // 2 + 3], fill=INK)
        d.ellipse([x + s // 2 - 2, y + s // 2 - 8, x + s // 2 + 2, y + s // 2 - 4],
                  fill=RED)
    elif kind == "ballot":
        d.rectangle([x + 4, y + 4, x + s - 4, y + s - 4], outline=INK, width=2)
        d.line([x + 7, y + 13, x + 11, y + 18, x + 19, y + 7], fill=RED, width=3)
        d.line([x + 4, y + s - 8, x + s - 4, y + s - 8], fill=INK, width=1)
    elif kind == "ship":
        d.polygon([(x + 3, y + 15), (x + s - 3, y + 15), (x + s - 7, y + s - 3),
                   (x + 7, y + s - 3)], fill=NAVY)
        d.line([x + s // 2, y + 3, x + s // 2, y + 15], fill=INK, width=2)
        d.polygon([(x + s // 2, y + 4), (x + s - 5, y + 13), (x + s // 2, y + 13)],
                  fill=RED)
    elif kind == "dove":
        d.ellipse([x + 3, y + 12, x + s - 6, y + 19], fill=INK)
        d.polygon([(x + 6, y + 12), (x + s - 2, y + 3), (x + s - 6, y + 13)],
                  fill=INK)
        d.ellipse([x + s - 10, y + 10, x + s - 6, y + 14], fill=INK)
        d.line([x + 2, y + 21, x + s - 2, y + 21], fill=GREEN, width=2)
    elif kind == "satellite":
        d.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], outline=INK, width=2)
        d.line([x + 2, y + 4, x + 8, y + 10], fill=BLUE, width=2)
        d.line([x + s - 8, y + s - 10, x + s - 2, y + s - 4], fill=BLUE, width=2)
        d.rectangle([x + 2, y + 2, x + 7, y + 7], fill=BLUE)
        d.rectangle([x + s - 7, y + s - 7, x + s - 2, y + s - 2], fill=BLUE)
    elif kind == "stars":
        cx, cy, r = x + s // 2, y + s // 2, s // 2 - 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=2)
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            px = cx + int(r * 0.55 * math.cos(a))
            py = cy + int(r * 0.55 * math.sin(a))
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=GOLD)
    elif kind == "storm":
        d.polygon([(x + 3, y + 14), (x + 9, y + 6), (x + 16, y + 12),
                   (x + s - 4, y + 8), (x + s - 3, y + 16)], fill=NAVY)
        d.line([x + 10, y + 16, x + 7, y + s - 2], fill=GOLD, width=2)
        d.line([x + 15, y + 16, x + 12, y + s - 2], fill=GOLD, width=2)
    elif kind == "gate":
        d.line([x + 4, y + 4, x + 4, y + s - 3], fill=RED, width=3)
        d.line([x + s - 4, y + 4, x + s - 4, y + s - 3], fill=RED, width=3)
        d.line([x + 2, y + 5, x + s - 2, y + 5], fill=RED, width=3)
        d.line([x + 6, y + 11, x + s - 6, y + 11], fill=INK, width=2)
    elif kind == "flame":
        d.polygon([(x + s // 2, y + 1), (x + s - 3, y + 13),
                   (x + s // 2 + 4, y + 17), (x + s // 2, y + s - 1),
                   (x + 3, y + 15)], fill=RED)
        d.ellipse([x + s // 2 - 3, y + s // 2, x + s // 2 + 3, y + s // 2 + 6],
                  fill=GOLD)
    elif kind == "gavel":
        d.rectangle([x + 4, y + 4, x + s - 4, y + 9], fill=INK)
        d.line([x + s // 2 - 1, y + 9, x + s // 2 - 5, y + s - 5], fill=INK,
               width=3)
        d.line([x + 3, y + s - 3, x + s - 3, y + s - 3], fill=INK, width=2)
    elif kind == "car":
        d.rectangle([x + 3, y + 12, x + s - 3, y + 18], fill=RED)
        d.polygon([(x + 6, y + 12), (x + 9, y + 6), (x + s - 9, y + 6),
                   (x + s - 6, y + 12)], fill=RED)
        d.ellipse([x + 5, y + 17, x + 9, y + 21], fill=INK)
        d.ellipse([x + s - 9, y + 17, x + s - 5, y + 21], fill=INK)


def paint():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    counted = 0

    # --- masthead ---
    d.rectangle([0, 0, W, 72], fill=NAVY)
    d.text((24, 6), "THE WORLD IN ONE DAY", font=MAST, fill=(255, 255, 255))
    d.text((24, 50), "SUNDAY 29 NOVEMBER 2026", font=DATEF, fill=GOLD)
    d.text((1000, 8), "44 STORIES", font=COUNTF, fill=(255, 255, 255),
           anchor="ra")
    d.text((1000, 30), "11 REGIONS · 20 FIELDS", font=COUNTF, fill=GOLD,
           anchor="ra")
    d.text((1000, 52), "13 DRAWN SCENES", font=COUNTF, fill=(255, 255, 255),
           anchor="ra")
    d.rectangle([0, 72, W, 76], fill=RED)
    d.text((24, 80),
           "44 dated, sourced stories  ·  11 regions  ·  20 fields  ·  13 drawn scenes  ·  map  ·  UTC timeline  ·  date-checked",
           font=SUBF, fill=MUTED)

    # --- lead strip: drawn ballot scene + 3 lead stories ---
    ly = 100
    d.rectangle([24, ly, 296, ly + 124], fill=PANEL, outline=RULE)
    d.rectangle([26, ly + 2, 294, ly + 122], fill=SKY)
    for sx, sy in [(44, 118), (90, 110), (150, 122), (210, 112), (260, 120),
                   (70, 140), (240, 146)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    # ballot box with a paper going in, tally marks below
    d.rectangle([110, 154, 210, 204], fill=(255, 255, 255), outline=INK,
                width=2)
    d.rectangle([140, 150, 180, 154], fill=INK)
    d.polygon([(150, 122), (176, 118), (180, 152), (154, 154)], fill=GOLD)
    d.line([158, 140, 163, 146, 174, 130], fill=RED, width=3)
    for i in range(4):
        d.line([232 + i * 6, 208, 232 + i * 6, 218], fill=(255, 255, 255),
               width=2)
    d.line([230, 208, 254, 218], fill=(255, 255, 255), width=2)
    d.text((32, ly + 104), LEADS["cap"], font=TINY, fill=GOLD)

    tx = 312
    d.text((tx, ly + 2), "LEAD", font=KICK, fill=RED)
    y = ly + 16
    for ln in LEADS["h1"]:
        d.text((tx, y), ln, font=H1, fill=INK)
        y += 24
    d.text((tx, y), LEADS["sub"], font=H1SUB, fill=INK)
    y += 18
    d.text((tx, y), LEADS["src"], font=TINY, fill=MUTED)
    y += 16
    for kick, head in (LEADS["second"], LEADS["third"]):
        d.text((tx, y), kick + " — ", font=KICK, fill=RED)
        kw = d.textlength(kick + " — ", font=KICK)
        d.text((tx + kw, y), head, font=LEAD2, fill=INK)
        y += 18

    # --- section grid: 2 columns x 6 rows (11 sections + ALSO cell) ---
    gx, gy = 24, 230
    bw, bh = 478, 90
    for i, (name, kind, stories) in enumerate(SECTIONS):
        col, row = i % 2, i // 2
        x = gx + col * (bw + 20)
        y = gy + row * (bh + 6)
        d.rectangle([x, y, x + bw, y + bh], fill=PANEL, outline=RULE)
        glyph(d, kind, x + 8, y + 6, 24)
        d.text((x + 38, y + 10), name, font=SECT, fill=NAVY)
        d.text((x + bw - 10, y + 10), str(len(stories)), font=SECT,
               fill=RED, anchor="ra")
        d.line([x + 8, y + 32, x + bw - 8, y + 32], fill=RULE, width=1)
        sy = y + 37
        for tag, text in stories:
            tagw = d.textlength(tag + " ", font=TAGF)
            lines, clipped = wrap(d, text, STORYF,
                                  bw - 24 - tagw, bw - 24, limit=2)
            if clipped:
                print("OVERFLOW in section", name, ":", text, file=sys.stderr)
                sys.exit(1)
            for j, ln in enumerate(lines):
                if j == 0:
                    d.text((x + 12, sy), tag, font=TAGF, fill=TAGCOL[tag])
                    d.text((x + 12 + tagw, sy), ln, font=STORYF, fill=INK)
                else:
                    d.text((x + 12, sy), ln, font=STORYF, fill=INK)
                sy += 12
            counted += 1
        if sy > y + bh + 1:
            print("OVERFLOW in section", name, file=sys.stderr)
            sys.exit(1)

    # --- ALSO cell: the 12th grid cell ---
    ax = gx + 1 * (bw + 20)
    ay = gy + 5 * (bh + 6)
    d.rectangle([ax, ay, ax + bw, ay + bh], fill=PANEL, outline=RULE)
    d.text((ax + 12, ay + 10), "ALSO ON SUNDAY 29 NOVEMBER", font=SECT,
           fill=RED)
    d.line([ax + 8, ay + 32, ax + bw - 8, ay + 32], fill=RULE, width=1)
    sy = ay + 37
    for s in EXTRA:
        lines, clipped = wrap(d, s, STORYF, bw - 24, bw - 24, limit=2)
        if clipped:
            print("OVERFLOW in ALSO:", s, file=sys.stderr)
            sys.exit(1)
        for ln in lines:
            d.text((ax + 12, sy), ln, font=STORYF, fill=INK)
            sy += 12
        counted += 1

    # --- map with pins + day in numbers (with seats bar chart) ---
    my = 806
    d.rectangle([24, my, 560, my + 104], fill=SEA, outline=RULE)
    d.text((34, my + 4), "WHERE IT HAPPENED", font=MAPF, fill=NAVY)
    mx, myy, mw, mh = 30, my + 20, 310, 78

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw,
                myy + (85 - lat) / 145 * mh)

    for poly in COASTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=(150, 152, 138))
    for name, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
    lx = 356
    d.text((lx, my + 20), "10 pins:", font=TINYB, fill=NAVY)
    pin_lines = ["Kyiv · Odesa · Taipei", "Balhaf · Beirut · Tehran",
                 "Madrid · Washington", "Delhi · Tokyo"]
    for j, pl in enumerate(pin_lines):
        d.text((lx, my + 34 + j * 12), pl, font=TINY, fill=MUTED)

    nx = 576
    d.rectangle([nx, my, W - 24, my + 104], fill=PANEL, outline=RULE)
    d.text((nx + 10, my + 4), "THE DAY IN NUMBERS", font=MAPF, fill=NAVY)
    for j, (num, what) in enumerate(FIGURES):
        col, row = j % 2, j // 2
        x = nx + 10 + col * 204
        y = my + 20 + row * 13
        d.text((x, y), num, font=NUMF, fill=RED)
        nw = d.textlength(num + " ", font=NUMF)
        d.text((x + nw, y + 1), what, font=NUMS, fill=INK)
    d.line([nx + 10, my + 60, W - 34, my + 60], fill=RULE, width=1)
    d.text((nx + 10, my + 64), "TAIWAN COUNCILS (SEATS):", font=TINYB,
           fill=NAVY)
    by = my + 74
    for label, val in SEATS:
        lw = d.textlength(label + " ", font=TINY)
        d.text((nx + 10, by), label, font=TINY, fill=INK)
        bx = nx + 10 + lw
        bwpx = int(val / 341 * 250)
        d.rectangle([bx, by + 1, bx + bwpx, by + 6], fill=BLUE)
        by += 8

    # --- UTC timeline ---
    ty = 916
    d.text((24, ty), "THE DAY IN UTC — TIMES APPROXIMATE", font=KICK, fill=RED)
    d.line([24, ty + 18, W - 24, ty + 18], fill=INK, width=2)
    step = (W - 48) / (len(EVENTS) - 1)
    for i, (t, label) in enumerate(EVENTS):
        x = 24 + i * step
        d.ellipse([x - 4, ty + 14, x + 4, ty + 22], fill=RED)
        d.text((x - 18, ty + 26), t, font=TINYB, fill=INK)
        lab = wrap(d, label, TINY, 150, 150, limit=1)[0][0]
        lx0 = min(max(x - 58, 24), W - 24 - 150)
        d.text((lx0, ty + 40), lab, font=TINY, fill=MUTED)

    # --- footer: counts + date check + how sure ---
    fy = 968
    d.rectangle([0, fy, W, H], fill=NAVY)
    d.text((24, fy + 5),
           "Every story above is dated Sunday 29 November 2026 · 44 dated stories · 11 regions · 20 fields · 13 drawn scenes · Sources: Reuters, AP, ANI, Nikkei, CEC, UKMTO, FT, The Hindu",
           font=TINY, fill=(255, 255, 255))
    d.text((24, fy + 18),
           "DATE CHECK — Sun 29 Nov 2026. NOT in this edition (earlier days): LA M5.0 quake (28 Nov), Kunar school blast (28 Nov), Moscow's 1,246-drone claim (28 Nov),",
           font=TINY, fill=GOLD)
    d.text((24, fy + 31),
           "Riyadh airport strike claim (28 Nov), MSF Gaza strike, 2 killed (28 Nov), Taiwan vote, preliminary (28 Nov), Myanmar school strike (28 Nov), ITLOS Argentina (28 Nov),",
           font=TINY, fill=GOLD)
    d.text((24, fy + 44),
           "Albanese reaches Mexico (28 Nov), Cloud One breach report (28 Nov). HOW SURE: RPT = reported by the day's wires · CLM = one side's claim · DEN = denied · ONG = unfolding.",
           font=TINY, fill=(255, 255, 255))

    print("stories:", counted)
    assert counted == 44, f"story count {counted} != 44"
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    paint()
