#!/usr/bin/env python3
"""Build the reader-facing website from wiki/.

Usage: python3 scripts/site/build.py <output dir> [--root <repo root>] [--drawings <folder>]

--drawings: folder of torch, axe, paddle and canoe .webp files for the section pages, and arms.webp for the home page. They are kept
out of this public repository; without the folder the site is built without them.

Embargoed blocks, internal sections (Open Questions, Research Notes, Revision History), status lines
and HTML comments never reach the output. Needs: pip install markdown pillow
"""
import argparse, base64, html, json, re, shutil, sys
from pathlib import Path
import markdown
from PIL import Image, ImageOps

import plaques
sys.path.insert(0, str(Path(__file__).resolve().parent / "map"))
import logos

HERE = Path(__file__).resolve().parent
INTERNAL = {"open questions", "research notes", "revision history", "related articles"}
CATS = [("history", "History"), ("people", "People"), ("site", "The site"),
        ("traditions", "Traditions and programs"), ("connections", "Connections"),
        ("documents", "Media and documents"), ("meta", "Sources")]
GROUPS = {"people/notable-alumni": "Notable alumni", "connections/institutional-lineage": "The Y and its institutions",
          "connections/related-camps": "Other camps"}
# Older articles still carry working references in their text: [f_1234], [src_x, src_y], `p_123`, "See [f_1]."
IDS = r"(?:f_\d{4}|c_\d{3}|p_\d{3}|r_\d{4}|src_\w+)"
IDLIST = rf"`?{IDS}`?(?:(?:\s*[,;]\s*|\s+and\s+)`?{IDS}`?)*"
CODES = [(re.compile(rf"\s*(?:[Ss]ee |[Ss]ee also )?[\[(]{IDLIST}[\])](?:\s*(?:,|and)\s*[\[(]{IDLIST}[\])])*"), ""),
         (re.compile(rf";?\s*\b[Ss]ee {IDLIST}\.?"), "")]
EMB = re.compile(r"<!--\s*embargo:(r_\d+)\s*-->.*?<!--\s*/embargo:\1\s*-->", re.S)
LINK = re.compile(r"\[\[([^\]|\\]+)(?:\\?\|([^\]]+))?\]\]")


def sections(md):
    """Split on '## ' headings: [(heading or None, text)]."""
    parts = re.split(r"(?m)^## +(.+?)\s*$", md)
    return [(None, parts[0])] + list(zip(parts[1::2], parts[2::2]))


def plain(h):
    h = re.sub(r"<sup.*?</sup>", "", h, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).replace(" ,", ",").replace(" .", ".").strip()


class Site:
    def __init__(self, root, out):
        self.root, self.out, self.images, self.missing = root, out, {}, []
        self.paths = {p.stem: p for p in sorted((root / "wiki").rglob("*.md")) if p.name != "README.md"}

    def image(self, src, base, crop=None, quad=None, name=None):
        p = (base / src).resolve()
        if not p.is_file():
            # images live in the checkout even when --root is an exported copy of wiki/
            p = HERE.parents[1] / "assets" / src.split("assets/", 1)[-1]
        if not p.is_file():
            self.missing.append(src)
            return None
        key = (p, tuple(crop or ()), str(quad or ""))
        if key not in self.images:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            if crop:  # fractions of the scan, to trim album mounts and margins
                im = im.crop([round(f * d) for f, d in zip(crop, im.size * 2)])
            if quad:
                im = plaques.straighten(im, quad)
            im.thumbnail((1400, 1400))
            name = re.sub(r"[^a-z0-9-]+", "-", Path(name or p).stem.lower()) + ("-crop" if crop else "-cut" if quad else "") + ".jpg"
            im.save(self.out / "img" / name, quality=80, optimize=True, progressive=True)
            self.images[key] = ("img/" + name, *im.size)
        return self.images[key]

    def article(self, slug, path):
        raw = EMB.sub("*This passage is private and is held back for now.*", path.read_text(encoding="utf-8"))
        if re.search(r"<!--\s*/?embargo:", raw):
            sys.exit(f"{path}: unpaired embargo marker, refusing to build")
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
        for rx, to in CODES:
            raw = rx.sub(to, raw)
        raw = re.sub(r"(?<=[\w.,;:)\"'”*\]])\^(\d+[a-z]?(?:,\s?\d+[a-z]?)*)", r"<sup>\1</sup>", raw)
        title = re.search(r"(?m)^# +(.+)$", raw).group(1).strip()
        updated = re.search(r"Last Updated:\s*(\d{4}-\d\d-\d\d)", raw)
        byline = re.search(r"(?m)^\*(As told by .+?)\*$", raw)
        raw = re.sub(r"(?m)^# +.+$", "", raw, count=1)
        raw = re.sub(r"(?m)^\*{0,2}(Status|Last Updated|Confidence|As told by)\b.*$", "", raw)
        links, body, sources = [], "", ""
        defs = "\n".join(re.findall(r"(?m)^\[\^[^\]]+\]:.*$", raw))
        for head, text in sections(raw):
            for m in LINK.finditer(text):
                s = m.group(1).split("#")[0].strip().split("/")[-1]
                if s in self.paths and s != slug and s not in links:
                    links.append(s)
            key = (head or "").lower()
            if slug == "plaques" and f"## {head}" == plaques.HEAD:
                text = "\n\nPLAQUEWALL\n\n"
            if key in INTERNAL:
                continue
            text = re.sub(r"(?m)^\[\^[^\]]+\]:.*$", "", text)
            if key.startswith("sources"):
                sources += text
            elif head and key != "overview":
                body += f"\n\n## {head}\n\n{text}"
            else:
                body += "\n\n" + text

        def link(m):
            s, label = m.group(1).split("#")[0].strip().split("/")[-1], m.group(2) or m.group(1).split("/")[-1]
            return f'<a href="#{s}">{label}</a>' if s in self.paths else label
        body, sources, defs = (LINK.sub(link, t) for t in (body, sources, defs))
        split = "\n\nSOURCESPLIT\n\n"
        out = markdown.markdown(body + split + sources + "\n\n///Footnotes Go Here///\n\n" + defs,
                                extensions=["tables", "footnotes", "sane_lists"])
        text, src = out.replace("<p>///Footnotes Go Here///</p>", "").split("<p>SOURCESPLIT</p>")
        first = None

        def fig(m):
            nonlocal first
            attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            got = self.image(html.unescape(attrs["src"]), path.parent)
            if not got:
                return ""
            u, w, h = got
            cap = (m.group(2) or "").strip() or html.escape(attrs.get("alt", ""))
            # A caption is italic in the source, so a title inside one is upright and closes the <em> early.
            # Captions are upright on the site: turn those tags around so that only the title is italic.
            if re.search(r"</?em>", cap) and re.search(r"</?em>", cap).group() == "</em>":
                cap = re.sub(r"<(/?)em>", lambda t: "<em>" if t.group(1) else "</em>", cap)
            first = first or dict(src=u, w=w, h=h, alt=html.unescape(attrs.get("alt", "")), cap=plain(cap))
            shape = "wide" if w > h * 1.9 else "tall" if h > w * 1.15 else ""
            return (f'<figure class="{shape}"><button class="zoom"><img loading="lazy" src="{u}" width="{w}" height="{h}" '
                    f'alt="{attrs.get("alt", "")}"></button><figcaption>{cap}</figcaption></figure>')
        text = re.sub(r"<p><img ([^>]*?)/?>\s*(?:<em>(.*?)</em>)?\s*</p>", fig, text, flags=re.S)
        text = re.sub(r"<img (?!loading)[^>]*>", "", text)
        text = text.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
        text = re.sub(r"<p>\s*</p>|<hr ?/?>\s*$", "", text)
        if slug == "plaques":
            wall, self.plaques = plaques.wall(self.root, lambda src, quad, name: self.image("assets/images/plaques/" + src, self.root, quad=quad, name=name))
            text = re.sub(r"<h2>[^<]*</h2>\s*<p>PLAQUEWALL</p>", lambda m: wall, text)
        paras = [plain(p) for p in re.findall(r"<p>(.*?)</p>", text, re.S) if not p.startswith("<em>")]
        folder = path.parent.relative_to(self.root / "wiki").as_posix()
        return dict(id=slug, title=title, cat=folder.split("/")[0], group=GROUPS.get(folder, ""),
                    updated=updated.group(1) if updated else "", byline=byline.group(1) if byline else "",
                    lead=next((p for p in paras if len(p) > 60), ""), img=first,
                    html=text.strip(), sources=re.sub(r"<hr ?/?>", "", src).strip(), links=links)


PACKED, PACK = 120, 14
BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="


def pack(out, arts, other):
    """An artifact may hold 512 files. Put the smallest pictures that are used once into pack-N.json files,
    which the page fetches only when an article needs them."""
    leads = {a["img"]["src"] for a in arts if a["img"]}
    used = [m for a in arts for m in re.findall(r'src="(img/[^"]+)"', a["html"])]
    once = [u for u in used if used.count(u) == 1 and u not in leads and u not in other]
    small = set(sorted(once, key=lambda u: ((out / u).stat().st_size, u))[:PACKED])
    order = [u for u in once if u in small]
    where = {u: i // PACK for i, u in enumerate(order)}
    for f in out.glob("pack-*.json"):
        f.unlink()
    for n in range((len(order) + PACK - 1) // PACK):
        part = {u: "data:image/jpeg;base64," + base64.b64encode((out / u).read_bytes()).decode() for u in order if where[u] == n}
        (out / f"pack-{n}.json").write_text(json.dumps(part, separators=(",", ":")) + "\n")
    for a in arts:
        # the size is set outright, or the page would jump when the blank gives way to the picture
        a["html"] = re.sub(r'src="(img/[^"]+)" width="(\d+)" height="(\d+)"', lambda m: f'src="{BLANK}" data-pack="{where[m[1]]}" data-img="{m[1]}" '
                           f'width="{m[2]}" height="{m[3]}" style="aspect-ratio:{m[2]}/{m[3]}"' if m[1] in where else m[0], a["html"])
    for u in order:
        (out / u).unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--root", type=Path, default=HERE.parents[1])
    ap.add_argument("--drawings", type=Path)
    a = ap.parse_args()
    (a.out / "img").mkdir(parents=True, exist_ok=True)
    s = Site(a.root.resolve(), a.out)
    arts = [s.article(k, p) for k, p in s.paths.items()]
    lead_photos = json.loads((HERE / "photos.json").read_text())
    for v in lead_photos.values():
        v["src"], v["w"], v["h"] = s.image("assets/" + v.pop("file"), a.root, v.pop("crop"))
    # what opens when something on the map is clicked
    tales = json.loads((HERE / "map/stories.json").read_text())
    heads = {x["id"]: set(re.findall(r"<h[23]>(.*?)</h[23]>", x["html"])) for x in arts}
    for t in tales["places"] + tales["events"] + tales["logos"]:
        if t["article"] not in heads or t.get("heading") and plain(t["heading"]) not in {plain(h) for h in heads[t["article"]]}:
            sys.exit(f"map/stories.json: {t['title']}: no such place in the wiki: {t['article']} {t.get('heading', '')}")
        if t.get("photo"):
            t["pic"] = dict(zip(("src", "w", "h"), s.image(t.pop("photo"), a.root)))
    pack(a.out, arts, json.dumps([s.plaques, lead_photos, tales]) + (HERE / "index.html").read_text())
    (a.out / "articles.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in arts) + "\n]\n")
    (a.out / "plaques.json").write_text(json.dumps(s.plaques, ensure_ascii=False, separators=(",", ":")) + "\n")
    drawings = sorted(a.drawings.glob("*.webp")) if a.drawings else []
    for f in [*sorted((HERE / "art").glob("*.webp")), *drawings]:
        shutil.copy(f, a.out / "img" / f.name)
    (a.out / "site.json").write_text("[" + json.dumps(dict(cats=CATS, photos=lead_photos, drawings=[f.stem for f in drawings]), ensure_ascii=False) + "]\n")
    page = (HERE / "index.html").read_text()
    for part in ("voyage.css", "voyage.js"):
        page = page.replace(f"/* {part} */", (HERE / part).read_text().rstrip())
    page = page.replace("/* map */", "const MAP=" + (HERE / "map/pieces.json").read_text().strip() + ";\nconst LOGOS=" + json.dumps([x[3] for x in logos.LOGOS], ensure_ascii=False)
                        + ";\nconst TALES=" + json.dumps(tales, ensure_ascii=False) + ";")
    logos.sheet(a.out / "img/map-logos.webp")
    for f in ("base", "pieces", "pieces-new"):
        shutil.copy(HERE / f"map/{f}.webp", a.out / "img" / f"map-{f}.webp")
    (a.out / "index.html").write_text(page)
    leaks = [x["id"] for x in arts if re.search(rf"<!--|\b{IDS}\b", x["html"] + x["sources"])]
    print(f"{len(arts)} articles, {len(s.images)} pictures, {len(s.missing)} missing pictures {s.missing[:5]}")
    print(f"articles still showing an internal reference code: {len(leaks)}", leaks[:12])


if __name__ == "__main__":
    main()
