"""Build the static pages from content.json using the Python standard library."""
from html import escape
import json
from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree as ET
from layout import BASE, ORIGIN, canonical, head, illustration
from notes.notebook import build_notes, read_pages

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
pages = data["pages"]
notes = read_pages()
name = data["name"]
# Only reviewed assets can reach the Pages artifact.
STATIC = (
    "style.css", "harry-nguyen-cv.pdf",
    "assets/Caladea-Regular.woff2", "assets/Caladea-Bold.woff2", "assets/OFL.txt",
    "assets/about.svg", "assets/interests.svg", "assets/other.svg", "assets/geometry.svg",
    "assets/grain.svg", "assets/favicon.svg", "assets/share.jpg",
    "assets/scholar.webp", "assets/scholar-192.webp", "assets/scholar-360.webp",
    "assets/crane.webp", "assets/crane-216.webp", "assets/ferris.webp", "assets/ferris-216.webp",
    "notebook/chip.svg", "notebook/clock.svg", "notebook/fork.svg",
    "notebook/tropical-handoff.webp", "notebook/notes.css", "notebook/notes.js",
)
SLUGS = ("index", *pages, *notes)
OUTPUT = {*STATIC, "robots.txt", "sitemap.xml", "404.html", *(s + ".html" for s in SLUGS)}


def portrait(homepage=False):
    loading = 'fetchpriority="high"' if homepage else 'loading="lazy"'
    return ('<img class="portrait" src="assets/scholar.webp" width="480" height="1440" '
            'srcset="assets/scholar-192.webp 192w, assets/scholar-360.webp 360w, assets/scholar.webp 480w" '
            f'sizes="(max-width: 32.25rem) 86px, 192px" {loading} alt="">')


def link(url, text, current=False):
    active = ' aria-current="page"' if current else ""
    return f'<a href="{escape(url)}"{active}>{escape(text)}</a>'


def page_link(slug, label=None, current=False):
    return link(f"{slug}.html", label or pages[slug]["label"], current)


def write_page(slug, title, description, body):
    kind = "home" if slug == "index" else "detail"
    html = f"""<!doctype html>
<html lang="en">
<head>
  {head(slug, title, description)}
</head>
<body class="{kind}">
  <div class="sheet">
    {body}
  </div>
</body>
</html>
"""
    (SITE / f"{slug}.html").write_text(html, encoding="utf-8")


def home():
    contacts = [
        f'<a href="{escape(data["cv"])}" download>CV (PDF)</a>',
        link(data["github"], "GitHub"),
        link("mailto:" + data["email"], "Email")
    ]
    summaries = " ".join(
        f'<strong>{link(p["note"] + ".html", p["heading"])}</strong> {escape(p["summary"])}'
        for p in pages["projects"]["sections"] if "summary" in p
    )
    example = f'<span class="aside">{escape(data["example"])}</span>'
    aside = f'<span class="aside">{escape(data["aside"])}</span>'
    panels = [
        ("About", "crane.webp", f"Hi! I’m <strong>{escape(name)}</strong>. {escape(data['bio'])}", contacts),
        ("Interests", "geometry.svg", f"{escape(data['interests'])} {example}",
         [page_link("experience"), page_link("publications"),
          page_link("questions", pages["questions"]["title"])]),
        ("Other", "ferris.webp", f"{summaries} {aside}",
         [page_link(key, pages[key]["title"]) for key in ("projects", "personal")])
    ]
    sections = []
    for title, art, copy, links in panels:
        key = title.lower()
        sections.append(f"""<section class="panel {key}" aria-labelledby="{key}">
        <h2 id="{key}"><span>{title}</span></h2>
        <p>{copy}</p>
        <div class="links">{' '.join(links)}</div>
      </section>
      {illustration(art, f"sketch {key}-sketch")}""")
    panels_html = "\n      ".join(sections)
    return f"""<main>
      {portrait(homepage=True)}
      <h1 class="hidden">{escape(name)}’s homepage</h1>
      {panels_html}
    </main>"""


def entry(item):
    title = link(item["url"], item["title"]) if "url" in item else escape(item["title"])
    parts = [f"<h3>{title}</h3>"]
    if "authors" in item:
        parts.append(f'<p class="authors">{escape(item["authors"])}</p>')
    if "date" in item:
        parts.append(f'<p class="meta">{escape(item["date"])}</p>')
    if "text" in item:
        parts.append(f'<p>{escape(item["text"])}</p>')
    return '<div class="entry">' + "".join(parts) + "</div>"


def section(group):
    heading = escape(group["heading"])
    if "note" in group:
        heading = link(group["note"] + ".html", group["heading"])
    parts = [f'<h2>{heading}</h2>']
    if "note" in group:
        note = notes[group["note"]]
        parts.insert(0, illustration(note["art"], "thumbnail", lazy=True))
        parts.append(f'<p class="meta">{escape(note["status"])}</p>')
        parts.append(f'<p>{escape(note["question"])}</p>')
    if "status" in group:
        parts.append(f'<p class="meta">{escape(group["status"])}</p>')
    for key in ("text", "more"):
        if key in group:
            parts.append(f'<p>{escape(group[key])}</p>')
    slug = group.get("note") or group.get("example")
    if slug:
        caption = notes[slug]["figures"][0]["label"]
        parts.append(link(slug + ".html#example", "A small example · " + caption))
    parts.extend(entry(item) for item in group.get("items", []))
    return "<section>" + "".join(parts) + "</section>"


def detail(slug, page):
    navigation = [link("index.html", "Home")]
    navigation.extend(page_link(key, current=key == slug) for key in pages)
    sections = "\n        ".join(section(group) for group in page["sections"])
    return f"""{portrait()}
    <div class="paper">
      <a href="#content" class="skip">Skip to content</a>
      <header>
        {link("index.html", data['name'])}
        <nav aria-label="Main">{' '.join(navigation)}</nav>
      </header>
      <main id="content">
        <h1>{escape(page['title'])}</h1>
        {sections}
      </main>
      <footer>{link("index.html", "Back home")} {link("mailto:" + data['email'], data['email'])}</footer>
    </div>"""


def discovery():
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for slug in SLUGS:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = canonical(slug)
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(SITE / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (SITE / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")


def build():
    for folder in (ROOT / "static", ROOT / "notes", SITE):
        if folder.is_symlink() or any(p.is_symlink() for p in folder.rglob("*")):
            raise ValueError(f"Unexpected symlink under {folder}")
    extra = {p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file()} - OUTPUT
    if extra:
        raise ValueError(f"Move unexpected files out of site/ before building: {sorted(extra)}")
    for path in STATIC:
        target = SITE / path
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / "static" / path, target)
    build_notes(SITE, notes)
    write_page("index", f"{name} · Case Western Reserve University", data["bio"], home())
    for slug, page in pages.items():
        write_page(slug, f"{page['title']} · {name}", page["description"], detail(slug, page))
    root = escape(ORIGIN.path)
    write_page("404", f"Page not found · {name}", "This page could not be found.",
               f'''<div class="paper not-found">
      <header><a href="{root}">{escape(name)}</a></header>
      <main><h1>404 · Page not found</h1>
        <p>This page may have moved. Try the <a href="{root}projects.html">project index</a>
        or <a href="{root}">return home</a>.</p>
      </main>
    </div>''')
    discovery()


if __name__ == "__main__":
    build()
