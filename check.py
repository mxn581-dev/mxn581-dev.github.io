"""Check the Pages artifact locally, including paths under a project prefix."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from build import OUTPUT, ROOT, SLUGS, data
from layout import BASE, canonical

site = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site").resolve()
if not __debug__:
    raise RuntimeError("Run check.py without Python optimization flags")


class Inspect(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.downloads = []
        self.tags = []
        self.meta = {}
        self.links = {}
        self.path = path
        self.feed(path.read_text(encoding="utf8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, attrs["id"])
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                self.refs.append(attrs[key])
        if "srcset" in attrs:
            self.refs.extend(item.split()[0] for item in attrs["srcset"].split(","))
        if tag == "a" and "download" in attrs:
            self.downloads.append(attrs["href"])
        if tag == "link":
            self.links[attrs["rel"]] = attrs["href"]
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta[key] = attrs["content"]
            if key in ("og:image", "og:url"):
                self.refs.append(attrs["content"])
        if tag == "img":
            assert {"alt", "width", "height"} <= attrs.keys(), self.path
        if tag == "input":
            assert attrs.get("type") == "range" and attrs.get("name"), self.path


actual = set()
for path in site.rglob("*"):
    assert not path.is_symlink(), path
    if path.is_file():
        assert path.stat().st_size and path.stat().st_nlink == 1, path
        actual.add(path.relative_to(site).as_posix())
assert actual == OUTPUT, actual ^ OUTPUT
pages = {p.name: Inspect(p) for p in site.glob("*.html")}
external = set()
targets = set()


def check_ref(source, ref):
    assert ref and not ref.startswith("//"), (source, ref)
    if ref.startswith("mailto:"):
        assert ref == "mailto:" + data["email"], ref
        return 0
    # The same 404 document must work at arbitrarily deep missing paths.
    base = "missing/sub/path/" if source == "404.html" else source
    target = urlsplit(urljoin(BASE + base, ref))
    assert target.scheme == "https" and target.netloc, (source, ref)
    origin = urlsplit(BASE)
    if target.netloc != origin.netloc:
        external.add(ref)
        return 0
    assert target.path.startswith(origin.path), (source, ref)
    name = unquote(target.path[len(origin.path):]) or "index.html"
    assert name in actual, (source, ref, name)
    if target.fragment:
        assert unquote(target.fragment) in pages[name].ids, (source, ref)
    targets.add(name)
    return 1


count = 0
for path, page in pages.items():
    assert page.tags.count("h1") == page.tags[:page.tags.index("body")].count("title") == 1, path
    assert {"icon", "stylesheet", "preload"} <= page.links.keys(), path
    assert page.meta["og:description"] == page.meta["description"] != "", path
    assert page.meta["og:title"] and page.meta["og:type"], path
    assert page.meta["og:image"] == BASE + "assets/share.jpg", path
    if path == "404.html":
        assert page.meta["robots"] == "noindex" and "canonical" not in page.links
    else:
        assert page.links["canonical"] == page.meta["og:url"] == canonical(Path(path).stem)
    count += sum(check_ref(path, ref) for ref in page.refs)
    if "notebook/notes.js" in page.refs:
        assert {"question", "why", "example", "method", "findings", "reading"} <= page.ids, path
        assert page.tags.count("figure") == page.tags.count("figcaption") > 0
        assert page.tags.count("h2") == 6

for css in site.rglob("*.css"):
    for ref in re.findall(r'url\(["\']?([^\)"\']+)', css.read_text()):
        count += check_ref(css.relative_to(site).as_posix(), ref)
for svg in site.rglob("*.svg"):
    ElementTree.parse(svg)
for font in site.rglob("*.woff2"):
    assert font.read_bytes().startswith(b"wOF2"), font
cv = (site / data["cv"]).read_bytes()
assert data["cv"] in pages["index.html"].downloads and cv.startswith(b"%PDF-") and cv.rstrip().endswith(b"%%EOF")
assert cv == (ROOT / "static" / data["cv"]).read_bytes()
original = (ROOT / "notes/figures/two-wings.svg").read_text()
assert original in (site / "uncrumple.html").read_text()
sitemap = ElementTree.parse(site / "sitemap.xml")
locations = sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
assert [loc.text for loc in locations] == [canonical(slug) for slug in SLUGS]
assert f"Sitemap: {BASE}sitemap.xml" in (site / "robots.txt").read_text().splitlines()
assert actual - targets == {"404.html", "robots.txt", "sitemap.xml", "assets/OFL.txt"}, actual - targets
print(f"{len(pages)} pages, {count} local references, CV, styles and metadata passed for {BASE}")
print(f"{len(external)} external URLs need separate connectivity checks")
