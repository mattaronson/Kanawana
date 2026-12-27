"""The map as a poster, 24 by 30 inches at 300 dots to the inch.

    python3 scripts/site/map/poster.py out.png [arms.webp]

The big map is the camp today, with the canoe route from voyage.js. The twelve small ones show the same shore in each decade.
"""
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

from draw import INK, PAPER, QUIET, SIZE, ground, smooth, standing
from ink import HERE
from logos import LOGOS, fitted

W, H, K = 7200, 9000, 2
RED, NAVY, GREEN = (178, 34, 34), (23, 33, 65), (27, 58, 44)
SHORE = (1850, 640, 2850, 1440)


def font(name, size):
    return ImageFont.truetype(str(HERE / f"{name}.ttf"), size)


def dashes(d, pts, w, on, off, colour):
    """A dashed line along points set close together."""
    run, draw, last = 0, True, pts[0]
    for p in pts[1:]:
        if draw:
            d.line([last, p], fill=colour, width=w)
            if on < 2 * w:
                d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=colour)
        run += ((p[0] - last[0]) ** 2 + (p[1] - last[1]) ** 2) ** .5
        if run > (on if draw else off):
            run, draw = 0, not draw
        last = p


def wrap(d, words, f, width):
    lines = [""]
    for w in words.split():
        t = f"{lines[-1]} {w}".strip()
        if d.textlength(t, font=f) > width and lines[-1]:
            lines.append(w)
        else:
            lines[-1] = t
    return lines


def main():
    js = (HERE.parent / "voyage.js").read_text() + "\nprocess.stdout.write(JSON.stringify([STOPS,VIA]))"
    stops, via = json.loads(subprocess.run(["node", "-"], input="const matchMedia=()=>({});" + js, capture_output=True, text=True, check=True).stdout)
    base, pieces = ground(K)

    def camp(decade, mark=False, first_lake=False):
        im = base.copy()
        for n in standing(pieces, decade) + ([n for n in pieces if n.startswith("sj-")] if first_lake else []):
            s, box, a, *_ = pieces[n]
            if mark and a == decade and not pieces[n][5] and not n.startswith(QUIET):
                r, g, b, al = s.split()
                s = Image.merge("RGBA", (r.point(lambda v: round(170 + v * .31)), g.point(lambda v: max(0, round(v * 1.09 - 22))), b.point(lambda v: round(v * .9 + 6)), al))
            im.paste(s, (round(box[0] * K), round(box[1] * K)), s)
        return im

    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    x0 = (W - SIZE[0] * K) // 2
    # the big map and the route
    big = camp(2020, first_lake=True)
    title = fitted(len(LOGOS) - 1, (545 * K, 400 * K))
    big.paste(title, (1393 * K - title.width // 2, 1970 * K - title.height // 2), title)
    b = ImageDraw.Draw(big)
    pts = []
    for i, s in enumerate(stops):
        pts.append((*s[4], i))
        extra = via.get(str(i), [])
        pts += [(*p, i + (j + 1) / (len(extra) + 1)) for j, p in enumerate(extra)]
    way = smooth([(x * K, y * K) for x, y, _ in pts], 60)
    where = [pts[i][2] + (pts[i + 1][2] - pts[i][2]) * j / 60 for i in range(len(pts) - 1) for j in range(60)] + [15]
    for lo, hi, on, off in ((0, 2.2, 46, 34), (2.2, 2.88, 4, 34), (2.88, 15, 46, 34)):
        dashes(b, [p for p, t in zip(way, where) if lo <= t <= hi], 15, on, off, RED)
    f = font("AlfaSlabOne-Regular", 66)
    for s in stops:
        x, y = s[4][0] * K, s[4][1] * K
        w = b.textlength(s[1], font=f) / 2 + 24
        b.rounded_rectangle([x - w, y - 50, x + w, y + 50], 12, fill=(251, 243, 223), outline=NAVY, width=7)
        b.text((x, y + 2), s[1], font=f, fill=NAVY, anchor="mm")
    top = 900
    page.paste(big, (x0, top))
    # the title
    d.text((W // 2, 370), "Kanawana", font=font("Playball-Regular", 620), fill=GREEN, anchor="mm")
    d.text((W // 2, 765), "A canoe route through its history, from 1894 to now", font=font("Bitter-Regular", 124), fill=INK, anchor="mm")
    if len(sys.argv) > 2:
        arms = Image.open(sys.argv[2]).convert("RGBA")
        arms = arms.resize((round(740 * arms.width / arms.height), 740), Image.LANCZOS)
        for x in (x0 + 60, W - x0 - 60 - arms.width):
            page.paste(arms, (x, 90), arms)
    # the same shore, twelve times
    gap, y = 90, top + SIZE[1] * K + 100
    w = (SIZE[0] * K - 5 * gap) // 6
    h = round(w * (SHORE[3] - SHORE[1]) / (SHORE[2] - SHORE[0]))
    f1, f2 = font("AlfaSlabOne-Regular", 92), font("Bitter-Regular", 56)
    for i, s in enumerate(stops[3:15]):
        x, yy = x0 + (i % 6) * (w + gap), y + (i // 6) * (h + 570)
        small = camp(1910 + i * 10, True).crop([v * K for v in SHORE]).resize((w, h), Image.LANCZOS)
        page.paste(small, (x, yy))
        d.rectangle([x - 4, yy - 4, x + w + 3, yy + h + 3], outline=INK, width=8)
        d.text((x, yy + h + 62), s[1], font=f1, fill=RED)
        badge = fitted(i, (w - 400, 190))
        page.paste(badge, (x + w - badge.width, yy + h + 20 + (190 - badge.height) // 2), badge)
        for j, t in enumerate(wrap(d, s[3], f2, w)):
            d.text((x, yy + h + 222 + j * 74), t, font=f2, fill=INK)
    d.text((W // 2, H - 80), "Drawn by John F. Lewis, probably in the 1930s. Coloured, with later buildings added from the camp\u2019s maps of 1962, 1975, 1994 and 2025. "
           "In the small maps, what is new is in red, and the lettering or crest is of its decade. Places are approximate.", font=font("Bitter-Regular", 46), fill=INK, anchor="mm")
    page.save(sys.argv[1], dpi=(300, 300), optimize=True)


if __name__ == "__main__":
    main()
