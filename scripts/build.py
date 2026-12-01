#!/usr/bin/env python3
"""Build static index.html from JSON files in data/."""

from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TEMPLATE_PATH = ROOT / "templates" / "index.template.html"
OUTPUT_PATH = ROOT / "index.html"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def load_json(filename: str):
    with (DATA_DIR / filename).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def render_bio(paragraphs: list[str]) -> str:
    return "\n            ".join(f"<p>{esc(p)}</p>" for p in paragraphs)


def render_hero_links(profile: dict) -> str:
    items = []
    for link in profile.get("links", []):
        label = esc(link["label"])
        url = esc(link["url"])
        attrs = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
        items.append(f'<a class="link-pill" href="{url}"{attrs}>{label}</a>')
    cv_url = profile.get("cvUrl", "").strip()
    if cv_url:
        items.append(
            f'<a class="link-pill" href="{esc(cv_url)}" target="_blank" rel="noopener noreferrer">CV</a>'
        )
    return "\n            ".join(items)


def render_avatar(profile: dict) -> str:
    avatar = profile.get("avatar", "").strip()
    if not avatar:
        return ""
    name = esc(profile["name"])
    return (
        '<div class="hero-avatar">\n'
        f'          <img src="{esc(avatar)}" alt="Portrait of {name}" />\n'
        "        </div>"
    )


def render_interests(interests: list[dict]) -> str:
    blocks = []
    for item in interests:
        blocks.append(
            "<div class=\"interest-item\">\n"
            f'            <h3 class="interest-title">{esc(item["title"])}</h3>\n'
            f'            <p class="interest-desc">{esc(item["description"])}</p>\n'
            "          </div>"
        )
    return "\n          ".join(blocks)


def render_authors(authors: list[str], self_name: str) -> str:
    rendered = []
    for author in authors:
        if author.strip() == self_name.strip():
            rendered.append(f'<span class="author-self">{esc(author)}</span>')
        else:
            rendered.append(esc(author))
    return ", ".join(rendered)


def render_publications(publications: list[dict], self_name: str) -> str:
    blocks = []
    for pub in publications:
        pub_id = esc(pub["id"])
        figure = pub.get("figure", "").strip()
        figure_html = ""
        if figure:
            fig_alt = esc(pub.get("figureAlt") or pub["title"])
            figure_html = (
                '<div class="pub-figure">\n'
                f'              <img src="{esc(figure)}" alt="{fig_alt}" loading="lazy" />\n'
                "            </div>\n            "
            )

        highlights = pub.get("highlights", [])
        highlights_html = ""
        if highlights:
            lis = "\n                ".join(f"<li>{esc(h)}</li>" for h in highlights)
            highlights_html = (
                '<ul class="pub-highlights">\n'
                f"                {lis}\n"
                "              </ul>"
            )

        links_map = pub.get("links", {})
        link_buttons = []
        for key, label in [("arxiv", "arXiv"), ("pdf", "PDF"), ("code", "Code"), ("project", "Project")]:
            url = (links_map.get(key) or "").strip()
            if url:
                link_buttons.append(
                    f'<a class="pub-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label}</a>'
                )
        actions_html = "\n                ".join(link_buttons)

        abstract = (pub.get("abstract") or "").strip()
        abstract_html = ""
        if abstract:
            abstract_html = (
                '<details class="pub-toggle">\n'
                "                <summary>Abstract</summary>\n"
                f'                <div class="pub-abstract-box">{esc(abstract)}</div>\n'
                "              </details>"
            )

        bibtex = (pub.get("bibtex") or "").strip()
        bibtex_html = ""
        if bibtex:
            bibtex_html = (
                '<details class="pub-toggle">\n'
                "                <summary>BibTeX</summary>\n"
                '                <div class="pub-bibtex-wrap">\n'
                f'                  <pre id="bib-{pub_id}" class="pub-bibtex">{esc(bibtex)}</pre>\n'
                f'                  <button class="copy-btn" type="button" data-copy-target="bib-{pub_id}">Copy BibTeX</button>\n'
                "                </div>\n"
                "              </details>"
            )

        details_group = ""
        if abstract_html or bibtex_html:
            details_group = (
                '<div class="pub-details-group">\n'
                f"              {abstract_html}\n"
                f"              {bibtex_html}\n"
                "            </div>"
            )

        blocks.append(
            f'<article class="pub-item" id="{pub_id}">\n'
            f"            {figure_html}"
            '<div class="pub-body">\n'
            '              <div class="pub-header-meta">\n'
            f'                <span class="pub-badge">{esc(pub.get("venue", "Preprint"))}</span>\n'
            f'                <span class="pub-date">{esc(pub.get("date", pub.get("year", "")))}</span>\n'
            "              </div>\n"
            f'              <h3 class="pub-title">{esc(pub["title"])}</h3>\n'
            f'              <p class="pub-authors">{render_authors(pub.get("authors", []), self_name)}</p>\n'
            f'              <p class="pub-summary">{esc(pub.get("summary", ""))}</p>\n'
            f"              {highlights_html}\n"
            '              <div class="pub-actions">\n'
            f"                {actions_html}\n"
            "              </div>\n"
            f"              {details_group}\n"
            "            </div>\n"
            "          </article>"
        )
    return "\n          ".join(blocks)


def render_projects(projects: list[dict]) -> str:
    blocks = []
    for proj in projects:
        tags_html = "\n              ".join(
            f'<span class="project-tag">{esc(t)}</span>' for t in proj.get("tags", [])
        )
        links_html = "\n              ".join(
            f'<a href="{esc(l["url"])}" target="_blank" rel="noopener noreferrer">{esc(l["label"])} &rarr;</a>'
            for l in proj.get("links", [])
            if (l.get("url") or "").strip()
        )
        blocks.append(
            '<article class="project-card">\n'
            "            <div>\n"
            f'              <div class="project-status">{esc(proj.get("status", ""))}</div>\n'
            f'              <h3 class="project-title">{esc(proj["title"])}</h3>\n'
            f'              <p class="project-desc">{esc(proj["description"])}</p>\n'
            "            </div>\n"
            "            <div>\n"
            '              <div class="project-tags">\n'
            f"                {tags_html}\n"
            "              </div>\n"
            '              <div class="project-links">\n'
            f"                {links_html}\n"
            "              </div>\n"
            "            </div>\n"
            "          </article>"
        )
    return "\n          ".join(blocks)


def render_contact(profile: dict) -> str:
    items = [
        (
            "Email",
            f'<a href="mailto:{esc(profile["email"])}">{esc(profile["email"])}</a>'
            f'<button class="inline-copy-btn" type="button" data-copy-text="{esc(profile["email"])}">Copy</button>',
        ),
        (
            "Affiliation",
            f'{esc(profile["department"])}, {esc(profile["institution"])}',
        ),
        (
            "Location",
            esc(profile.get("location", "")),
        ),
    ]
    for link in profile.get("links", []):
        if link["label"].lower() != "email":
            text = esc(link.get("text") or link["url"])
            items.append(
                (
                    esc(link["label"]),
                    f'<a href="{esc(link["url"])}" target="_blank" rel="noopener noreferrer">{text}</a>',
                )
            )
    return "\n          ".join(
        f'<li class="contact-item"><span class="contact-label">{label}</span>{value}</li>'
        for label, value in items
        if value
    )


def build() -> None:
    profile = load_json("profile.json")
    publications = load_json("publications.json")
    projects = load_json("projects.json")
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    advisor = profile.get("advisor", {})
    advisor_name = advisor.get("name", "").strip()
    advisor_url = advisor.get("url", "").strip()
    if advisor_url:
        advisor_html = f'Advisor: <a href="{esc(advisor_url)}" target="_blank" rel="noopener noreferrer">{esc(advisor_name)}</a>'
    elif advisor_name:
        advisor_html = f"Advisor: {esc(advisor_name)}"
    else:
        advisor_html = ""

    native = profile.get("nativeName", "").strip()
    native_span = f" ({esc(native)})" if native else ""

    replacements = {
        "{{SITE_TITLE}}": f'{esc(profile["name"])} — {esc(profile["institution"])}',
        "{{META_DESCRIPTION}}": esc(
            f'{profile["name"]}, {profile["role"]} at {profile["department"]}, {profile["institution"]}. {profile["headline"]}'
        ),
        "{{BRAND_NAME}}": esc(profile["name"]),
        "{{NAME}}": esc(profile["name"]),
        "{{NATIVE_NAME}}": native_span,
        "{{ROLE_AFFILIATION}}": esc(
            f'{profile["role"]} · {profile["department"]}, {profile["institution"]}'
        ),
        "{{ADVISOR_LINE}}": advisor_html,
        "{{HEADLINE}}": esc(profile["headline"]),
        "{{BIO_PARAGRAPHS}}": render_bio(profile.get("bio", [])),
        "{{HERO_LINKS}}": render_hero_links(profile),
        "{{AVATAR_BLOCK}}": render_avatar(profile),
        "{{RESEARCH_INTERESTS}}": render_interests(profile.get("researchInterests", [])),
        "{{PUBLICATIONS_LIST}}": render_publications(publications, profile["name"]),
        "{{PROJECTS_LIST}}": render_projects(projects),
        "{{CONTACT_LIST}}": render_contact(profile),
        "{{CURRENT_YEAR}}": str(datetime.now().year),
        "{{FOOTER_NOTE}}": esc(profile.get("footerNote", "")),
    }

    output = template
    for key, value in replacements.items():
        output = output.replace(key, value)

    OUTPUT_PATH.write_text(output, encoding="utf-8")
    print(f"Built {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
