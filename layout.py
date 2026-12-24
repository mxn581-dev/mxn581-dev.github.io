"""Shared page metadata and illustrations for the homepage and notebook."""
from html import escape
from os import environ
from urllib.parse import urlsplit

BASE = (environ.get("SITE_URL") or "https://mxn581-dev.github.io").rstrip("/") + "/"
ORIGIN = urlsplit(BASE)
if ORIGIN.scheme != "https" or not ORIGIN.hostname or ORIGIN.username is not None or ORIGIN.query or ORIGIN.fragment:
    raise ValueError("SITE_URL must be an HTTPS site root")


def canonical(slug):
    return BASE if slug == "index" else BASE + slug + ".html"


def head(slug, title, description, article=False):
    title, description = escape(title), escape(description)
    # Pages serves 404.html at the requested URL, possibly several levels deep.
    root = escape(ORIGIN.path) if slug == "404" else ""
    css = "notebook/notes.css" if article else "style.css"
    if slug == "404":
        location = '<meta name="robots" content="noindex">'
    else:
        address = escape(canonical(slug))
        location = (f'<link rel="canonical" href="{address}">\n'
                    f'  <meta property="og:url" content="{address}">')
    return f'''<meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="author" content="Harry Nguyen">
  <meta name="theme-color" content="#f8f6eb">
  {location}
  <meta property="og:site_name" content="Harry Nguyen">
  <meta property="og:type" content="{"article" if article else "website"}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{escape(BASE)}assets/share.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Harry Nguyen’s research notebook and projects, with a red paper crane">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/svg+xml" href="{root}assets/favicon.svg">
  <link rel="preload" as="font" type="font/woff2" crossorigin href="{root}assets/Caladea-Regular.woff2">
  <link rel="stylesheet" href="{root}{css}">'''


def illustration(filename, classes="", lazy=False):
    dims = {"chip.svg": (158, 124), "clock.svg": (154, 124), "fork.svg": (154, 124),
            "geometry.svg": (174, 154), "crane.webp": (450, 300), "ferris.webp": (450, 300)}
    width, height = dims[filename]
    folder = "notebook" if filename in ("chip.svg", "clock.svg", "fork.svg") else "assets"
    attrs = f'class="{classes}" ' if classes else ""
    if lazy:
        attrs += 'loading="lazy" '
    if filename.endswith(".webp"):
        attrs += f'srcset="assets/{filename[:-5]}-216.webp 1x, assets/{filename} 2x" '
    return (f'<img {attrs}src="{folder}/{filename}" width="{width}" height="{height}" '
            'decoding="async" alt="">')
