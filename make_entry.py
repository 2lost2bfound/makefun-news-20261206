#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page.

Build-time only. Pillow, embedded story data, no clock, no randomness, no
network. Renders at 3x (3072x3072) and downsamples once to entry.png.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1024
S = 3
CW, CH = W * S, H * S
MARGIN = 14

PAPER = (233, 231, 223)
INK = (20, 20, 15)
GREY = (110, 107, 97)
RED = (198, 58, 43)

FONT_PATHS = {
    "head": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "head_obl": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "serif_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "serif_it": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "mono_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
_FONTS = {}


def F(kind, size):
    key = (kind, round(size, 2))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(FONT_PATHS[kind], max(1, int(round(size * S))))
    return _FONTS[key]


def TW(text, kind, size):
    return F(kind, size).getlength(text) / S


# ---------------------------------------------------------------- story data
# 24 verified stories. No facts beyond the supplied brief.
STORIES = [
    dict(n=1, region="UNITED STATES", city="WASHINGTON",
         title="Waltz named White House press secretary",
         line="UN ambassador Waltz takes the White House podium.",
         source="NBC NEWS", time="01:39Z", glyph="podium"),
    dict(n=2, region="UNITED STATES", city="WASHINGTON",
         title="Fort Hood shooter executed by firing squad",
         line="Nidal Hasan, the 2009 Fort Hood killer, is executed by firing squad.",
         source="N.Y. TIMES", time="00:31Z", glyph="gavel"),
    dict(n=3, region="UNITED STATES", city="NEW YORK",
         title="Marchers honour chef killed on subway",
         line="Marchers cross Brooklyn Bridge for a chef killed on the subway.",
         source="AL JAZEERA", time="01:09Z", glyph="bridge"),
    dict(n=4, region="UNITED STATES", city="WASHINGTON",
         title="CIA chief: Russia cannot end the war this winter",
         line="Moscow lacks the force to end the war this winter, CIA says.",
         source="AP", time="02:36Z", glyph="dish"),
    dict(n=5, region="UNITED STATES", city="SACRAMENTO",
         title="Trump renames landmarks for John Wayne",
         line="Two California landmarks renamed for the actor John Wayne.",
         source="NPR", time="00:28Z", glyph="hat"),
    dict(n=6, region="IRAN", city="STRAIT OF HORMUZ",
         title="F-16 loss near Hormuz probed as friendly fire",
         line="The US fighter that went down near the Strait of Hormuz is being "
              "investigated as a friendly-fire loss, as Tehran says its own air "
              "defences fired.",
         source="STUFF, AL JAZEERA", time="02:15Z", glyph="jet"),
    dict(n=7, region="UNITED KINGDOM", city="LONDON",
         title="MI6 chief warns of AI's catastrophic risk",
         line="MI6 chief: AI poses catastrophic risk; Russia not inexorable.",
         source="REUTERS", time="01:22Z", glyph="eye"),
    dict(n=8, region="UKRAINE", city="KYIV",
         title="Strike hits cruise-missile fuel plant",
         line="Drones hit Redkino, the plant fuelling Russian cruise missiles.",
         source="REUTERS", time="OVERNIGHT", glyph="flame"),
    dict(n=9, region="CHINA", city="BEIJING",
         title="Tunnel fire kills 26",
         line="Road-tunnel fire kills 26 in one of the year's worst accidents.",
         source="AP", time="02:19Z", glyph="tunnel"),
    dict(n=10, region="PAKISTAN", city="QUETTA",
         title="Mine camp attack kills eight hostages",
         line="Eight hostages killed at a Balochistan mine; all attackers dead.",
         source="AP, GUARDIAN", time="02:15Z", glyph="pickaxe"),
    dict(n=11, region="NIGERIA", city="JOS",
         title="Plateau attacks death toll reaches 62",
         line="Plateau toll rises to 62; governors suspend their campaigns.",
         source="THISDAY", time="03:21Z", glyph="pin"),
    dict(n=12, region="INDIA", city="NEW DELHI",
         title="Opposition targets government over short winter session",
         line="Opposition: 21 December session leaves too little scrutiny time.",
         source="HINDUSTAN TIMES", time="01:11Z", glyph="ballot"),
    dict(n=13, region="KENYA", city="NAIROBI",
         title="MPs clash over Sh13.1 trillion debt",
         line="MPs trade accusations over Sh13.1 trillion public debt.",
         source="THE STANDARD", time="03:00Z", glyph="banknote"),
    dict(n=14, region="NEW ZEALAND", city="WELLINGTON",
         title="Luxon takes the finance portfolio",
         line="Luxon becomes acting finance minister in a cabinet reshuffle.",
         source="RNZ", time="03:35Z", glyph="fern"),
    dict(n=15, region="AUSTRALIA", city="MELBOURNE",
         title="Two dead as boat capsizes off Victoria",
         line="Two die as a boat capsizes near Barwon Heads, Victoria.",
         source="NINE", time="01:59Z", glyph="boat"),
    dict(n=16, region="CANADA", city="OTTAWA",
         title="Interac breach widens a wave of hacks",
         line="Interac cyberattack adds to breaches at banks and retailers.",
         source="GLOBE & MAIL", time="00:21Z", glyph="chain"),
    dict(n=17, region="SINGAPORE", city="SINGAPORE",
         title="Standard Chartered apps down for hours",
         line="Standard Chartered's Singapore banking apps down for hours.",
         source="CNA", time="00:23Z", glyph="phone"),
    dict(n=18, region="EUROPE", city="DUBLIN",
         title="Woman to return over rape claim",
         line="French woman accused of a false rape claim likely to return.",
         source="IRISH INDEP.", time="00:00Z", glyph="document"),
    dict(n=19, region="SCIENCE", city="PARIS",
         title="Gaia maps two billion stars",
         line="Gaia's new map of two billion stars sharpens Milky Way history.",
         source="SCIENCE X", time="03:30Z", glyph="stars"),
    dict(n=20, region="SCIENCE", city="BEIJING",
         title="Tianwen-2 takes its first asteroid sample",
         line="Tianwen-2 takes its first sample from a near-Earth asteroid.",
         source="CCTV", time="01:31Z", glyph="asteroid"),
    dict(n=21, region="SPACE", city="VANDENBERG",
         title="Spy satellites launched for the NRO",
         line="SpaceX launches a classified NRO spy-satellite batch.",
         source="SPACE.COM", time="02:41Z", glyph="satellite"),
    dict(n=22, region="HEALTH", city="GENEVA",
         title="WHO links cannabis smoke to cancer",
         line="WHO says smoking cannabis is likely to cause cancer.",
         source="PRESSREADER", time="00:42Z", glyph="virus"),
    dict(n=23, region="TECHNOLOGY", city="WASHINGTON",
         title="Nvidia's Huang faces the Senate",
         line="Huang's Senate turn previews scrutiny of chips and AI.",
         source="BBC", time="01:04Z", glyph="chip"),
    dict(n=24, region="CULTURE", city="NEW YORK",
         title="Marlyne Barrett dies at 48",
         line="Chicago Med's Marlyne Barrett dies at 48 after a brief illness.",
         source="NYT", time="01:37Z", glyph="reel"),
]

BY_N = {s["n"]: s for s in STORIES}
LEAD = BY_N[6]
FEATURES = [BY_N[2], BY_N[4], BY_N[7], BY_N[11]]
GRID_COLS = [
    [BY_N[n] for n in (1, 3, 8, 9, 12, 16, 19)],
    [BY_N[n] for n in (5, 10, 13, 15, 18, 20, 22)],
    [BY_N[n] for n in (14, 17, 21, 23, 24)],
]


# ---------------------------------------------------------------- text utils
def wrap(text, kind, size, maxw):
    """Greedy word wrap with char-splitting; avoids one-word widows."""
    f = F(kind, size)

    def wd(t):
        return f.getlength(t) / S

    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if wd(trial) <= maxw:
            cur = trial
            continue
        if cur:
            lines.append(cur)
            cur = ""
        if wd(word) <= maxw:
            cur = word
            continue
        part = ""
        for ch in word:
            if wd(part + ch) <= maxw:
                part += ch
            else:
                if part:
                    lines.append(part)
                part = ch
        cur = part
    if cur:
        lines.append(cur)

    # widow repair: if the last line is a single short word, pull one down.
    if len(lines) > 1 and len(lines[-1].split()) == 1 and len(lines[-1]) <= 12:
        prev = lines[-2].split()
        if len(prev) > 1:
            trial = prev[-1] + " " + lines[-1]
            if wd(trial) <= maxw:
                lines[-2] = " ".join(prev[:-1])
                lines[-1] = trial
    return lines


def fit_para(text, kind, maxw, max_lines, sizes):
    for size in sizes:
        lines = wrap(text, kind, size, maxw)
        if len(lines) <= max_lines:
            return size, lines
    size = sizes[-1]
    lines = wrap(text, kind, size, maxw)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and F(kind, size).getlength(lines[-1] + "\u2026") / S > maxw:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1] + "\u2026"
    return size, lines


def fit_head(text, kind, maxw, max_lines, sizes, tight=0.975):
    """Largest size that wraps within max_lines and keeps clear of the rule."""
    for size in sizes:
        lines = wrap(text, kind, size, maxw)
        if len(lines) <= max_lines and max(TW(ln, kind, size) for ln in lines) <= maxw * tight:
            return size, lines
    for size in sizes:
        lines = wrap(text, kind, size, maxw)
        if len(lines) <= max_lines:
            return size, lines
    return fit_para(text, kind, maxw, max_lines, sizes)


def fit_one(text, kind, maxw, sizes, tight=0.982):
    for size in sizes:
        if TW(text, kind, size) <= maxw * tight:
            return size
    size = sizes[-1]
    while text and TW(text + "\u2026", kind, size) > maxw:
        text = text[:-1]
    return size


def text(d, xy, s, kind, size, fill=INK, tracking=0.0):
    x, y = xy
    if tracking:
        f = F(kind, size)
        cx = x
        for ch in s:
            d.text((int(round(cx * S)), int(round(y * S))), ch, font=f, fill=fill)
            cx += f.getlength(ch) / S + tracking
    else:
        d.text((int(round(x * S)), int(round(y * S))), s, font=F(kind, size), fill=fill)


def text_right(d, xr, y, s, kind, size, fill=INK):
    text(d, (xr - TW(s, kind, size), y), s, kind, size, fill)


def tracked_width(s, kind, size, tracking):
    f = F(kind, size)
    return sum(f.getlength(ch) / S for ch in s) + tracking * (len(s) - 1)


def rect(d, box, fill=None, outline=None, width=1.0):
    d.rectangle([int(round(box[0] * S)), int(round(box[1] * S)),
                 int(round(box[2] * S)), int(round(box[3] * S))],
                fill=fill, outline=outline, width=max(1, int(round(width * S))))


def line(d, xy, fill=INK, width=1.0):
    d.line([int(round(xy[0] * S)), int(round(xy[1] * S)),
            int(round(xy[2] * S)), int(round(xy[3] * S))],
           fill=fill, width=max(1, int(round(width * S))))


# ---------------------------------------------------------------- halftone
def _dots(mask, spacing, radius):
    w, h = mask.size
    pat = Image.new("L", (w, h), 0)
    tile = Image.new("L", (spacing, spacing), 0)
    td = ImageDraw.Draw(tile)
    c = spacing / 2.0
    td.ellipse((c - radius, c - radius, c + radius, c + radius), fill=255)
    for yy in range(0, h, spacing):
        for xx in range(0, w, spacing):
            pat.paste(tile, (xx, yy))
    return ImageChops.multiply(mask, pat)


def ht_poly(img, pts, spacing=7, radius=2.3, color=GREY):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0 = max(0, int(min(xs)))
    y0 = max(0, int(min(ys)))
    x1 = min(CW, int(max(xs)) + 1)
    y1 = min(CH, int(max(ys)) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).polygon([(int(x - x0), int(y - y0)) for x, y in pts], fill=255)
    mask = _dots(mask, spacing, radius)
    layer = Image.new("RGB", mask.size, color)
    img.paste(layer, (x0, y0), mask)


def ht_ellipse(img, box, spacing=7, radius=2.3, color=GREY):
    x0 = max(0, int(box[0]))
    y0 = max(0, int(box[1]))
    x1 = min(CW, int(box[2]) + 1)
    y1 = min(CH, int(box[3]) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).ellipse((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0), fill=255)
    mask = _dots(mask, spacing, radius)
    layer = Image.new("RGB", mask.size, color)
    img.paste(layer, (x0, y0), mask)


# ---------------------------------------------------------------- lead scene
def lead_scene(img, x0, y0, w, h):
    d = ImageDraw.Draw(img)

    def P(u, v):
        return (int(round((x0 + u * w) * S)), int(round((y0 + v * h) * S)))

    def L(a, b, c, e, width=1.2, fill=INK):
        d.line([P(a, b), P(c, e)], fill=fill, width=max(1, int(round(width * S))))

    def POLY(pts, fill=None, outline=INK, width=1.2):
        d.polygon([P(u, v) for u, v in pts], fill=fill, outline=outline,
                  width=max(1, int(round(width * S))))

    def ELL(u0, v0, u1, v1, fill=None, outline=INK, width=1.2):
        d.ellipse([P(u0, v0), P(u1, v1)], fill=fill, outline=outline,
                  width=max(1, int(round(width * S))))

    # sky marks: thin weather strokes
    for i, (u, v, ln) in enumerate([(0.05, 0.12, 0.13), (0.06, 0.17, 0.09),
                                    (0.79, 0.10, 0.10), (0.80, 0.14, 0.06)]):
        L(u, v, u + ln, v, 0.8, GREY)

    # low sun disc, outlined, half-tone filled
    ht_ellipse(img, (P(0.66, 0.08)[0], P(0.66, 0.08)[1], P(0.80, 0.30)[0], P(0.80, 0.30)[1]),
               spacing=8, radius=2.0)
    ELL(0.66, 0.08, 0.80, 0.30, fill=None, outline=INK, width=1.3)

    # billowing smoke: halftone puffs, still flat two-ink
    def PUFF(u, v, rpix, spacing=7):
        cx = (x0 + u * w) * S
        cy = (y0 + v * h) * S
        r = rpix * S
        ht_ellipse(img, (cx - r, cy - r, cx + r, cy + r), spacing=spacing, radius=2.3)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK,
                  width=max(1, int(round(0.9 * S))))

    plume1 = [(0.245, 0.550, 9), (0.255, 0.495, 11), (0.275, 0.442, 13),
              (0.312, 0.392, 13), (0.355, 0.348, 11), (0.400, 0.315, 9),
              (0.442, 0.298, 6)]
    for u, v, r in plume1:
        PUFF(u, v, r)
    plume2 = [(0.635, 0.550, 7), (0.650, 0.500, 9), (0.678, 0.455, 9),
              (0.712, 0.420, 7), (0.738, 0.402, 5)]
    for u, v, r in plume2:
        PUFF(u, v, r, spacing=6)

    # horizon and a halftone haze band
    L(0.0, 0.56, 1.0, 0.56, 1.5)
    ht_poly(img, [P(0.0, 0.56), P(1.0, 0.56), P(1.0, 0.67), P(0.0, 0.67)],
            spacing=8, radius=2.0)
    L(0.0, 0.67, 1.0, 0.67, 0.8, GREY)

    # sea: ink wave dashes, heavier near the bottom
    for row in range(7):
        v = 0.585 + row * 0.058
        step = 0.055 + (row % 3) * 0.012
        u = 0.015 + ((row * 0.037) % 0.05)
        while u < 0.985:
            L(u, v, u + step, v, 0.75, INK)
            u += step + 0.026

    # ---- tanker, port side of frame
    hull = [(0.02, 0.655), (0.47, 0.655), (0.50, 0.705), (0.48, 0.775),
            (0.44, 0.805), (0.07, 0.805), (0.025, 0.765)]
    ht_poly(img, [P(u, v) for u, v in [(0.02, 0.705), (0.48, 0.705), (0.44, 0.805), (0.07, 0.805)]],
            spacing=5, radius=2.2)
    POLY(hull, fill=None, outline=INK, width=1.5)
    L(0.02, 0.705, 0.485, 0.705, 1.4)
    # deck rail
    L(0.06, 0.640, 0.45, 0.640, 1.2)
    for i in range(11):
        u = 0.075 + i * 0.034
        L(u, 0.640, u, 0.655, 0.8)
    # stern house and funnel
    rect(d, (x0 + 0.395 * w, y0 + 0.545 * h, x0 + 0.462 * w, y0 + 0.655 * h),
         fill=INK, outline=INK, width=1.0)
    rect(d, (x0 + 0.414 * w, y0 + 0.505 * h, x0 + 0.441 * w, y0 + 0.552 * h),
         fill=INK, outline=INK, width=1.0)
    for i in range(4):
        u = 0.407 + (i % 2) * 0.020
        v = 0.585 + (i // 2) * 0.026
        rect(d, (x0 + u * w, y0 + v * h, x0 + (u + 0.012) * w, y0 + (v + 0.014) * h),
             fill=PAPER, outline=None)
    # foremast and signal flag (the small vermilion mark)
    L(0.185, 0.640, 0.185, 0.470, 1.4)
    L(0.185, 0.495, 0.235, 0.510, 1.0)
    POLY([(0.185, 0.470), (0.205, 0.478), (0.185, 0.488)], fill=RED, outline=RED, width=0.4)
    # hull portholes
    for i in range(7):
        u = 0.10 + i * 0.048
        ELL(u, 0.735, u + 0.011, 0.748, fill=PAPER, outline=None)

    # ---- warship, starboard
    whull = [(0.605, 0.685), (0.955, 0.685), (0.975, 0.715), (0.945, 0.760),
             (0.635, 0.775), (0.610, 0.745)]
    ht_poly(img, [P(u, v) for u, v in [(0.61, 0.710), (0.96, 0.710), (0.945, 0.775), (0.635, 0.775)]],
            spacing=5, radius=2.1)
    POLY(whull, fill=None, outline=INK, width=1.4)
    L(0.607, 0.712, 0.968, 0.712, 1.2)
    # superstructure
    POLY([(0.690, 0.690), (0.700, 0.600), (0.745, 0.565), (0.830, 0.565),
          (0.855, 0.605), (0.860, 0.690)], fill=INK, outline=INK, width=1.0)
    # bridge windows
    for i in range(4):
        u = 0.735 + i * 0.025
        rect(d, (x0 + u * w, y0 + 0.610 * h, x0 + (u + 0.014) * w, y0 + 0.628 * h),
             fill=PAPER, outline=None)
    # mast / radar
    L(0.775, 0.565, 0.775, 0.470, 1.4)
    L(0.742, 0.505, 0.810, 0.505, 1.2)
    L(0.775, 0.470, 0.800, 0.485, 0.8)
    ELL(0.805, 0.478, 0.830, 0.500, fill=None, outline=INK, width=1.0)
    # gun turret
    POLY([(0.865, 0.690), (0.872, 0.648), (0.910, 0.648), (0.925, 0.690)],
         fill=INK, outline=INK, width=1.0)
    L(0.902, 0.650, 0.940, 0.628, 1.6)
    # missile cells
    for i in range(3):
        u = 0.820 + i * 0.018
        L(u, 0.680, u, 0.700, 0.8)

    # ---- F-16, top view, banking left
    body = [(0.790, 0.174), (0.742, 0.161), (0.665, 0.160), (0.590, 0.166),
            (0.560, 0.178), (0.588, 0.190), (0.665, 0.196), (0.742, 0.195),
            (0.790, 0.182)]
    POLY(body, fill=INK, outline=INK, width=0.8)
    # swept main wings
    POLY([(0.704, 0.163), (0.588, 0.074), (0.622, 0.070), (0.738, 0.158)],
         fill=INK, outline=INK, width=0.7)
    POLY([(0.704, 0.193), (0.588, 0.282), (0.622, 0.286), (0.738, 0.198)],
         fill=INK, outline=INK, width=0.7)
    # tailplanes
    POLY([(0.608, 0.170), (0.548, 0.136), (0.568, 0.129), (0.628, 0.168)],
         fill=INK, outline=INK, width=0.6)
    POLY([(0.608, 0.190), (0.548, 0.224), (0.568, 0.231), (0.628, 0.192)],
         fill=INK, outline=INK, width=0.6)
    # canopy and intake
    ELL(0.703, 0.163, 0.757, 0.181, fill=PAPER, outline=INK, width=0.8)
    L(0.790, 0.178, 0.744, 0.178, 0.7, PAPER)
    # vapour trail
    for i in range(8):
        u = 0.548 - i * 0.030
        L(u, 0.180 + i * 0.002, u - 0.019, 0.180 + i * 0.002, 0.8, GREY)

    # waterline reflections
    for u, v in [(0.10, 0.825), (0.16, 0.845), (0.24, 0.830), (0.33, 0.850),
                 (0.64, 0.800), (0.72, 0.835), (0.84, 0.810)]:
        L(u, v, u + 0.045, v, 1.0, INK)

    # frame rule and in-image credit tab
    rect(d, (x0, y0, x0 + w, y0 + h), fill=None, outline=INK, width=1.0)
    rect(d, (x0 + 6, y0 + 6, x0 + 100, y0 + 22), fill=INK, outline=None)
    text(d, (x0 + 10, y0 + 7.5), "THE LEAD \u00b7 06 DEC", "mono", 6.3, PAPER)
    rect(d, (x0 + w - 104, y0 + h - 17, x0 + w - 4, y0 + h - 4), fill=INK, outline=None)
    text(d, (x0 + w - 100, y0 + h - 14.5), "ILLUSTRATION \u00b7 6 DEC 2026",
         "mono", 5.9, PAPER)


# ---------------------------------------------------------------- glyphs
def _gp(x, y, s):
    def p(u, v):
        return (int(round((x + u * s) * S)), int(round((y + v * s) * S)))
    return p


def glyph(img, key, x, y, s=44):
    d = ImageDraw.Draw(img)
    p = _gp(x, y, s)
    lw = 1.55
    w = max(1, int(round(lw * S)))

    def PL(pts, fill=None, outline=INK, width=w):
        d.polygon([p(u, v) for u, v in pts], fill=fill, outline=outline,
                  width=max(1, int(round(width * S))))

    def LN(a, b, c, e, width=lw, fill=INK):
        d.line([p(a, b), p(c, e)], fill=fill, width=max(1, int(round(width * S))))

    def EL(u0, v0, u1, v1, fill=None, outline=INK, width=lw):
        d.ellipse([p(u0, v0), p(u1, v1)], fill=fill, outline=outline,
                  width=max(1, int(round(width * S))))

    def RC(u0, v0, u1, v1, fill=None, outline=INK, width=lw):
        d.rectangle([p(u0, v0), p(u1, v1)], fill=fill, outline=outline,
                    width=max(1, int(round(width * S))))

    if key == "podium":
        PL([(0.14, 0.40), (0.86, 0.40), (0.93, 0.94), (0.07, 0.94)], fill=INK)
        RC(0.24, 0.51, 0.76, 0.82, fill=PAPER, outline=None)
        LN(0.32, 0.60, 0.68, 0.60, 1.1)
        LN(0.32, 0.69, 0.60, 0.69, 1.1)
        LN(0.50, 0.40, 0.50, 0.33, 1.4)
        EL(0.42, 0.18, 0.58, 0.34, fill=INK)
    elif key == "gavel":
        PL([(0.30, 0.16), (0.78, 0.34), (0.66, 0.58), (0.18, 0.40)], fill=INK)
        LN(0.46, 0.54, 0.78, 0.86, 2.4)
        RC(0.10, 0.76, 0.62, 0.92, fill=INK)
        LN(0.20, 0.69, 0.52, 0.69, 1.0, GREY)
    elif key == "bridge":
        LN(0.06, 0.64, 0.94, 0.64, 1.7)
        LN(0.22, 0.30, 0.22, 0.80, 1.7)
        LN(0.78, 0.30, 0.78, 0.80, 1.7)
        LN(0.22, 0.30, 0.78, 0.30, 1.3)
        for i in range(7):
            u = 0.22 + i * 0.093
            lvl = 0.30 + 0.16 * (1 - abs((u - 0.5) / 0.28) ** 2)
            LN(u, lvl, u, 0.64, 0.7)
        LN(0.0, 0.30, 0.22, 0.30, 1.3)
        LN(0.78, 0.30, 1.0, 0.30, 1.3)
        LN(0.08, 0.80, 0.92, 0.80, 1.1, GREY)
    elif key == "dish":
        d.arc([p(0.12, 0.10), p(0.82, 0.66)], 205, 335, fill=INK, width=w)
        LN(0.47, 0.36, 0.47, 0.78, 1.7)
        LN(0.25, 0.86, 0.69, 0.86, 1.7)
        LN(0.30, 0.80, 0.47, 0.86, 1.1)
        LN(0.64, 0.80, 0.47, 0.86, 1.1)
        d.arc([p(0.58, 0.18), p(0.92, 0.52)], 300, 40, fill=INK, width=max(1, int(1.1 * S)))
        d.arc([p(0.68, 0.08), p(1.06, 0.60)], 300, 40, fill=GREY, width=max(1, int(0.9 * S)))
    elif key == "hat":
        PL([(0.05, 0.62), (0.95, 0.62), (0.84, 0.74), (0.16, 0.74)], fill=INK)
        PL([(0.30, 0.24), (0.70, 0.24), (0.77, 0.62), (0.23, 0.62)], fill=INK)
        LN(0.25, 0.53, 0.75, 0.53, 1.2, PAPER)
        LN(0.30, 0.36, 0.70, 0.36, 0.8, GREY)
    elif key == "flame":
        PL([(0.50, 0.05), (0.66, 0.28), (0.63, 0.44), (0.78, 0.34),
            (0.84, 0.56), (0.76, 0.82), (0.50, 0.95), (0.24, 0.82),
            (0.16, 0.58), (0.28, 0.40), (0.35, 0.52), (0.38, 0.28)], fill=INK)
        PL([(0.50, 0.40), (0.60, 0.56), (0.58, 0.74), (0.50, 0.84),
            (0.41, 0.73), (0.40, 0.56)], fill=PAPER, outline=None)
    elif key == "tunnel":
        d.pieslice([p(0.08, 0.18), p(0.92, 0.94)], 180, 360, fill=GREY, outline=INK,
                   width=w)
        RC(0.08, 0.55, 0.92, 0.94, fill=PAPER, outline=INK, width=w)
        RC(0.22, 0.45, 0.78, 0.94, fill=INK, outline=None)
        for i in range(3):
            LN(0.44, 0.62 + i * 0.11, 0.56, 0.62 + i * 0.11, 1.0, PAPER)
        for u, v in [(0.20, 0.14), (0.36, 0.08), (0.72, 0.11)]:
            EL(u, v, u + 0.12, v + 0.09, fill=GREY, outline=INK, width=0.8)
    elif key == "pickaxe":
        LN(0.18, 0.84, 0.74, 0.16, 2.4)
        d.arc([p(0.28, 0.02), p(0.98, 0.52)], 195, 350, fill=INK, width=w)
        PL([(0.10, 0.72), (0.24, 0.62), (0.30, 0.80), (0.16, 0.90)], fill=INK)
        LN(0.06, 0.90, 0.34, 0.90, 1.2, GREY)
    elif key == "pin":
        PL([(0.50, 0.96), (0.22, 0.50), (0.20, 0.30), (0.32, 0.12),
            (0.50, 0.05), (0.68, 0.12), (0.80, 0.30), (0.78, 0.50)],
           fill=None, outline=INK, width=w)
        EL(0.36, 0.22, 0.64, 0.50, fill=INK)
        EL(0.44, 0.30, 0.56, 0.42, fill=PAPER)
        LN(0.30, 0.55, 0.70, 0.55, 0.8, GREY)
    elif key == "ballot":
        RC(0.14, 0.40, 0.86, 0.92, fill=None, outline=INK, width=w)
        PL([(0.30, 0.10), (0.70, 0.10), (0.70, 0.46), (0.30, 0.46)],
           fill=PAPER, outline=INK, width=1.2)
        LN(0.38, 0.26, 0.48, 0.36, 1.4)
        LN(0.48, 0.36, 0.64, 0.18, 1.4)
        LN(0.30, 0.46, 0.70, 0.46, 2.0)
        LN(0.24, 0.66, 0.56, 0.66, 1.0, GREY)
        LN(0.24, 0.78, 0.48, 0.78, 1.0, GREY)
    elif key == "banknote":
        RC(0.04, 0.28, 0.96, 0.72, fill=None, outline=INK, width=w)
        RC(0.14, 0.37, 0.86, 0.63, fill=None, outline=GREY, width=0.9)
        EL(0.38, 0.36, 0.62, 0.64, fill=None, outline=INK, width=1.3)
        LN(0.50, 0.30, 0.50, 0.38, 1.0)
        LN(0.50, 0.62, 0.50, 0.70, 1.0)
        for u in (0.08, 0.88):
            LN(u, 0.32, u + 0.04, 0.32, 1.0)
            LN(u, 0.68, u + 0.04, 0.68, 1.0)
    elif key == "fern":
        stem = [(0.30, 0.95), (0.37, 0.82), (0.44, 0.67), (0.50, 0.51),
                (0.55, 0.35), (0.59, 0.20), (0.61, 0.07)]
        for (u0, v0), (u1, v1) in zip(stem, stem[1:]):
            LN(u0, v0, u1, v1, 1.5)
        for i in range(1, 6):
            u, v = stem[i]
            span = 0.16 - i * 0.014
            LN(u, v, u - span, v - 0.075, 1.2)
            LN(u, v, u + span, v - 0.075, 1.2)
            LN(u, v, u - span * 0.75, v + 0.055, 1.0)
            LN(u, v, u + span * 0.75, v + 0.055, 1.0)
        LN(0.30, 0.95, 0.22, 0.99, 1.2)
    elif key == "boat":
        d.arc([p(0.12, 0.28), p(0.88, 0.92)], 0, 180, fill=INK, width=max(2, int(2.0 * S)))
        LN(0.50, 0.28, 0.50, 0.62, 1.4)
        LN(0.50, 0.30, 0.74, 0.43, 1.2)
        LN(0.50, 0.30, 0.30, 0.44, 1.2)
        for v in (0.74, 0.86):
            d.arc([p(0.04, v - 0.05), p(0.48, v + 0.07)], 200, 340, fill=INK,
                  width=max(1, int(1.2 * S)))
            d.arc([p(0.50, v - 0.05), p(0.96, v + 0.07)], 200, 340, fill=GREY,
                  width=max(1, int(1.2 * S)))
    elif key == "chain":
        EL(0.08, 0.22, 0.50, 0.62, fill=None, outline=INK, width=w)
        EL(0.44, 0.38, 0.86, 0.78, fill=None, outline=INK, width=w)
        LN(0.30, 0.32, 0.44, 0.26, 1.3, GREY)
        LN(0.46, 0.68, 0.34, 0.82, 1.3, GREY)
        LN(0.60, 0.18, 0.78, 0.24, 2.0)
    elif key == "phone":
        RC(0.26, 0.04, 0.74, 0.96, fill=None, outline=INK, width=w)
        RC(0.33, 0.16, 0.67, 0.70, fill=None, outline=INK, width=0.9)
        for u, v in [(0.38, 0.22), (0.50, 0.22), (0.62, 0.22),
                     (0.38, 0.34), (0.50, 0.34), (0.62, 0.34)]:
            RC(u, v, u + 0.06, v + 0.06, fill=INK, outline=None)
        LN(0.34, 0.80, 0.66, 0.15, 2.0)
        LN(0.43, 0.84, 0.57, 0.84, 1.2, GREY)
    elif key == "document":
        PL([(0.18, 0.04), (0.68, 0.04), (0.84, 0.22), (0.84, 0.94),
            (0.18, 0.94)], fill=None, outline=INK, width=w)
        LN(0.68, 0.04, 0.68, 0.22, 1.2)
        LN(0.68, 0.22, 0.84, 0.22, 1.2)
        for i in range(5):
            LN(0.28, 0.34 + i * 0.09, 0.72, 0.34 + i * 0.09, 0.9)
        EL(0.36, 0.66, 0.58, 0.88, fill=INK)
        PL([(0.42, 0.84), (0.38, 0.98), (0.49, 0.89), (0.58, 0.98), (0.54, 0.84)],
           fill=INK)
    elif key == "stars":
        pts = [(0.18, 0.22), (0.36, 0.12), (0.62, 0.18), (0.80, 0.34),
               (0.72, 0.58), (0.52, 0.72), (0.28, 0.62), (0.14, 0.44)]
        for u, v in pts:
            LN(u - 0.05, v, u + 0.05, v, 1.2)
            LN(u, v - 0.05, u, v + 0.05, 1.2)
        EL(0.16, 0.30, 0.86, 0.80, fill=None, outline=GREY, width=1.0)
        EL(0.46, 0.40, 0.58, 0.52, fill=INK)
        LN(0.20, 0.16, 0.20, 0.28, 0.8, GREY)
    elif key == "asteroid":
        PL([(0.16, 0.54), (0.20, 0.30), (0.36, 0.18), (0.58, 0.20),
            (0.72, 0.34), (0.70, 0.58), (0.56, 0.72), (0.30, 0.72),
            (0.18, 0.64)], fill=INK)
        EL(0.30, 0.34, 0.40, 0.44, fill=GREY, outline=None)
        EL(0.48, 0.50, 0.58, 0.60, fill=GREY, outline=None)
        EL(0.56, 0.28, 0.64, 0.36, fill=GREY, outline=None)
        LN(0.72, 0.34, 0.92, 0.14, 1.2)
        PL([(0.82, 0.18), (0.94, 0.08), (0.92, 0.22)], fill=None, outline=INK, width=1.0)
    elif key == "satellite":
        RC(0.38, 0.34, 0.62, 0.66, fill=INK)
        RC(0.04, 0.30, 0.34, 0.40, fill=None, outline=INK, width=1.2)
        RC(0.66, 0.30, 0.96, 0.40, fill=None, outline=INK, width=1.2)
        RC(0.04, 0.60, 0.34, 0.70, fill=None, outline=INK, width=1.2)
        RC(0.66, 0.60, 0.96, 0.70, fill=None, outline=INK, width=1.2)
        for u in (0.12, 0.20, 0.28, 0.74, 0.82, 0.90):
            LN(u, 0.30, u, 0.40, 0.7)
            LN(u, 0.60, u, 0.70, 0.7)
        LN(0.50, 0.34, 0.50, 0.16, 1.2)
        d.arc([p(0.38, 0.02), p(0.62, 0.22)], 180, 360, fill=INK, width=max(1, int(round(1.2 * S))))
        LN(0.50, 0.66, 0.50, 0.84, 1.0)
        EL(0.38, 0.84, 0.62, 0.98, fill=None, outline=GREY, width=0.9)
    elif key == "virus":
        EL(0.22, 0.22, 0.78, 0.78, fill=None, outline=INK, width=w)
        for i in range(8):
            a = i * math.pi / 4
            cx, cy = 0.5 + 0.30 * math.cos(a), 0.5 + 0.30 * math.sin(a)
            bx, by = 0.5 + 0.40 * math.cos(a), 0.5 + 0.40 * math.sin(a)
            LN(cx, cy, bx, by, 1.4)
            EL(bx - 0.055, by - 0.055, bx + 0.055, by + 0.055, fill=INK, outline=None)
        EL(0.40, 0.40, 0.46, 0.46, fill=INK)
        EL(0.55, 0.37, 0.61, 0.43, fill=INK)
        EL(0.50, 0.56, 0.56, 0.62, fill=INK)
    elif key == "chip":
        RC(0.18, 0.18, 0.82, 0.82, fill=None, outline=INK, width=w)
        RC(0.32, 0.32, 0.68, 0.68, fill=None, outline=INK, width=1.2)
        RC(0.42, 0.42, 0.58, 0.58, fill=INK, outline=None)
        for i in range(4):
            v = 0.26 + i * 0.16
            LN(0.02, v, 0.18, v, 1.2)
            LN(0.82, v, 0.98, v, 1.2)
            u = 0.26 + i * 0.16
            LN(u, 0.02, u, 0.18, 1.2)
            LN(u, 0.82, u, 0.98, 1.2)
        LN(0.18, 0.18, 0.32, 0.32, 0.8, GREY)
        LN(0.82, 0.82, 0.68, 0.68, 0.8, GREY)
    elif key == "reel":
        EL(0.10, 0.10, 0.82, 0.82, fill=None, outline=INK, width=w)
        EL(0.38, 0.38, 0.54, 0.54, fill=INK)
        for u, v in [(0.28, 0.24), (0.56, 0.24), (0.28, 0.52), (0.56, 0.52)]:
            EL(u, v, u + 0.12, v + 0.12, fill=None, outline=INK, width=1.0)
        PL([(0.78, 0.46), (0.98, 0.52), (0.92, 0.66), (0.74, 0.60)],
           fill=None, outline=INK, width=1.0)
        for i in range(3):
            EL(0.80 + i * 0.05, 0.52, 0.83 + i * 0.05, 0.55, fill=INK, outline=None)
    elif key == "eye":
        PL([(0.04, 0.50), (0.28, 0.28), (0.50, 0.22), (0.72, 0.28),
            (0.96, 0.50), (0.72, 0.72), (0.50, 0.78), (0.28, 0.72)],
           fill=None, outline=INK, width=w)
        EL(0.34, 0.34, 0.66, 0.66, fill=None, outline=INK, width=1.4)
        EL(0.44, 0.44, 0.56, 0.56, fill=INK)
        for u in (0.16, 0.26, 0.74, 0.84):
            LN(u, 0.18, u + 0.02, 0.28, 1.0, GREY)
    else:
        RC(0.15, 0.15, 0.85, 0.85, fill=None, outline=INK, width=w)


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(0.02, 0.12), (0.18, 0.06), (0.31, 0.14), (0.28, 0.28), (0.20, 0.34),
     (0.17, 0.48), (0.09, 0.38), (0.04, 0.25)],
    [(0.31, 0.05), (0.39, 0.03), (0.38, 0.13), (0.32, 0.14)],
    [(0.20, 0.50), (0.29, 0.48), (0.33, 0.62), (0.29, 0.82), (0.23, 0.93),
     (0.19, 0.73), (0.17, 0.58)],
    [(0.44, 0.13), (0.55, 0.10), (0.58, 0.22), (0.50, 0.29), (0.44, 0.23)],
    [(0.44, 0.36), (0.57, 0.35), (0.62, 0.51), (0.56, 0.69), (0.50, 0.81),
     (0.44, 0.63), (0.41, 0.46)],
    [(0.55, 0.09), (0.82, 0.06), (0.95, 0.18), (0.90, 0.37), (0.78, 0.45),
     (0.68, 0.33), (0.60, 0.35), (0.55, 0.23)],
    [(0.76, 0.43), (0.84, 0.41), (0.86, 0.51), (0.79, 0.55)],
    [(0.93, 0.29), (0.96, 0.35), (0.93, 0.36)],
    [(0.80, 0.67), (0.93, 0.65), (0.95, 0.79), (0.86, 0.83), (0.79, 0.77)],
    [(0.965, 0.85), (0.99, 0.89), (0.97, 0.90)],
]
DATELINES = [
    (0.22, 0.27), (0.26, 0.24), (0.10, 0.24), (0.21, 0.16), (0.09, 0.31),
    (0.45, 0.15), (0.43, 0.17), (0.56, 0.18), (0.48, 0.21), (0.66, 0.37),
    (0.68, 0.38), (0.49, 0.51), (0.58, 0.61), (0.69, 0.39), (0.82, 0.26),
    (0.78, 0.51), (0.91, 0.79), (0.98, 0.87),
]


def in_poly(u, v, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        ui, vi = poly[i]
        uj, vj = poly[j]
        if ((vi > v) != (vj > v)) and (u < (uj - ui) * (v - vi) / (vj - vi) + ui):
            inside = not inside
        j = i
    return inside


def draw_map(img, x, y, w, h):
    d = ImageDraw.Draw(img)
    step = 3.55
    radius = 0.72
    v = 0.02
    while v < 0.99:
        u = 0.006
        while u < 0.996:
            if any(in_poly(u, v, poly) for poly in CONTINENTS):
                cx = int(round((x + u * w) * S))
                cy = int(round((y + v * h) * S))
                rr = max(1, int(round(radius * S)))
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=INK)
            u += step / w
        v += step / h
    for u, v in DATELINES:
        cx = int(round((x + u * w) * S))
        cy = int(round((y + v * h) * S))
        rr = max(2, int(round(1.8 * S)))
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=RED)


# ---------------------------------------------------------------- layout
TOP = 14
MAST_SIZE = 66
MAST_TRACK = -1.25
MAST_W = tracked_width("THE WORLD IN ONE DAY", "head", MAST_SIZE, MAST_TRACK)
BOX = (1010 - 158, 22, 1010, 74)

LEAD_X, LEAD_Y, LEAD_W, LEAD_H = 14, 126, 460, 240
FEAT_X = 482
FEAT_W = (1010 - 482 - 8) // 2
NUM_Y = 374
GRID_TOP = 526
GRID_BOT = 926
COL_W = (1010 - 14 - 16) / 3.0
COL_X = [14, 14 + COL_W + 8, 14 + 2 * (COL_W + 8)]
TXT_W = COL_W - 44 - 9


def draw_region_line(d, x, y, st, maxw, size=6.8):
    reg = st["region"] + " \u00b7 " + st["city"]
    src = " \u00b7 " + st["source"] + " " + st["time"]
    rs = size
    while TW(reg, "head", rs) + TW(src, "mono", 5.7) > maxw and rs > 5.6:
        rs -= 0.2
    text(d, (x, y), reg, "head", rs, RED)
    x2 = x + TW(reg, "head", rs)
    text(d, (x2, y + 0.3), src, "mono", 5.7, GREY)


def block_metrics(st, maxw, head_sizes=(15.2, 14.8, 14.4, 14.0)):
    hs, lines = fit_head(st["title"], "head", maxw, 2, list(head_sizes))
    ss = fit_one(st["line"], "serif", maxw, [8.8, 8.5, 8.2, 7.9, 7.6])
    lh = hs * 1.06
    h = 9.5 + len(lines) * lh + 1.5 + 9.2 + 2.0
    return hs, lines, ss, h, lh


def draw_block(img, st, x, y, maxw, hs, lines, ss, lh):
    d = ImageDraw.Draw(img)
    glyph(img, st["glyph"], x, y + 1.5, 44)
    tx = x + 44 + 9
    draw_region_line(d, tx, y, st, maxw)
    hy = y + 9.5
    for i, ln in enumerate(lines):
        text(d, (tx, hy + i * lh), ln, "head", hs, INK)
    sy = hy + len(lines) * lh + 1.5
    text(d, (tx, sy), st["line"], "serif", ss, INK)


def draw_masthead(img):
    d = ImageDraw.Draw(img)
    line(d, (14, 12, 1010, 12), INK, 0.9)
    text(d, (14, 11), "THE WORLD IN ONE DAY", "head", MAST_SIZE, INK, MAST_TRACK)
    rect(d, BOX, fill=INK, outline=None)
    late = "LATE EDITION"
    ls = 13.2
    lw = TW(late, "head", ls)
    text(d, ((BOX[0] + BOX[2]) / 2 - lw / 2, 27), late, "head", ls, PAPER)
    sub = "06 DEC \u00b7 2026"
    sw = TW(sub, "mono", 6.6)
    text(d, ((BOX[0] + BOX[2]) / 2 - sw / 2, 50), sub, "mono", 6.6, PAPER)
    # date rule
    line(d, (14, 88, 1010, 88), INK, 2.2)
    rect(d, (14, 94, 18.5, 114), fill=RED, outline=None)
    text(d, (25, 91.5), "SUNDAY 6 DECEMBER 2026", "head", 16.5, INK, -0.25)
    right = "24 STORIES \u00b7 10 REGIONS \u00b7 ALL REPORTED 6 DEC"
    text_right(d, 1010, 96.5, right, "mono", 7.7, INK)
    line(d, (14, 118, 1010, 118), INK, 0.9)


def draw_lead(img):
    d = ImageDraw.Draw(img)
    lead_scene(img, LEAD_X, LEAD_Y, LEAD_W, LEAD_H)
    kick_y = 374
    draw_region_line(d, LEAD_X, kick_y, LEAD, LEAD_W, size=7.2)
    hs, lines = fit_head(LEAD["title"], "head", LEAD_W, 2, [44, 43, 42, 41, 40], tight=0.99)
    assert len(lines) == 2, lines
    hy = 384.5
    lh = hs * 1.08
    for i, ln in enumerate(lines):
        text(d, (LEAD_X, hy + i * lh), ln, "head", hs, INK, -0.35)
    deck_y = hy + len(lines) * lh + 4
    deck = [
        "The US fighter that went down near the Strait of Hormuz is being",
        "investigated as a friendly-fire loss, as Tehran says its own",
        "air defences fired.",
    ]
    for i, ln in enumerate(deck):
        text(d, (LEAD_X, deck_y + i * 13.0), ln, "serif", 11.2, INK)
    return deck_y + 3 * 13.0


def draw_features(img):
    d = ImageDraw.Draw(img)
    heights = [116, 116]
    for i, st in enumerate(FEATURES):
        col = i % 2
        row = i // 2
        x = FEAT_X + col * (FEAT_W + 8)
        y = 126 + row * (116 + 8)
        maxw = FEAT_W - 44 - 8
        hs, lines = fit_head(st["title"], "head", maxw, 3, [18, 17.5, 17, 16.5, 16])
        ss, slines = fit_para(st["line"], "serif", maxw, 2, [8.6, 8.2, 7.8])
        glyph(img, st["glyph"], x, y + 6, 44)
        tx = x + 44 + 8
        draw_region_line(d, tx, y + 2, st, maxw, size=6.6)
        hy = y + 12
        lh = hs * 1.08
        for j, ln in enumerate(lines):
            text(d, (tx, hy + j * lh), ln, "head", hs, INK)
        sy = hy + len(lines) * lh + 1.5
        for j, ln in enumerate(slines):
            text(d, (tx, sy + j * 9.3), ln, "serif", ss, INK)
        text_right(d, x + FEAT_W, y + 2, "%02d" % st["n"], "mono", 6.2, GREY)
        line(d, (x, y + 110, x + FEAT_W, y + 110), INK, 0.7)


def draw_numbers(img):
    d = ImageDraw.Draw(img)
    x0, x1 = FEAT_X, 1010
    line(d, (x0, NUM_Y, x1, NUM_Y), INK, 1.6)
    rect(d, (x0, NUM_Y + 7, x0 + 4, NUM_Y + 13), fill=RED, outline=None)
    text(d, (x0 + 8, NUM_Y + 7), "THE DAY IN NUMBERS", "mono_bold", 7.4, INK, 0.4)
    text_right(d, x1, NUM_Y + 6, "00:00\u201303:35Z", "mono", 6.4, GREY)
    stats = [
        ("62", "killed in Plateau State attacks", "NIGERIA"),
        ("26", "dead in a China road-tunnel fire", "CHINA"),
        ("8", "hostages killed at a Balochistan mine", "PAKISTAN"),
        ("2bn", "stars mapped by the Gaia mission", "SCIENCE"),
    ]
    cw = (x1 - x0) / 2.0
    for i, (num, lab, tag) in enumerate(stats):
        cx = x0 + (i % 2) * cw + (6 if i % 2 else 0)
        cy = NUM_Y + 20 + (i // 2) * 52
        text(d, (cx, cy), num, "head", 25, INK, -0.4)
        lx = cx + 58
        ls, llines = fit_para(lab, "serif", cw - 64, 2, [7.6, 7.3, 7.0])
        for j, ln in enumerate(llines):
            text(d, (lx, cy + 2 + j * 9.0), ln, "serif", ls, INK)
        text(d, (lx, cy + 2 + len(llines) * 9.0), tag, "head", 5.8, RED, 0.35)
    line(d, (x0, NUM_Y + 20 + 50, x1, NUM_Y + 20 + 50), INK, 0.8)
    line(d, (x0 + cw, NUM_Y + 20, x0 + cw, NUM_Y + 120), INK, 0.8)
    line(d, (x0, NUM_Y + 124, x1, NUM_Y + 124), INK, 0.8)
    note = ("FIGURES AS REPORTED 6 DEC · PLATEAU (THISDAY) · TUNNEL (AP) "
            "· MINE (AP, GUARDIAN) · GAIA (SCIENCE X)")
    text(d, (x0, NUM_Y + 127), note, "mono", 5.8, GREY)


def draw_grid(img):
    d = ImageDraw.Draw(img)
    line(d, (14, 520, 1010, 520), INK, 1.6)
    # column rules
    for cx in (COL_X[1] - 4, COL_X[2] - 4):
        line(d, (cx, GRID_TOP, cx, GRID_BOT), INK, 0.7)
    budget = GRID_BOT - GRID_TOP
    map_h = 104
    map_gap = 10
    for ci, col in enumerate(GRID_COLS):
        x = COL_X[ci]
        maxw = TXT_W
        avail = budget if ci < 2 else budget - map_h - map_gap
        # choose the largest size set that fits with at least 4px gaps
        chosen = None
        for sizes in ((15.2, 14.8, 14.4, 14.0), (14.8, 14.4, 14.0), (14.4, 14.0), (14.0,)):
            rows = [block_metrics(st, maxw, sizes) for st in col]
            total = sum(r[3] for r in rows)
            gap = (avail - total) / max(1, len(rows) - 1)
            if gap >= 4.0:
                chosen = (rows, gap)
                break
        if chosen is None:
            rows = [block_metrics(st, maxw, (14.0,)) for st in col]
            total = sum(r[3] for r in rows)
            gap = max(2.0, (avail - total) / max(1, len(rows) - 1))
            chosen = (rows, gap)
        rows, gap = chosen
        y = GRID_TOP
        for st, (hs, lines, ss, h, lh) in zip(col, rows):
            draw_block(img, st, x, y, maxw, hs, lines, ss, lh)
            y += h + gap
    # dotted map at the foot of the right column
    mx = COL_X[2]
    my = GRID_BOT - map_h
    line(d, (mx, my, mx + COL_W, my), INK, 0.8)
    rect(d, (mx, my + 6, mx + 4, my + 12), fill=RED, outline=None)
    text(d, (mx + 8, my + 4), "DATELINES \u00b7 6 DEC 2026", "mono", 6.2, GREY, 0.3)
    cap = "24 CITIES \u00b7 10 REGIONS"
    cap_x = mx + COL_W - tracked_width(cap, "mono", 6.0, 0.3)
    text(d, (cap_x, my + 4), cap, "mono", 6.0, GREY, 0.3)
    draw_map(img, mx + 3, my + 13, COL_W - 6, map_h - 27)


def draw_bottom(img):
    d = ImageDraw.Draw(img)
    line(d, (14, 938, 1010, 938), INK, 1.6)
    rect(d, (14, 944, 19, 952), fill=RED, outline=None)
    text(d, (23, 942.5), "ALSO DATED 6 DEC", "mono_bold", 8.4, INK, 0.5)
    text_right(d, 1010, 944.5, "MORE WORLD NEWS, PAGES 2\u20139", "mono", 6.3, GREY)
    items = [
        ("SACRAMENTO", "Two landmarks renamed for John Wayne"),
        ("QUETTA", "Eight hostages killed at a Balochistan mine"),
        ("NEW DELHI", "Opposition attacks short winter session"),
        ("MELBOURNE", "Two die as a boat capsizes off Victoria"),
        ("SINGAPORE", "Standard Chartered apps down for hours"),
        ("NEW YORK", "Chicago Med's Marlyne Barrett dies at 48"),
    ]
    cw = (1010 - 14) / 3.0
    for i, (place, s) in enumerate(items):
        cx = 14 + (i % 3) * cw
        cy = 958 + (i // 3) * 18
        text(d, (cx, cy), place, "head", 7.0, RED, 0.3)
        px = cx + TW(place + " ", "head", 7.0) + 2
        size = 8.4
        while TW(" \u2014 " + s, "serif", size) > (cx + cw - 6) - px and size > 7.0:
            size -= 0.2
        text(d, (px, cy - 0.5), " \u2014 " + s, "serif", size, INK)
    text(d, (14, 1001), "THE WORLD IN ONE DAY \u00b7 LATE EDITION \u00b7 6 DEC 2026", "mono", 6.0, GREY)
    text_right(d, 1010, 1001, "COMPILED FROM AGENCY REPORTS \u00b7 ALL TIMES UTC", "mono", 6.0, GREY)


def main():
    img = Image.new("RGB", (CW, CH), PAPER)
    draw_masthead(img)
    draw_lead(img)
    draw_features(img)
    draw_numbers(img)
    draw_grid(img)
    draw_bottom(img)
    out = img.resize((W, H), Image.LANCZOS)
    out.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, out.size, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
