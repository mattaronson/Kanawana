"""The camp's own name and crest in each decade, cut out of the pictures in assets/images.

build.py calls sheet() to make img/map-logos.webp. The cut-outs are made at build time and not kept in the
repository, because some of the originals may not be passed on in altered form. LOGOS follows the stops in voyage.js
from the 1910s on. The camp had no name of its own before 1910, so the first three stops have none. Every mark carries
the triangle, the double K or the word Kanawana.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

from ink import HERE

ART = HERE.parents[2] / "assets/images"
CELL = (560, 400)
INK = (27, 36, 33)
# file, part of the picture, how to cut it out, what it is
LOGOS = [
    ("newspapers/1916-high-school-magazine-kamp-kanawana.jpg", (1030, 200, 1715, 478), "ink", "An advertisement in the High School Magazine, 1916"),
    ("artifacts/award-ribbon-hike.jpg", (640, 640, 1730, 2020), "red", "An honour ribbon, 1920s"),
    ("archive/1938-kamp-kanawana-letterhead.jpg", (215, 65, 1085, 305), "pale", "The letterhead, 1938"),
    ("newspapers/1941-westmount-examiner-hi-there-fellows.png", ((55, 126, 405, 212), (468, 126, 1096, 206)), "stack", "An advertisement in the Westmount Examiner, 1941"),
    ("newspapers/1950-westmount-examiner-kamp-kanawana.png", (40, 36, 1085, 232), "ink", "An advertisement in the Westmount Examiner, 1950"),
    ("", (), "shirt", "The staff T-shirt, about the 1960s, redrawn from a photograph"),
    ("archive/1976-kamp-kanawana-report-cover.jpg", (120, 830, 780, 1060), "ink", "The cover of the camp report, 1976"),
    ("art/advertisement-1982.jpg", (530, 240, 2110, 790), "white", "An advertisement, 1982"),
    ("maps/concordia-1980-2001-site-map.jpg", (360, 405, 756, 578), "ink", "The double K, on a camp map of the 1990s"),
    ("plaques/c-de-bs-staff-2006.jpg", (238, 70, 356, 133), "stamp", "The double K, stamped on a staff paddle, 2006"),
    ("artifacts/mug-kanawana-2019.jpg", (340, 400, 1500, 2160), "mug", "The 2019 design, on camp shirts and mugs"),
    ("art/tshirt-staff-2022.jpg", (140, 280, 1750, 1960), "colour", "The staff shirt, 2022"),
    ("art/tshirt-staff-2023-back.jpg", (80, 300, 1860, 1400), "white", "The back of the staff shirt, 2023"),
    ("", (), "lewis", "John F. Lewis's map, probably 1930s"),
]
# Bright reflections on the 2019 mug, between the lines of the drawing (on a 1000 x 1517 copy)
GLARE = [
    [(0, 0), (1000, 0), (1000, 390), (930, 400), (884, 400), (880, 300), (830, 278), (780, 290), (765, 370), (690, 370), (690, 190), (480, 130), (290, 200), (285, 310), (330, 350), (200, 395), (190, 330), (130, 300), (0, 400)],
    [(382, 335), (412, 315), (412, 330), (468, 400), (468, 468), (440, 470), (400, 440), (380, 395)],
    [(345, 418), (362, 418), (395, 480), (430, 502), (482, 510), (490, 540), (415, 610), (408, 585), (350, 535), (400, 522), (398, 510), (350, 490), (340, 455)],
    [(490, 580), (708, 752), (712, 878), (590, 882), (545, 800), (503, 700), (492, 700), (450, 810), (410, 885), (298, 895), (295, 770)],
    [(500, 760), (560, 880), (440, 884)],
    [(395, 130), (404, 186), (392, 196), (416, 250), (398, 280), (330, 220), (380, 180)],
    [(560, 330), (585, 330), (596, 380), (585, 430), (560, 450), (532, 470), (530, 440)],
    [(468, 468), (518, 468), (510, 486), (470, 484)],
    [(470, 502), (515, 502), (515, 520), (493, 542), (470, 540)],
    [(600, 906), (735, 900), (735, 985), (600, 985)],
    [(515, 722), (545, 780), (600, 878), (640, 878), (560, 700)],
]


def lift(im, dark, light):
    """Transparent paper: how much ink is on it, from the darkest channel against the paper round about."""
    a = np.asarray(im.convert("RGB")).astype(float)
    small = im.convert("RGB").resize((max(8, im.width // 12), max(8, im.height // 12)), Image.BOX)
    paper = small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
    t = 1 - (a / np.maximum(np.asarray(paper).astype(float), 1)).min(axis=2)
    return a, np.clip((t - light) / (dark - light), 0, 1)


def cut(k):
    file, box, how, _ = LOGOS[k]
    if how == "lewis":
        scan = Image.open(HERE / "lewis-map.jpg").convert("L").crop((1105, 1762, 1670, 2182))
        out = Image.new("RGBA", scan.size, INK + (0,))
        out.putalpha(scan.point(lambda v: max(0, min(255, round(255 * (190 - v) / 95)))))
        return keep_near_middle(out)
    if how == "shirt":
        return shirt()
    im = ImageOps.exif_transpose(Image.open(ART / file)).convert("RGB")
    if how == "stack":  # one line of type, set as two
        words = [im.crop(b) for b in box]
        im = Image.new("RGB", (max(w.width for w in words), sum(w.height for w in words) + 8), words[0].getpixel((2, 2)))
        for n, w in enumerate(words):
            im.paste(w, ((im.width - w.width) // 2, n * (words[0].height + 8)))
    else:
        im = im.crop(box)
    if max(im.size) > 1100:
        im.thumbnail((1100, 1100), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    if how in ("ink", "stack"):
        _, t = lift(im, .62, .3)
        out = Image.new("RGBA", im.size, INK + (0,))
    elif how == "red":
        t = np.clip((118 - np.asarray(im.filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., 0]) / 40, 0, 1)
        out = Image.new("RGBA", im.size, INK + (0,))
    elif how in ("colour", "pale"):
        a, t = lift(im, .5, .2) if how == "colour" else lift(im, .3, .08)
        out = im.convert("RGBA") if how == "colour" else Image.new("RGBA", im.size, (24, 92, 58, 0))
        if "2022" in file:  # a shadow on the cloth, outside the badge
            t[round(im.height * .86):, round(im.width * .82):] = 0
    elif how == "white":  # white on black, turned round
        t = np.clip((a.min(axis=2) - 105) / 60, 0, 1)
        if "1982" in file:  # the frame of the advertisement, under the name and round the point of the triangle
            keep = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
            edge = [(530, 240), (1000, 240), (1000, 298), (2075, 298), (2075, 558), (1938, 558), (1892, 640), (1860, 693), (1832, 742), (1816, 750), (1803, 746), (1757, 662), (1703, 558), (530, 558)]
            ImageDraw.Draw(keep).polygon([(x - box[0], y - box[1]) for x, y in edge], fill=255)
            t = t * (np.asarray(keep.resize(im.size)) / 255)
        out = Image.new("RGBA", im.size, INK + (0,))
    elif how == "stamp":
        im = im.resize((im.width * 8, im.height * 8), Image.LANCZOS)
        t = np.clip((106 - np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(5))).astype(float)) / 16, 0, 1)
        out = Image.new("RGBA", im.size, INK + (0,))
    else:  # white on a shiny black mug, turned round, with the glare painted out
        im = im.resize((1000, 1517), Image.LANCZOS)
        glare = ImageDraw.Draw(im)
        for spot in GLARE:
            glare.polygon(spot, fill=0)
        low = np.clip((np.mgrid[0:im.height, 0:im.width][0] - 1000) / 100, 0, 1)  # the light falls off towards the bottom
        t = np.clip((np.asarray(im.convert("L").filter(ImageFilter.MedianFilter(5))).astype(float) - 135 + 25 * low) / (50 - 20 * low), 0, 1)
        t = unroll(t)
        out = Image.new("RGBA", t.shape[::-1], INK + (0,))
    out.putalpha(Image.fromarray((t * 255).astype("uint8")))
    return out.crop(out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())


def shirt():
    """KAMP KANAWANA in an arch over the YMCA triangle, as on the shirts in historical/concordia-1960-1980-staff-photo.jpg.
    The photograph is too small to cut from, so this is drawn from it."""
    m = Image.new("L", (1200, 1000), 0)
    d = ImageDraw.Draw(m)
    font = ImageFont.truetype(str(HERE / "Anton-Regular.ttf"), 158)
    word, r, gap = "KAMP KANAWANA", 1050, 11
    wide = [font.getlength(c) + gap if c != " " else 50 for c in word]
    at = -sum(wide) / 2
    for c, w in zip(word, wide):
        turn = (at + w / 2) / r
        at += w
        t = Image.new("L", (300, 360), 0)
        ImageDraw.Draw(t).text((150, 300), c, font=font, fill=255, anchor="ms")
        t = t.rotate(-math.degrees(turn), Image.BICUBIC, center=(150, 300))
        x, y = 600 + r * math.sin(turn), 270 + r - r * math.cos(turn)
        m.paste(ImageChops.lighter(t, m.crop((round(x) - 150, round(y) - 300, round(x) + 150, round(y) + 60))), (round(x) - 150, round(y) - 300))
    d.polygon([(330, 335), (870, 335), (600, 780)], fill=255)
    d.polygon([(462, 412), (738, 412), (715, 450), (485, 450)], fill=0)
    d.rectangle((310, 450, 890, 590), fill=255)
    d.polygon([(576, 612), (624, 612), (600, 652)], fill=0)
    bar = ImageFont.truetype(str(HERE / "AlfaSlabOne-Regular.ttf"), 96)
    for x, c in zip((388, 530, 672, 812), "YMCA"):
        d.text((x, 554), c, font=bar, fill=0, anchor="ms")
    strokes = {"S": [(80, 0, 0, 0, 0, 50, 80, 50, 80, 100, 0, 100)], "T": [(-6, 0, 86, 0), (40, 0, 40, 100)],
               "A": [(0, 108, 0, 0, 80, 0, 80, 108), (0, 56, 80, 56)], "F": [(86, 0, 0, 0, 0, 108), (0, 52, 70, 52)]}
    for n, c in enumerate("STAFF"):
        for line in strokes[c]:
            p = [(332 + n * 114 + x, 836 + y) for x, y in zip(line[::2], line[1::2])]
            d.line(p, fill=255, width=22, joint="curve")
    out = Image.new("RGBA", m.size, (24, 92, 58, 0))
    out.putalpha(m)
    return out.crop(m.getbbox())


def unroll(t, far=4.2):
    """The mug's drawing laid flat. The mug's edges in the photograph give its radius (579) and its lean (2 degrees);
    far is how far off the camera was, in radiuses, from the curve of the rims."""
    f, lean = 579 * math.sqrt(far ** 2 - 1), math.radians(2.06)
    near = f / (far - 1)  # size of one radian in the middle
    turn, up = np.meshgrid(np.arange(-1.1, 1.1, 1 / near), np.arange(-820 / near, 850 / near, 1 / near))
    x, y = f * np.sin(turn) / (far - np.cos(turn)), f * up / (far - np.cos(turn))
    x, y = 500 + x * math.cos(lean) + y * math.sin(lean), 819 - x * math.sin(lean) + y * math.cos(lean)
    t = np.pad(t, 1)
    x, y = np.clip(x + 1, 0, t.shape[1] - 1.001), np.clip(y + 1, 0, t.shape[0] - 1.001)
    c, r = x.astype(int), y.astype(int)
    x, y = x - c, y - r
    return (t[r, c] * (1 - x) + t[r, c + 1] * x) * (1 - y) + (t[r + 1, c] * (1 - x) + t[r + 1, c + 1] * x) * y


def keep_near_middle(im):
    """Drop the trees round the edge of Lewis's title."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(24, 110), (80, 62), (170, 25), (290, 5), (410, 25), (500, 70), (552, 120), (552, 310), (480, 362), (400, 392), (350, 412), (230, 412), (110, 375), (24, 300)], fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im.crop(im.getbbox())


def fitted(k, size):
    im = cut(k)
    if LOGOS[k][2] == "stamp":  # two letters on their own look too big at full width
        size = (size[0] * .6, size[1] * .6)
    s = min(size[0] / im.width, size[1] / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def sheet(path):
    out = Image.new("RGBA", (CELL[0], CELL[1] * len(LOGOS)), (0, 0, 0, 0))
    for k in range(len(LOGOS)):
        im = fitted(k, (CELL[0] - 12, CELL[1] - 12))
        out.paste(im, ((CELL[0] - im.width) // 2, k * CELL[1] + (CELL[1] - im.height) // 2))
    out.save(path, quality=78, method=4)
