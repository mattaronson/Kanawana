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
    ("artifacts/ymca-pennant-crest.jpg", (560, 1930, 1480, 2850), "crest", "The crest on a felt pennant, about 2003"),
    ("archive/2015-camp-kanawana-map-roundel.jpg", (61, 8, 423, 370), "disc", "The YMCA's map, 2015"),
    ("art/tshirt-staff-2022.jpg", (140, 280, 1750, 1960), "colour", "The staff shirt, 2022"),
    ("art/tshirt-staff-2023-back.jpg", (80, 300, 1860, 1400), "white", "The back of the staff shirt, 2023"),
    ("", (), "lewis", "John F. Lewis's map, probably 1930s"),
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
    if how == "crest":
        c = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        im = im.rotate(-64.8, Image.BICUBIC, center=c).crop(box)
    elif how == "stack":  # one line of type, set as two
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
    elif how == "disc":
        m = Image.new("L", (im.width * 3, im.height * 3), 0)
        ImageDraw.Draw(m).ellipse([6, 6, m.width - 7, m.height - 7], fill=255)
        t = np.asarray(m.resize(im.size, Image.LANCZOS)) / 255
        out = im.convert("RGBA")
    else:
        on = (a[..., 0] > 105) & (a[..., 0] - a[..., 1] > -25)
        m = Image.fromarray((on * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
        m = biggest(m.filter(ImageFilter.MaxFilter(3)))
        t = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))) / 255
        out = im.convert("RGBA")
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


def biggest(m):
    """The one shape in the middle, with its holes filled."""
    m = m.point(lambda v: 255 if v > 127 else 0)
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))
    pad = ImageOps.expand(m, 2, 0)
    ImageDraw.floodfill(pad, (0, 0), 128)
    m = pad.crop((2, 2, m.width + 2, m.height + 2)).point(lambda v: 0 if v == 128 else 255)
    m = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))
    c = (m.width // 2, m.height // 2)
    spot = min(((x, y) for x in range(0, m.width, 6) for y in range(0, m.height, 6) if m.getpixel((x, y)) == 255), key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2)
    ImageDraw.floodfill(m, spot, 200)
    return m.point(lambda v: 255 if v == 200 else 0)


def keep_near_middle(im):
    """Drop the trees round the edge of Lewis's title."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(24, 110), (80, 62), (170, 25), (290, 5), (410, 25), (500, 70), (552, 120), (552, 310), (480, 362), (400, 392), (350, 412), (230, 412), (110, 375), (24, 300)], fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im.crop(im.getbbox())


def fitted(k, size):
    im = cut(k)
    s = min(size[0] / im.width, size[1] / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def sheet(path):
    out = Image.new("RGBA", (CELL[0], CELL[1] * len(LOGOS)), (0, 0, 0, 0))
    for k in range(len(LOGOS)):
        im = fitted(k, (CELL[0] - 12, CELL[1] - 12))
        out.paste(im, ((CELL[0] - im.width) // 2, k * CELL[1] + (CELL[1] - im.height) // 2))
    out.save(path, quality=78, method=4)
