#!/usr/bin/env python3
"""Build index.html from site.json.

Usage:  python3 build.py

All content (bio, papers, abstracts, links) lives in site.json.
The look lives in assets/style.css. This script only joins the two.
"""
import datetime
import hashlib
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
esc = html.escape


def versioned(path):
    """Return path?v=<hash of the file>, so browsers refetch a file when it changes."""
    digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]
    return f"{path}?v={digest}"


def join_names(parts):
    if len(parts) <= 1:
        return "".join(parts)
    if len(parts) == 2:
        return " and ".join(parts)
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def is_external(href):
    return href.startswith("http://") or href.startswith("https://")


def link(href, label, title=None):
    attrs = f' href="{esc(href, quote=True)}"'
    if title:
        attrs += f' title="{esc(title, quote=True)}"'
    if is_external(href):
        attrs += ' target="_blank" rel="noopener"'
    return f"<a{attrs}>{label}</a>"


def render_paper(paper, people):
    pid = paper["id"]
    out = [f'<article class="paper" id="{esc(pid, quote=True)}">']

    resources = []
    pdf = paper.get("pdf")
    title = esc(paper["title"])
    if pdf:
        title_html = link(pdf, title).replace("<a ", '<a class="paper-title-text" ', 1)
        resources.append(link(pdf, "PDF"))
    else:
        title_html = f'<span class="paper-title-text">{title}</span>'
    if paper.get("abstract"):
        resources.append(
            f'<button type="button" class="abstract-toggle" aria-expanded="false" '
            f'aria-controls="abstract-{esc(pid, quote=True)}">Abstract</button>'
        )
    for extra in paper.get("extra", []):
        resources.append(link(extra["href"], esc(extra["label"]), extra.get("title")))

    out.append('  <h3 class="paper-title">')
    out.append(f"    {title_html}")
    if resources:
        out.append('    <span class="paper-resources">')
        for res in resources:
            out.append(f'      <span class="paper-resource">{res}</span>')
        out.append("    </span>")
    out.append("  </h3>")

    coauthors = paper.get("coauthors", [])
    if coauthors:
        names = [link(people[n], esc(n)) if n in people else esc(n) for n in coauthors]
        out.append(f'  <p class="paper-authors">with {join_names(names)}</p>')

    bits = []
    if paper.get("status"):
        bits.append(f"<em>{esc(paper['status'])}</em>")
    if paper.get("venue"):
        bits.append(f"<strong>{esc(paper['venue'])}</strong>")
    if paper.get("venue_detail"):
        bits.append(esc(paper["venue_detail"]))
    line = ", ".join(bits)
    if paper.get("status_note"):
        line += f" <em>({esc(paper['status_note'])})</em>"
    if line:
        out.append(f'  <p class="paper-status">{line}</p>')

    if paper.get("abstract"):
        out.append(
            f'  <p class="paper-abstract" id="abstract-{esc(pid, quote=True)}" hidden>'
            f"{esc(paper['abstract'])}</p>"
        )
    out.append("</article>")
    return "\n".join(out)


def build():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    name = esc(site["name"])
    desc = esc(site["description"], quote=True)
    today = datetime.date.today()
    canonical = ""
    if site.get("url"):
        url = esc(site["url"], quote=True)
        canonical = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'

    photo = site.get("photo")
    photo_html = ""
    profile_class = "profile no-photo"
    if photo and (ROOT / photo["src"]).exists():
        profile_class = "profile"
        srcset = ""
        if photo.get("src2x") and (ROOT / photo["src2x"]).exists():
            srcset = f' srcset="{esc(photo["src"], quote=True)} 1x, {esc(photo["src2x"], quote=True)} 2x"'
        photo_html = (
            '  <div class="profile-photo">\n'
            f'    <img src="{esc(photo["src"], quote=True)}"{srcset} width="280" height="350" '
            f'alt="{esc(photo["alt"], quote=True)}">\n'
            "  </div>\n"
        )

    intro = "\n".join(f"    <p>{p}</p>" for p in site["intro"])
    cv = ""
    if site.get("cv"):
        cv = f'    <p>You can find my CV {link(site["cv"], "<strong>here</strong>")}.</p>\n'
    emails = " | ".join(f'<a href="mailto:{esc(e, quote=True)}">{esc(e)}</a>' for e in site.get("emails", []))
    links = " | ".join(link(l["href"], esc(l["label"])) for l in site.get("links", []))
    contact = ""
    if emails:
        contact += f"      <p><strong>Contact:</strong> {emails}</p>\n"
    if links:
        contact += f"      <p><strong>Links:</strong> {links}</p>\n"

    sections = []
    for section in site["sections"]:
        sid = section["title"].lower().replace(" ", "-")
        papers = "\n".join(render_paper(p, site.get("people", {})) for p in section["papers"])
        sections.append(f'<section id="{esc(sid, quote=True)}">\n<h2>{esc(section["title"])}</h2>\n{papers}\n</section>')

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<meta name="description" content="{desc}">
<meta name="author" content="{name}">
<meta property="og:type" content="website">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}">
{canonical}<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/source-sans-3-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{versioned("assets/style.css")}">
<noscript><style>.paper-abstract[hidden]{{display:block}}.abstract-toggle{{display:none}}</style></noscript>
</head>
<body>
<a class="skip-link" href="#publications">Skip to research</a>
<main>
<section class="{profile_class}" id="about">
{photo_html}  <div class="profile-copy">
    <h1>{name}</h1>
{intro}
{cv}    <div class="profile-contact">
{contact}    </div>
  </div>
</section>

{chr(10).join(sections)}
</main>
<footer>
  <span>&copy; {today.year} {name}</span>
  <span>Last updated {today.strftime("%B %Y")}</span>
</footer>
<script src="{versioned("assets/site.js")}" defer></script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print("wrote index.html")


if __name__ == "__main__":
    build()
