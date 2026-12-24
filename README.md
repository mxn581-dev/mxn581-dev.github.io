# Harry Nguyen’s homepage

The site uses Python 3.11 or newer, its standard library, local fonts and plain JavaScript. Build and check from this directory.

```sh
python3 build.py
python3 check.py
python3 -m http.server --bind 127.0.0.1 --directory site 8026
```

Open [the local preview](http://127.0.0.1:8026/). The ordinary pages also work directly from `site/index.html`. The custom 404 uses paths from the web root so it can handle nested missing URLs on Pages.

## Editing

- Edit `content.json` for the homepage and academic pages. Projects with a `summary` appear on the homepage. Include a short description for each new page.
- Edit the five notebook entries in `notes/pages/`, the six example templates in `notes/examples/` and the inline drawing in `notes/figures/`. The examples use fictional or simulated inputs. Keep the captions and drawings readable with scripting disabled.
- `build.py`, `layout.py` and `notes/notebook.py` generate the HTML. The shared page head includes canonical links, Open Graph metadata and a local sharing image. Change styles in `static/style.css` and `static/notebook/notes.css`. The interactive controls live in `static/notebook/notes.js`.
- Replace `static/harry-nguyen-cv.pdf` only with a reviewed public CV. Check its visible text, metadata, embedded links and attachments before committing.
- Register new public assets in `STATIC` in `build.py`. All tracked sources and their Git history will also be visible in a public repository. Keep private material outside this folder.

The build regenerates `site/` and rejects unexpected output files and symlinks. The checker covers local paths, fragments, responsive image candidates, CSS references, font signatures, the PDF, metadata, the sitemap and the notebook structure. It runs offline. Check third-party links separately and try all six examples on a phone and desktop after interactive changes.

## GitHub Pages

The default URL is `https://mxn581-dev.github.io/`. After publication is approved, use the repository `mxn581-dev/mxn581-dev.github.io` and select **Settings → Pages → Build and deployment → Source → GitHub Actions**. Check any existing repository, its history and its Pages settings before uploading. Avoid overwriting existing content.

The [Pages workflow](.github/workflows/pages.yml) uses GitHub’s [custom workflow for Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). A push to `main` builds and checks the site before uploading only `site/`. A separate job deploys through the `github-pages` environment. Manual runs are limited to `main`. No personal access token is needed in the source.

The workflow supplies the Pages URL automatically. To test a different base locally, set `SITE_URL` to the full HTTPS root, including any project path, for both commands. Run both again without the override to restore the default. For project sites, the domain owner controls the root robots.txt.

After deployment, test a nested missing address, the CV link, the five research notes, all controls, and the social preview image at the published URL.

## Art and fonts

The reader, paper crane and Ferris illustrations were generated for this site. The site owner confirmed permission to publish the artwork, original diagrams, lettering, texture and simulated Tropical capture. The social preview uses the crane. The favicon uses a custom H. [Ferris the Rustacean](https://rustacean.net/) is the unofficial Rust mascot, with a public-domain dedication by Karen Rustad Tölva.

The two Caladea faces are WOFF2 conversions of the fonts-crosextra-caladea package. The [SIL Open Font License](static/assets/OFL.txt) travels with the fonts. The smaller WebP variants are prebuilt so deployment needs no image or font tooling.
