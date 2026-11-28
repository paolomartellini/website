# paolomartellini.com

Personal website of Paolo Martellini. A plain static site served by GitHub Pages:
no framework, no build service.

## Layout

| Path | What it is |
| --- | --- |
| `site.json` | All content: bio, links, papers, abstracts |
| `build.py` | Turns `site.json` into `index.html` (Python 3, no dependencies) |
| `index.html` | The generated page. Do not edit by hand |
| `assets/style.css` | The look |
| `assets/site.js` | The click-to-show abstracts |
| `assets/img/` | Portrait |
| `assets/fonts/` | Source Sans 3 (SIL Open Font License, see `assets/fonts/LICENSE`) |
| `papers/` | Paper PDFs, served at `/papers/<name>.pdf` |

## Common changes

**Update a paper's PDF.** Replace the file in `papers/` under the same name. The
link stays the same, so nothing else changes.

**Add a paper.** Put the PDF in `papers/`, add an entry to the right section of
`site.json`, then run `python3 build.py`.

**Change text.** Edit `site.json`, then run `python3 build.py`.

Commit and push to `main`, then publish with `git push origin main:gh-pages`.
GitHub Pages serves the `gh-pages` branch and updates within a minute or two.

## Paper file names

File names in `papers/` are meant to be permanent, so they do not carry a year.
Each paper's `source_file` in `site.json` records the name of the file it was
copied from.
