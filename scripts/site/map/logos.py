"""The camp's own name and crest in each decade, cut out of the pictures in assets/images.

build.py calls sheet() to make img/map-logos.webp. The cut-outs are made at build time and not kept in the
repository, because some of the originals may not be passed on in altered form. LOGOS follows the stops in voyage.js.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from ink import HERE

ART = HERE.parents[2] / "assets/images"
CELL = (560, 400)
INK = (27, 36, 33)
# file, part of the picture, how to cut it out, what it is
LOGOS = [
    ("archive/1893-annual-report-cover-t-d-patton-copy.jpg", (55, 545, 760, 850), "ink", "The YMCA's annual report, 1893"),
    ("documents/1897-gazette-ymca-summer-camp.png", (150, 0, 640, 48), "ink", "A headline in the Gazette, 1897"),
    ("documents/1904-men-of-montreal-summer-camp-number-cover.jpg", (230, 225, 1252, 570), "ink", "The YMCA's magazine, 1904"),
    ("newspapers/1913-gazette-kamp-kanawana.png", (190, 14, 780, 72), "ink", "A headline in the Gazette, 1913"),
    ("artifacts/award-ribbon-hike.jpg", (640, 640, 1730, 2020), "red", "An honour ribbon, 1920s"),
    ("archive/1938-kamp-kanawana-letterhead.jpg", (215, 65, 1085, 305), "pale", "The letterhead, 1938"),
    ("artifacts/felt-award-small-k.jpg", (440, 760, 2050, 2740), "felt", "The small K, a felt award, about 1940"),
    ("newspapers/1950-westmount-examiner-kamp-kanawana.png", (40, 36, 1085, 232), "ink", "An advertisement in the Westmount Examiner, 1950"),
    ("archive/1965-kanawana-report-cover-lettering.jpg", (20, 30, 1012, 610), "ink", "The cover of the camp report, 1965"),
    ("archive/1975-kanawana-crest-non-nobis-solum.jpg", (10, 10, 860, 847), "ink", "The crest on the camp map, 1975"),
    ("archive/1981-kanawana-letterhead.jpg", (0, 20, 520, 400), "colour", "The letterhead, 1981"),
    ("art/tshirt-art-1990s-a.jpg", (215, 380, 2448, 3000), "green", "Artwork for a T-shirt, 1990s"),
    ("artifacts/ymca-pennant-crest.jpg", (560, 1930, 1480, 2850), "crest", "The crest on a felt pennant, about 2003"),
    ("archive/2015-camp-kanawana-map-roundel.jpg", (61, 8, 423, 370), "disc", "The YMCA's map, 2015"),
    ("art/tshirt-staff-2022.jpg", (140, 280, 1750, 1960), "colour", "The staff shirt, 2022"),
    ("art/tshirt-staff-2023.jpg", (160, 548, 1596, 1984), "disc", "The staff shirt, 2023"),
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
    im = ImageOps.exif_transpose(Image.open(ART / file)).convert("RGB")
    if how == "crest":
        c = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        im = im.rotate(-64.8, Image.BICUBIC, center=c).crop(box)
    else:
        im = im.crop(box)
    if max(im.size) > 1100:
        im.thumbnail((1100, 1100), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    if how == "ink":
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
    elif how == "green":
        t = np.clip((a[..., 1] - a[..., 0] - 25) / 45, 0, 1)
        out = Image.new("RGBA", im.size, (20, 122, 66, 0))
    elif how == "disc":
        m = Image.new("L", (im.width * 3, im.height * 3), 0)
        ImageDraw.Draw(m).ellipse([6, 6, m.width - 7, m.height - 7], fill=255)
        t = np.asarray(m.resize(im.size, Image.LANCZOS)) / 255
        out = im.convert("RGBA")
    else:
        if how == "felt":
            on, grow = (a[..., 1] - a[..., 0] > 12) & (a.mean(axis=2) < 120), 33
        else:
            on, grow = (a[..., 0] > 105) & (a[..., 0] - a[..., 1] > -25), 3
        m = Image.fromarray((on * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
        m = biggest(m.filter(ImageFilter.MaxFilter(grow)), how == "crest")
        t = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))) / 255
        out = im.convert("RGBA")
    out.putalpha(Image.fromarray((t * 255).astype("uint8")))
    return out.crop(out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())


def biggest(m, solid):
    """The one shape in the middle; solid fills its holes."""
    m = m.point(lambda v: 255 if v > 127 else 0)
    if solid:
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
