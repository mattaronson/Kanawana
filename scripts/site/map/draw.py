"""The map on the home page, and the poster of it: Lewis's sheet, coloured, with what was built since.

    python3 scripts/site/map/draw.py            writes base.webp, pieces.webp, pieces-new.webp and pieces.json here
    python3 scripts/site/map/poster.py out.png  the poster

Positions after 1941 come from the camp maps of 1962, 1975, 1994 and 2025, fitted to his sheet by eye.
"""
import json
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from ink import FRAME, HERE, INK, LAKES, MEND, SIZE, layers, smooth

PAPER, WATER, WOODS = (244, 236, 212), (158, 203, 214), (186, 204, 140)


class Pen:
    """Draws one new piece in ink, on its own small sheet, at three times the size it is kept at."""

    def __init__(self, box, k=1):
        self.box, self.s = box, 3 * k
        size = [round((box[2] - box[0]) * self.s), round((box[3] - box[1]) * self.s)]
        self.im = Image.new("RGBA", size, INK + (0,))
        self.d, self.k = ImageDraw.Draw(self.im), k
        self.r = random.Random(repr(box))

    def at(self, p):
        return ((p[0] - self.box[0]) * self.s, (p[1] - self.box[1]) * self.s)

    def line(self, pts, w=2.2, shake=.5):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b) / 9))
            out += [(a[0] + (b[0] - a[0]) * i / n + (self.r.uniform(-shake, shake) if i < n else 0),
                     a[1] + (b[1] - a[1]) * i / n + (self.r.uniform(-shake, shake) if i < n else 0)) for i in range(1, n + 1)]
        self.d.line([self.at(p) for p in out], fill=INK + (255,), width=max(1, round(w * self.s)), joint="curve")

    def fill(self, pts, c=PAPER):
        self.d.polygon([self.at(p) for p in pts], fill=c + (255,))

    def shape(self, pts, w=2.2, c=PAPER):
        self.fill(pts, c)
        self.line(pts + pts[:1], w)

    def house(self, x, y, long=60, wide=32, wall=17, roof=16, windows=3, door=True, chimney=False, porch=False, w=2.2):
        """x, y is the left foot of the long wall, which runs down to the right, as Lewis drew them."""
        a, b = (long * .88, long * .47), (wide * .86, -wide * .4)
        add = lambda p, q, m=1: (p[0] + q[0] * m, p[1] + q[1] * m)
        up = lambda p, h: (p[0], p[1] - h)
        p0, p1 = (x, y), add((x, y), a)
        p2 = add(p1, b)
        r1 = up(((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2), wall + roof)
        r0 = add(r1, a, -1)
        for i in range(int(long / 5)):   # shade behind
            q = add(r0, a, i * 5 / long)
            self.line([(q[0] + 3, q[1] - 1), (q[0] + 12, q[1] - 13)], .7, 0)
        self.shape([p0, p1, up(p1, wall), up(p0, wall)], w)
        self.shape([p1, p2, up(p2, wall), r1, up(p1, wall)], w)
        e0, e1 = add(up(p0, wall - 3), a, -.05), add(up(p1, wall - 3), a, .03)
        self.shape([e0, e1, add(r1, a, .03), add(r0, a, -.05)], w)
        self.line([add(r0, a, -.05), add(r1, a, .03), up(p2, wall - 3)], w * 1.7)
        for i in range(windows):
            t = (i + .5) / windows
            q = up(add(p0, a, t), wall * .72)
            h, ww = wall * .42, min(long / windows * .42, 9)
            self.line([q, (q[0] + ww * .88, q[1] + ww * .47), (q[0] + ww * .88, q[1] + ww * .47 + h), (q[0], q[1] + h), q], w * .55, 0)
        if door:
            q = add(p1, b, .36)
            self.shape([q, add(q, b, .28), up(add(q, b, .28), wall * .7), up(q, wall * .7)], w * .55, INK if door == "dark" else PAPER)
        if porch:
            q0, q1 = (p0[0] - 7, p0[1] + 8), (p1[0] - 7, p1[1] + 8)
            self.shape([p0, p1, q1, q0], w * .7)
            for i in range(5):
                m = add(q0, a, i / 4)
                self.line([m, up(m, 8)], w * .6, 0)
            self.line([up(q0, 8), up(q1, 8)], w * .6)
        if chimney:
            q = add(r0, a, .3)
            self.shape([(q[0] - 4, q[1] + 3), (q[0] + 4, q[1] + 6), (q[0] + 4, q[1] - 11), (q[0] - 4, q[1] - 13)], w * .7)
            self.line([(q[0] + math.sin(i * .9) * 4 + i, q[1] - 15 - i * 5) for i in range(6)], w * .6)

    def tent(self, x, y, s=1.0):
        """x, y is the front left peg."""
        f = lambda u, v: (x + u * s, y + v * s)
        for i in range(6):
            self.line([f(22 + i * 5, -26 + i * 2.4), f(29 + i * 5, -36 + i * 2.4)], .7, 0)
        self.shape([f(32, 5), f(16, -23), f(44, -13), f(60, 14)], 1.8)
        self.shape([f(0, 0), f(16, -23), f(32, 5)], 2)
        self.fill([f(13, 2), f(16, -14), f(20, 3)], INK)

    def dock(self, x, y, a, b, posts=3):
        p = [(x, y), (x + a[0], y + a[1]), (x + a[0] + b[0], y + a[1] + b[1]), (x + b[0], y + b[1])]
        self.shape(p, 2.2)
        for i in range(posts + 1):
            q = (p[3][0] + (p[2][0] - p[3][0]) * i / posts, p[3][1] + (p[2][1] - p[3][1]) * i / posts)
            self.line([q, (q[0], q[1] + 9)], 2.6, 0)
        for i in range(1, 7):
            t = i / 7
            self.line([(x + a[0] * t, y + a[1] * t), (x + a[0] * t + b[0], y + a[1] * t + b[1])], .8, .3)

    def canoe(self, x, y, s=1.0, turn=0.0):
        c, n = math.cos(turn), math.sin(turn)
        f = lambda u, v: (x + (u * c - v * n) * s, y + (u * n + v * c) * s)
        self.shape(smooth([f(-24, -4), f(-12, -7), f(0, -8), f(12, -7), f(24, -4)], 4) + smooth([f(24, -4), f(16, 6), f(0, 8), f(-16, 6), f(-24, -4)], 4), 1.9)
        self.line(smooth([f(-20, -2), f(0, 2), f(20, -2)], 4), 1.1)

    def ripples(self, x, y, n=3, w=46):
        for i in range(n):
            u = w - i * 9
            self.line(smooth([(x - u / 2 + j * u / 8, y + i * 8 + (3 if j % 2 else 0)) for j in range(9)], 3), 1.3, .2)

    def text(self, x, y, words, size=30, turn=0, halo=True, anchor="mm"):
        font = ImageFont.truetype(str(HERE / "Playball-Regular.ttf"), round(size * self.s))
        w = font.getbbox(words, stroke_width=round(size * .16 * self.s))
        sheet = Image.new("RGBA", (w[2] - w[0] + 40 * self.s, round(size * 2.2 * self.s)), PAPER + (0,))
        d, c = ImageDraw.Draw(sheet), (sheet.width / 2, sheet.height / 2)
        if halo:
            soft = Image.new("L", sheet.size, 0)
            ImageDraw.Draw(soft).text(c, words, font=font, fill=255, anchor="mm", stroke_width=round(size * .15 * self.s))
            sheet.putalpha(soft)
        d.text(c, words, font=font, fill=INK + (255,), anchor="mm")
        if turn:
            sheet = sheet.rotate(-turn, Image.BICUBIC, expand=True)
        q = self.at((x, y))
        self.im.alpha_composite(sheet, (max(0, round(q[0] - sheet.width / 2)), max(0, round(q[1] - sheet.height / 2))))

    def done(self):
        return self.im.resize((self.im.width // 3, self.im.height // 3), Image.LANCZOS)


# name: box, first decade, last decade, what the card says when it appears, how to draw it
NEW = {}


def new(name, box, a, b, says=""):
    def keep(f):
        NEW[name] = (box, a, b, says, f)
    return keep


def tents(p, spots, s=.8):
    for x, y in spots:
        p.tent(x, y, s)


def cabins(p, spots, long=30, wide=26):
    for x, y in sorted(spots, key=lambda q: q[1]):
        p.house(x, y, long, wide, 15, 13, 1, "dark", w=1.8)


# Lake Saint-Joseph, in the corner box
@new("sj-tents", (2560, 200, 3010, 420), 1890, 1980, "Six tents and a marquee on an island")
def _(p):
    tents(p, [(2705, 292), (2752, 306), (2800, 290), (2690, 332), (2738, 348), (2788, 338)], .78)


@new("sj-club", (2820, 190, 3010, 350), 1890, 1980, "A log clubhouse")
def _(p):
    p.house(2862, 262, 74, 40, 20, 20, 4, "dark", True, True)


@new("sj-kitchen", (2550, 380, 2700, 510), 1890, 1980, "A log kitchen and an ice house")
def _(p):
    p.house(2580, 442, 34, 26, 15, 14, 1)
    p.house(2628, 462, 26, 24, 14, 13, 0, "dark")


@new("sj-suez", (2660, 380, 2850, 520), 1900, 1980, "The first bridge called the Suez")
def _(p):
    a, b = (2690, 440), (2792, 424)
    arc = [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8 - math.sin(math.pi * t / 8) * 20) for t in range(9)]
    p.shape(arc + [(x + 6, y + 13) for x, y in reversed(arc)], 1.8)
    for x, y in arc:
        p.line([(x, y), (x, y - 11)], 1.4, 0)
    p.line([(x, y - 11) for x, y in arc], 1.6)
    p.text(2745, 480, "The Suez", 28, -6, False)


@new("sj-wharf", (2930, 290, 3120, 400), 1900, 1980, "A wharf and a small fleet of boats")
def _(p):
    p.dock(2966, 318, (44, 18), (-16, 18))
    p.canoe(3050, 345, .8, .2)
    p.canoe(3040, 372, .8, .1)


# Lake Kanawana
@new("council", (1840, 650, 2020, 772), 1920, 2020, "The Council Ring")
def _(p):
    c = (1925, 718)
    for r in (76, 60, 44):
        ring = [(c[0] + math.cos(t / 20 * math.pi) * r, c[1] + math.sin(t / 20 * math.pi) * r * .55) for t in range(-23, 24)]
        p.line(ring, 3.4 if r == 76 else 2.4)
        p.line([(x, y + 5) for x, y in ring], 1.2)
    for u, v in ((-14, 6), (-14, -2), (14, 6), (14, -2)):
        p.line([(c[0] - u, c[1] + 10 - v), (c[0] + u, c[1] + 8 + v)], 3, 0)
    p.shape(smooth([(c[0] - 9, c[1] + 4), (c[0] - 11, c[1] - 10), (c[0] - 3, c[1] - 18), (c[0] - 1, c[1] - 34), (c[0] + 9, c[1] - 16), (c[0] + 11, c[1] - 4), (c[0] + 7, c[1] + 5)], 5), 2)


@new("long-house", (2050, 960, 2250, 1190), 1950, 1970, "The Long House, where the lower pavilion stood")
def _(p):
    p.house(2072, 1075, 104, 46, 22, 26, 6, True, False, True)
    p.text(2128, 1057, "Long House", 21, 28, False)


@new("boating", (1935, 960, 2120, 1180), 1950, 2020, "")
def _(p):
    p.dock(2042, 978, (-74, 42), (22, 28), 3)
    for i in range(4):
        p.canoe(2000 + i * 25, 1076 + i * 15, .72, 1.9)


@new("office", (2292, 885, 2490, 1000), 1950, 2020, "The Business Office")
def _(p):
    p.house(2318, 942, 44, 28, 16, 14, 2, "dark")
    p.text(2424, 930, "Business Office", 19)


@new("lookout-name", (2830, 1360, 2990, 1420), 1950, 2020, "")
def _(p):
    p.text(2902, 1390, "The Lookout", 27)


@new("rangers", (1125, 1240, 1420, 1450), 1950, 1960, "The Rangers' tents, across the lake")
def _(p):
    tents(p, [(1200, 1330), (1250, 1352), (1206, 1372)], .85)
    p.text(1258, 1408, "Rangers", 28)


@new("swim", (2370, 1330, 2660, 1600), 1960, 2020, "The swimming docks")
def _(p):
    p.dock(2508, 1412, (-70, 52), (16, 22), 3)
    p.dock(2606, 1484, (-70, 52), (16, 22), 3)
    p.dock(2462, 1462, (92, 66), (-16, 20), 4)
    p.ripples(2446, 1540, 3, 60)
    p.text(2534, 1352, "Beach", 26, 40)


@new("caretaker", (2905, 1715, 3110, 1850), 1960, 2020, "The caretaker's house")
def _(p):
    p.house(2948, 1786, 50, 34, 18, 18, 2, "dark", True)


@new("tasse", (2930, 1820, 3110, 1880), 1960, 1970, "")
def _(p):
    p.text(3000, 1836, "Mr. Tass\u00e9", 26)


@new("caretaker-name", (2930, 1820, 3130, 1880), 1980, 2020, "")
def _(p):
    p.text(3004, 1836, "Caretaker", 26)


@new("farmhouse", (3040, 2094, 3240, 2145), 1960, 2010, "The Pag\u00e9 farm, now the camp's Farmhouse")
def _(p):
    p.text(3140, 2119, "Farmhouse", 26)


@new("lighthouse", (2480, 1180, 2660, 1300), 1960, 2020, "The Lighthouse")
def _(p):
    p.house(2524, 1232, 40, 28, 16, 15, 2)
    p.text(2566, 1282, "Lighthouse", 22)


# The sections, where the maps of 1962, 1975 and 2025 put them
@new("s62-a", (1945, 780, 2150, 930), 1960, 1960, "Pathfinders, Coureurs de Bois, Pioneers and Woodsmen, each in a corner of its own")
def _(p):
    tents(p, [(1960, 846), (2006, 834), (2052, 840), (1984, 884), (2034, 880)], .74)
    p.text(2064, 808, "Pathfinders", 22)


@new("s62-b", (2070, 765, 2280, 905), 1960, 1960, "")
def _(p):
    tents(p, [(2112, 852), (2156, 844), (2134, 884)], .7)
    p.text(2176, 788, "Coureurs de Bois", 22)


@new("s62-c", (2410, 960, 2690, 1130), 1960, 1960, "")
def _(p):
    cabins(p, [(2432, 1036), (2480, 1030), (2528, 1040), (2576, 1050), (2456, 1078), (2506, 1084), (2556, 1094)])
    p.text(2530, 990, "Pioneers", 30)


@new("s62-d", (2540, 1300, 2790, 1490), 1960, 1960, "")
def _(p):
    tents(p, [(2574, 1378), (2622, 1364), (2672, 1370), (2690, 1420), (2640, 1418)], .78)
    p.text(2660, 1322, "Woodsmen", 30)


@new("s75-a", (1945, 780, 2180, 930), 1970, 1970, "Senior Girls and Junior Girls, beside the Senior and Junior Boys")
def _(p):
    tents(p, [(1968, 846), (2014, 834), (2060, 840), (2108, 850), (1990, 884), (2040, 880)], .74)
    p.text(2060, 806, "Senior Boys", 27)


@new("s75-b", (2410, 960, 2690, 1130), 1970, 1970, "")
def _(p):
    cabins(p, [(2432, 1036), (2480, 1030), (2528, 1040), (2456, 1078), (2506, 1084)])
    p.text(2510, 990, "Junior Boys", 28)


@new("s75-c", (2640, 1080, 2900, 1250), 1970, 1970, "")
def _(p):
    cabins(p, [(2672, 1164), (2720, 1156), (2768, 1168), (2696, 1206), (2746, 1212)])
    p.text(2764, 1112, "Senior Girls", 28)


@new("s75-d", (2540, 1300, 2790, 1490), 1970, 1970, "")
def _(p):
    cabins(p, [(2580, 1382), (2628, 1374), (2676, 1386), (2602, 1424), (2652, 1430)])
    p.text(2660, 1322, "Junior Girls", 28)


@new("cdb", (1925, 775, 2160, 925), 1980, 2020, "The old section names again: Pioneers, Woodsmen, Pathfinders, Coureurs des Bois")
def _(p):
    tents(p, [(1946, 842), (1990, 830), (2034, 838), (1964, 878)], .7)
    p.text(2076, 798, "Coureurs des Bois", 19)


@new("pio-80", (2070, 755, 2290, 910), 1980, 2000, "")
def _(p):
    cabins(p, [(2100, 850), (2144, 844), (2086, 888), (2130, 886)], 28, 24)
    p.text(2196, 786, "Pioneers", 24)


@new("woo-80", (2410, 960, 2690, 1130), 1980, 2000, "")
def _(p):
    cabins(p, [(2432, 1036), (2480, 1030), (2528, 1040), (2456, 1078), (2506, 1084)])
    p.text(2520, 990, "Woodsmen", 28)


@new("pat-80", (2540, 1300, 2790, 1490), 1980, 2020, "")
def _(p):
    tents(p, [(2574, 1378), (2622, 1364), (2672, 1370), (2690, 1420), (2640, 1418)], .78)
    p.text(2660, 1322, "Pathfinders", 30)


@new("pio-10", (2070, 755, 2290, 915), 2010, 2020, "Twelve new cabins, six for the Pioneers and six for the Woodsmen")
def _(p):
    cabins(p, [(2098, 850), (2142, 842), (2184, 850), (2078, 890), (2122, 890), (2162, 892)], 28, 24)
    p.text(2200, 786, "Pioneers", 24)


@new("woo-10", (2410, 950, 2720, 1145), 2010, 2020, "")
def _(p):
    cabins(p, [(2432, 1034), (2490, 1026), (2548, 1036), (2450, 1082), (2508, 1088), (2566, 1096)], 34, 28)
    p.text(2520, 976, "Woodsmen", 30)


# Later buildings
@new("grand-portage", (2090, 930, 2190, 1010), 1970, 1990, "Grand Portage, an old cabin with a new name")
def _(p):
    p.house(2106, 966, 40, 26, 15, 15, 2, "dark")


@new("gp-name", (2030, 905, 2180, 950), 1970, 1990, "")
def _(p):
    p.text(2126, 922, "Grand Portage", 18)


@new("katimavik", (1825, 690, 2110, 1010), 1970, 2020, "The Katimavik, a gymnasium")
def _(p):
    p.house(1964, 930, 88, 46, 24, 22, 5, "dark")
    p.text(2012, 909, "Katimavik", 19, 28, False)


@new("sauna", (2210, 1700, 2360, 1830), 1970, 1990, "A sauna on the far shore")
def _(p):
    p.house(2250, 1762, 34, 28, 17, 15, 1, "dark", True)
    p.text(2290, 1808, "Sauna", 26)


@new("cabooses", (2920, 1925, 3110, 2040), 1970, 1990, "Five little cabooses by the farm")
def _(p):
    for i in range(5):
        p.house(2936 + i * 30, 1968 + i * 2, 15, 17, 12, 8, 1, False, w=1.5)
    p.text(3010, 2014, "Cabooses", 22)


@new("ranger-site", (95, 1430, 330, 1580), 1970, 1970, "A campsite on Lake Wilson")
def _(p):
    tents(p, [(150, 1512), (200, 1524)], .85)
    p.text(206, 1556, "Ranger Site", 26)


@new("cit-site", (95, 1430, 330, 1580), 1980, 1990, "The Ranger Site is now the C.I.T. Site")
def _(p):
    tents(p, [(150, 1512), (200, 1524)], .85)
    p.text(206, 1556, "C.I.T. Site", 26)


@new("ranger-site-2", (95, 1430, 330, 1580), 2000, 2020, "The C.I.T. Site is the Ranger Site again")
def _(p):
    tents(p, [(150, 1512), (200, 1524)], .85)
    p.text(206, 1556, "Ranger Site", 26)


@new("washrooms", (2050, 905, 2200, 1010), 2000, 2020, "Washrooms that make compost, where Grand Portage stood")
def _(p):
    p.house(2094, 960, 58, 28, 16, 13, 5, "dark")
    p.text(2132, 922, "Washrooms", 18)


@new("beach-lodge", (2275, 1266, 2440, 1312), 2010, 2020, "The craft shop is the Beach Lodge")
def _(p):
    p.text(2350, 1291, "Beach Lodge", 26, 0, False)


@new("ropes", (2110, 580, 2290, 745), 1990, 2020, "A ropes course")
def _(p):
    a, b = (2150, 600), (2246, 612)
    for x, y in (a, b):
        p.line([(x, y), (x, y + 88)], 4)
    for v in (16, 34):
        p.line(smooth([(a[0], a[1] + v), ((a[0] + b[0]) / 2, a[1] + v + 14), (b[0], b[1] + v)], 8), 1.6)
    for i in range(1, 8):
        t = i / 8
        x, dip = a[0] + (b[0] - a[0]) * t, 4 * t * (1 - t) * 11
        p.line([(x, a[1] + 16 + 12 * t + dip), (x, a[1] + 34 + 12 * t + dip)], 1.2, 0)
    p.text(2198, 722, "Ropes Course", 24)


# Out on the water. They come and go without a word, so they are never drawn in red
def sailboat(p, x, y, s, sail, lean=0):
    f = lambda u, v: (x + (u + v * lean) * s, y + v * s)
    p.shape([f(2, -6), f(2, -52), f(27, -10)], 1.8, sail)
    p.shape([f(-3, -8), f(-1, -46), f(-19, -10)], 1.6)
    p.line([f(0, 0), f(0, -55)], 2.4, 0)
    p.shape(smooth([f(-25, -4), f(26, -4), f(17, 7), f(-16, 7), f(-25, -4)], 2), 2, (178, 34, 34))
    p.line([f(-32, 11), f(-12, 12)], 1.2, .3)
    p.line([f(2, 13), f(30, 11)], 1.2, .3)


def kayak(p, x, y, s, hull, flip=1):
    f = lambda u, v: (x + u * s * flip, y + v * s)
    p.line([f(-23, -22), f(21, 0)], 2, 0)
    for a in ((-23, -22), (21, 0)):
        p.shape(smooth([f(a[0] - 7, a[1] - 4), f(a[0] + 1, a[1] - 4), f(a[0] + 7, a[1] + 3), f(a[0] - 1, a[1] + 3), f(a[0] - 7, a[1] - 4)], 3), 1.2, (246, 201, 79))
    p.shape(smooth([f(-7, 0), f(-7, -14), f(0, -18), f(7, -13), f(7, 0)], 3) + [f(-7, 0)], 1.6, (178, 34, 34))
    p.shape(smooth([f(6 * math.cos(i * .7), -24 + 6 * math.sin(i * .7)) for i in range(10)], 2), 1.6)
    p.line([f(-6, -10), f(-10, -16)], 2, 0)
    p.line([f(6, -10), f(7, -7)], 2, 0)
    p.shape(smooth([f(-37, -4), f(-12, -3), f(12, -3), f(37, -4), f(18, 7), f(-18, 7), f(-37, -4)], 4), 2, hull)
    p.line([f(-34, 12), f(-14, 13)], 1.2, .3)
    p.line([f(4, 14), f(32, 12)], 1.2, .3)


@new("sail-1", (1600, 745, 1690, 835), 1970, 1990, "")
def _(p):
    sailboat(p, 1642, 814, 1, (251, 243, 223), .06)


@new("sail-2", (2170, 1262, 2260, 1352), 1970, 1990, "")
def _(p):
    sailboat(p, 2214, 1330, 1, (246, 201, 79), -.05)


@new("sail-3", (2376, 1592, 2470, 1692), 1970, 1990, "")
def _(p):
    sailboat(p, 2420, 1670, 1.1, (251, 243, 223), .05)


@new("kayak-1", (1597, 760, 1690, 830), 2000, 2020, "")
def _(p):
    kayak(p, 1642, 804, 1, (246, 201, 79))


@new("kayak-2", (2168, 1280, 2262, 1350), 2000, 2020, "")
def _(p):
    kayak(p, 2214, 1326, 1, (92, 150, 84), -1)


@new("kayak-3", (2374, 1620, 2468, 1692), 2000, 2010, "")
def _(p):
    kayak(p, 2420, 1668, 1.05, (222, 122, 48))


@new("fishing", (2346, 1590, 2500, 1700), 2020, 2020, "")
def _(p):
    f = lambda u, v: (2412 + u * 1.1, 1670 + v * 1.1)
    p.line([f(7, -17), f(24, -27), f(46, -52)], 1.8, 0)
    p.line(smooth([f(46, -52), f(56, -30), f(58, 8)], 5), 1, 0)
    p.line([f(52, 9), f(64, 9)], 1.2, 0)
    p.shape(smooth([f(-9, 0), f(-9, -17), f(-1, -23), f(7, -16), f(6, 0)], 3) + [f(-9, 0)], 1.8, (178, 34, 34))
    p.line([f(-4, -14), f(3, -10), f(8, -17)], 2.4, 0)
    p.shape(smooth([f(-1 + 7 * math.cos(i * .7), -29 + 7 * math.sin(i * .7)) for i in range(10)], 2), 1.6)
    p.shape([f(-14, -32), f(13, -32), f(6, -35), f(4, -41), f(-6, -41), f(-8, -35)], 1.6, (246, 201, 79))
    p.shape(smooth([f(-36, -8), f(-12, -3), f(14, -3), f(36, -9)], 3) + [f(29, 9), f(-29, 9)], 2.2, (166, 120, 74))
    p.line([f(-33, -1), f(33, -2)], 1.2, .2)
    p.line([f(10, -1), f(-18, 13)], 2, 0)
    p.line([f(-46, 15), f(-20, 16)], 1.2, .3)
    p.line([f(2, 17), f(34, 15)], 1.2, .3)


QUIET = ("n-", "sail-", "kayak-", "fishing")


SAYS = {"becsies": "A second camp over the hill, on Lac des Becscies", "chapel": "The Chapel", "junior": "The first tents on Lake Kanawana", "waterfront": "The lower pavilion, the wharf and the chute",
        "hospital": "The Hospital", "dining": "The Dining Hall", "chief": "The Chief's Cabin", "wigwam": "The Wigwam", "lodge": "The Lodge", "juvenile": "Cabins for the Juveniles",
        "craftshop": "A craft shop", "divers": "High diving boards", "golf": "A golf course", "logcabin": "A log cabin", "bridge": "A bridge over the Suez", "gate": "The gate", "lookout": "The Lookout"}
GONE = {"long-house": "The Long House", "grand-portage": "Grand Portage", "farm": "The Farmhouse", "waterfront": "The lower pavilion", "golf": "The golf course", "ritz": "The Ritz", "logcabin": "The log cabin", "becsies": "The camp on Lac des Becscies"}


def inset(im, k, water=WATER):
    """Lake Saint-Joseph, in the corner where Lewis had his own small map. Nobody has found a map of it, so the shapes are invented."""
    p = Pen((2430, 40, 3300, 680), k)
    x0, y0, x1, y1 = 2466, FRAME[1], FRAME[2] - 4, 652
    p.fill([(2440, 50), (3280, 50), (3280, 670), (2440, 670)])
    lake = smooth([(2510, 170), (2600, 118), (2740, 142), (2880, 108), (3040, 128), (3170, 176), (3208, 290), (3160, 400), (3188, 500), (3080, 570), (2930, 548), (2800, 584), (2640, 560), (2530, 500), (2550, 390), (2500, 290), (2510, 170)], 10)
    p.fill(lake, water)
    p.line(lake, 5, 1)
    c = (sum(q[0] for q in lake) / len(lake), sum(q[1] for q in lake) / len(lake))
    for s in (.975, .955):
        p.line([(c[0] + (x - c[0]) * s, c[1] + (y - c[1]) * s) for x, y in lake], 1, .8)
    for isle in ([(2660, 300), (2720, 240), (2850, 226), (2980, 240), (3006, 300), (2950, 366), (2820, 390), (2700, 380), (2660, 300)],
                 [(2562, 440), (2600, 400), (2676, 404), (2706, 450), (2670, 500), (2590, 502), (2562, 440)],
                 [(2790, 440), (2850, 412), (2910, 440), (2890, 490), (2820, 498), (2790, 440)],
                 [(3080, 230), (3120, 212), (3146, 240), (3110, 262), (3080, 230)]):
        ring = smooth(isle, 8)
        p.fill(ring)
        p.line(ring, 3.4, .8)
        p.line([(x, y + 7) for x, y in ring if y > sum(q[1] for q in isle) / len(isle)], 1, .6)
    for x, y, h in ((2836, 468, 44), (2866, 480, 52), (2944, 318, 50), (2976, 306, 44), (3112, 250, 40), (2690, 304, 40), (2652, 424, 38), (3232, 620, 60), (3214, 600, 46), (2500, 560, 56)):
        p.line([(x, y), (x, y - h)], 2, 0)
        for i in range(6):
            w = 3 + i * 2.6
            yy = y - h + 5 + i * h * .14
            p.line([(x - w, yy + 5), (x, yy), (x + w, yy + 5)], 2.2, .8)
    p.text(3042, 458, "Lake Saint-Joseph", 32, 0, False)
    p.text(2690, 626, "The first lake, 1894 to 1909. Not to scale", 26, 0, False)
    p.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 5, .3)
    p.line([(x0 + 9, y0 + 9), (x1 - 9, y0 + 9), (x1 - 9, y1 - 9), (x0 + 9, y1 - 9), (x0 + 9, y0 + 9)], 1.6, .3)
    im.paste(p.done(), (2430 * k, 40 * k), p.done())


def border(im, k):
    d = ImageDraw.Draw(im)
    a, b, c, e = 14, 10, SIZE[0] - 14, SIZE[1] - 10
    for i, w in ((0, 5), (32, 5)):
        d.rectangle([(a + i) * k, (b + i) * k, (c - i) * k, (e - i) * k], outline=INK, width=w * k)
    nx, ny = 26, 19
    for n, lo, hi, side in ((nx, a + 32, c - 32, 0), (ny, b + 32, e - 32, 1)):
        for i in range(0, n, 2):
            u, v = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            for t in ((b, b + 32), (e - 32, e)) if not side else ((a, a + 32), (c - 32, c)):
                r = (u, t[0], v, t[1]) if not side else (t[0], u, t[1], v)
                d.rectangle([q * k for q in r], fill=INK)


def ground(k=1):
    ink, old, water = layers(k)
    im = Image.new("RGB", ink.size, PAPER)
    # green where the pen drew trees: small marks, thickly set, away from the water and the lettering
    small = ink.resize((SIZE[0] // 4, SIZE[1] // 4), Image.BOX)
    d = ImageDraw.Draw(small)
    for x0, y0, x1, y1 in ((150, 130, 510, 570), (1125, 1760, 1660, 2175), (1360, 780, 1600, 890), (1500, 960, 2320, 1590), (2180, 690, 2720, 890), (460, 1540, 740, 1660), (230, 1810, 400, 2010)):
        d.rectangle([x0 // 4, y0 // 4, x1 // 4, y1 // 4], fill=0)
    d.rectangle([0, 0, small.width, 17], fill=0)
    d.rectangle([small.width - 18, 0, small.width, small.height], fill=0)
    trees = small.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, max(0, (v - 17) * 14))).filter(ImageFilter.GaussianBlur(4))
    lake = water.resize((SIZE[0] // 4, SIZE[1] // 4)).filter(ImageFilter.MaxFilter(3))
    trees = ImageChops.subtract(trees, lake)
    im.paste(WOODS, mask=trees.resize(ink.size, Image.BICUBIC).point(lambda v: round(v * .8)))
    mask = water.resize(ink.size, Image.BICUBIC).point(lambda v: min(255, max(0, (v - 90) * 3)))
    im.paste(WATER, mask=mask)
    edge = ImageChops.subtract(mask, mask.resize((SIZE[0] // 4, SIZE[1] // 4)).filter(ImageFilter.GaussianBlur(5)).resize(ink.size, Image.BICUBIC))
    im.paste((112, 166, 184), mask=edge.point(lambda v: min(150, v)))
    im.paste(INK, mask=ink)
    inset(im, k)
    border(im, k)
    out = {}
    for name, (alpha, box, a, b) in old.items():
        s = Image.new("RGBA", alpha.size, INK + (0,))
        s.putalpha(alpha)
        out[name] = (s, box, a, b, SAYS.get(name, ""), "")
    for i, (line, under) in enumerate(MEND):
        pts = smooth(line)
        box = (min(x for x, _ in pts) - 8, min(y for _, y in pts) - 8, max(x for x, _ in pts) + 8, max(y for _, y in pts) + 8)
        box = tuple(int(v) for v in box)
        p = Pen(box, k)
        p.line(pts, 6, .5)
        out[f"shore-{i}"] = (p.done(), box, 1880, 2020, "", under)
    for name, (box, a, b, says, f) in NEW.items():
        p = Pen(box, k)
        f(p)
        out[name] = (p.done(), box, a, b, says, "")
    return im, out


def standing(pieces, decade):
    here = {n for n, v in pieces.items() if v[2] <= decade <= v[3]}
    return [n for n in pieces if n in here and pieces[n][5] not in here]


def main():
    im, pieces = ground()
    im.save(HERE / "base.webp", quality=74, method=6)
    x = y = row = 2
    width, spots = 1500, {}
    for name, (s, *_) in sorted(pieces.items(), key=lambda v: -v[1][0].height):
        if x + s.width + 2 > width:
            x, y, row = 2, y + row + 2, 0
        spots[name] = (x, y)
        x, row = x + s.width + 2, max(row, s.height)
    sheet = Image.new("RGBA", (width, y + row + 2), INK + (0,))
    out = []
    for name, (s, box, a, b, says, under) in pieces.items():
        sheet.paste(s, spots[name])
        out.append({"n": name, "x": round(box[0]), "y": round(box[1]), "w": s.width, "h": s.height, "u": spots[name][0], "v": spots[name][1],
                    "a": a, "b": b, **({"say": says} if says else {}), **({"under": under} if under else {}), **({"gone": GONE[name]} if name in GONE else {}), **({"still": 1} if name.startswith(QUIET) else {})})
    sheet.save(HERE / "pieces.webp", quality=80, method=6)
    # the same in red, for the decade in which a piece is new
    r, g, b, a = sheet.split()
    fresh = Image.merge("RGBA", (r.point(lambda v: round(170 + v * .31)), g.point(lambda v: max(0, round(v * 1.09 - 22))), b.point(lambda v: round(v * .9 + 6)), a))
    fresh.save(HERE / "pieces-new.webp", quality=80, method=6)
    (HERE / "pieces.json").write_text(json.dumps({"size": SIZE, "sheet": sheet.size, "pieces": out}, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
