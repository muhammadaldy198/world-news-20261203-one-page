#!/usr/bin/env python3
"""Render one 1024x1024 broadsheet image summing up Thursday 3 December 2026.

Every scene, icon and map inset is drawn here with plain geometry.
Text is set on a fixed grid so edges align at any display size.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor, downscaled at the end
W = H = 1024
FD = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FD + "LiberationSerif-Bold.ttf"
SERIF = FD + "LiberationSerif-Regular.ttf"
SERIF_I = FD + "LiberationSerif-Italic.ttf"
SANS_B = FD + "LiberationSans-Bold.ttf"
SANS = FD + "LiberationSans-Regular.ttf"
SANS_I = FD + "LiberationSans-Italic.ttf"

PAPER = (247, 243, 234)
INK = (24, 24, 28)
MUTED = (92, 90, 86)
RULE = (24, 24, 28)
RED = (178, 34, 34)
NAVY = (27, 52, 92)
TEAL = (13, 110, 110)
AMBER = (196, 110, 12)
PLUM = (106, 44, 104)
GREEN = (46, 110, 58)
SLATE = (62, 74, 92)
BROWN = (128, 74, 32)


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def sc(box):
    return tuple(v * S for v in box)


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(sc(box), fill=fill, outline=outline,
                         width=int(width * S))

    def line(self, pts, fill=INK, width=1):
        self.d.line([ (x * S, y * S) for x, y in pts ], fill=fill,
                    width=int(width * S), joint="curve")

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        if fill:
            self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=int(width * S),
                        joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline,
                       width=int(width * S))

    def text(self, xy, s, fnt, fill=INK, anchor="la", spacing=2):
        self.d.multiline_text((xy[0] * S, xy[1] * S), s, font=fnt,
                              fill=fill, anchor=anchor,
                              spacing=int(spacing * S))

    def text_w(self, s, fnt):
        return self.d.textlength(s, font=fnt) / S

    def wrap(self, s, fnt, max_w):
        words, lines, cur = s.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_w(trial, fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, fnt, max_w, leading, fill=INK, max_lines=99):
        lines = self.wrap(s, fnt, max_w)[:max_lines]
        for i, ln in enumerate(lines):
            self.text((x, y + i * leading), ln, fnt, fill=fill)
        return y + len(lines) * leading


# ---------------------------------------------------------------- scenes
def scene_kyiv(c, x0, y0, x1, y1):
    """Dawn over Obolon: skyline, the Oasis mall, smoke, metro sign."""
    # sky bands
    bands = [(38, 52, 86), (62, 76, 112), (104, 102, 128),
             (168, 124, 108), (222, 168, 116)]
    bh = (y1 - y0) / len(bands)
    for i, col in enumerate(bands):
        c.rect((x0, y0 + i * bh, x1, y0 + (i + 1) * bh + 1), fill=col)
    # low sun glow
    c.ellipse((x0 + 392, y0 + 118, x0 + 492, y0 + 218),
              fill=(246, 196, 110, 120))
    # distant skyline silhouettes with lit windows
    sky = [(0, 150, 46), (40, 118, 34), (70, 168, 52), (118, 132, 30),
           (392, 140, 40), (428, 108, 34), (458, 156, 48)]
    for dx, top, wid in sky:
        c.rect((x0 + dx, y0 + top, x0 + dx + wid, y1 - 34),
               fill=(30, 36, 54))
        for wy in range(top + 12, 232, 18):
            for wx in range(7, wid - 6, 13):
                if (wx * 7 + wy * 3 + dx) % 5 in (0, 2):
                    c.rect((x0 + dx + wx, y0 + wy,
                            x0 + dx + wx + 5, y0 + wy + 7),
                           fill=(240, 205, 130))
    # Dnipro river strip
    c.rect((x0, y1 - 34, x1, y1), fill=(52, 84, 112))
    for i in range(9):
        rx = x0 + 18 + i * 56
        c.line([(rx, y1 - 22 + (i % 3) * 6), (rx + 30, y1 - 22 + (i % 3) * 6)],
               fill=(150, 190, 215), width=2)
    # the mall: three storeys, glass front, broken roof
    mx0, mx1, my0, my1 = x0 + 128, x0 + 404, y0 + 150, y1 - 34
    c.rect((mx0, my0, mx1, my1), fill=(216, 208, 194), outline=(20, 20, 24),
           width=2)
    for r in range(3):
        fy = my0 + 14 + r * 34
        for col in range(8):
            fx = mx0 + 14 + col * 32
            broken = (r == 0 and col in (3, 4, 5)) or (r == 1 and col == 4)
            c.rect((fx, fy, fx + 24, fy + 24),
                   fill=(70, 66, 70) if broken else (140, 178, 198),
                   outline=(90, 88, 84), width=1)
            if broken:
                c.line([(fx, fy), (fx + 24, fy + 24)], fill=(210, 205, 195),
                       width=1)
                c.line([(fx + 24, fy), (fx, fy + 24)], fill=(210, 205, 195),
                       width=1)
    # torn roof slab, tilted
    c.poly([(mx0 - 6, my0), (mx0 + 96, my0 - 16), (mx0 + 188, my0 - 2),
            (mx0 + 196, my0 + 10), (mx0, my0 + 10)],
           fill=(96, 92, 90), outline=(20, 20, 24), width=2)
    c.poly([(mx0 + 196, my0 - 2), (mx1 + 6, my0 - 12), (mx1 + 6, my0 + 8),
            (mx0 + 204, my0 + 10)], fill=(120, 114, 108),
           outline=(20, 20, 24), width=2)
    # fire glow in the breach
    for r, col in [(30, (232, 110, 30, 150)), (19, (246, 164, 48, 190)),
                   (10, (252, 214, 110, 230))]:
        cx, cy = mx0 + 140, my0 + 4
        c.ellipse((cx - r, cy - r * 0.72, cx + r, cy + r * 0.72), fill=col)
    # smoke plume curling up-left
    for i in range(19):
        t = i / 18
        cx = mx0 + 138 - 104 * t + 13 * math.sin(t * 6.1) + (7 if i % 3 == 0 else -5)
        cy = my0 - 12 - 116 * t
        r = 10 + 21 * t
        shade = int(46 + 58 * t)
        c.ellipse((cx - r, cy - r * 0.78, cx + r, cy + r * 0.78),
                  fill=(shade, shade, shade + 6, 205))
    # rescue lights at the kerb
    for i, col in enumerate([(220, 40, 40), (40, 90, 230), (220, 40, 40)]):
        lx = mx0 + 34 + i * 74
        c.ellipse((lx - 9, my1 - 16, lx + 9, my1 + 2), fill=col + (90,))
        c.ellipse((lx - 4, my1 - 11, lx + 4, my1 - 3), fill=col)
    # metro M sign, station closed
    sx, sy = x0 + 452, y0 + 196
    c.line([(sx + 17, sy + 34), (sx + 17, y1 - 34)], fill=(20, 20, 24),
           width=4)
    c.rect((sx, sy, sx + 34, sy + 34), fill=(178, 34, 34),
           outline=(250, 248, 242), width=2)
    c.text((sx + 17, sy + 17), "M", font(SANS_B, 24),
           fill=(250, 248, 242), anchor="mm")
    # caption bar
    c.rect((x0, y1 - 30, x0 + 252, y1), fill=(16, 18, 24, 215))
    c.text((x0 + 12, y1 - 15), "OBOLON, KYIV  ·  THU 08:50",
           font(SANS_B, 14), fill=(250, 248, 242), anchor="lm")


def mini_hormuz(c, x, y):
    """Strait inset: Iran above, Oman below, mined southern route."""
    c.rect((x, y, x + 76, y + 58), fill=(196, 222, 236),
           outline=(120, 140, 155), width=1)
    c.poly([(x, y), (x + 76, y), (x + 76, y + 16), (x + 44, y + 24),
            (x + 20, y + 18), (x, y + 26)], fill=(226, 205, 160))
    c.poly([(x, y + 58), (x + 76, y + 58), (x + 76, y + 40),
            (x + 40, y + 44), (x + 14, y + 38), (x, y + 46)],
           fill=(214, 190, 140))
    c.line([(x + 6, y + 36), (x + 34, y + 33), (x + 70, y + 30)],
           fill=RED, width=2)
    for mx, my in [(30, 34), (48, 32)]:
        c.ellipse((x + mx - 3, y + my - 3, x + mx + 3, y + my + 3),
                  fill=INK)
        for a in range(0, 360, 60):
            c.line([(x + mx, y + my),
                    (x + mx + 6 * math.cos(math.radians(a)),
                     y + my + 6 * math.sin(math.radians(a)))],
                   fill=INK, width=1)
    c.text((x + 38, y + 8), "IRAN", font(SANS_B, 9), anchor="mm")
    c.text((x + 38, y + 51), "OMAN", font(SANS_B, 9), anchor="mm")


def icon(c, kind, cx, cy, col):
    """Small authored line icons, one per card."""
    c.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=col)
    wht = (250, 248, 242)
    if kind == "thermo":
        c.line([(cx, cy - 12), (cx, cy + 6)], fill=wht, width=5)
        c.ellipse((cx - 6, cy + 2, cx + 6, cy + 14), fill=wht)
        for i in range(3):
            c.line([(cx + 5, cy - 10 + i * 6), (cx + 11, cy - 10 + i * 6)],
                   fill=wht, width=2)
    elif kind == "tent":
        c.poly([(cx - 13, cy + 10), (cx, cy - 12), (cx + 13, cy + 10)],
               outline=wht, width=3)
        c.poly([(cx - 5, cy + 10), (cx, cy - 2), (cx + 5, cy + 10)],
               fill=wht)
        c.line([(cx - 14, cy + 14), (cx + 14, cy + 14)], fill=wht, width=2)
    elif kind == "peak":
        c.poly([(cx - 14, cy + 11), (cx - 3, cy - 12), (cx + 5, cy + 2),
                (cx + 9, cy - 6), (cx + 14, cy + 11)], outline=wht, width=3)
        c.poly([(cx - 7, cy - 4), (cx - 3, cy - 12), (cx + 1, cy - 4),
                (cx - 3, cy - 1)], fill=wht)
    elif kind == "seats":
        for r in range(3):
            for i in range(5 - r):
                c.ellipse((cx - 12 + r * 4 + i * 7, cy + 6 - r * 8,
                           cx - 7 + r * 4 + i * 7, cy + 11 - r * 8),
                          fill=wht)
    elif kind == "atom":
        c.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=wht)
        for a in (0, 60, 120):
            pts = []
            for t in range(0, 361, 20):
                ex = 14 * math.cos(math.radians(t))
                ey = 6 * math.sin(math.radians(t))
                pts.append((cx + ex * math.cos(math.radians(a))
                            - ey * math.sin(math.radians(a)),
                            cy + ex * math.sin(math.radians(a))
                            + ey * math.cos(math.radians(a))))
            c.line(pts, fill=wht, width=2)
    elif kind == "chip":
        c.rect((cx - 9, cy - 9, cx + 9, cy + 9), outline=wht, width=3)
        c.rect((cx - 4, cy - 4, cx + 4, cy + 4), fill=wht)
        for i in (-6, 0, 6):
            c.line([(cx + i, cy - 14), (cx + i, cy - 9)], fill=wht, width=2)
            c.line([(cx + i, cy + 9), (cx + i, cy + 14)], fill=wht, width=2)
            c.line([(cx - 14, cy + i), (cx - 9, cy + i)], fill=wht, width=2)
            c.line([(cx + 9, cy + i), (cx + 14, cy + i)], fill=wht, width=2)
    elif kind == "train":
        c.rect((cx - 13, cy - 6, cx + 13, cy + 6), outline=wht, width=3)
        for i in range(3):
            c.rect((cx - 10 + i * 8, cy - 3, cx - 5 + i * 8, cy + 2),
                   fill=wht)
        c.line([(cx - 14, cy + 11), (cx + 14, cy + 11)], fill=wht, width=2)
        c.ellipse((cx - 9, cy + 6, cx - 4, cy + 11), fill=wht)
        c.ellipse((cx + 4, cy + 6, cx + 9, cy + 11), fill=wht)


# ---------------------------------------------------------------- layout
CARDS = [
    # kicker, headline, big number, body, source, colour, icon
    ("STRAIT OF HORMUZ", "Tanker hits a mine, Iran says",
     "1 tanker",
     "IRGC: ship on the \u201cunauthorised southern route\u201d under "
     "U.S. air cover hit a mine, burned.",
     "Reuters, Dec 3 · ship unnamed; IRGC claim unverified",
     RED, "map"),
    ("GENEVA · CLIMATE", "Strongest El Ni\u00f1o since 1950",
     "+3.6\u00b0C",
     "Pacific Dec\u2013Feb vs normal; near-100% to Mar 2027; peak "
     "Dec\u2013Jan; 49m food risk.",
     "WMO update, Dec 3 · \u201cplanetary pressure cooker\u201d \u2014 Guterres",
     AMBER, "thermo"),
    ("GAZA · WINTER STORM", "Rain floods 20,000 tents",
     "4,902 families",
     "67 sites hit; a child drowned near Khan Younis; wards flooded; "
     "2,000 buildings may collapse.",
     "Gaza media office via Reuters, Dec 3 · count attributed",
     TEAL, "tent"),
    ("NEPAL · AUGUST FLOODS", "3,915 missing declared dead",
     "5,366 toll",
     "Aug 26 glacial flood; 623 foreigners from 19 countries; "
     "certificates unlock family aid.",
     "NDRRMA chief to AFP, Dec 3 · several hundred still missing",
     SLATE, "peak"),
    ("JERUSALEM · COALITION", "Eisenkot back on track",
     "Sun Dec 6",
     "Bennett\u2019s six lawmakers break ranks; a UTJ draft deal "
     "awaits rabbis\u2019 approval.",
     "Reuters / Jerusalem Post, Dec 3 · no government presented yet",
     PLUM, "seats"),
    ("PARIS · DETERRENCE", "Denmark joins French nuclear shield",
     "~12 allies",
     "Declaration of intent signed; no nukes stationed in Denmark; "
     "Paris keeps launch authority.",
     "Reuters, Dec 3 · details not made public",
     NAVY, "atom"),
    ("WASHINGTON · CHIPS", "Huang: our chips are being smuggled",
     "3+ hours",
     "Senators grill Nvidia\u2019s CEO; he concedes smuggling, "
     "denies knowing diversion.",
     "AP / USA Today, Dec 3 · Megaspeed under investigation",
     GREEN, "chip"),
    ("TIANJIN · STATE VISIT", "Kim ends first China state visit",
     "44 years",
     "First since 1982: Tianjin port, city plan and dairy; tea with "
     "Xi, then the armoured train home.",
     "Reuters / KCNA, Dec 3 · visit confirmed over by Beijing",
     BROWN, "train"),
]


DETAILS = [
    "About 1/5 of world oil transits the strait.",
    "2026 among the hottest years on record.",
    "558 of 3,100+ rescue calls answered Wed.",
    "112 victims formally identified so far.",
    "Change bloc 48 \u00b7 Netanyahu camp 46.",
    "Cites Russian sabotage, cyberattacks.",
    "Stock \u22120.8%; 25 hrs of questions.",
    "Beijing: Pyongyang\u2019s main trading partner.",
]


def card(c, x, y, w, h, data, detail=""):
    kicker, head, big, body, source, col, kind = data
    c.rect((x, y, x + w, y + h), fill=(255, 253, 248), outline=(198, 192, 180),
           width=1)
    c.rect((x, y, x + w, y + 7), fill=col)
    pad = 14
    c.text((x + pad, y + 16), kicker, font(SANS_B, 11.5), fill=col)
    if kind == "map":
        mini_hormuz(c, x + w - 90, y + 34)
        head_w = w - 2 * pad - 84
    else:
        icon(c, kind, x + w - 36, y + 44, col)
        head_w = w - 2 * pad - 52
    hy = c.para(x + pad, y + 34, head, font(SERIF_B, 21), head_w, 24,
                max_lines=3)
    by = max(hy + 2, y + 94)
    c.text((x + pad, by), big, font(SERIF_B, 29), fill=col)
    ey = c.para(x + pad, by + 36, body, font(SANS, 13.5), w - 2 * pad, 17,
                fill=(40, 40, 44), max_lines=3)
    if detail:
        c.para(x + pad, ey + 4, detail, font(SERIF_I, 13), w - 2 * pad,
               16, fill=(70, 66, 60), max_lines=2)
    c.line([(x + pad, y + h - 34), (x + w - pad, y + h - 34)],
           fill=(210, 204, 192), width=1)
    c.para(x + pad, y + h - 28, source, font(SANS_I, 10.5), w - 2 * pad,
           13, fill=MUTED, max_lines=2)


def build():
    c = Canvas()
    M = 28
    # masthead
    c.rect((M, 22, W - M, 26), fill=RULE)
    c.text((M, 34), "THE WORLD IN ONE PAGE", font(SANS_B, 13), fill=RED)
    c.text((W - M, 34), "NINE STORIES · SOURCES ON EVERY CARD",
           font(SANS_B, 13), fill=MUTED, anchor="ra")
    c.text((M, 52), "Thursday, 3 December 2026", font(SERIF_B, 41))
    c.text((W - M, 66), "all stories dated Dec 3\nunless labelled",
           font(SANS_I, 12.5), fill=MUTED, anchor="ra", spacing=3)
    c.rect((M, 104, W - M, 107), fill=RULE)

    # lead story
    ly0, ly1 = 118, 404
    scene_kyiv(c, M, ly0, M + 520, ly1)
    tx = M + 540
    c.text((tx, ly0 + 2), "KYIV · THIRD DAY OF ATTACKS",
           font(SANS_B, 13), fill=RED)
    hy = c.para(tx, ly0 + 22, "Mall roof hit above the metro: 5 dead, 31 hurt",
                font(SERIF_B, 33), W - M - tx, 37, max_lines=3)
    by = c.para(tx, hy + 8,
                "A strike tore the roof of the three-storey Oasis centre "
                "in Obolon on Thursday morning, setting it ablaze above "
                "Heroiv Dnipra station, which closed. The toll rose "
                "3 \u2192 4 \u2192 5 through the day, after 24 people were "
                "killed across Ukraine on Wednesday. Kyiv pressed allies "
                "again for air-defence interceptors.",
                font(SANS, 15), W - M - tx, 20, fill=(40, 40, 44),
                max_lines=6)
    # stat chips
    chips = [("5", "DEAD"), ("31", "INJURED"), ("08:50", "STRIKE")]
    cw = (W - M - tx - 16) / 3
    for i, (num, lab) in enumerate(chips):
        cx0 = tx + i * (cw + 8)
        c.rect((cx0, ly1 - 70, cx0 + cw, ly1 - 24), fill=(24, 24, 28))
        c.text((cx0 + cw / 2, ly1 - 66), num, font(SERIF_B, 21),
               fill=(250, 248, 242), anchor="ma")
        c.text((cx0 + cw / 2, ly1 - 40), lab, font(SANS_B, 10),
               fill=(220, 180, 120), anchor="ma")
    c.text((tx, ly1 - 14),
           "Reuters · Kyiv mayor & city military administration · toll updated Dec 3",
           font(SANS_I, 11), fill=MUTED)

    # card grid: 2 rows x 4, one shared grid
    gx, gy, gw, gh, gap = M, 412, 236, 248, 8
    for i, data in enumerate(CARDS):
        col, row = i % 4, i // 4
        card(c, gx + col * (gw + gap), gy + row * (gh + gap), gw, gh,
             data, DETAILS[i])

    # footer ticker: two more Dec 3 stories with their numbers
    fy = gy + 2 * gh + gap + 12
    c.rect((M, fy, W - M, 996), fill=(24, 24, 28))
    c.text((M + 14, fy + 8), "ALSO DEC 3", font(SANS_B, 12),
           fill=(220, 180, 120))
    c.para(M + 14, fy + 26,
           "EU ministers agree to cut Russian tourist visas to a minimum "
           "(477,478 issued in 2025; pact non-binding, no target set)  ·  "
           "U.S. November job-cut plans jump 71% to 75,321, AI cited for "
           "20,992 (Challenger report released Dec 3; plans, not layoffs).",
           font(SANS, 13), W - 2 * M - 28, 16, fill=(246, 243, 236),
           max_lines=2)

    out = c.img.resize((W, H), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    out.save(os.path.join(here, "entry.png"), optimize=True)
    print("wrote entry.png", out.size)


if __name__ == "__main__":
    build()
