#!/usr/bin/env python3
"""Build the 6 December 2026 world-news dossier as a 1024 px front page."""

from io import BytesIO
from pathlib import Path
import math

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat


HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1024
S = 3
CW, CH = W * S, H * S

PAPER = (246, 240, 225)
INK = (20, 19, 15)
COBALT = (27, 58, 107)
RED = (192, 57, 43)
OCHRE = (201, 138, 46)
GREEN = (46, 94, 78)

FONT_PATHS = {
    "head": "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf",
    "head_obl": "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-BoldOblique.otf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
    "sans_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "serif": "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf",
    "serif_bold": "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf",
    "serif_it": "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Italic.otf",
    "date": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
}
_FONT_CACHE = {}


def F(kind, size):
    key = (kind, round(size, 2))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(FONT_PATHS[kind], max(1, round(size * S)))
    return _FONT_CACHE[key]


def tw(content, kind, size, tracking=0.0):
    if tracking:
        return (F(kind, size).getlength(content) / S) + tracking * max(0, len(content) - 1)
    return F(kind, size).getlength(content) / S


def tracked_width(content, kind, size, tracking):
    return sum(F(kind, size).getlength(ch) / S for ch in content) + tracking * max(0, len(content) - 1)


def wrap(content, kind, size, maxw):
    lines, cur = [], ""
    for word in content.split():
        trial = word if not cur else cur + " " + word
        if tw(trial, kind, size) <= maxw:
            cur = trial
            continue
        if cur:
            lines.append(cur)
            cur = ""
        if tw(word, kind, size) <= maxw:
            cur = word
            continue
        part = ""
        for ch in word:
            if tw(part + ch, kind, size) <= maxw:
                part += ch
            else:
                if part:
                    lines.append(part)
                part = ch
        cur = part
    if cur:
        lines.append(cur)
    return lines


def ellipsize(line, kind, size, maxw):
    if tw(line + "\u2026", kind, size) <= maxw:
        return line + "\u2026"
    while line and tw(line + "\u2026", kind, size) > maxw:
        line = line[:-1].rstrip()
    return (line + "\u2026") if line else "\u2026"


def fit_lines(content, kind, maxw, max_lines, sizes):
    for size in sizes:
        lines = wrap(content, kind, size, maxw)
        if len(lines) <= max_lines:
            return size, lines
    size = sizes[-1]
    lines = wrap(content, kind, size, maxw)[:max_lines]
    if lines:
        lines[-1] = ellipsize(lines[-1], kind, size, maxw)
    return size, lines


def fit_one(content, kind, maxw, sizes):
    for size in sizes:
        if tw(content, kind, size) <= maxw:
            return size, content
    size = sizes[-1]
    return size, ellipsize(content, kind, size, maxw)


def text(d, x, y, content, kind, size, fill=INK, tracking=0.0, anchor="la",
         stroke_width=0, stroke_fill=None):
    extra = {}
    if stroke_width:
        extra = {"stroke_width": stroke_width, "stroke_fill": stroke_fill or PAPER}
    if not tracking:
        d.text((x * S, y * S), content, font=F(kind, size), fill=fill, anchor=anchor, **extra)
        return
    width = tracked_width(content, kind, size, tracking)
    if anchor == "ma":
        x -= width / 2
    cx = x
    for ch in content:
        d.text((cx * S, y * S), ch, font=F(kind, size), fill=fill, anchor="la", **extra)
        cx += F(kind, size).getlength(ch) / S + tracking


def hline(d, x0, y, x1, fill=INK, width=0.7):
    d.line((x0 * S, y * S, x1 * S, y * S), fill=fill, width=max(1, round(width * S)))


def vline(d, x, y0, y1, fill=INK, width=0.7):
    d.line((x * S, y0 * S, x * S, y1 * S), fill=fill, width=max(1, round(width * S)))


def pill(d, x, y, label, fill, size=8.0, pad=5.0, height=13.5, radius=4.0):
    width = tw(label, "sans_bold", size, 0.25) + pad * 2
    d.rounded_rectangle(
        (x * S, y * S, (x + width) * S, (y + height) * S),
        radius=radius * S,
        fill=fill,
    )
    text(d, x + pad, y + 2.25, label, "sans_bold", size, PAPER, 0.25)
    return width


DATE = "Sunday 6 December 2026"
TOP_TIMES = (
    "00:18Z GAZA  ·  04:05Z NIGERIA  ·  07:12Z HORMUZ  ·  "
    "09:40Z CHINA  ·  12:22Z UKRAINE  ·  18:04Z USA"
)
MAST_DECK = (
    "GAZA: HAMAS MILITARY CHIEF KILLED  ·  NIGERIA: 72 DIE IN SIMULTANEOUS ATTACKS  ·  "
    "ISRAEL: EISENKOT'S MIDNIGHT DEADLINE"
)

STATS = [
    ("72", "killed in simultaneous gunmen attacks across north-central Nigeria", RED),
    ("26", "killed by fire in a Chinese road tunnel", COBALT),
    ("5", "tankers Iran's Revolutionary Guards say they hit in the Strait of Hormuz", RED),
    ("800+", "arrivals on small boats across the Channel on Saturday alone", COBALT),
    ("40%", "of London-area Covid cases from a new variant", RED),
    ("958", "pages of Premier League findings against Manchester City published", COBALT),
]

CARDS = [
    dict(no=1, region="MIDDLE EAST · GAZA", head="Israeli strike kills Hamas military chief Nafez Sabih",
         deck="The Israeli military says the head of Hamas' armed wing died in an overnight strike in Gaza; AP and the BBC report the same identification.",
         why="Decapitating the armed wing reshapes who can negotiate, and who can hold a ceasefire.",
         status="CONFIRMED", src="BBC · AP · RTE", icon="strike"),
    dict(no=2, region="MIDDLE EAST · ISRAEL", head="Eisenkot has until midnight to form a government",
         deck="Benny Gantz's partner in the Knesset has until the end of the day to assemble a coalition that would end Netanyahu's run.",
         why="A first Israeli government without Netanyahu in more than a decade turns on one night of coalition arithmetic.",
         status="REPORTED", src="AP · Reuters · NYT", icon="knesset"),
    dict(no=3, region="AFRICA · NIGERIA", head="At least 72 killed in simultaneous attacks in north-central Nigeria",
         deck="Gunmen struck several communities at once; local leaders say the toll is still climbing as bodies are counted.",
         why="Simultaneous attacks across states point to coordination, not banditry.",
         status="REPORTED", src="NBC · France 24", icon="map"),
    dict(no=4, region="MIDDLE EAST · HORMUZ", head="Iran's Guards say they hit five tankers in the Strait of Hormuz",
         deck="The Revolutionary Guards claim five tankers were struck; Al Jazeera asks whether Oman-coast smugglers are being used as cover.",
         why="A fifth of the world's oil moves through the strait.",
         status="CLAIM", src="DW · Al Jazeera", icon="ship"),
    dict(no=5, region="NORTH AMERICA · USA", head="Fort Hood shooter executed by firing squad",
         deck="Nidal Hasan, convicted of the 2009 Fort Hood killings, was put to death by firing squad, the first such federal execution in years.",
         why="The first military firing squad execution in decades reopens the debate over method.",
         status="OFFICIAL", src="Axios · Sky News · Reuters", icon="gavel"),
    dict(no=6, region="ASIA · CHINA", head="Tunnel fire kills 26",
         deck="A fire in a road tunnel killed 26 people, one of the year's deadliest transport accidents.",
         why="Tunnel safety rules in China are under scrutiny again.",
         status="OFFICIAL", src="NPR · AP", icon="flame"),
    dict(no=7, region="ASIA · PAKISTAN", head="Mine camp attack kills eight hostages",
         deck="All attackers are dead after a raid on a mining camp in Balochistan that killed eight hostages, one of them an Australian.",
         why="Balochistan's insurgency is reaching foreign workers and investment.",
         status="REPORTED", src="AP · Guardian", icon="mine"),
    dict(no=8, region="EUROPE · UKRAINE", head="Drone strike hits Russia's cruise-missile fuel plant",
         deck="Ukrainian drones struck the Redkino plant that feeds Russian cruise-missile production.",
         why="Hitting the fuel chain is cheaper than intercepting the missiles.",
         status="CLAIM", src="Reuters", icon="drone"),
    dict(no=9, region="NORTH AMERICA · USA", head="Schumer will not seek re-election in 2028",
         deck="The Senate Democratic leader told the New York Times he will step away at the end of this term.",
         why="An open leadership race in the Senate starts now, two years early.",
         status="CONFIRMED", src="BBC · CNN · CTV", icon="senate"),
    dict(no=10, region="EUROPE · UK", head="MI6 chief warns AI could arm chemical weapons",
         deck="The head of MI6 said AI carries 'catastrophic' risk and accused Russia of sabotage across Europe.",
         why="The West's spy chief is now openly naming AI as a weapons risk.",
         status="OFFICIAL", src="Independent · Reuters", icon="chip"),
    dict(no=11, region="EUROPE · UK", head="Premier League publishes 958 pages against Manchester City",
         deck="The full written reasons of the charges case were released, escalating the fight between the club and the league.",
         why="The most expensive legal fight in football now has a public record.",
         status="OFFICIAL", src="Sky Sports · NYT", icon="ball"),
    dict(no=12, region="SPACE · CHINA", head="Tianwen-2 collects its first asteroid sample",
         deck="China's probe sampled near-Earth asteroid Kamo'oalewa, state media said.",
         why="A second country now returns material from an asteroid.",
         status="OFFICIAL", src="EarthSky · CCTV", icon="asteroid"),
]

ALSO = [
    "Two arrested over the Channel death of an 11-year-old girl, as more than 800 arrived by small boat on Saturday (Sky)",
    "A surfer died in a suspected shark attack off eastern Australia (BBC)",
    "Ultra-Orthodox leaders are discussing joining an Eisenkot coalition (Guardian)",
    "The CIA chief says Iran's Revolutionary Guards could oust Khamenei (Gulf News)",
    "The EU says recent Russian attacks could amount to war crimes (DW)",
    "The UK business secretary rejected calls for a new AI law (Guardian)",
    "Singapore and Oman will upgrade ties with resident ambassadors (CNA)",
    "Two Kenyan police reservists and a civilian were killed in a bandit ambush in Kitui (The Star)",
    "Interac, Canada's payments network, was hit by a cyberattack (Globe and Mail)",
    "New Zealand's Luxon became acting finance minister (RNZ)",
    "India's opposition attacked a winter session cut to three weeks (Hindustan Times)",
    "Trump named UN ambassador Mike Waltz as White House press secretary (NBC)",
    "Trump renamed two California landmarks for John Wayne (NPR)",
    "New Yorkers marched for the Chinese chef killed on the subway (Al Jazeera)",
    "The WHO said smoking cannabis is likely to cause cancer (PressReader)",
    "SpaceX launched classified NRO satellites from California (Space.com)",
    "Gaia published a map of more than two billion stars (Science X)",
    "Standard Chartered's Singapore apps stayed down for hours (CNA)",
]

CHECK = (
    "Every story above happened, was first reported, or was scheduled on Sunday 6 December 2026 (UTC). "
    "Later US-evening developments are excluded and will be added in the 7 December refresh. "
    "Status: OFFICIAL = stated by an authority; CONFIRMED = several outlets; REPORTED = one outlet; "
    "CLAIM = one side's assertion; SCHEDULED = announced for later."
)

STATUS_COLORS = {"OFFICIAL": COBALT, "CONFIRMED": GREEN, "REPORTED": OCHRE, "CLAIM": RED}
CARD_COLORS = [RED, COBALT, OCHRE, RED, COBALT, RED, OCHRE, COBALT, GREEN, COBALT, RED, OCHRE]


def draw_icon(d, x, y, size, kind, color):
    u = size / 64.0

    def p(lx, ly):
        return ((x + lx * u) * S, (y + ly * u) * S)

    lw = max(1, round(1.4 * u * S))
    if kind == "strike":
        d.ellipse((p(4, 28)[0], p(4, 28)[1], p(60, 54)[0], p(60, 54)[1]), outline=color, width=lw)
        d.ellipse((p(15, 39)[0], p(15, 39)[1], p(49, 43)[0], p(49, 43)[1]), outline=color, width=lw)
        d.polygon([p(40, 4), p(44, 16), p(57, 17), p(47, 26), p(51, 39), p(40, 31), p(29, 38), p(32, 26), p(23, 18), p(36, 16)], fill=RED)
        d.line((p(47, 9), p(38, 23)), fill=OCHRE, width=lw)
    elif kind == "knesset":
        d.polygon([p(5, 26), p(32, 8), p(59, 26)], fill=color)
        d.rectangle((p(9, 28)[0], p(9, 28)[1], p(55, 56)[0], p(55, 56)[1]), fill=color)
        for lx in (16, 27, 38, 49):
            d.rectangle((p(lx - 3, 32)[0], p(lx - 3, 32)[1], p(lx + 3, 52)[0], p(lx + 3, 52)[1]), fill=PAPER)
        d.rectangle((p(5, 57)[0], p(5, 57)[1], p(59, 61)[0], p(59, 61)[1]), fill=color)
    elif kind == "map":
        d.polygon([p(5, 15), p(21, 9), p(36, 14), p(33, 30), p(22, 39), p(28, 54), p(16, 58), p(8, 44), p(12, 31)], fill=color)
        d.polygon([p(38, 12), p(57, 18), p(55, 37), p(43, 44), p(37, 30)], fill=color)
        d.ellipse((p(40, 7)[0], p(40, 7)[1], p(52, 19)[0], p(52, 19)[1]), fill=RED)
        d.ellipse((p(44, 11)[0], p(44, 11)[1], p(48, 15)[0], p(48, 15)[1]), fill=PAPER)
    elif kind == "ship":
        d.line((p(4, 56), p(19, 53), p(34, 57), p(49, 53), p(62, 56)), fill=color, width=lw)
        d.polygon([p(8, 35), p(56, 35), p(48, 51), p(15, 51)], fill=color)
        d.rectangle((p(30, 22)[0], p(30, 22)[1], p(49, 34)[0], p(49, 34)[1]), fill=RED)
        d.rectangle((p(20, 26)[0], p(20, 26)[1], p(28, 34)[0], p(28, 34)[1]), fill=OCHRE)
        d.rectangle((p(50, 25)[0], p(50, 25)[1], p(54, 34)[0], p(54, 34)[1]), fill=OCHRE)
    elif kind == "gavel":
        d.polygon([p(15, 52), p(36, 21), p(44, 27), p(24, 58)], fill=color)
        d.polygon([p(35, 8), p(54, 20), p(47, 30), p(28, 18)], fill=color)
        d.rectangle((p(8, 53)[0], p(8, 53)[1], p(36, 60)[0], p(36, 60)[1]), fill=RED)
    elif kind == "flame":
        d.polygon([p(32, 4), p(45, 22), p(42, 31), p(52, 25), p(55, 43), p(45, 57), p(20, 57), p(10, 43), p(18, 28), p(25, 36), p(23, 20)], fill=RED)
        d.polygon([p(32, 28), p(41, 42), p(37, 54), p(26, 55), p(20, 45), p(26, 36)], fill=OCHRE)
    elif kind == "mine":
        d.arc((p(10, 4)[0], p(10, 4)[1], p(52, 46)[0], p(52, 46)[1]), 205, 335, fill=color, width=lw)
        d.line((p(29, 18), p(44, 59)), fill=OCHRE, width=max(lw, round(3 * u * S)))
        d.polygon([p(4, 58), p(18, 51), p(56, 58), p(49, 63), p(17, 63)], fill=color)
    elif kind == "drone":
        d.line((p(12, 32), p(52, 32)), fill=color, width=lw)
        d.line((p(32, 13), p(32, 51)), fill=color, width=lw)
        d.polygon([p(24, 26), p(40, 26), p(44, 32), p(40, 38), p(24, 38), p(20, 32)], fill=color)
        for cx, cy in ((12, 20), (52, 20), (12, 44), (52, 44)):
            d.ellipse((p(cx - 9, cy - 2)[0], p(cx - 9, cy - 2)[1], p(cx + 9, cy + 2)[0], p(cx + 9, cy + 2)[1]), outline=RED, width=lw)
        d.ellipse((p(27, 28)[0], p(27, 28)[1], p(37, 36)[0], p(37, 36)[1]), fill=RED)
    elif kind == "senate":
        d.arc((p(15, 5)[0], p(15, 5)[1], p(49, 39)[0], p(49, 39)[1]), 180, 360, fill=color, width=lw)
        d.rectangle((p(10, 25)[0], p(10, 25)[1], p(54, 31)[0], p(54, 31)[1]), fill=color)
        for lx in (14, 25, 36, 47):
            d.rectangle((p(lx - 3, 32)[0], p(lx - 3, 32)[1], p(lx + 3, 55)[0], p(lx + 3, 55)[1]), fill=color)
        d.rectangle((p(6, 56)[0], p(6, 56)[1], p(58, 61)[0], p(58, 61)[1]), fill=color)
    elif kind == "chip":
        d.rectangle((p(13, 13)[0], p(13, 13)[1], p(51, 51)[0], p(51, 51)[1]), outline=color, width=max(lw, round(2 * u * S)))
        d.rectangle((p(25, 25)[0], p(25, 25)[1], p(39, 39)[0], p(39, 39)[1]), fill=RED)
        for q in (21, 32, 43):
            d.line((p(q, 4), p(q, 13)), fill=color, width=lw)
            d.line((p(q, 51), p(q, 60)), fill=color, width=lw)
            d.line((p(4, q), p(13, q)), fill=color, width=lw)
            d.line((p(51, q), p(60, q)), fill=color, width=lw)
    elif kind == "ball":
        d.ellipse((p(5, 5)[0], p(5, 5)[1], p(59, 59)[0], p(59, 59)[1]), outline=color, width=max(lw, round(2 * u * S)))
        d.polygon([p(32, 17), p(43, 25), p(39, 39), p(25, 39), p(21, 25)], fill=RED)
        for q in ((32, 17), (43, 25), (39, 39), (25, 39), (21, 25)):
            d.line((p(32, 32), p(q[0], q[1])), fill=color, width=lw)
    elif kind == "asteroid":
        d.polygon([p(10, 28), p(18, 13), p(37, 9), p(51, 20), p(49, 41), p(35, 54), p(18, 50), p(9, 39)], fill=color)
        d.ellipse((p(28, 23)[0], p(28, 23)[1], p(36, 31)[0], p(36, 31)[1]), fill=PAPER)
        d.ellipse((p(21, 38)[0], p(21, 38)[1], p(27, 44)[0], p(27, 44)[1]), fill=PAPER)
        d.line((p(48, 14), p(59, 5)), fill=RED, width=lw)
        d.rectangle((p(53, 2)[0], p(53, 2)[1], p(61, 7)[0], p(61, 7)[1]), fill=RED)


def draw_top(d):
    hline(d, 14, 11, 1010, INK, 1.0)
    hline(d, 14, 36, 1010, INK, 0.8)
    text(d, 14, 18.5, "THE WORLD IN ONE DAY", "sans_bold", 9.2, INK, 1.1)
    text(d, 482, 19.5, TOP_TIMES, "sans", 8.0, INK, 0.15, "ma")
    d.rectangle((770 * S, 12 * S, 1010 * S, 35 * S), fill=RED)
    text(d, 890, 18.6, "12 STORIES · 9 REGIONS", "sans_bold", 8.2, PAPER, 0.45, "ma")


def draw_masthead(d):
    text(d, 512, 42, DATE, "date", 63, INK, 0, "ma")
    hline(d, 14, 112, 1010, COBALT, 2.4)
    hline(d, 14, 115, 1010, INK, 0.55)
    text(d, 512, 120, MAST_DECK, "head", 13.7, COBALT, 0.08, "ma")


def draw_stats(d):
    top, bottom = 146, 214
    hline(d, 14, top, 1010, INK, 0.7)
    hline(d, 14, bottom, 1010, INK, 0.7)
    cell = 996 / 6
    for i, (number, label, color) in enumerate(STATS):
        x = 14 + i * cell
        if i:
            vline(d, x, top, bottom, INK, 0.55)
        text(d, x + 8, 150.0, number, "head", 32, color, -0.4)
        size, lines = fit_lines(label, "sans", cell - 15, 3, [8.05])
        for j, line in enumerate(lines):
            text(d, x + 8, 181.7 + j * 8.7, line, "sans", size, INK, 0.02)


def draw_card(d, card, x, y, color):
    w, h = 249, 162
    pad = 7
    d.ellipse((x * S, (y + 7) * S, (x + 19) * S, (y + 26) * S), fill=color)
    text(d, x + 9.5, y + 9.0, str(card["no"]), "sans_bold", 10.4, PAPER, 0, "ma")
    text(d, x + 25, y + 9.9, card["region"], "sans_bold", 8.0, color, 0.45)
    pill_w = tw(card["status"], "sans_bold", 8.0, 0.25) + 10
    pill(d, x + w - pad - pill_w, y + 7.2, card["status"], STATUS_COLORS[card["status"]])

    draw_icon(d, x + 8, y + 32, 58, card["icon"], color)

    headline_x = x + 70
    headline_w = w - 70 - pad
    size, lines = fit_lines(card["head"], "head", headline_w, 3, [19, 18, 17, 16, 15])
    if len(lines) == 3 and size > 17:
        size, lines = fit_lines(card["head"], "head", headline_w, 3, [17, 16, 15])
    for j, line in enumerate(lines):
        text(d, headline_x, y + 30.0 + j * (size * 1.01), line, "head", size, INK, -0.1)

    deck_size, deck_lines = fit_lines(card["deck"], "serif", w - 2 * pad, 2, [8.2, 8.0])
    for j, line in enumerate(deck_lines):
        text(d, x + pad, y + 87.0 + j * 9.0, line, "serif", deck_size, INK)

    d.ellipse(((x + pad) * S, (y + 111.6) * S, (x + pad + 4) * S, (y + 115.6) * S), fill=color)
    text(d, x + pad + 7, y + 109.5, "WHY IT MATTERS", "serif_it", 8.0, color, 0.35)
    why_size, why_lines = fit_lines(card["why"], "serif_it", w - 2 * pad, 2, [8.1, 8.0])
    for j, line in enumerate(why_lines):
        text(d, x + pad, y + 119.5 + j * 8.8, line, "serif_it", why_size, INK)

    src_size, src = fit_one(card["src"], "serif", 112, [8.0])
    text(d, x + pad, y + 142.6, src, "serif", src_size, INK)


def draw_cards(d):
    top, bottom = 220, 706
    for r in range(4):
        x = 14 + r * 249
        vline(d, x, top, bottom, INK, 0.65)
    vline(d, 1010, top, bottom, INK, 0.65)
    for r in range(4):
        hline(d, 14, top + r * 162, 1010, INK, 0.65)
    for i, card in enumerate(CARDS):
        col, row = i % 4, i // 4
        draw_card(d, card, 14 + col * 249, top + row * 162, CARD_COLORS[i])


LAND = {
    "north_america": [(-168, 64), (-158, 58), (-146, 60), (-136, 56), (-128, 50), (-124, 43), (-122, 36), (-117, 31), (-109, 24), (-102, 20), (-95, 17), (-88, 15), (-83, 10), (-77, 8), (-80, 16), (-85, 21), (-81, 26), (-80, 31), (-75, 36), (-70, 42), (-66, 46), (-59, 47), (-55, 52), (-63, 59), (-75, 62), (-81, 70), (-96, 73), (-111, 72), (-126, 70), (-142, 70), (-160, 71)],
    "greenland": [(-43, 60), (-20, 68), (-24, 81), (-49, 83), (-61, 76), (-55, 66)],
    "south_america": [(-81, 11), (-74, 11), (-67, 13), (-60, 10), (-52, 5), (-45, 0), (-35, -6), (-35, -16), (-41, -24), (-49, -30), (-56, -37), (-60, -44), (-66, -55), (-73, -53), (-73, -40), (-71, -29), (-70, -18), (-76, -5), (-80, 1)],
    "europe": [(-10, 36), (-9, 43), (-5, 48), (-2, 50), (2, 51), (5, 53), (8, 55), (11, 58), (15, 58), (20, 61), (24, 65), (30, 70), (40, 68), (46, 61), (50, 55), (48, 49), (42, 46), (35, 45), (30, 41), (27, 37), (21, 37), (15, 40), (11, 44), (7, 43), (3, 42), (0, 38), (-6, 36)],
    "britain": [(-7, 50), (-5, 55), (-3, 59), (1, 58), (2, 53), (1, 51), (-2, 50)],
    "africa": [(-17, 15), (-17, 21), (-13, 28), (-6, 35), (0, 37), (10, 37), (20, 32), (31, 31), (35, 28), (40, 15), (43, 11), (51, 12), (51, 4), (43, -2), (40, -11), (35, -20), (32, -27), (28, -34), (20, -35), (16, -29), (12, -18), (9, -1), (3, 5), (-8, 5), (-13, 9)],
    "madagascar": [(43, -13), (50, -16), (49, -25), (45, -26), (43, -20)],
    "asia": [(30, 70), (45, 68), (60, 70), (80, 73), (100, 76), (120, 72), (140, 72), (160, 68), (172, 66), (170, 60), (160, 58), (155, 50), (145, 44), (140, 35), (132, 33), (127, 40), (122, 40), (120, 35), (115, 23), (108, 20), (105, 10), (100, 5), (97, 8), (95, 15), (90, 22), (88, 20), (80, 8), (77, 8), (72, 20), (67, 24), (60, 25), (55, 27), (50, 30), (45, 37), (42, 42), (38, 45), (35, 45), (33, 42), (30, 41), (28, 37), (30, 45), (32, 50), (35, 55), (30, 60)],
    "japan": [(130, 32), (136, 37), (141, 42), (145, 44), (143, 39), (140, 35), (135, 33)],
    "australia": [(113, -22), (114, -34), (119, -35), (124, -34), (129, -32), (137, -35), (140, -38), (147, -38), (153, -28), (153, -25), (146, -19), (142, -11), (135, -12), (130, -11), (126, -14), (122, -17)],
    "new_zealand": [(166, -35), (173, -38), (178, -45), (173, -47), (167, -43), (164, -38)],
}

STORY_PINS = [(1, 34.4, 31.5), (2, 35.2, 31.8), (3, 8.7, 9.1), (4, 56.4, 26.6),
              (5, -97.8, 31.1), (6, 112.5, 34.5), (7, 66.0, 29.5), (8, 35.5, 56.5),
              (9, -77.0, 38.9), (10, -0.1, 51.5), (11, -2.2, 53.5), (12, 116.4, 39.9)]


def geo(lon, lat):
    x = 14 + (lon + 180) / 360 * 996
    y = 718 + (85 - lat) / 143 * 168
    return x, y


def draw_map(d):
    top, bottom = 712, 892
    d.rectangle((0, top * S, W * S, bottom * S), fill=GREEN)
    for points in LAND.values():
        polygon = [tuple(v * S for v in geo(lon, lat)) for lon, lat in points]
        d.polygon(polygon, fill=PAPER)
        d.line(polygon + [polygon[0]], fill=INK, width=max(1, round(0.45 * S)))
    text(d, 20, 716.5, "WHERE THE DAY HAPPENED", "sans_bold", 8.0, PAPER, 1.0)

    labels = [("NORTH AMERICA", -108, 55), ("EUROPE", 18, 49), ("AFRICA", 19, 6),
              ("MIDDLE EAST", 45, 14), ("ASIA", 93, 54)]
    for label, lon, lat in labels:
        x, y = geo(lon, lat)
        text(d, x, y, label, "sans_bold", 8.0, GREEN, 0.75, "ma", stroke_width=3)

    placed = []
    for number, lon, lat in STORY_PINS:
        px, py = geo(lon, lat)
        qx, qy = px, py
        if placed:
            for ring in range(1, 9):
                if all(math.hypot(qx - ax, qy - ay) >= 16 for ax, ay in placed):
                    break
                angle = (number * 2.399963 + ring * 0.65) % (2 * math.pi)
                qx = px + math.cos(angle) * ring * 2.5
                qy = py + math.sin(angle) * ring * 2.5
        if math.hypot(qx - px, qy - py) > 1.5:
            d.line((px * S, py * S, qx * S, qy * S), fill=RED, width=max(1, round(0.75 * S)))
        r = 7.1
        d.ellipse(((qx - r) * S, (qy - r) * S, (qx + r) * S, (qy + r) * S), fill=RED)
        text(d, qx, qy - 4.4, str(number), "sans_bold", 8.4, PAPER, 0, "ma")
        placed.append((qx, qy))


def draw_also(d):
    top = 898
    text(d, 14, top, "ALSO ON SUNDAY 6 DECEMBER", "sans_bold", 10.0, COBALT, 0.9)
    hline(d, 14, 908.5, 1010, INK, 0.55)
    col_x = [14, 516]
    col_w = [480, 494]
    for i, item in enumerate(ALSO):
        col = i % 2
        row = i // 2
        x = col_x[col]
        y = 912.5 + row * 8.25
        text(d, x, y, f"{i + 1:02d}", "sans_bold", 8.0, RED)
        size, line = fit_one(item, "sans", col_w[col] - 23, [8.0])
        text(d, x + 22, y, line, "sans", size, INK)


def draw_check(d):
    size, lines = fit_lines(CHECK, "serif_it", 996, 2, [8.0])
    for j, line in enumerate(lines):
        text(d, 14, 990 + j * 8.4, line, "serif_it", size, INK)


def render():
    img = Image.new("RGB", (CW, CH), PAPER)
    d = ImageDraw.Draw(img)
    draw_top(d)
    draw_masthead(d)
    draw_stats(d)
    draw_cards(d)
    draw_map(d)
    draw_also(d)
    draw_check(d)
    return img.resize((W, H), Image.Resampling.LANCZOS)


def png_bytes(image, **save_args):
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True, **save_args)
    return buffer.getvalue()


def save_best(image):
    rgb = image.convert("RGB")
    candidates = [("rgb", 0.0, png_bytes(rgb))]
    for colors in (256, 192, 128, 112, 96, 80, 64):
        quant = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                             dither=Image.Dither.NONE)
        diff = ImageChops.difference(rgb, quant.convert("RGB"))
        rms = ImageStat.Stat(diff).rms
        error = math.sqrt(sum(v * v for v in rms) / 3)
        candidates.append((f"pal{colors}", error, png_bytes(quant)))
    for name, error, payload in candidates:
        print(f"  {name:6s} {len(payload) / 1024:7.1f} KiB  rmse {error:.2f}")
    good = [item for item in candidates if item[1] <= 1.8]
    if not good:
        good = [candidates[0]]
    chosen = min(good, key=lambda item: len(item[2]))
    OUT.write_bytes(chosen[2])
    print(f"wrote {OUT} ({len(chosen[2])} bytes, {chosen[0]})")


def main():
    image = render()
    save_best(image)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
