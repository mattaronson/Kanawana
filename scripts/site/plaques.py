#!/usr/bin/env python3
"""The Plaques page: every plaque photograph in order by year, and who is named on each.

Imported by build.py. Needs: pip install numpy pillow. Run on its own (from the repo root) it rewrites the list in wiki/traditions/plaques.md.
"""
import html, json, re, unicodedata
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = "## Every plaque, by year"


def shape(s):
    """Lower case, no accents, titles or punctuation. index.html shapes what the reader types in the same way."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("'", "")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", re.sub(r"^(sir|lady) ", "", s))).strip()


def tidy(s):
    s = re.sub(r"\s*(\[probably[^\]]*\]|\((?:set apart|marked|cursive)[^)]*\)|\('[^)]*'\))", "", s)
    s = re.sub(r"^(Sir|Lady) ", "", s)
    return re.sub(r"\s+", " ", re.sub(r"\[\?\]", "…", s).replace("[", "").replace("]", "")).strip()


def load(root):
    kb = root / "kb/plaque-audit"
    cat = json.loads((kb / "catalogue.json").read_text(encoding="utf-8"))
    index = json.loads((kb / "person-index.json").read_text(encoding="utf-8"))
    low = {}
    for line in (kb / "audit.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        low[row["image"]] = {shape(re.sub(r"\s*(\(|--).*", "", x)) for x in row["low_conf"]}
    plaques = cat["plaques"]
    at = {p["image"]: i for i, p in enumerate(plaques)}
    people = {k: dict(n=tidy(v["display"]), k={shape(tidy(f)) for f in v["forms"]}, p={}) for k, v in index.items()}
    rows = [(k, a["image"], a["as_written"], a["year"]) for k, v in index.items() for a in v["appearances"]]
    for image, names in cat["extra_names"].items():
        for x in names:
            name, year = x if isinstance(x, list) else (x, None)
            bare = shape(re.sub(r"""["'][^"']*["']""", " ", tidy(name)))
            # one word is not enough to say that two people are the same
            key = bare if " " in bare and "…" not in tidy(name) else f"{bare}@{image}"
            person = people.setdefault(key, dict(n=tidy(name), k=set(), p={}))
            person["k"].add(shape(tidy(name)))
            person["k"].add(bare)
            rows.append((key, image, name, year))
    for key, image, written, year in rows:
        i, p = at[image], plaques[at[image]]
        # year only where one plaque covers many of them, as the Knights and the Pip Award do
        people[key]["p"].setdefault(i, [i, year if p["to"] and year else 0, tidy(written), int(shape(tidy(written)) in low.get(image, ()))])
    out = [dict(n=v["n"], k=" | ".join(sorted(v["k"] | {shape(v["n"])})),
                p=[v["p"][i] for i in sorted(v["p"])]) for v in people.values() if v["p"]]
    return plaques, sorted(out, key=lambda v: shape(v["n"].split()[-1]) + " " + shape(v["n"]))


def straighten(im, quad):
    """Cut the plaque out of its photograph. quad: its corners in percent of the photograph, top left, top right,
    bottom right, bottom left, as the plaque reads upright."""
    q = [(x * im.width / 100, y * im.height / 100) for x, y in quad]
    side = lambda a, b: ((q[a][0] - q[b][0]) ** 2 + (q[a][1] - q[b][1]) ** 2) ** .5
    w, h = round(max(side(0, 1), side(3, 2))), round(max(side(0, 3), side(1, 2)))
    a, b = [], []
    for (u, v), (x, y) in zip([(0, 0), (w, 0), (w, h), (0, h)], q):
        a += [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]]
        b += [x, y]
    return im.transform((w, h), Image.PERSPECTIVE, list(np.linalg.solve(np.array(a, float), np.array(b, float))), Image.BICUBIC)


def wall(root, image):
    """The page's HTML, and what its search box looks through: {"plaques": [...], "people": [...]}."""
    plaques, people = load(root)
    groups, ids = [], []
    for p in plaques:
        ids.append(Path(p["image"]).stem)
        src, w, h = image(p.get("photo", p["image"]), p.get("corners"), p["image"])
        year = str(p["year"] or "Year not known")
        if not groups or groups[-1][0] != year:
            groups.append((year, []))
        esc = html.escape
        date = f", {esc(p['when'][0].lower() + p['when'][1:])}"
        note = f"<span>{esc(p['note'])}</span>" if p["note"] else ""
        r = min(max(w / h, .45), 3.2)
        groups[-1][1].append(f'<figure id="plaques/{ids[-1]}" style="--r:{r:.2f}"><button class="zoom"><img loading="lazy" src="{src}" width="{w}" height="{h}" '
                             f'alt="{esc(p["title"])}, {esc(p["when"])}"></button><figcaption><b>{esc(p["title"])}</b>{date}{note}</figcaption></figure>')
    page, ten = "", None
    for y, f in groups:
        d = f"{y[:3]}0s" if y.isdigit() else ""
        if d != ten:
            ten = d
            more = f'<a href="#kanawana-in-the-{d}">Read about Kanawana in the {d}</a>' if d else ""
            page += f'<div class="ten" id="y{d or "Year"}"><h2>{"The " + d if d else "Year not known"}</h2>{more}</div>'
        page += f'<section>{f"""<h3 id="y{y}">{y}</h3>""" if d else ""}<div class="hang">{"".join(f)}</div></section>'
    data = [dict(i=i, y=p["year"] or 0, to=p["to"] or p["year"] or 0, w=p["when"], t=p["title"], k=shape(p["title"] + " " + p["note"]))
            for i, p in zip(ids, plaques)]
    return f'<div id="wall">{page}</div>', dict(plaques=data, people=people)


def main():
    root = Path(__file__).resolve().parents[2]
    path = root / "wiki/traditions/plaques.md"
    plaques, people = load(root)
    rows, ten = ["| Year | Plaque |", "|---|---|"], None
    for p in plaques:
        d = f"{p['year'] // 10 * 10}s" if p["year"] else "Year not known"
        if d != ten:
            ten = d
            rows.append(f"| **{d}** | [[history/kanawana-in-the-{d}\\|Kanawana in the {d}]] |" if p["year"] else f"| **{d}** | |")
        note = f" {p['note']}" if p["note"] else ""
        rows.append(f"| {p['when']} | [{p['title']}](../../assets/images/plaques/{p['image']}).{note} |".replace("!).", ").") )
    text = path.read_text(encoding="utf-8")
    start = text.index(HEAD) + len(HEAD)
    end = text.index("\n## ", start)
    path.write_text(text[:start] + "\n\n" + "\n".join(rows) + "\n" + text[end:], encoding="utf-8")
    print(len(plaques), "photographs,", len(people), "names,", sum(len(p["p"]) for p in people), "places on a plaque")


if __name__ == "__main__":
    main()
