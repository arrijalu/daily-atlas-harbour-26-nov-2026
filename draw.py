#!/usr/bin/env python3
"""THE DAILY ATLAS - HARBOUR EDITION - Thursday 26 November 2026.

One page, 1024x1024, 23 stories.  Everything on the page that is a word,
a number, a rule or a shape is drawn here with Pillow.  The only imported
pixels are the flat-editorial illustrations in assets/ (f1-f3.jpg for the
three featured panels, g1-g12.jpg for the twelve grid tiles); those images
carry no lettering, and every letter on this page is typeset by this file.

The page asserts its own layout before it writes anything: geometry stays
inside 1024, region counts sum to 23, every numeral 1..23 is printed once
per story, no two text lines overlap, map pins are separated, the accent
palette stays under its budget, and the finished PNG is a whole 1024x1024
image under 1 MiB.

Run with the project venv:  .venv/bin/python draw.py
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (234, 240, 238)     # #EAF0EE  page
INK = (16, 34, 43)          # #10222B  body, headlines
HARBOUR = (20, 80, 110)     # #14506E  masthead rule, kickers, numerals, pins
BRASS = (169, 126, 47)      # #A97E2F  hairlines, pin rings
CREAM = (244, 247, 244)     # #F4F7F4  panels
LAND = (199, 211, 204)      # #C7D3CC  map tint
MUTED = (86, 108, 118)      # secondary ink, derived from INK
RULE = (188, 200, 197)      # panel hairlines, derived from LAND

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ------------------------------------------------------------- story data
# 23 stories, Wednesday 25 November 2026 unless the item says otherwise.
# Every figure printed on the page comes from this table and nowhere else.

FEATURED = [
    dict(
        num=1, region="MIDDLE EAST", topic="WAR", sure="CLAIM",
        place="STRAIT OF HORMUZ",
        headline="Two more tankers, and a 48-hour offer",
        dek=("IRGC says mines hit two tankers; Arab News counts a third "
             "since Tuesday. Tehran offers to reopen Hormuz within 48 hours "
             "of Washington lifting its naval blockade. "
             "About 12m b/d still move, some 10m crude (analyst estimate)."),
        art="f1.jpg", lat=26.5, lon=56.3,
        src="Reuters · Iran International · Arab News · Al Jazeera",
    ),
    dict(
        num=2, region="GLOBAL", topic="TRADE", sure="OFFICIAL",
        place="WASHINGTON",
        headline="Fourteen economies, a number each",
        dek=("USTR finds 14 of 16 actionable under Section 301 and proposes "
             "duties: China to 20%, Vietnam 35%, India 25%, EU 15%, "
             "Indonesia 18%. Comments close 5 January 2027; no determination "
             "for Mexico or Norway."),
        art="f2.jpg", lat=38.9, lon=-77.0,
        src="USTR · BBC · WWD · Reuters",
    ),
    dict(
        num=3, region="ASIA-PACIFIC", topic="DISASTER", sure="OFFICIAL",
        place="PONGKOR, BOGOR",
        headline="Nine out, seventeen still inside",
        dek=("By 19:00 WIB nine bodies had been recovered from the flooded "
             "gold-mine shaft at Nanggung and pumps ran for 17 still "
             "trapped 100 m down. Twenty-six were inside on Monday."),
        art="f3.jpg", lat=-6.6, lon=106.7,
        src="Kompas.com · detikNews · AP · Reuters",
    ),
]

# 12 grid tiles: numeral, place, region, topic, headline, strip image.
GRID = [
    dict(num=4, place="CAIRO", region="MIDDLE EAST", topic="DISASTER",
         headline="Thirty dead on the ring road", art="g1.jpg",
         lat=30.0, lon=31.2, sure="REPORTED"),
    dict(num=5, place="BLUE NILE, SUDAN", region="AFRICA", topic="WAR",
         headline="Drones over Damazin", art="g2.jpg",
         lat=11.8, lon=34.4, sure="REPORTED"),
    dict(num=6, place="NIGER STATE, NIGERIA", region="AFRICA",
         topic="ATROCITY", headline="A village burned in reprisal",
         art="g3.jpg", lat=9.6, lon=6.5, sure="REPORTED"),
    dict(num=7, place="SAMARA AND ROSTOV", region="EUROPE",
         topic="ENERGY WAR", headline="Three refineries hit in one night",
         art="g4.jpg", lat=53.2, lon=50.1, sure="REPORTED"),
    dict(num=8, place="SERANG, BANTEN", region="ASIA-PACIFIC",
         topic="FOLLOW-THROUGH", headline="Day five, and four still missing",
         art="g5.jpg", lat=-6.1, lon=106.2, sure="OFFICIAL"),
    dict(num=9, place="CARTAGENA, COLOMBIA", region="AMERICAS",
         topic="SECURITY", headline="Seventeen hours, then police go in",
         art="g6.jpg", lat=10.4, lon=-75.5, sure="OFFICIAL"),
    dict(num=10, place="DHAKA", region="ASIA-PACIFIC", topic="LABOUR",
         headline="A 36% rise, and protests go on", art="g7.jpg",
         lat=23.8, lon=90.4, sure="OFFICIAL"),
    dict(num=11, place="LONDON", region="EUROPE", topic="BUSINESS",
         headline="Poundland goes into administration", art="g8.jpg",
         lat=51.5, lon=-0.1, sure="CONFIRMED"),
    dict(num=12, place="BROOKLYN, NEW YORK", region="AMERICAS",
         topic="TECH/LAW", headline="Huawei guilty on 10 of 12 counts",
         art="g9.jpg", lat=40.7, lon=-74.0, sure="CONFIRMED"),
    dict(num=13, place="CANBERRA", region="ASIA-PACIFIC",
         topic="TECH POLICY", headline="A duty of care, 97 votes to 43",
         art="g10.jpg", lat=-35.3, lon=149.1, sure="OFFICIAL"),
    dict(num=14, place="ATHENS", region="EUROPE", topic="LABOUR",
         headline="A general strike, 14,000 in the streets", art="g11.jpg",
         lat=38.0, lon=23.7, sure="REPORTED"),
    dict(num=15, place="HORN ISLAND, MISS.", region="AMERICAS",
         topic="AVIATION", headline="Six of one family, lost in the Gulf",
         art="g12.jpg", lat=30.3, lon=-88.5, sure="OFFICIAL"),
]

# 8 briefs, numerals 16-23, one printed paragraph each.
BRIEFS = [
    dict(num=16, place="BAGHDAD / ERBIL", region="MIDDLE EAST",
         topic="POLITICS", lat=33.3, lon=44.4, sure="OFFICIAL",
         text=("Iraq's top court ruled Baghdad may post federal forces on "
               "all borders, Kurdistan included. Reuters")),
    dict(num=17, place="CANBERRA / HONIARA", region="ASIA-PACIFIC",
         topic="DIPLOMACY", lat=-9.4, lon=160.0, sure="OFFICIAL",
         text=("Australia and Solomon Islands signed a treaty naming "
               "Canberra their primary security partner. DFAT")),
    dict(num=18, place="PYONGYANG", region="ASIA-PACIFIC",
         topic="DIPLOMACY", lat=39.0, lon=125.8, sure="REPORTED",
         text=("North Korea declared Switzerland's top diplomat persona "
               "non grata, giving him 48 hours. KCNA via Al Jazeera")),
    dict(num=19, place="JERUSALEM", region="MIDDLE EAST", topic="POLITICS",
         lat=31.8, lon=35.2, sure="REPORTED",
         text=("Likud challenged the result at 120 polling stations as "
               "rivals moved toward a coalition. Jerusalem Post")),
    dict(num=20, place="TARTOUS, SYRIA", region="MIDDLE EAST",
         topic="DRUGS", lat=34.9, lon=35.9, sure="OFFICIAL",
         text=("Syria seized 2.3 million captagon pills in the coastal "
               "province. Arab News")),
    dict(num=21, place="JIUQUAN / TIANGONG", region="ASIA-PACIFIC",
         topic="SPACE", lat=39.7, lon=98.5, sure="REPORTED",
         text=("A Chinese mission lifted off carrying the first Pakistani "
               "astronaut to Tiangong. BBC")),
    dict(num=22, place="US EAST COAST", region="AMERICAS", topic="WEATHER",
         lat=35.0, lon=-76.0, sure="REPORTED",
         text=("A pre-Thanksgiving storm put 44 million under wind alerts "
               "before the Macy's parade's 100th. CBS News")),
    dict(num=23, place="EASTERN DR CONGO", region="AFRICA",
         topic="HEALTH / CONFLICT", lat=0.5, lon=29.0, sure="REPORTED",
         text=("UN peacekeepers evacuated Ebola workers trapped by fighting "
               "in the east. Reuters via Straits Times")),
]

STATS = [
    ("17", "miners still trapped 100 m down at Pongkor after nine recovered"),
    ("35%", "top proposed US tariff rate, on Vietnam; China up to 20% extra"),
    ("14", "economies USTR named under its Section 301 determination"),
    ("30", "killed when a fuel tanker burned on Cairo's Ring Road"),
    ("76", "hostages freed after about 17 hours in a Cartagena supermarket"),
    ("12m b/d", "oil still moving through the Strait of Hormuz (analyst estimate)"),
]

SURE_KEYS = [
    ("CONFIRMED", "two independent wires agree"),
    ("OFFICIAL", "a government, court or agency says so"),
    ("REPORTED", "a single news organisation reports it"),
    ("CLAIM", "one party's assertion, not verified"),
]

DATE_LEFT_OUT = [
    ("11 MARCH 2026", "Section 301 opened; only Wednesday's rates are ours"),
    ("MONDAY 23 NOV", "Pongkor flood; the 8/18 and 3/23 snapshots superseded"),
    ("SUNDAY 22 NOV", "Serang fire; the 26 toll confirmed 24 November"),
    ("TUESDAY 24 NOV", "the IRGC's first tanker-mine statement"),
    ("BEFORE 25 NOV", "Nigeria's 64 and 35 killed: earlier reprisal rounds"),
    ("23-24 NOV", "Huang's resignation; Nvidia's reinstatement rally"),
]

DATE_NOT_YET = [
    ("WALL STREET", "S&P 500 -2.7% in AP's wrap; Dow and Nasdaq not read, "
                    "US markets shut for Thanksgiving"),
    ("TEHRAN'S OFFER", "whether the 48-hour reopening offer is answered"),
    ("PONGKOR", "the rescue outcome for the 17 still inside"),
    ("USTR", "final rates after the 5 January 2027 deadline"),
    ("CAIRO", "the toll, which officials say may rise"),
    ("BLUE NILE", "the wounded count, 20 against 22"),
]

# ------------------------------------------------------------ text engine
# Every line of type on this page is measured before it is drawn, and every
# drawn line files its own bounding box in LINE_BOXES.  Nothing is allowed to
# be truncated: if a string will not fit it is re-wrapped or re-sized, and a
# single word wider than its column is a hard error, not an ellipsis.

LINE_BOXES = []   # (x0, y0, x1, y1, tag) for the overlap assertion
_DRAWS = []       # every string drawn, for the audit of numerals
TYPE_SIZES = []   # (tag, px) for the type-floor assertion
PAGE = [None]     # the canvas, set by render(), used by the paste calls


def tsize(d, s, f):
    """Width and height of a string in this font, from the font itself."""
    box = d.textbbox((0, 0), s, font=f)
    return box[2] - box[0], box[3] - box[1], box


def twidth(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, maxw):
    """Greedy wrap that never truncates and never splits a word.

    Returns a list of lines; every line is <= maxw wide.  If one word alone
    is wider than maxw this raises instead of clipping, because a clipped
    word on a front page is a defect, not a compromise.
    """
    words = s.split()
    if not words:
        return [""]
    for w in words:
        if twidth(d, w, f) > maxw + 0.01:
            raise ValueError("word %r is wider than its column (%.1f > %.1f)"
                             % (w, twidth(d, w, f), maxw))
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if twidth(d, trial, f) <= maxw + 0.01:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit_size(d, s, maxw, path, start, floor, tag=""):
    """Largest integer size in [floor, start] at which s wraps to <= maxw.

    Used for kickers and labels that must sit on one line: the size shrinks
    until the line fits, and below `floor` it is an error rather than a
    silently tiny label.
    """
    size = start
    while size >= floor:
        f = font(path, size)
        if twidth(d, s, f) <= maxw + 0.01:
            return f
        size -= 1
    raise ValueError("%s: %r will not fit %.1fpx even at %dpx"
                     % (tag, s, maxw, floor))


def line(d, x, y, s, f, fill=INK, tag="", align="left"):
    """Draw one line at its top-left corner and file its box."""
    w, h, box = tsize(d, s, f)
    if align == "right":
        x = x - twidth(d, s, f)
    elif align == "center":
        x = x - twidth(d, s, f) / 2.0
    d.text((x, y), s, font=f, fill=fill)
    LINE_BOXES.append((x, y, x + w, y + h, tag or s[:18]))
    _DRAWS.append(s)
    TYPE_SIZES.append((tag or s[:18], f.size))
    return w, h


def block(d, x, y, lines, f, fill=INK, lh=None, tag="", align="left"):
    """Draw pre-wrapped lines from y downward; return the bottom edge."""
    if lh is None:
        lh = int(round(f.size * 1.22))
    for i, s in enumerate(lines):
        line(d, x, y + i * lh, s, f, fill, "%s/%d" % (tag, i), align)
    return y + len(lines) * lh


def tracked(d, x, y, s, f, fill, track=1.0, tag="", align="left"):
    """Letter-spaced small caps; files the whole run as one box."""
    total = sum(twidth(d, ch, f) for ch in s) + track * (len(s) - 1)
    if align == "right":
        x -= total
    elif align == "center":
        x -= total / 2.0
    cx = x
    for ch in s:
        d.text((cx, y), ch, font=f, fill=fill)
        cx += twidth(d, ch, f) + track
    h = tsize(d, s, f)[1]
    LINE_BOXES.append((x, y, x + total, y + h, tag or s[:18]))
    _DRAWS.append(s)
    TYPE_SIZES.append((tag or s[:18], f.size))
    return total, h


# ---------------------------------------------------------------- panels
def panel(d, box, fill=CREAM, edge=RULE, r=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=edge, width=1)


def hairline(d, x0, y, x1, colour=BRASS, w=1):
    d.line([(x0, y), (x1, y)], fill=colour, width=w)


def art(name, w, h, focus=0.5):
    """Load a generated illustration and center-crop it to exactly w x h.

    The images are 2:1 or wider; the crop keeps the vertical centre and, for
    near-square sources, the horizontal centre biased by `focus`.
    """
    im = Image.open(os.path.join(ASSETS, name)).convert("RGB")
    sw, sh = im.size
    target = w / float(h)
    if sw / float(sh) > target:
        nw = int(round(sh * target))
        x0 = int(round((sw - nw) * focus))
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(round(sw / target))
        y0 = int(round((sh - nh) * focus))
        im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((w, h), Image.LANCZOS)


# ------------------------------------------------------------- the grid
# Vertical budget.  Every band is a (top, bottom) pair and the assertions
# below prove the bands are ordered, non-overlapping and inside the page.
MARGIN = 28
X0 = MARGIN
X1 = W - MARGIN
COLW = X1 - X0                      # 968

# These are measured, not guessed.  The featured row is taller than the
# brief's 264..476 because a 141px illustration plus a caption block under it
# leaves room for kicker, headline and dek, and the dek may not go below the
# 11px floor: the two corrected deks in F1 and F2 now wrap to five lines at
# 11px, so the art gives back 16px rather than any type drop under the floor.  The grid gives back
# what it can (51px tiles instead of 58) and the bottom three bands sit on the
# brief's own anchors exactly.
BANDS = [
    ("masthead", 28, 146),
    ("timeline", 150, 172),
    ("region", 176, 198),
    ("stats", 202, 248),
    ("featured", 252, 558),
    ("grid", 562, 754),
    ("bottom", 760, 884),
    ("sure", 890, 908),
    ("datecheck", 914, 1000),
]
BAND = {name: (a, b) for name, a, b in BANDS}

REGIONS = ["MIDDLE EAST", "ASIA-PACIFIC", "EUROPE",
           "AMERICAS", "AFRICA", "GLOBAL"]

DATE_STR = "Thursday 26 November 2026"


def all_stories():
    return FEATURED + GRID + BRIEFS


def region_counts():
    counts = dict((r, 0) for r in REGIONS)
    for s in all_stories():
        counts[s["region"]] += 1
    return counts


# ------------------------------------------------- stage c: the top bands
def draw_masthead(d):
    top, bot = BAND["masthead"]
    tracked(d, X0, top + 4, "THE DAILY ATLAS", font(SANS_B, 10),
            HARBOUR, track=1.7, tag="mast.name")
    tracked(d, X1, top + 5,
            "%d STORIES · HARBOUR EDITION" % len(all_stories()),
            font(SANS_B, 9), MUTED, track=1.3, tag="mast.edition",
            align="right")

    f = fit_size(d, DATE_STR, 940, SERIF_B, 62, 40, "mast.date")
    w, h, _ = tsize(d, DATE_STR, f)
    line(d, 512, top + 22, DATE_STR, f, INK, "mast.date", align="center")

    d.rectangle((X0, 124, X1, 127), fill=HARBOUR)
    hairline(d, X0, 130, X1, BRASS, 1)

    tracked(d, X0, 134, "WEDNESDAY 25 NOVEMBER 2026 · COMPILED FROM WIRE COPY",
            font(SANS, 8), MUTED, track=0.9, tag="mast.sub")
    tracked(d, X1, 134,
            "%d FEATURED · %d GRID · %d BRIEFS"
            % (len(FEATURED), len(GRID), len(BRIEFS)),
            font(SANS, 8), MUTED, track=0.9, tag="mast.counts",
            align="right")
    return f


def draw_timeline(d):
    top, bot = BAND["timeline"]
    tracked(d, X0, top, "UTC · WEDNESDAY 25 NOVEMBER 2026",
            font(SANS_B, 8), HARBOUR, track=1.1, tag="tl.label")
    tracked(d, X1, top, "EVERY STORY BROKE INSIDE THIS WINDOW",
            font(SANS, 8), MUTED, track=0.9, tag="tl.note", align="right")

    ry = 163
    d.line([(X0, ry), (X1, ry)], fill=RULE, width=1)
    for hour in range(0, 25, 3):
        x = X0 + (X1 - X0) * hour / 24.0
        d.line([(x, ry - 4), (x, ry)], fill=BRASS, width=1)
        lab = "%02d" % hour
        f = font(SANS, 7)
        if hour == 24:
            line(d, X1, ry + 2, lab, f, MUTED, "tl.h24", align="right")
        else:
            line(d, x, ry + 2, lab, f, MUTED, "tl.h%d" % hour, align="center")


def draw_region_bar(d):
    top, bot = BAND["region"]
    counts = region_counts()
    assert sum(counts.values()) == len(all_stories()) == 23, \
        "region counts must sum to 23, got %r" % counts

    # Width is proportional to the story count, but never narrower than the
    # label needs; then the whole run is normalised back onto the column.
    gap = 4
    avail = COLW - gap * (len(REGIONS) - 1)
    raw = []
    for r in REGIONS:
        need = (twidth(d, r, font(SANS_B, 9)) +
                twidth(d, str(counts[r]), font(SANS_B, 11)) + 30)
        raw.append(max(avail * counts[r] / 23.0, need))
    scale = avail / sum(raw)
    widths = [w * scale for w in raw]

    x = float(X0)
    for r, w in zip(REGIONS, widths):
        box = (int(round(x)), top, int(round(x + w)), bot)
        d.rounded_rectangle(box, radius=2, fill=CREAM, outline=RULE, width=1)
        num = str(counts[r])
        fn = font(SANS_B, 11)
        nw = twidth(d, num, fn)
        # the label gets the segment minus the count, minus both insets
        labw = w - nw - 22
        f = fit_size(d, r, labw, SANS_B, 9, 6, "region." + r)
        tracked(d, box[0] + 7, top + 6, r, f, INK, track=0.6,
                tag="region.%s" % r)
        line(d, box[2] - 7, top + 4, num, fn, HARBOUR,
             "region.%s.n" % r, align="right")
        x += w + gap


def draw_stats(d):
    top, bot = BAND["stats"]
    n = len(STATS)
    gap = 8
    cw = (COLW - gap * (n - 1)) / float(n)
    for i, (value, caption) in enumerate(STATS):
        cx0 = X0 + i * (cw + gap)
        cx1 = cx0 + cw
        d.rectangle((int(cx0), top, int(cx0) + 3, bot), fill=BRASS)
        fv = fit_size(d, value, cw - 10, SERIF_B, 22, 14, "stat.v%d" % i)
        line(d, cx0 + 9, top - 1, value, fv, HARBOUR, "stat.v%d" % i)

        # The caption must wrap to at most two lines, at the largest size
        # between 8 and 10 that does so.  If no size works the wording is
        # too long and this raises rather than shrinking below 8px.
        chosen = None
        for size in (10, 9, 8):
            fc = font(SANS, size)
            ls = wrap(d, caption, fc, cw - 10)
            if len(ls) <= 2:
                chosen = (fc, ls)
                break
        if chosen is None:
            raise ValueError("stat caption needs more than two lines at 8px: %r"
                             % caption)
        fc, ls = chosen
        block(d, cx0 + 9, top + 22, ls, fc, INK, lh=fc.size + 2,
              tag="stat.c%d" % i)


# ------------------------------------------- stage d: featured and the grid
FEAT_W = 314
FEAT_ART_H = 141
FEAT_GAP = 13


def draw_featured(d):
    top, bot = BAND["featured"]
    colw = (COLW - 2 * FEAT_GAP) / 3.0
    assert abs(colw - FEAT_W) < 1.0, "featured column is %.1f, art is %d" \
        % (colw, FEAT_W)
    for i, s in enumerate(FEATURED):
        x0 = int(round(X0 + i * (colw + FEAT_GAP)))
        x1 = x0 + FEAT_W
        d.rectangle((x0, top, x1, bot), fill=CREAM)
        d.rectangle((x0, top, x1, top + 3), fill=HARBOUR)

        # kicker row: numeral, region, topic, confidence
        fn = font(SERIF_B, 15)
        line(d, x0 + 9, top + 9, str(s["num"]), fn, HARBOUR,
             "feat%d.num" % s["num"])
        kx = x0 + 9 + twidth(d, str(s["num"]), fn) + 7
        fk = fit_size(d, s["region"], x1 - kx - 8, SANS_B, 8, 7,
                      "feat%d.reg" % s["num"])
        tracked(d, kx, top + 13, s["region"], fk, HARBOUR, track=0.9,
                tag="feat%d.reg" % s["num"])
        tracked(d, x1 - 9, top + 13, s["sure"], font(SANS_B, 7), MUTED,
                track=0.8, tag="feat%d.sure" % s["num"], align="right")

        ay = top + 28
        PAGE[0].paste(art(s["art"], FEAT_W, FEAT_ART_H), (x0, ay))
        d.rectangle((x0, ay, x1 - 1, ay + FEAT_ART_H - 1),
                    outline=RULE, width=1)

        ty = ay + FEAT_ART_H + 7
        tracked(d, x0 + 9, ty, s["place"], font(SANS_B, 8), BRASS,
                track=1.0, tag="feat%d.place" % s["num"])

        # headline: largest size 19..14 that wraps to at most three lines
        chosen = None
        for size in (19, 18, 17, 16, 15, 14):
            fh = font(SERIF_B, size)
            ls = wrap(d, s["headline"], fh, FEAT_W - 18)
            if len(ls) <= 3:
                chosen = (fh, ls)
                break
        if chosen is None:
            raise ValueError("featured headline needs >3 lines: %r"
                             % s["headline"])
        fh, ls = chosen
        hy = ty + 12
        hy = block(d, x0 + 9, hy, ls, fh, INK, lh=fh.size + 2,
                   tag="feat%d.head" % s["num"])

        # dek: 11px sans, wrapped; must not run past the band
        fd = font(SANS, 11)
        dl = wrap(d, s["dek"], fd, FEAT_W - 18)
        block(d, x0 + 9, hy + 4, dl, fd, INK, lh=14,
              tag="feat%d.dek" % s["num"])


GRID_COLS = 3
TILE_GAP_Y = 5
STRIP_W = 62
# tile height is derived from the band so four rows always fit exactly
TILE_H = (BAND["grid"][1] - BAND["grid"][0] - 3 * TILE_GAP_Y) // 4
STRIP_H = TILE_H - 8


def draw_grid(d):
    top, bot = BAND["grid"]
    gap = 6
    tw = (COLW - gap * (GRID_COLS - 1)) / float(GRID_COLS)
    assert len(GRID) == 12
    for i, s in enumerate(GRID):
        r, c = divmod(i, GRID_COLS)
        x0 = int(round(X0 + c * (tw + gap)))
        y0 = top + r * (TILE_H + TILE_GAP_Y)
        x1 = int(round(x0 + tw))
        y1 = y0 + TILE_H
        d.rectangle((x0, y0, x1, y1), fill=CREAM)
        d.rectangle((x0, y0, x0 + 2, y1), fill=HARBOUR)

        PAGE[0].paste(art(s["art"], STRIP_W, STRIP_H, focus=0.5),
                      (x0 + 5, y0 + 4))

        fn = font(SERIF_B, 12)
        nx = x0 + 5 + STRIP_W + 6
        line(d, nx, y0 + 5, str(s["num"]), fn, HARBOUR,
             "tile%d.num" % s["num"])
        tx = nx + twidth(d, str(s["num"]), fn) + 5

        # 11px is the headline floor; measured, 10 of the 12 headlines still
        # set on one line at this size and the two long ones (11, 14) wrap to
        # two.  The stack (headline + place) is centred in the tile with a
        # fixed gap, so a two-line tile and a one-line tile carry the same
        # optical margins instead of the place line crowding the second
        # headline line while the one-line tiles float high in the box.
        fh = font(SANS_B, 11)
        hl = wrap(d, s["headline"], fh, x1 - tx - 5)
        if len(hl) > 2:
            raise ValueError("tile headline needs >2 lines: %r" % s["headline"])

        fp = fit_size(d, s["place"], x1 - tx - 6, SANS, 8, 7,
                      "tile%d.place" % s["num"])
        lh = fh.size + 2
        gap = 3
        stack = len(hl) * lh + gap + tsize(d, s["place"], fp)[1]
        pad = max(2, int(round((TILE_H - stack) / 2.0)))
        by = block(d, tx, y0 + pad, hl, fh, INK, lh=lh,
                   tag="tile%d.head" % s["num"])
        line(d, tx, by + gap, s["place"], fp, MUTED,
             "tile%d.place" % s["num"])


# ---------------------------------------------------------------- the map
# Coarse coastlines, typed here as lon/lat pairs.  This is a locator map, not
# an atlas: it exists so that 23 numbered pins can be read against a shape the
# eye recognises.  No geodata is imported from anywhere.
LAND_SHAPES = [
    # North America
    [(-168, 65), (-160, 71), (-140, 70), (-125, 70), (-110, 68), (-95, 68),
     (-80, 70), (-65, 60), (-55, 50), (-60, 45), (-70, 42), (-75, 35),
     (-81, 25), (-90, 29), (-97, 26), (-105, 20), (-115, 30), (-125, 40),
     (-124, 48), (-135, 58), (-150, 60), (-165, 60)],
    # Central America
    [(-92, 16), (-84, 15), (-78, 8), (-83, 8), (-88, 13)],
    # South America
    [(-78, 8), (-70, 11), (-60, 10), (-50, 0), (-35, -6), (-38, -15),
     (-48, -25), (-58, -38), (-65, -45), (-70, -55), (-75, -50), (-73, -40),
     (-71, -30), (-70, -18), (-78, -5)],
    # Africa
    [(-17, 15), (-10, 5), (0, 5), (8, 4), (9, -1), (12, -6), (13, -17),
     (18, -28), (20, -35), (27, -34), (33, -26), (40, -16), (41, -5),
     (51, 12), (44, 12), (43, 15), (35, 22), (32, 31), (25, 32), (10, 37),
     (0, 36), (-10, 30), (-17, 21)],
    # Europe and Asia
    [(-10, 36), (-9, 43), (-2, 43), (-5, 48), (2, 51), (5, 53), (8, 55),
     (10, 58), (5, 62), (15, 69), (28, 71), (40, 68), (60, 70), (75, 73),
     (100, 76), (130, 72), (160, 70), (180, 66), (170, 60), (160, 60),
     (155, 50), (140, 45), (130, 40), (122, 32), (120, 22), (108, 15),
     (105, 10), (100, 5), (98, 12), (90, 22), (80, 15), (75, 22), (68, 24),
     (60, 25), (57, 22), (50, 28), (44, 38), (35, 36), (28, 41), (24, 40),
     (20, 42), (18, 40), (13, 45), (12, 38), (6, 43), (0, 39)],
    # Britain
    [(-5, 50), (-3, 58), (0, 54), (1, 51)],
    # Iceland
    [(-24, 65), (-14, 66), (-18, 63)],
    # Japan
    [(130, 31), (135, 34), (140, 36), (142, 40), (145, 44), (141, 45),
     (139, 38), (136, 35), (132, 33)],
    # Indonesia and New Guinea
    [(95, 5), (105, 0), (115, -3), (125, -8), (135, -3), (145, -6),
     (150, -10), (140, -9), (130, -8), (120, -9), (110, -8), (100, 0)],
    # Australia
    [(114, -22), (113, -26), (118, -35), (129, -32), (137, -35), (146, -39),
     (153, -28), (146, -19), (142, -11), (132, -12), (126, -14), (122, -17)],
    # New Zealand
    [(173, -35), (178, -38), (174, -41), (170, -46), (167, -45), (171, -41)],
    # Madagascar
    [(44, -16), (50, -15), (48, -25), (44, -22)],
]

MAP_BOX = (580, 762, 996, 882)


def make_map_projector(box, pad=9):
    """Linear lon/lat -> page mapping fitted to the stories actually on the
    page, so the pins fill the panel instead of huddling in one corner."""
    x0, y0, x1, y1 = box
    lats = [s["lat"] for s in all_stories()]
    lons = [s["lon"] for s in all_stories()]
    lo_lon, hi_lon = min(lons) - 12, max(lons) + 10
    lo_lat, hi_lat = min(lats) - 12, max(lats) + 10
    sx = (x1 - x0 - 2 * pad) / (hi_lon - lo_lon)
    sy = (y1 - y0 - 2 * pad) / (hi_lat - lo_lat)

    def project(lat, lon):
        return (x0 + pad + (lon - lo_lon) * sx,
                y1 - pad - (lat - lo_lat) * sy)
    return project, (lo_lon, hi_lon, lo_lat, hi_lat)


def place_pins(project, min_gap=15.0, rounds=400):
    """Project every story, then push apart any two pins closer than min_gap.

    A world map at this size puts Cairo, Jerusalem and Tartus within a few
    pixels of each other; the brief's rule is to nudge and assert, so the
    nudging is a relaxation that keeps each pin near its true position.
    """
    pins = []
    for s in all_stories():
        x, y = project(s["lat"], s["lon"])
        pins.append([x, y, s["num"]])

    x0, y0, x1, y1 = MAP_BOX
    for _ in range(rounds):
        moved = False
        for i in range(len(pins)):
            for j in range(i + 1, len(pins)):
                dx = pins[j][0] - pins[i][0]
                dy = pins[j][1] - pins[i][1]
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < min_gap:
                    if dist < 0.01:
                        dx, dy, dist = 1.0, 0.0, 1.0
                    push = (min_gap - dist) / 2.0 + 0.05
                    ux, uy = dx / dist, dy / dist
                    pins[i][0] -= ux * push
                    pins[i][1] -= uy * push
                    pins[j][0] += ux * push
                    pins[j][1] += uy * push
                    moved = True
        for p in pins:
            p[0] = max(x0 + 9, min(x1 - 9, p[0]))
            p[1] = max(y0 + 9, min(y1 - 9, p[1]))
        if not moved:
            break
    return pins


def draw_map(d):
    x0, y0, x1, y1 = MAP_BOX
    d.rectangle(MAP_BOX, fill=PAPER, outline=RULE, width=1)
    project, bounds = make_map_projector(MAP_BOX)

    for shape in LAND_SHAPES:
        pts = [project(lat, lon) for lon, lat in shape]
        d.polygon(pts, fill=LAND, outline=(178, 194, 186))

    tracked(d, x0 + 6, y0 + 4, "WHERE THE 23 STORIES ARE",
            font(SANS_B, 8), HARBOUR, track=1.0, tag="map.title")

    pins = place_pins(project)
    assert len(pins) == 23

    for px, py, num in pins:
        r = 7
        d.ellipse((px - r, py - r, px + r, py + r), fill=HARBOUR,
                  outline=BRASS, width=1)
        s = str(num)
        f = font(SANS_B, 9)
        w = twidth(d, s, f)
        box = d.textbbox((0, 0), s, font=f)
        line(d, px - w / 2.0, py - (box[3] - box[1]) / 2.0 - box[1] - 0.5,
             s, f, PAPER, "map.pin%d" % num)

    # the count label must equal the pins drawn and the pool count
    lab = "%d STORIES, %d PINS" % (len(all_stories()), len(pins))
    tracked(d, x1 - 6, y1 - 11, lab, font(SANS_B, 8), HARBOUR,
            track=0.9, tag="map.count", align="right")
    return pins


def draw_sure(d):
    top, bot = BAND["sure"]
    x = X0
    tracked(d, x, top, "HOW SURE", font(SANS_B, 8), HARBOUR, track=1.0,
            tag="sure.title")
    x += twidth(d, "HOW SURE", font(SANS_B, 8)) + 14
    for key, definition in SURE_KEYS:
        fk = font(SANS_B, 8)
        w = twidth(d, key, fk)
        line(d, x, top, key, fk, HARBOUR, "sure.%s" % key)
        x += w + 4
        fd = font(SANS, 8)
        wd = twidth(d, definition, fd)
        line(d, x, top, definition, fd, INK, "sure.%s.d" % key)
        x += wd + 12


def draw_datecheck(d):
    top, bot = BAND["datecheck"]
    d.rectangle((X0, top, X1, bot), fill=CREAM, outline=RULE, width=1)
    d.rectangle((X0, top, X0 + 3, bot), fill=BRASS)

    tw, _th = tracked(d, X0 + 12, top + 7, "DATE CHECK", font(SANS_B, 10),
                      HARBOUR, track=1.4, tag="dc.title")
    tracked(d, X0 + 12 + tw + 12, top + 9,
            "OTHER DAYS' STORIES, LEFT OUT ON PURPOSE · WHAT IS STILL OPEN",
            font(SANS, 7), MUTED, track=0.7, tag="dc.note")

    colw = (COLW - 34) / 2.0
    left_x = X0 + 12
    right_x = X0 + 12 + colw + 10
    fh = font(SANS_B, 8)
    fb = font(SANS, 8)

    y = top + 20
    tracked(d, left_x, y, "LEFT OUT · 6", font(SANS_B, 8), BRASS,
            track=0.9, tag="dc.h1")
    tracked(d, right_x, y, "NOT YET · 6", font(SANS_B, 8), BRASS,
            track=0.9, tag="dc.h2")

    rows = top + 27
    lead = 9
    for i, (lab, txt) in enumerate(DATE_LEFT_OUT):
        yy = rows + i * lead
        line(d, left_x, yy, lab, fh, HARBOUR, "dc.lo%d.date" % i)
        line(d, left_x + twidth(d, lab, fh) + 4, yy, txt, fb, INK,
             "dc.lo%d" % i)
    for i, (lab, txt) in enumerate(DATE_NOT_YET):
        yy = rows + i * lead
        line(d, right_x, yy, lab, fh, HARBOUR, "dc.ny%d.date" % i)
        line(d, right_x + twidth(d, lab, fh) + 4, yy, txt, fb, INK,
             "dc.ny%d" % i)

    return rows + 6 * lead


BRIEF_COLS = 2
BRIEF_ROWS = 4


def draw_briefs(d):
    top, bot = BAND["bottom"]
    left_x1 = 556
    gap = 14
    colw = (left_x1 - X0 - gap) / 2.0
    assert len(BRIEFS) == 8

    tracked(d, X0, top, "ALSO ON THE WIRE · EIGHT BRIEFS, CONTINUING THE NUMBERS",
            font(SANS_B, 8), HARBOUR, track=1.1, tag="briefs.title")
    hairline(d, X0, top + 11, left_x1, BRASS, 1)

    ry0 = top + 14
    rowh = (bot - ry0) / float(BRIEF_ROWS)
    assert rowh >= 27.0, "briefs rows are %.1fpx, need 27" % rowh
    for i, s in enumerate(BRIEFS):
        r, c = divmod(i, BRIEF_COLS)
        x0 = X0 + c * (colw + gap)
        y0 = int(round(ry0 + r * rowh))
        tag = "brief%d" % s["num"]

        # Header line: the story's numeral and its place, in harbour blue.
        fn = font(SANS_B, 9)
        num = str(s["num"])
        line(d, x0, y0, num, fn, HARBOUR, tag + ".num")
        tx = x0 + twidth(d, num, fn) + 5
        fp = fit_size(d, s["place"], colw - (tx - x0), SANS_B, 8, 7,
                      tag + ".place")
        line(d, tx, y0 + 1, s["place"], fp, HARBOUR, tag + ".place")

        # Body: two lines at 8px, leading 9, starting just under the header.
        # wrap() refuses to split a word and raises if the text cannot be
        # laid out, so nothing is ever cut.
        fb = font(SANS, 8)
        ls = wrap(d, s["text"], fb, colw)
        if len(ls) > 2:
            raise ValueError("%s needs %d lines in %.0fpx; tighten the wording"
                             % (tag, len(ls), colw))
        block(d, x0, y0 + 9, ls, fb, INK, lh=9, tag=tag + ".text")


# ------------------------------------------------------------ assertions
def check_bands():
    """Bands ordered, non-overlapping, inside the page."""
    prev_bot = None
    for name, a, b in BANDS:
        assert 0 <= a < b <= H, "%s band %d..%d is not inside the page" % (
            name, a, b)
        if prev_bot is not None:
            assert a >= prev_bot, "%s starts at %d, above the previous band's %d" \
                % (name, a, prev_bot)
        prev_bot = b


def check_regions():
    counts = region_counts()
    assert sum(counts.values()) == 23, "region counts sum to %d, not 23" \
        % sum(counts.values())
    assert len(all_stories()) == 23
    nums = sorted(s["num"] for s in all_stories())
    assert nums == list(range(1, 24)), "numerals are not exactly 1..23: %r" % nums
    for s in all_stories():
        assert s["region"] in REGIONS, "unknown region %r" % s["region"]


def check_numerals_drawn():
    """Each story carries exactly one printed numeral, and one map pin.

    Audited by tag rather than by string, because a bare "1" on the page can
    also be a region count or a stat; only these four tags are the numbering
    device.
    """
    page_nums, pin_nums = [], []
    for tag, _size in TYPE_SIZES:
        if tag.endswith(".num") and tag.split(".")[0][:4] in (
                "feat", "tile", "brie"):
            page_nums.append(int(tag.replace("feat", "").replace("tile", "")
                                 .replace("brief", "").split(".")[0]))
        elif tag.startswith("map.pin"):
            pin_nums.append(int(tag.replace("map.pin", "")))
    assert sorted(page_nums) == list(range(1, 24)), \
        "printed numerals are not 1..23 exactly once: %r" % sorted(page_nums)
    assert sorted(pin_nums) == list(range(1, 24)), \
        "map pins are not 1..23 exactly once: %r" % sorted(pin_nums)
    assert len(_DRAWS) == len(TYPE_SIZES)


def check_no_overlap():
    """No two text line-boxes intersect.  Boxes are compared with a 0.4px
    tolerance so that adjacent lines that merely touch do not fail."""
    boxes = LINE_BOXES
    for i in range(len(boxes)):
        ax0, ay0, ax1, ay1, at = boxes[i]
        for j in range(i + 1, len(boxes)):
            bx0, by0, bx1, by1, bt = boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > 0.4 and oy > 0.4:
                raise AssertionError(
                    "text overlap: %r (%.1f,%.1f,%.1f,%.1f) and %r "
                    "(%.1f,%.1f,%.1f,%.1f)"
                    % (at, ax0, ay0, ax1, ay1, bt, bx0, by0, bx1, by1))


# Which band each tag family belongs to.  Used by check_band_containment.
TAG_BAND = [
    ("mast.", "masthead"), ("tl.", "timeline"), ("region.", "region"),
    ("stat.", "stats"), ("feat", "featured"), ("tile", "grid"),
    ("brief", "bottom"), ("map.", "bottom"), ("sure.", "sure"),
    ("dc.", "datecheck"),
]


def band_of(tag):
    for prefix, name in TAG_BAND:
        if tag.startswith(prefix):
            return name
    raise AssertionError("text %r belongs to no band" % tag)


def check_band_containment():
    """Every line of type must sit inside the band that owns it.

    check_no_overlap compares text against text only, so a line that is
    overpainted by a panel rectangle drawn later in the render is invisible
    to it.  This is the guard for that failure: a dek that runs past its
    cream panel into the grid below now fails here instead of shipping.
    A 2px optical allowance is given at the top edge, where the stat values
    are nudged up to sit on the serif cap line; the bottom edge is strict,
    because that is the direction that eats the next band.
    """
    for x0, y0, x1, y1, tag in LINE_BOXES:
        name = band_of(tag)
        top, bot = BAND[name]
        assert y0 >= top - 2, "%r starts at %.1f, above the %s band (%d)" \
            % (tag, y0, name, top)
        assert y1 <= bot, "%r ends at %.1f, below the %s band (%d)" \
            % (tag, y1, name, bot)


def check_type_floor():
    """The law is about body copy: deks, headlines and brief text may not go
    below 11px.  Kickers, places, source lines, the stat captions and the
    DATE CHECK text are label/small-print sizes with their own 7-8px floors,
    and the briefs are explicitly allowed down to 8px."""
    body = []
    for tag, size in TYPE_SIZES:
        # block() files each wrapped line as "<tag>/<i>", so strip the line
        # suffix before testing the family.  Without this the tile headlines,
        # tagged "tile4.head/0", never matched ".head" and their 11px floor
        # was silently unenforced.
        base = tag.split("/")[0]
        if base.endswith((".dek", ".head")):
            body.append((tag, size, 11))
        elif base.startswith("brief") and base.endswith(".text"):
            body.append((tag, size, 8))
        elif base.startswith("stat.c"):
            body.append((tag, size, 8))
        else:
            body.append((tag, size, 7))
    for tag, size, floor in body:
        assert size >= floor, "%s drawn at %dpx (floor %d)" % (tag, size, floor)


def check_pins(pins):
    assert len(pins) == 23, "map drew %d pins, pool is 23" % len(pins)
    x0, y0, x1, y1 = MAP_BOX
    for px, py, num in pins:
        assert x0 <= px <= x1 and y0 <= py <= y1, \
            "pin %d at (%.1f,%.1f) is outside the map box" % (num, px, py)
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dx = pins[i][0] - pins[j][0]
            dy = pins[i][1] - pins[j][1]
            d2 = (dx * dx + dy * dy) ** 0.5
            assert d2 >= 14.0, "pins %d and %d are %.1fpx apart" % (
                pins[i][2], pins[j][2], d2)


def check_accent(page):
    """Accent-family pixels must stay under 12% of the page."""
    a = np.asarray(page.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    # harbour blue: blue clearly above red, mid-dark; brass: red>green>blue
    harbour = (b - r > 28) & (b > 60) & (r < 120)
    brass = (r - b > 55) & (g - b > 30) & (r > 110)
    frac = float((harbour | brass).mean())
    assert frac < 0.12, "accent family covers %.2f%% of the page (limit 12%%)" \
        % (frac * 100.0)
    return frac


def render():
    page = Image.new("RGB", (W, H), PAPER)
    PAGE[0] = page
    d = ImageDraw.Draw(page)

    check_bands()
    check_regions()

    draw_masthead(d)
    draw_timeline(d)
    draw_region_bar(d)
    draw_stats(d)
    draw_featured(d)
    draw_grid(d)
    draw_briefs(d)
    pins = draw_map(d)
    draw_sure(d)
    dc_bottom = draw_datecheck(d)          # DATE CHECK is drawn last

    # clearance above DATE CHECK: no earlier band's ink may cross into it,
    # and DATE CHECK's own ink must stay inside its box
    top, bot = BAND["datecheck"]
    for x0, y0, x1, y1, tag in LINE_BOXES:
        if tag.startswith("dc."):
            assert y0 >= top and y1 <= bot, \
                "DATE CHECK line %r leaves its box (%.1f..%.1f)" % (tag, y0, y1)
        else:
            assert y1 <= top - 2, \
                "%r runs to %.1f, into the DATE CHECK band at %d" % (tag, y1, top)
    assert dc_bottom <= bot - 2, "DATE CHECK ink runs to %d, box ends %d" % (
        dc_bottom, bot)

    check_numerals_drawn()
    check_no_overlap()
    check_band_containment()
    check_type_floor()
    check_pins(pins)
    frac = check_accent(page)

    page.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s  %d bytes  accent %.2f%%" % (OUT, size, frac * 100.0))
    assert size <= 1048576, "entry.png is %d bytes, over 1 MiB" % size
    return page


if __name__ == "__main__":
    render()
