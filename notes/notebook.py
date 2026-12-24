"""Build self-contained research notes for the homepage."""
from html import escape as e
from pathlib import Path
import tomllib

from layout import head, illustration

HERE = Path(__file__).resolve().parent
ORDER = ("uncrumple", "loom", "forecasting", "pharm-jepa", "tropical")


def read_pages():
    return {slug: tomllib.loads((HERE / "pages" / (slug + ".toml")).read_text("utf8"))
            for slug in ORDER}


def figure(spec, number):
    """The examples are trusted local markup, complete even without scripting."""
    key = spec["id"]
    drawing = (HERE / "examples" / (key + ".html")).read_text("utf8")
    if "[[two-wings]]" in drawing:
        original = (HERE / "figures/two-wings.svg").read_text("utf8")
        drawing = drawing.replace("[[two-wings]]", original)
    intro = f'<p>{e(spec["intro"])}</p>' if "intro" in spec else ""
    return f'''{intro}
    <figure data-example="{key}" aria-labelledby="label-{key}">
      <h3 id="label-{key}"><span>Fig. {number}</span> {e(spec["label"])}</h3>
      <p class="kind">{e(spec["kind"])}</p>
      {drawing}
      <figcaption>{e(spec["caption"])}</figcaption>
    </figure>'''


def math_note(p):
    body = f'<p>{e(p["method"])}</p>'
    if "equation" in p:
        body += f'<p class="equation">{e(p["equation"])}</p><p>{e(p["explanation"])}</p>'
    return body


def section(number, anchor, label, body):
    return f'''<section id="{anchor}" aria-labelledby="p{number}">
      <h2 id="p{number}"><span aria-hidden="true">0{number}</span> {label}</h2>
      {body}
    </section>'''


def link(url, label):
    return f'<a href="{e(url)}">{e(label)}</a>'


def page(slug, pages, index):
    p = pages[slug]
    title = e(p["title"])
    examples = "".join(figure(item, i) for i, item in enumerate(p["figures"], 1))
    refs = "".join(f"<li>{link(url, label)}</li>" for label, url in p["links"])
    sections = [
        ("question", "The question", f'<p class="question">{e(p["question"])}</p>'),
        ("why", "Why it matters", f'<p>{e(p["why"])}</p>'),
        ("example", "A small example", f'<p>{e(p["example"])}</p>{examples}'),
        ("method", "A closer look", math_note(p)),
        ("findings", "What we learned", f'<p>{e(p["finding"])}</p><aside><strong>Limits &amp; open questions</strong><p>{e(p["limit"])}</p></aside>'),
        ("reading", "Further reading", f'<p>{e(p["reading"])}</p><ul>{refs}</ul>')
    ]
    body = "\n    ".join(section(i, *s) for i, s in enumerate(sections, 1))
    number = ORDER.index(slug)
    adjacent = []
    for j, arrow in [(-1, "← "), (1, " →")]:
        key = ORDER[(number + j) % len(ORDER)]
        name = pages[key].get("short", pages[key]["title"])
        adjacent.append(link(key + ".html", arrow + name if j < 0 else name + arrow))
    return f'''<!doctype html>
<html lang="en">
<head>
  {head(slug, p["title"] + " · Harry Nguyen", p["question"], article=True)}
  <script defer src="notebook/notes.js"></script>
</head>
<body>
  <a href="#main" class="skip">Skip to content</a>
  <header>
    <nav aria-label="Notebook">{link("index.html", "Harry Nguyen")} {link(index, "Projects")} {link("#example", "A small example ↓")}</nav>
    <div class="mast">
      <div><p class="folio">Research notebook &nbsp; / &nbsp; {number+1:02d}</p>
        <h1>{title}</h1><p>{e(p["category"])}</p><p class="status">{e(p["status"])}</p>
      </div>
      {illustration(p["art"])}
    </div>
  </header>
  <main id="main">
    {body}
  </main>
  <footer><nav aria-label="More research notes">{adjacent[0]} <a href="#main">Top</a> {adjacent[1]}</nav></footer>
</body>
</html>
'''


def build_notes(out, pages, index="projects.html"):
    for slug in pages:
        (out / (slug + ".html")).write_text(page(slug, pages, index), encoding="utf8")
