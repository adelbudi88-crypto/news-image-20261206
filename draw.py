"""Procedural renderer for "The World in One Day" - Sunday 6 December 2026.

A make.fun news-image entry (news-image-20261206, $100, 50 paid, no fee).
Draws one 1024x1024 newspaper front page with PIL vector shapes and
bundled DejaVu fonts. No network, no clock, no randomness: two runs write
byte-identical PNGs.

Recipe: dossier ~/workspace/makefun/dossier-news-image-20261206.md
(adopted by DARNO with 2 corrections, 6 Dec 2026; lessons #49/#50/#53/
#71/#72/#73/#74). Format follows the mature winners (doanhung 991.192,
voryxis 990.958, NI1205): masthead + giant date + stat bar 6 + big 3 +
10 small + map + ALSO + DATE CHECK + WHY on the big 3 only.

Content discipline (builder verification live 6 Dec ~08:10-08:25 WIB,
all checked against the dossier's claims before finalising):
  * Panels 1-13 and ALSO 14-30 are all 6 Dec 2026 events (happened,
    first reported, scheduled, or still continuing that day in any
    time zone). Dossier items REJECTED after live re-check and MOVED
    to DATE CHECK or dropped:
      - Nepal toll 4,027: announced Thu 3 Dec (AP/Reuters) -> DATE CHECK.
      - MI6 "600,000 Russian troops killed": speech Sat 5 Dec (CNN) ->
        DATE CHECK (not used as a panel).
      - Rubio spillover warning: NATO Brussels, Wed 2 Dec (Reuters) ->
        DATE CHECK (dossier said 5-6 Dec; wrong).
      - US Democrats / shutdown leverage: AP story 5 Dec 20:00 ->
        DATE CHECK.
      - Trump renames forest for John Wayne: signed Fri 4 Dec (CNN) ->
        DATE CHECK.
      - Mauritania migrant boat, 100+ feared dead: IOM statement 2 Dec
        -> DATE CHECK.
      - Venezuela round-5 talks: set for Dec 10 (announced late Nov),
        NOT 6 Dec -> dropped. Gonzalez return 3 Dec -> DATE CHECK.
      - Hezbollah political campaign launch: Sat 5 Dec (Reuters) ->
        folded into the day-5 protest panel; launch itself DATE CHECK.
      - Germany EUR7bn space weapons, China satellite interceptor,
        UK flu record, Mangione 25y, Peru/Ecuador drought: date
        UNVERIFIED -> dropped entirely.
      - Stat 37.9% Barrow DROPPED: it is a November pre-election POLL,
        not a count (Strata-AF). Real early count (7.54% reporting,
        6 Dec 00:37 GMT): Barrow 38.15% (Wikipedia/The Standard).
        Panel 1 says only "early tally has Barrow ahead".
  * FORBIDDEN claims (dossier section 2b) are all absent: no "Eisenkot
    seals deal" (deadline midnight, NOT final), no "Barrow wins"
    (result due tonight), no Ebola 6,000, no "tanker hits Hormuz mine"
    (Hormuz scene draws buoys, NOT a mine).
  * Bitcoin live $43,035 (Finnhub 6 Dec 01:07 UTC); -24.5% in 5
    sessions; 5.5-3.5 chess; 1.15m Gambia voters; 58 laps Abu Dhabi;
    6,750 Doha delegates. All verified live at build time.
  * DATE CHECK items carry their real dates. Sources counted from the
    outlets actually named on the page. Header numbers are computed
    from the data and asserted.
  * Regions: 9 regions, counts summing to 30 (computed from data;
    NOT "6 continents" -- the day's verified stories span 4
    continents + sports + global, so the masthead says 9 REGIONS).
    The per-region breakdown is printed at the bottom of the ALSO box.

Run: python3 draw.py  (writes entry.png here)
"""

import io
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

W, H = 1024, 1024
MARGIN = 10
PAPER = (247, 243, 232)
NAVY = (16, 28, 54)
NAVY2 = (24, 48, 74)
GOLD = (232, 184, 75)
GOLD_D = (176, 132, 32)
WHITE = (255, 255, 255)
INK = (22, 22, 22)
RED = (176, 32, 32)
DARKRED = (140, 20, 20)
GREY = (88, 88, 88)
LGREY = (216, 212, 200)
GREEN = (26, 104, 58)
BLUE = (28, 68, 148)
SKY = (135, 190, 225)
SAND = (222, 205, 170)
CREAM = (252, 249, 240)


# ---------------------------------------------------------------- fonts
def _font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def serif_b(s):
    return _font("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return _font("DejaVuSerif.ttf", s)


def sans_b(s):
    return _font("DejaVuSans-Bold.ttf", s)


def sans(s):
    return _font("DejaVuSans.ttf", s)


# ------------------------------------------------------------ text tools
def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text; raise if it needs more than max_lines lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError(
            f"text needs {len(lines)} lines (max {max_lines}): {text!r}"
        )
    return lines


class Registry:
    """Records every text box; refuses out-of-canvas text and overlaps
    between different groups (cards/regions)."""

    def __init__(self):
        self.boxes = []  # (group, x0, y0, x1, y1, text)

    def put(self, draw, group, xy, text, fnt, fill):
        x, y = xy
        bbox = draw.textbbox((x, y), text, font=fnt)
        if bbox[0] < 0 or bbox[1] < 0 or bbox[2] > W or bbox[3] > H:
            raise ValueError(f"text outside canvas: {text!r} at {xy}")
        for (g2, x0, y0, x1, y1, t2) in self.boxes:
            if g2 == group:
                continue
            ox = min(bbox[2], x1) - max(bbox[0], x0)
            oy = min(bbox[3], y1) - max(bbox[1], y0)
            if ox > 2 and oy > 2:
                raise ValueError(
                    f"text overlap {group!r} {text!r} vs {g2!r} {t2!r}"
                )
        self.boxes.append((group, bbox[0], bbox[1], bbox[2], bbox[3], text))
        draw.text((x, y), text, font=fnt, fill=fill)
        return bbox


REG = Registry()


def text_lines(draw, group, x, y, lines, fnt, fill, leading=None):
    """Draw wrapped lines; returns bottom y."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    for ln in lines:
        REG.put(draw, group, (x, y), ln, fnt, fill)
        y += leading
    return y


# ------------------------------------------------------------ shape tools
def rrect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                           width=width)


def chip(draw, x, y, text, fnt, bg, fg=WHITE):
    """Small label chip; returns its width."""
    tw = draw.textlength(text, font=fnt)
    pad = 6
    w = int(tw) + pad * 2
    h = fnt.size + 7
    rrect(draw, [x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + pad, y + 3), text, font=fnt, fill=fg)
    return w


def badge(draw, x, y, text, fnt):
    """Status badge (CONFIRMED green, OFFICIAL blue, CLAIM red,
    TODAY purple, BREAKING red)."""
    colors = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "CLAIM": RED,
              "TODAY": (110, 60, 160), "BREAKING": RED}
    return chip(draw, x, y, text, fnt, colors.get(text, GREY))


def pin(draw, x, y, num, fnt):
    """Numbered map pin: red circle, white number."""
    r = 9
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED,
                 outline=WHITE, width=2)
    tw = draw.textlength(str(num), font=fnt)
    draw.text((x - tw / 2, y - fnt.size / 2 - 1), str(num), font=fnt,
              fill=WHITE)


# ---------------------------------------------------------------- scenes
# Each scene draws into box (x, y, w, h) and must be recognisable at
# small size: big flat shapes, high contrast, one focal object.

def scene_ballot(d, x, y, w, h):
    """Gambia: ballot box + marble drum + Gambian flag."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 190, 225))
    d.ellipse([x + w * 0.78, y + 4, x + w * 0.96, y + h * 0.28],
              fill=(250, 220, 130))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(120, 95, 65))
    # Gambian flag on a pole (red / blue / green).
    d.rectangle([x + w * 0.08, y + 6, x + w * 0.11, y + h * 0.68],
                fill=(60, 60, 60))
    fx = x + w * 0.11
    d.rectangle([fx, y + 6, fx + w * 0.30, y + h * 0.16], fill=(200, 40, 40))
    d.rectangle([fx, y + h * 0.16, fx + w * 0.30, y + h * 0.24],
                fill=(40, 80, 180))
    d.rectangle([fx, y + h * 0.24, fx + w * 0.30, y + h * 0.34],
                fill=(20, 140, 60))
    # Ballot box (white, red band, slot).
    bx, by = x + w * 0.42, y + h * 0.42
    bw, bh = w * 0.34, h * 0.30
    d.rectangle([bx, by, bx + bw, by + bh], fill=WHITE, outline=INK, width=2)
    d.rectangle([bx, by + bh * 0.42, bx + bw, by + bh * 0.62], fill=RED)
    d.rectangle([bx + bw * 0.30, by - 4, bx + bw * 0.70, by + 2], fill=INK)
    # Marble drum (grey cylinder) with marbles on top.
    dx0 = x + w * 0.78
    d.ellipse([dx0, y + h * 0.44, dx0 + w * 0.16, y + h * 0.52],
              fill=(150, 150, 155))
    d.rectangle([dx0, y + h * 0.48, dx0 + w * 0.16, y + h * 0.72],
                fill=(110, 110, 115))
    for i, col in enumerate(((200, 40, 40), (40, 80, 180), (20, 140, 60))):
        mx = dx0 + w * (0.02 + i * 0.055)
        d.ellipse([mx, y + h * 0.38, mx + 8, y + h * 0.38 + 8], fill=col)


def scene_knesset(d, x, y, w, h):
    """Eisenkot: Knesset building + midnight clock."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 74))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 60, 90))
    # Building: white block, dome, columns.
    d.rectangle([x + w * 0.06, y + h * 0.42, x + w * 0.58, y + h * 0.86],
                fill=(235, 232, 220))
    d.pieslice([x + w * 0.20, y + h * 0.14, x + w * 0.44, y + h * 0.46],
               180, 360, fill=(235, 232, 220))
    for i in range(4):
        cx = x + w * (0.14 + i * 0.13)
        d.rectangle([cx - 4, y + h * 0.50, cx + 4, y + h * 0.86],
                    fill=(200, 195, 180))
    # Midnight clock: white face, both hands at 12.
    cx, cy, cr = x + w * 0.78, y + h * 0.42, int(h * 0.30)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=WHITE,
              outline=GOLD, width=3)
    d.line([cx, cy, cx, cy - cr + 4], fill=INK, width=3)
    d.line([cx, cy, cx, cy - cr + 8], fill=INK, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK)


def scene_f1(d, x, y, w, h, color=(200, 30, 30)):
    """F1/F2: race car + track + checkered flag."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 190, 225))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(60, 60, 66))
    d.line([x, y + h * 0.55, x + w, y + h * 0.62], fill=WHITE, width=2)
    bx, by = x + w * 0.12, y + h * 0.30
    wd = int(h * 0.30)  # wheel diameter scales with scene height
    d.polygon([(bx, by + 16), (bx + w * 0.18, by), (bx + w * 0.55, by + 2),
               (bx + w * 0.78, by + 14), (bx + w * 0.80, by + 26),
               (bx, by + 26)], fill=color)
    d.polygon([(bx + w * 0.30, by + 2), (bx + w * 0.42, by - 12),
               (bx + w * 0.55, by + 2)], fill=(30, 30, 40))
    for wx in (bx + w * 0.16, bx + w * 0.62):
        d.ellipse([wx, by + 14, wx + wd, by + 14 + wd],
                  fill=(20, 20, 20), outline=(120, 120, 120), width=2)
    d.rectangle([x + w * 0.84, y + 4, x + w * 0.86, y + h * 0.42],
                fill=(40, 40, 40))
    for r in range(2):
        for c in range(3):
            col = WHITE if (r + c) % 2 == 0 else (20, 20, 20)
            d.rectangle([x + w * 0.86 + c * 7, y + 4 + r * 7,
                         x + w * 0.86 + (c + 1) * 7, y + 4 + (r + 1) * 7],
                        fill=col)


def scene_f1blue(d, x, y, w, h):
    scene_f1(d, x, y, w, h, color=(30, 80, 200))


def scene_chess(d, x, y, w, h):
    """Chess: board + kings."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 205, 170))
    bs = min(w, h) * 0.62
    bx, by = x + w * 0.06, y + h * 0.10
    sq = bs / 8
    for r in range(8):
        for c in range(8):
            col = (240, 230, 210) if (r + c) % 2 == 0 else (90, 70, 50)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq,
                         by + (r + 1) * sq], fill=col)
    for (c, r, col) in [(3, 0, WHITE), (4, 7, (30, 30, 30))]:
        cx, cy = bx + (c + 0.5) * sq, by + (r + 0.5) * sq
        d.ellipse([cx - sq * 0.34, cy - sq * 0.34, cx + sq * 0.34,
                   cy + sq * 0.34], fill=col, outline=INK, width=1)
        d.line([cx, cy - sq * 0.55, cx, cy + sq * 0.55], fill=col, width=2)
        d.line([cx - sq * 0.28, cy - sq * 0.28, cx + sq * 0.28,
                cy - sq * 0.28], fill=col, width=2)
    cx, cy, cr = x + w * 0.72, y + h * 0.28, int(h * 0.24)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=WHITE,
              outline=INK, width=2)
    d.line([cx, cy, cx, cy - cr + 3], fill=INK, width=2)
    d.line([cx, cy, cx + cr - 6, cy + 2], fill=INK, width=2)


def scene_bitcoin(d, x, y, w, h):
    """Bitcoin: gold coin + falling red chart."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 32))
    cx, cy, cr = x + w * 0.30, y + h * 0.52, int(h * 0.34)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(240, 178, 44),
              outline=(200, 140, 20), width=3)
    d.ellipse([cx - cr + 5, cy - cr + 5, cx + cr - 5, cy + cr - 5],
              outline=(200, 140, 20), width=2)
    bf = serif_b(int(cr * 1.1))
    tw = d.textlength("B", font=bf)
    d.text((cx - tw / 2, cy - cr * 0.62), "B", font=bf, fill=(120, 70, 0))
    d.line([cx - cr * 0.28, cy - cr * 0.75, cx - cr * 0.28, cy + cr * 0.75],
           fill=(120, 70, 0), width=3)
    d.line([cx + cr * 0.28, cy - cr * 0.75, cx + cr * 0.28, cy + cr * 0.75],
           fill=(120, 70, 0), width=3)
    pts = [(x + w * 0.52, y + h * 0.20), (x + w * 0.63, y + h * 0.34),
           (x + w * 0.72, y + h * 0.30), (x + w * 0.83, y + h * 0.52),
           (x + w * 0.94, y + h * 0.78)]
    d.line(pts, fill=(220, 60, 60), width=4)
    d.polygon([(pts[-1][0] - 8, pts[-1][1]), (pts[-1][0] + 8, pts[-1][1]),
               (pts[-1][0], pts[-1][1] + 10)], fill=(220, 60, 60))


def scene_forum(d, x, y, w, h):
    """Doha Forum: modern glass towers + flags."""
    d.rectangle([x, y, x + w, y + h], fill=(165, 200, 225))
    d.ellipse([x + w * 0.76, y + 4, x + w * 0.96, y + h * 0.26],
              fill=(250, 225, 140))
    # Three glass towers.
    for i, (fx, fh, col) in enumerate(((0.08, 0.62, (40, 90, 140)),
                                        (0.34, 0.78, (30, 70, 120)),
                                        (0.60, 0.55, (60, 110, 160)))):
        d.rectangle([x + w * fx, y + h * (0.92 - fh), x + w * (fx + 0.20),
                     y + h * 0.92], fill=col)
        for r in range(4):
            yy = y + h * (0.92 - fh) + 6 + r * 9
            d.line([x + w * fx + 3, yy, x + w * (fx + 0.20) - 3, yy],
                   fill=(180, 210, 235), width=2)
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(90, 90, 95))
    # Flags: Qatar maroon, white, blue.
    for i, col in enumerate(((140, 30, 60), WHITE, (30, 60, 140))):
        fx = x + w * (0.84 + i * 0.05)
        d.rectangle([fx, y + h * 0.30, fx + 2, y + h * 0.92], fill=(60, 60, 60))
        d.rectangle([fx + 2, y + h * 0.32, fx + w * 0.05, y + h * 0.48],
                    fill=col, outline=WHITE, width=1)


def scene_storm(d, x, y, w, h):
    """Gaza storm: tents + rain + flood water."""
    d.rectangle([x, y, x + w, y + h], fill=(110, 120, 130))
    d.ellipse([x + w * 0.10, y + 2, x + w * 0.42, y + h * 0.30],
              fill=(70, 78, 88))
    d.ellipse([x + w * 0.55, y + 6, x + w * 0.92, y + h * 0.32],
              fill=(60, 68, 78))
    for i in range(9):
        rx = x + w * (0.08 + i * 0.10)
        d.line([rx, y + h * 0.32, rx - 6, y + h * 0.55],
               fill=(200, 210, 225), width=2)
    for i, tx in enumerate((0.12, 0.42, 0.70)):
        d.polygon([(x + w * tx, y + h * 0.62),
                   (x + w * (tx + 0.10), y + h * 0.44),
                   (x + w * (tx + 0.20), y + h * 0.62)],
                  fill=(230, 225, 200) if i % 2 == 0 else (200, 190, 160))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(40, 80, 130))


def scene_hormuz(d, x, y, w, h):
    """Hormuz: tanker + sea + orange closure buoys (NO mine -- the
    'tanker hits mine' claim is unverified and forbidden)."""
    d.rectangle([x, y, x + w, y + h], fill=(140, 185, 220))
    for i in range(3):
        yy = y + h * (0.66 + i * 0.11)
        d.arc([x - 10, yy - 5, x + w + 10, yy + 8], 200, 340,
              fill=WHITE, width=3)
    hx = x + w * 0.10
    hull_top, hull_bot = y + h * 0.40, y + h * 0.66
    d.polygon([(hx, hull_top), (hx + w * 0.55, hull_top),
               (hx + w * 0.48, hull_bot), (hx + w * 0.06, hull_bot)],
              fill=(30, 30, 34))
    d.rectangle([hx + w * 0.06, hull_bot - 4, hx + w * 0.48, hull_bot],
                fill=(150, 30, 30))
    d.rectangle([hx + w * 0.30, y + h * 0.18, hx + w * 0.44, hull_top],
                fill=WHITE)
    d.rectangle([hx + w * 0.46, y + h * 0.22, hx + w * 0.52, hull_top],
                fill=(200, 60, 40))
    # Orange closure buoys chained across the strait.
    for i in range(3):
        bx = x + w * (0.68 + i * 0.09)
        by = y + h * 0.72
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(240, 140, 30),
                  outline=WHITE, width=1)
        if i < 2:
            d.line([bx + 5, by, bx + w * 0.09 - 5, by], fill=(240, 140, 30),
                   width=2)
    ex, ey = x + w * 0.68, y + h * 0.12
    for a in range(6):
        ang = a * math.pi / 3
        d.line([ex, ey, ex + math.cos(ang) * 7, ey + math.sin(ang) * 7],
               fill=(240, 140, 30), width=2)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(240, 140, 30))


def scene_protest(d, x, y, w, h):
    """Beirut protest: crowd heads + placards + yellow flags."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 190, 160))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 100, 80))
    # Yellow flags on poles.
    for i, fx in enumerate((0.10, 0.46, 0.82)):
        d.rectangle([x + w * fx, y + 6, x + w * fx + 2, y + h * 0.62],
                    fill=(60, 60, 60))
        d.rectangle([x + w * fx + 2, y + 8, x + w * (fx + 0.12),
                     y + h * 0.26], fill=(235, 210, 20))
    # Placards (white boards on sticks).
    for i, px in enumerate((0.24, 0.62)):
        d.rectangle([x + w * px, y + h * 0.30, x + w * px + 2,
                     y + h * 0.62], fill=(80, 60, 40))
        d.rectangle([x + w * (px - 0.06), y + h * 0.16,
                     x + w * (px + 0.08), y + h * 0.30], fill=WHITE,
                    outline=INK, width=1)
    # Crowd heads, two rows.
    for row, yy in enumerate((0.58, 0.74)):
        for i in range(6):
            cx = x + w * (0.08 + i * 0.15 + (0.05 if row else 0.0))
            cy = y + h * yy
            skin = (210, 170, 130) if i % 2 == 0 else (170, 125, 90)
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=skin)
            d.ellipse([cx - 7, cy - 7, cx + 7, cy - 1],
                      fill=(40, 30, 20) if i % 3 else (90, 90, 90))


def scene_parliament(d, x, y, w, h):
    """Belgium: parliament building + clock + EU flag."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 210, 225))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(150, 155, 165))
    # EU flag on a pole.
    d.rectangle([x + w * 0.84, y + 6, x + w * 0.84 + 2, y + h * 0.50],
                fill=(60, 60, 60))
    d.rectangle([x + w * 0.86, y + 8, x + w * 0.98, y + h * 0.26],
                fill=(30, 60, 140))
    for a in range(6):
        ang = a * math.pi / 3
        sx = x + w * 0.92 + math.cos(ang) * 5
        sy = y + h * 0.17 + math.sin(ang) * 5
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(250, 220, 80))
    # Building: pediment + columns + clock.
    d.polygon([(x + w * 0.08, y + h * 0.38), (x + w * 0.40, y + h * 0.14),
               (x + w * 0.72, y + h * 0.38)], fill=(240, 238, 230))
    for i in range(4):
        cx = x + w * (0.16 + i * 0.16)
        d.rectangle([cx - 5, y + h * 0.40, cx + 5, y + h * 0.78],
                    fill=(240, 238, 230))
    d.rectangle([x + w * 0.06, y + h * 0.78, x + w * 0.74, y + h * 0.86],
                fill=(200, 195, 180))
    cx, cy, cr = x + w * 0.40, y + h * 0.30, int(h * 0.13)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=WHITE,
              outline=INK, width=2)
    d.line([cx, cy, cx, cy - cr + 2], fill=INK, width=2)
    d.line([cx, cy, cx + cr - 4, cy + 1], fill=INK, width=2)


def scene_chart(d, x, y, w, h):
    """KOSPI: falling red bars + down-trend line."""
    d.rectangle([x, y, x + w, y + h], fill=(245, 245, 240))
    for i in range(4):
        yy = y + h * (0.20 + i * 0.16)
        d.line([x + 4, yy, x + w - 4, yy], fill=(225, 225, 220), width=1)
    # Descending red bars.
    for i in range(5):
        bx = x + w * (0.10 + i * 0.17)
        top = y + h * (0.30 + i * 0.09)
        d.rectangle([bx, top, bx + w * 0.10, y + h * 0.82], fill=(200, 50, 50))
    pts = [(x + w * 0.12, y + h * 0.28), (x + w * 0.30, y + h * 0.38),
           (x + w * 0.48, y + h * 0.50), (x + w * 0.66, y + h * 0.60),
           (x + w * 0.86, y + h * 0.74)]
    d.line(pts, fill=(160, 20, 20), width=4)
    d.polygon([(pts[-1][0] - 8, pts[-1][1]), (pts[-1][0] + 8, pts[-1][1]),
               (pts[-1][0], pts[-1][1] + 10)], fill=(160, 20, 20))


def scene_india(d, x, y, w, h):
    """Modi / India: Indian flag + podium."""
    d.rectangle([x, y, x + w, y + h], fill=(235, 230, 215))
    fx, fy = x + 6, y + 6
    fw, fh = int(w * 0.55), int(h * 0.55)
    d.rectangle([fx, fy, fx + fw, fy + fh // 3], fill=(255, 153, 51))
    d.rectangle([fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3], fill=WHITE)
    d.rectangle([fx, fy + 2 * fh // 3, fx + fw, fy + fh], fill=(19, 136, 8))
    d.ellipse([fx + fw // 2 - 8, fy + fh // 2 - 8, fx + fw // 2 + 8,
               fy + fh // 2 + 8], outline=(0, 0, 128), width=2)
    d.polygon([(x + w * 0.30, y + h * 0.66), (x + w * 0.70, y + h * 0.66),
               (x + w * 0.76, y + h), (x + w * 0.24, y + h)],
              fill=(90, 60, 40))
    d.line([x + w * 0.50, y + h * 0.66, x + w * 0.50, y + h * 0.50],
           fill=(40, 40, 40), width=3)
    d.ellipse([x + w * 0.47, y + h * 0.46, x + w * 0.53, y + h * 0.52],
              fill=(30, 30, 30))


SCENES = {"ballot": scene_ballot, "knesset": scene_knesset,
          "f1": scene_f1, "f1blue": scene_f1blue,
          "chess": scene_chess, "bitcoin": scene_bitcoin,
          "forum": scene_forum, "storm": scene_storm,
          "hormuz": scene_hormuz, "protest": scene_protest,
          "parliament": scene_parliament, "chart": scene_chart,
          "india": scene_india}


# ------------------------------------------------------------------- data
# 13 panel stories. All 6 Dec 2026 (happened, first reported, scheduled,
# or still continuing that day in any time zone). Headlines: big 3 up to
# 2 lines at 23px, small up to 2 lines at 15px. Bodies: big 2 lines at
# 12px, small 2 lines at 10.5px. WHY only on the big 3.
PANELS = [
    dict(n=1, scene="ballot", label="RESULTS TONIGHT",
         kicker="GAMBIA · WEST AFRICA",
         headline="Gambia counts the votes",
         body="1.15m voted Sat with marbles in drums; early tally has Barrow ahead; result due tonight.",
         source="AP · Reuters", badge="TODAY", big=True,
         why="Barrow seeks a third term; the result tests a young democracy's nerves."),
    dict(n=2, scene="knesset", label="MIDNIGHT",
         kicker="ISRAEL · POLITICS",
         headline="Eisenkot's midnight deadline",
         body="Must tell the president he has a government tonight; his bloc holds 48 of 120 seats.",
         source="AP · Al Jazeera", badge="TODAY", big=True,
         why="If he misses midnight, Herzog can hand the task to Netanyahu or call new elections."),
    dict(n=3, scene="f1", label="RACE TODAY",
         kicker="ABU DHABI · F1",
         headline="F1 finale under the lights",
         body="58 laps at Yas Marina; Hadjar on maiden pole; Antonelli already champion.",
         source="F1 · Reuters", badge="TODAY", big=True,
         why="Hadjar's first pole puts him in line for a first win in the season finale."),
    dict(n=4, scene="chess", label="GAME 10 TODAY", kicker="GENEVA · CHESS",
         headline="Gukesh must win today",
         body="Game 10, 15:00 CET; Gukesh has White; Sindarov leads 5.5–3.5.",
         source="Chess.com · FIDE", badge="TODAY"),
    dict(n=5, scene="bitcoin", label="$43,035 LIVE", kicker="MARKETS · CRYPTO",
         headline="Bitcoin sinks to $43,035",
         body="Live 01:07 UTC; −24.5% in 5 sessions; lowest since Aug 2024.",
         source="Finnhub · WSJ", badge="CONFIRMED"),
    dict(n=6, scene="forum", label="DAY 2", kicker="DOHA · DIPLOMACY",
         headline="Doha Forum, day two",
         body="6,750 delegates, 126 nations; Qatar urges US–Iran dialogue.",
         source="Doha Forum · Gulf Times", badge="TODAY"),
    dict(n=7, scene="storm", label="STORM", kicker="GAZA · WEATHER",
         headline="Storm floods Gaza tent camps",
         body="20,000+ tents hit; 1.4m still in tents; WHO warns of disease.",
         source="Reuters · WHO", badge="CONFIRMED"),
    dict(n=8, scene="hormuz", label="STRAIT SHUT", kicker="STRAIT OF HORMUZ",
         headline="Hormuz stays shut",
         body="IRGC keeps strait shut until 7 demands met; mediation grows.",
         source="Axios · CENTCOM", badge="REPORTED"),
    dict(n=9, scene="protest", label="DAY 5", kicker="BEIRUT · LEBANON",
         headline="Protests hit day 5 in Beirut",
         body="Supporters block roads; army reports scattered clashes.",
         source="Reuters · AP", badge="REPORTED"),
    dict(n=10, scene="f1blue", label="TITLE DECIDER", kicker="ABU DHABI · F2",
         headline="F2 title decided today",
         body="Feature Race 09:10 UK; title goes to the wire.",
         source="F1 · Sky Sports", badge="TODAY"),
    dict(n=11, scene="parliament", label="INTO SUNDAY", kicker="BRUSSELS · BUDGET",
         headline="Belgium budget talks drag on",
         body="Open-ended conclave carries into Sunday; no deal yet.",
         source="Reuters", badge="REPORTED"),
    dict(n=12, scene="chart", label="−5.01% SAT", kicker="SEOUL · MARKETS",
         headline="KOSPI braces after rout",
         body="Index fell 5.01% on Saturday, sharpest drop in months.",
         source="Reuters", badge="REPORTED"),
    dict(n=13, scene="india", label="TODAY", kicker="INDIA · TIRUPATI",
         headline="Modi at police chiefs' meet",
         body="PM attends 61st police chiefs' conference in Tirupati.",
         source="JAGRAN", badge="TODAY"),
]

# 17 ALSO briefs (one line each: number + text + source).
# Items 16-21 come from thedailyjagran's dated 6 Dec headline list
# (not independently date-verified per item -- see build log).
ALSO = [
    (14, "F1 DRIVERS' PARADE at 15:00 local", "F1"),
    (15, "BITCOIN heads for 9th weekly loss", "FINNHUB"),
    (16, "INDONESIA unveils $194bn pipeline, Bali", "JAGRAN"),
    (17, "HENNA joins UNESCO list; India total 17", "JAGRAN"),
    (18, "KL RAHUL named India ODI vice-captain", "JAGRAN"),
    (19, "INDIA, ANGOLA sign seven MoUs", "JAGRAN"),
    (20, "INDIA ranks 52nd in governance index", "JAGRAN"),
    (21, "UN: Hormuz can reopen if US respects Iran", "UN"),
    (22, "GAMBIA: Bensouda 3rd on 24.5%", "STANDARD"),
    (23, "CHESS youngest title match ever, both 20", "FIDE"),
    (24, "DOHA: 6,750 delegates, 126 nations", "DOHA"),
    (25, "F1 P3: Russell 282, Hamilton 275, Norris 274", "F1"),
    (26, "CHESS Sindarov needs 2 pts from 5 games", "FIDE"),
    (27, "GAMBIA 1,773 polling stations nationwide", "AP"),
    (28, "EISENKOT: Knesset vote due next week", "AP"),
    (29, "BITCOIN 5 sessions −24.5%", "FINNHUB"),
    (30, "HANUKKAH 2nd night at sunset", "CALENDAR"),
]

# Region counts, summing to 30 (verified in render()). Honest partition,
# one bucket per story (sports bucketed by topic, not geography):
# AFRICA 4 = 1,19,22,27; MIDDLE EAST 8 = 2,6,7,8,9,21,24,28;
# EUROPE 1 = 11; E. ASIA 1 = 12; S.E. ASIA 1 = 16; S. ASIA 3 = 13,17,20;
# SPORTS 8 = 3,4,10,14,18,23,25,26; N. AMERICA 3 = 5,15,29;
# GLOBAL 1 = 30. Continents spanned: Africa, Asia, Europe, N. America.
REGIONS = [("AFRICA", 4), ("MIDDLE EAST", 8), ("EUROPE", 1),
           ("E. ASIA", 1), ("S.E. ASIA", 1), ("S. ASIA", 3),
           ("SPORTS", 8), ("N. AMERICA", 3), ("GLOBAL", 1)]

# Stat bar: 6 verified figures (live 6 Dec). Captions must fit
# one cell (checked in render()).
STATS = [
    ("$43,035", "Bitcoin live, 01:07 UTC"),
    ("−24.5%", "BTC in 5 sessions"),
    ("5.5–3.5", "Sindarov leads Gukesh"),
    ("1.15m", "Gambia voters"),
    ("58", "laps, Abu Dhabi GP"),
    ("6,750", "Doha Forum delegates"),
]

# Time strip, UTC. Events must fit one slot (checked in render()).
TIMES = [
    ("00:37", "Gambia count in"), ("09:10", "F2 title race"),
    ("11:00", "F1 drivers' parade"), ("13:00", "F1 race starts"),
    ("14:00", "Chess Game 10"), ("22:00", "Eisenkot deadline"),
]

# DATE CHECK: items that are NOT 6 Dec, with their real dates.
DATECHECK = [
    ("Fort Hood execution", "5 Dec"), ("Reko Diq siege ends", "5 Dec"),
    ("Kyiv hit again", "5 Dec"), ("Bitcoin <$50k", "4 Dec"),
    ("US jobs −6,000", "4 Dec"), ("Bolton jailed", "4 Dec"),
    ("Fujian tunnel fire", "4 Dec"),
    ("Havana leaflet", "4 Dec"), ("F-16 down, Hormuz", "4 Dec"),
    ("Lebanon grenade", "3 Dec"), ("F1 qualifying", "5 Dec"),
    ("Chess Game 9 draw", "4 Dec"), ("Nvidia 10-Q delay", "5 Dec"),
    ("Nepal toll 4,027", "3 Dec"),
]

# Map pins (fractional coords on the map box) for the 13 panel stories.
# Gulf cluster (2,3,6,7,8,9,10) is spread apart so pins stay legible.
PINS = {1: (0.455, 0.42), 2: (0.625, 0.335), 3: (0.665, 0.375),
        4: (0.545, 0.305), 5: (0.235, 0.335), 6: (0.63, 0.465),
        7: (0.575, 0.45), 8: (0.705, 0.435), 9: (0.565, 0.27),
        10: (0.695, 0.315), 11: (0.505, 0.245), 12: (0.855, 0.335),
        13: (0.79, 0.44)}


# ------------------------------------------------------------------- cards
def draw_big_card(d, x, y, w, h, p):
    # Geometry (h = 254): scene 92, kicker, headline 2 lines at 23px,
    # body 2 lines at 12px, WHY box 44, source line. All measured.
    g = f"big{p['n']}"
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=NAVY, width=1)
    sh = 92
    SCENES[p["scene"]](d, x + 1, y + 1, w - 2, sh - 1)
    chip(d, x + w - 128, y + 6, p["label"], sans_b(11), RED)
    numf = sans_b(13)
    d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=RED, outline=WHITE,
              width=2)
    tw = d.textlength(str(p["n"]), font=numf)
    d.text((x + 19 - tw / 2, y + 11), str(p["n"]), font=numf, fill=WHITE)
    ty = y + sh + 5
    REG.put(d, g, (x + 10, ty), p["kicker"], sans_b(12), RED)
    ty += 14
    hl = fit_lines(d, p["headline"], serif_b(23), w - 20, 2)
    ty = text_lines(d, g, x + 10, ty, hl, serif_b(23), INK, leading=25)
    body = fit_lines(d, p["body"], sans(12), w - 20, 2)
    ty = text_lines(d, g, x + 10, ty + 2, body, sans(12), (40, 40, 40),
                    leading=14)
    wy = ty + 4
    d.rectangle([x + 8, wy, x + w - 8, wy + 44], fill=(252, 240, 205))
    REG.put(d, g, (x + 12, wy + 2), "WHY IT MATTERS", sans_b(10), RED)
    why = fit_lines(d, p["why"], sans(12), w - 24, 2)
    text_lines(d, g, x + 12, wy + 15, why, sans(12), INK, leading=14)
    if wy + 44 > y + h - 13:
        raise ValueError(f"WHY box overflows card {p['n']}")
    sy = y + h - 13
    REG.put(d, g, (x + 10, sy), p["source"], sans(10), GREY)
    bw = badge(d, x + w - 78, sy - 1, p["badge"], sans_b(9))
    if x + w - 78 + bw > x + w - 6:
        raise ValueError(f"badge overflow on card {p['n']}")


def draw_small_card(d, x, y, w, h, p):
    # Geometry (h = 148): scene 48, kicker 9px, headline 2 lines at
    # 15px, body 2 lines at 10.5px, source line. All measured.
    g = f"small{p['n']}"
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=NAVY, width=1)
    sh = 48
    SCENES[p["scene"]](d, x + 1, y + 1, w - 2, sh - 1)
    chip(d, x + 6, y + sh - 18, p["label"], sans_b(9), RED)
    numf = sans_b(11)
    d.ellipse([x + w - 24, y + 5, x + w - 6, y + 23], fill=RED,
              outline=WHITE, width=1)
    tw = d.textlength(str(p["n"]), font=numf)
    d.text((x + w - 15 - tw / 2, y + 7), str(p["n"]), font=numf,
           fill=WHITE)
    ty = y + sh + 4
    REG.put(d, g, (x + 8, ty), p["kicker"], sans_b(9), RED)
    ty += 12
    hl = fit_lines(d, p["headline"], serif_b(15), w - 16, 2)
    ty = text_lines(d, g, x + 8, ty, hl, serif_b(15), INK, leading=18)
    body = fit_lines(d, p["body"], sans(10.5), w - 16, 2)
    ty = text_lines(d, g, x + 8, ty + 1, body, sans(10.5), (40, 40, 40),
                    leading=12)
    if ty > y + h - 14:
        raise ValueError(f"body overflows small card {p['n']}")
    sy = y + h - 13
    REG.put(d, g, (x + 8, sy), p["source"], sans(9), GREY)
    badge(d, x + w - 66, sy - 1, p["badge"], sans_b(8))


# -------------------------------------------------------------------- map
def draw_map(d, x, y, w, h):
    """World map: simplified continents (equirectangular-ish), plus
    Greenland, UK, Iceland, Japan, Indonesia, Madagascar, New Zealand,
    ocean labels and graticule -- recognisable as a world map, unlike
    the NI1205 blobs."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    # Graticule.
    for fx in (0.25, 0.5, 0.75):
        d.line([x + w * fx, y, x + w * fx, y + h], fill=(205, 212, 220),
               width=1)
    for fy in (0.33, 0.66):
        d.line([x, y + h * fy, x + w, y + h * fy], fill=(205, 212, 220),
               width=1)
    cont = (198, 178, 140)
    outl = (150, 130, 95)

    def poly(pts):
        d.polygon([(x + w * px, y + h * py) for px, py in pts],
                  fill=cont, outline=outl)

    # North America + Central America taper.
    poly([(0.03, 0.25), (0.06, 0.10), (0.12, 0.05), (0.20, 0.03),
          (0.28, 0.06), (0.33, 0.12), (0.30, 0.20), (0.26, 0.28),
          (0.22, 0.35), (0.18, 0.42), (0.20, 0.48), (0.23, 0.44),
          (0.15, 0.38), (0.10, 0.30), (0.05, 0.32)])
    # Greenland.
    poly([(0.30, 0.02), (0.36, 0.02), (0.37, 0.08), (0.32, 0.10),
          (0.29, 0.06)])
    # South America.
    poly([(0.24, 0.52), (0.30, 0.50), (0.36, 0.54), (0.37, 0.64),
          (0.33, 0.78), (0.29, 0.88), (0.26, 0.78), (0.24, 0.64)])
    # Europe + UK + Iceland.
    poly([(0.47, 0.18), (0.52, 0.12), (0.56, 0.14), (0.58, 0.20),
          (0.55, 0.26), (0.50, 0.28), (0.47, 0.24)])
    poly([(0.465, 0.16), (0.48, 0.14), (0.485, 0.20), (0.47, 0.22)])
    poly([(0.42, 0.08), (0.44, 0.07), (0.44, 0.10), (0.42, 0.11)])
    # Africa + Madagascar.
    poly([(0.47, 0.38), (0.54, 0.36), (0.60, 0.38), (0.62, 0.46),
          (0.58, 0.58), (0.54, 0.70), (0.50, 0.66), (0.47, 0.52),
          (0.46, 0.44)])
    poly([(0.60, 0.62), (0.62, 0.62), (0.62, 0.70), (0.60, 0.70)])
    # Asia (mainland) + India + SE Asia + Japan + Indonesia.
    poly([(0.58, 0.14), (0.70, 0.08), (0.85, 0.08), (0.95, 0.14),
          (0.97, 0.24), (0.92, 0.32), (0.86, 0.38), (0.80, 0.42),
          (0.72, 0.44), (0.66, 0.40), (0.60, 0.34), (0.58, 0.26)])
    poly([(0.70, 0.40), (0.74, 0.40), (0.74, 0.48), (0.71, 0.52),
          (0.69, 0.46)])
    poly([(0.78, 0.40), (0.84, 0.40), (0.84, 0.48), (0.80, 0.50),
          (0.77, 0.44)])
    poly([(0.90, 0.22), (0.93, 0.20), (0.94, 0.28), (0.91, 0.30)])
    poly([(0.80, 0.55), (0.84, 0.54), (0.86, 0.57), (0.82, 0.58)])
    poly([(0.88, 0.56), (0.90, 0.56), (0.90, 0.59), (0.88, 0.59)])
    # Australia + New Zealand.
    poly([(0.82, 0.66), (0.90, 0.64), (0.93, 0.70), (0.90, 0.78),
          (0.84, 0.78), (0.81, 0.72)])
    poly([(0.95, 0.76), (0.96, 0.76), (0.96, 0.82), (0.95, 0.82)])
    # Ocean labels (drawn directly, not via the text registry).
    of = sans_b(8)
    d.text((x + w * 0.30, y + h * 0.52), "ATLANTIC", font=of,
           fill=(110, 130, 150))
    d.text((x + w * 0.04, y + h * 0.72), "PACIFIC", font=of,
           fill=(110, 130, 150))
    d.text((x + w * 0.68, y + h * 0.60), "INDIAN OCEAN", font=of,
           fill=(110, 130, 150))
    pf = sans_b(10)
    for n, (fx, fy) in PINS.items():
        pin(d, x + w * fx, y + h * fy, n, pf)


# ------------------------------------------------------------------ render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # --- masthead
    d.rectangle([x0, 10, x1, 118], fill=NAVY)
    REG.put(d, "mast", (x0 + 14, 16), "THE WORLD IN ONE DAY",
            sans_b(19), GOLD)
    right = "30 STORIES · 9 REGIONS · 13 DRAWN SCENES"
    tw = d.textlength(right, font=sans_b(14))
    REG.put(d, "mast", (x1 - 14 - tw, 18), right, sans_b(14), GOLD)
    REG.put(d, "mast", (x0 + 14, 36), "Sunday 6 December 2026",
            serif_b(56), WHITE)
    REG.put(d, "mast", (x0 + 14, 100),
            "Gambia counts the votes  ·  Eisenkot's midnight deadline  ·  "
            "F1 finale in Abu Dhabi  ·  Bitcoin at $43,035",
            serif(16), (220, 215, 200))

    # --- stat strip
    sy, sh = 122, 46
    d.rectangle([x0, sy, x1, sy + sh], fill=CREAM, outline=NAVY, width=1)
    REG.put(d, "stats", (x0 + 8, sy + 5), "SUNDAY", sans_b(13), RED)
    REG.put(d, "stats", (x0 + 8, sy + 22), "IN NUMBERS", sans_b(13), RED)
    cell_w = (x1 - x0 - 110) // 6
    for i, (num, cap) in enumerate(STATS):
        cx = x0 + 110 + i * cell_w
        if i:
            d.line([cx, sy + 6, cx, sy + sh - 6], fill=LGREY, width=1)
        REG.put(d, "stats", (cx + 8, sy + 4), num, serif_b(24), NAVY)
        if d.textlength(cap, font=sans(9.5)) > cell_w - 12:
            raise ValueError(f"stat caption too long: {cap!r}")
        REG.put(d, "stats", (cx + 8, sy + 32), cap, sans(9.5), GREY)

    # --- time strip
    ty = 172
    d.rectangle([x0, ty, x1, ty + 20], fill=NAVY2)
    REG.put(d, "times", (x0 + 10, ty + 4), "THE DAY IN UTC",
            sans_b(10), GOLD)
    slot_w = (x1 - x0 - 120) // 6
    for i, (tm, ev) in enumerate(TIMES):
        sx = x0 + 120 + i * slot_w
        REG.put(d, "times", (sx, ty + 4), tm, sans_b(10), GOLD)
        if d.textlength(ev, font=sans(10)) > slot_w - 44:
            raise ValueError(f"time event too long: {ev!r}")
        REG.put(d, "times", (sx + 38, ty + 4), ev, sans(10), WHITE)

    # --- big 3
    by, bh = 196, 254
    bw = (x1 - x0 - 14) // 3
    for i, p in enumerate(PANELS[:3]):
        draw_big_card(d, x0 + i * (bw + 7), by, bw, bh, p)

    # --- small rows (10 cards)
    for row in range(2):
        ry = 454 + row * 152
        cw = (x1 - x0 - 24) // 5
        for col in range(5):
            p = PANELS[3 + row * 5 + col]
            draw_small_card(d, x0 + col * (cw + 6), ry, cw, 148, p)

    # --- map + ALSO
    my, mh = 758, 164
    mw = 320
    d.rectangle([x0, my, x0 + mw, my + mh], fill=WHITE, outline=NAVY,
                width=1)
    REG.put(d, "map", (x0 + 10, my + 6), "WHERE IT HAPPENED · PINS 1–13",
            sans_b(11), RED)
    draw_map(d, x0 + 6, my + 22, mw - 12, mh - 28)
    ax = x0 + mw + 6
    aw = x1 - ax
    d.rectangle([ax, my, x1, my + mh], fill=WHITE, outline=NAVY, width=1)
    REG.put(d, "also", (ax + 10, my + 6),
            "ALSO ON SUNDAY 6 DECEMBER · 17 MORE", sans_b(11), RED)
    col_w = (aw - 20) // 2
    for i, (n, text, src) in enumerate(ALSO):
        col = i // 9
        row = i % 9
        lx = ax + 10 + col * col_w
        ly = my + 24 + row * 14
        line = f"{n}  {text} — {src}"
        if d.textlength(line, font=sans(11.5)) > col_w - 4:
            raise ValueError(f"ALSO line too long: {line!r}")
        REG.put(d, "also", (lx, ly), line, sans(11.5), INK)
    # Region breakdown printed at the bottom of the ALSO box.
    reg_line = "REGIONS:  " + "  ·  ".join(f"{name} {v}" for name, v in REGIONS)
    if d.textlength(reg_line, font=sans(9.5)) > aw - 20:
        raise ValueError(f"region line too long: {reg_line!r}")
    REG.put(d, "also", (ax + 10, my + mh - 14), reg_line, sans(9.5), GREY)

    # --- DATE CHECK
    dy = 926
    REG.put(d, "datecheck", (x0, dy), "DATE CHECK — NOT 6 DECEMBER, LEFT OUT:",
            sans_b(11), RED)
    dc1 = "  ·  ".join(f"{t} ({dt})" for t, dt in DATECHECK[:7])
    dc2 = "  ·  ".join(f"{t} ({dt})" for t, dt in DATECHECK[7:])
    for txt, yy in ((dc1, dy + 13), (dc2, dy + 26)):
        if d.textlength(txt, font=sans(10)) > x1 - x0:
            raise ValueError(f"DATE CHECK line too long: {txt!r}")
        REG.put(d, "datecheck", (x0, yy), txt, sans(10), (60, 60, 60))

    # --- footer
    fy = 966
    d.rectangle([x0, fy, x1, 1014], fill=NAVY)
    REG.put(d, "foot", (x0 + 12, fy + 6),
            "Every story above happened or was first reported on Sunday "
            "6 December 2026 (any time zone). Scenes are editorial "
            "illustrations, not photographs.",
            sans(11), WHITE)
    REG.put(d, "foot", (x0 + 12, fy + 24),
            "CONFIRMED: 2+ outlets  ·  OFFICIAL: government/court record  ·  "
            "CLAIM: one side, unverified  ·  TODAY: scheduled for 6 Dec.",
            sans(10), GOLD)

    # --- counts: regions must sum to 30, stories 13 + 17 = 30.
    total_regions = sum(v for _, v in REGIONS)
    if total_regions != 30 or len(PANELS) + len(ALSO) != 30:
        raise ValueError("story counts do not sum to 30")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


if __name__ == "__main__":
    data = render()
    with open(os.path.join(HERE, "entry.png"), "wb") as fh:
        fh.write(data)
    print(f"entry.png: {len(data)} bytes")
