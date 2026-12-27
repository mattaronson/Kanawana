"""Take the pen drawing off the old camp map by John F. Lewis (public domain) and sort it into layers.

lewis-map.jpg is the full scan, https://archive.org/details/1928-kamp-kanawana-map
layers(scale) gives the ground (paper, water, woods and everything that never changes) and one
transparent picture for each piece that comes and goes. All coordinates are pixels of the scan.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SIZE = (3340, 2470)
FRAME = (68, 66, 3264, 2404)   # the inside of the border
INK = (27, 36, 33)
R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]

# Left out: cartoon figures of Indigenous people, a mock grave, the corner box (draw.py draws a new one) and his title (logos.py has it)
GONE = [R(1155, 155, 1325, 365), R(1890, 130, 2335, 415), R(1845, 662, 1962, 768), R(1845, 1745, 2165, 2015),
        [(1672, 1290), (1800, 1285), (1838, 1283), (1862, 1300), (1862, 1425), (1672, 1425)], R(2436, 50, 3300, 672),
        [(1129, 1872), (1185, 1824), (1275, 1787), (1395, 1767), (1515, 1787), (1605, 1832), (1657, 1882), (1657, 2072), (1585, 2124), (1505, 2154), (1455, 2174), (1335, 2174), (1215, 2137), (1129, 2062)]]
# Odds and ends of his shading that belong to no building
CRUMBS = [R(1912, 868, 1972, 912), R(2105, 872, 2135, 892), R(2208, 690, 2240, 850), R(2455, 1090, 2482, 1108), R(2560, 1130, 2625, 1185), R(2268, 1128, 2284, 1146), R(2486, 1345, 2520, 1372), R(2740, 1320, 2802, 1362), R(2975, 1340, 3015, 1375), R(2555, 1475, 2598, 1500), R(2190, 1152, 2290, 1200), R(1966, 911, 2022, 925), R(2206, 1100, 2238, 1132), R(2184, 1130, 2215, 1152)]
# name: outline, first decade, last decade
PIECES = {
    "lookout": ([(2738, 1385), (2762, 1362), (2806, 1364), (2832, 1395), (2826, 1432), (2760, 1430), (2742, 1410)], 1920, 2020),
    "becsies": ([(670, 415), (770, 330), (1010, 320), (1060, 470), (1130, 500), (1230, 580), (1320, 660), (1385, 745), (1362, 772), (1290, 735), (1200, 640), (1090, 565), (1020, 515), (850, 520), (640, 500), (640, 470)], 1920, 1960),
    "chapel": ([(1622, 560), (1840, 560), (1840, 690), (1800, 742), (1770, 737), (1622, 726)], 1920, 2020),
    "council-name": ([(1846, 768), (2012, 768), (2012, 815), (1960, 815), (1846, 796)], 1920, 2020),
    "junior": ([(1920, 880), (1925, 835), (1985, 819), (2014, 816), (2020, 796), (2165, 795), (2165, 875), (2070, 880), (2072, 920), (2030, 925), (1985, 922), (1955, 905)], 1910, 1950),
    "volleyball": (R(2030, 620, 2215, 795), 1920, 1950),
    "waterfront": ([(1902, 922), (1955, 938), (1985, 924), (2078, 925), (2080, 965), (2110, 975), (2150, 990), (2160, 1030), (2190, 1068), (2222, 1085), (2212, 1120), (2186, 1142), (2120, 1175), (1935, 1175), (1935, 1090), (1902, 1085)], 1920, 1940),
    "ritz": (R(2082, 893, 2146, 968), 1920, 1940),
    "hospital": (R(2172, 900, 2272, 988), 1920, 2020),
    "dining": ([(2158, 1000), (2175, 988), (2230, 985), (2268, 1000), (2292, 1018), (2284, 1036), (2258, 1062), (2250, 1092), (2214, 1092), (2202, 1080), (2186, 1066), (2160, 1030)], 1920, 2020),
    "chief": ([(2298, 1012), (2382, 1012), (2382, 1060), (2326, 1056), (2318, 1040), (2298, 1036)], 1920, 2020),
    "wigwam": ([(2270, 1035), (2322, 1050), (2325, 1106), (2255, 1095), (2255, 1088)], 1930, 1940),
    "lodge": ([(2336, 1060), (2370, 1055), (2390, 1000), (2402, 1000), (2406, 1062), (2425, 1082), (2420, 1120), (2368, 1122), (2352, 1182), (2334, 1178)], 1920, 2020),
    "pumphouse": ([(2208, 1110), (2275, 1110), (2285, 1202), (2250, 1204), (2196, 1186), (2190, 1160), (2214, 1152)], 1930, 1960),
    "juvenile": ([(2408, 995), (2640, 1010), (2660, 1100), (2648, 1180), (2560, 1130), (2500, 1105), (2408, 1070)], 1930, 1950),
    "stairs": (R(2412, 1106, 2502, 1268), 1930, 2020),
    "craftshop": ([(2316, 1205), (2340, 1200), (2396, 1240), (2396, 1278), (2362, 1278), (2358, 1262), (2316, 1232)], 1920, 2020),
    "craft-name": ([(2285, 1278), (2300, 1270), (2355, 1278), (2408, 1278), (2408, 1302), (2370, 1302), (2285, 1302)], 1920, 2000),
    "senior": ([(2555, 1325), (2760, 1325), (2790, 1350), (2785, 1362), (2760, 1362), (2738, 1385), (2738, 1412), (2756, 1432), (2752, 1475), (2700, 1490), (2560, 1480)], 1910, 1950),
    "divers": ([(2288, 1310), (2370, 1300), (2388, 1330), (2430, 1370), (2480, 1385), (2502, 1355), (2545, 1370), (2552, 1420), (2560, 1490), (2628, 1506), (2622, 1530), (2590, 1550), (2550, 1580), (2325, 1580), (2325, 1460), (2288, 1430)], 1920, 1950),
    "golf": ([(1752, 1545), (2030, 1545), (2100, 1575), (2160, 1640), (2196, 1650), (2196, 1712), (1960, 1755), (1750, 1755)], 1930, 1940),
    "logcabin": ([(1112, 1050), (1258, 1050), (1258, 1108), (1215, 1138), (1150, 1160), (1100, 1175), (1100, 1140)], 1920, 1960),
    "bridge": (R(960, 1205, 1142, 1346), 1920, 2020),
    "gate": (R(2798, 1785, 2905, 1935), 1920, 2020),
    "farm": (R(3070, 2035, 3200, 2098), 1910, 2010),
    "farm-name": (R(3045, 2098, 3230, 2140), 1910, 1950),
}
# Shoreline for the decades when nothing stands on it: the line, and the piece that hides it
MEND = [([(1962, 930), (2004, 948), (2048, 975), (2088, 1008), (2118, 1050), (2160, 1092), (2196, 1128), (2208, 1146)], "waterfront"),
        ([(2206, 1142), (2226, 1166), (2256, 1190), (2282, 1212), (2300, 1228)], "pumphouse"),
        ([(2394, 1300), (2424, 1328), (2470, 1366), (2510, 1402), (2560, 1436), (2606, 1476), (2628, 1510)], "divers"),
        ([(2292, 1222), (2322, 1244), (2350, 1268), (2376, 1288), (2398, 1304)], "craftshop"),
        ([(1116, 1202), (1088, 1232), (1066, 1262), (1040, 1290), (1032, 1326)], "bridge"), ([(1142, 1212), (1122, 1236), (1106, 1262), (1062, 1310), (1036, 1348)], "bridge"),
        ([(772, 330), (735, 385), (700, 430), (655, 478), (634, 520)], "becsies")]
# Lakes and streams traced by eye; the water is poured inside these and stops at the ink
LAKES = {
    "becsies": [(480, 58), (530, 150), (580, 220), (595, 300), (578, 370), (578, 480), (615, 545), (640, 560), (630, 520), (700, 430), (770, 310), (825, 240), (838, 150), (832, 58)],
    "round": [(550, 705), (525, 790), (560, 900), (590, 1010), (640, 1110), (690, 1180), (705, 1080), (690, 1000), (665, 900), (640, 820), (590, 745)],
    "wilson": [(765, 1375), (900, 1335), (1000, 1340), (1040, 1320), (1030, 1400), (1055, 1480), (1010, 1590), (950, 1660), (900, 1760), (780, 1790), (600, 1795), (480, 1820), (420, 1900), (400, 2000), (340, 2130), (250, 2120), (180, 2160), (125, 2150), (90, 2130), (90, 2070), (165, 2010), (170, 1820), (200, 1770), (290, 1700), (320, 1580), (380, 1510), (550, 1430), (740, 1385)],
    "suez": [(1036, 1345), (1032, 1318), (1066, 1262), (1085, 1238), (1118, 1202), (1150, 1184), (1205, 1165), (1218, 1186), (1150, 1194), (1130, 1212), (1106, 1262), (1064, 1312)],
    "kanawana": [(1200, 1165), (1290, 1110), (1340, 1070), (1320, 1045), (1200, 1030), (1150, 950), (1180, 870), (1220, 865), (1310, 910), (1350, 885), (1365, 840), (1450, 835), (1480, 790), (1540, 735), (1660, 745), (1770, 750), (1850, 790), (1900, 870), (1960, 930), (2030, 965), (2088, 1008), (2118, 1050), (2200, 1130), (2290, 1220), (2400, 1305), (2480, 1370), (2560, 1436), (2630, 1510), (2640, 1580), (2670, 1650), (2710, 1700), (2760, 1760), (2780, 1830), (2760, 1890), (2715, 1910), (2700, 1950), (2650, 1970), (2600, 1970), (2550, 1920), (2480, 1860), (2400, 1800), (2320, 1740), (2250, 1650), (2180, 1600), (2080, 1520), (2020, 1420), (1950, 1330), (1890, 1280), (1800, 1240), (1700, 1215), (1620, 1210), (1560, 1280), (1480, 1340), (1400, 1320), (1310, 1260)],
    "snowshoe": [(3110, 720), (3140, 712), (3160, 712), (3180, 735), (3205, 750), (3232, 800), (3264, 802), (3264, 1038), (3215, 1036), (3205, 1000), (3195, 945), (3175, 930), (3172, 860), (3130, 805), (3104, 765)],
}
# Dry corners at the top of the sheet, where the shore is cut by the frame
DRY = [[(836, 40), (900, 40), (900, 340), (785, 332), (828, 255), (838, 215), (842, 150), (836, 90)], R(420, 40, 482, 80)]
SEEDS = [(700, 200), (560, 900), (400, 1700), (1500, 950), (2300, 1450), (2700, 1850), (3215, 890), (1090, 1235), (1050, 1300), (1200, 1165), (2050, 1080), (2560, 1530), (1040, 1450)]


def smooth(pts, n=8):
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


def layers(k=1):
    scan = Image.open(HERE / "lewis-map.jpg").convert("L")
    if k != 1:
        scan = scan.resize((scan.width * k, scan.height * k), Image.LANCZOS)
    lo, hi = (95, 190) if k == 1 else (125, 165)
    ink = Image.new("L", (SIZE[0] * k, SIZE[1] * k), 0)
    ink.paste(scan.point(lambda v: 0 if v > hi else 255 if v < lo else round(255 * (hi - v) / (hi - lo))))
    S = lambda pts: [(x * k, y * k) for x, y in pts]
    keep = Image.new("L", ink.size, 0)
    ImageDraw.Draw(keep).rectangle([v * k for v in FRAME], fill=255)
    ink = ImageChops.multiply(ink, keep)
    base, d, pieces = ink.copy(), None, {}
    d = ImageDraw.Draw(base)
    for p in GONE:
        d.polygon(S(p), fill=0)
    left = base.copy()
    for name, (p, a, b) in PIECES.items():
        m = Image.new("L", ink.size, 0)
        ImageDraw.Draw(m).polygon(S(p), fill=255)
        box = m.getbbox()
        alpha = ImageChops.multiply(left, m).crop(box)
        d.polygon(S(p), fill=0)
        pieces[name] = (alpha, [v / k for v in box], a, b)
    for p in CRUMBS:
        d.polygon(S(p), fill=0)
    # water
    half = (SIZE[0] // 2, SIZE[1] // 2)
    small = base.resize(half, Image.LANCZOS).point(lambda v: 255 if v > 70 else 0)
    ds = ImageDraw.Draw(small)
    for line, _ in MEND:
        ds.line([(x / 2, y / 2) for x, y in smooth(line)], fill=255, width=4)
    near = Image.new("L", half, 0)
    core = near.copy()
    for name, p in LAKES.items():
        pts = [(x / 2, y / 2) for x, y in smooth(p + p[:1])]
        ImageDraw.Draw(near).polygon(pts, fill=255)
        ImageDraw.Draw(near).line(pts, fill=255, width=3 if name == "suez" else 16, joint="curve")
        ImageDraw.Draw(core).polygon(pts, fill=255)
    core = ImageChops.subtract(core, Image.composite(core, Image.new("L", half, 0), ImageChops.invert(core.filter(ImageFilter.MinFilter(13)))))
    small = small.filter(ImageFilter.MaxFilter(3))
    pool = ImageChops.lighter(small, ImageChops.invert(near))
    ImageDraw.Draw(pool).rectangle([v // 2 + e for v, e in zip(FRAME, (0, 3, -2, 0))], outline=255, width=3)
    keep = Image.new("L", half, 0)
    ImageDraw.Draw(keep).rectangle([v // 2 for v in FRAME], fill=255)
    for p in DRY:
        ImageDraw.Draw(keep).polygon([(x / 2, y / 2) for x, y in p], fill=0)
    for x, y in SEEDS:
        if pool.getpixel((x // 2, y // 2)) == 0:
            ImageDraw.floodfill(pool, (x // 2, y // 2), 128)
    # slivers between his shore line and the ripple beside it
    inside = np.array(core) > 0
    for y, x in np.argwhere(inside & (np.array(pool) == 0))[::7]:
        if pool.getpixel((int(x), int(y))) == 0:
            ImageDraw.floodfill(pool, (int(x), int(y)), 128)
    water = ImageChops.lighter(pool.point(lambda v: 255 if v == 128 else 0), core)
    water = ImageChops.multiply(water, keep)
    water = water.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))
    return base, pieces, water
