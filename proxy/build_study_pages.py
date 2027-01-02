#!/usr/bin/env python3
"""Build study_pages.caddy: what the proxy adds to the server HTML of a wiki study page.

  python3 proxy/build_study_pages.py            write proxy/study_pages.caddy
  python3 proxy/build_study_pages.py --check    exit 1 if that file is out of date

Wiki.js sends these pages with no <h1>, no canonical <link>, no structured data and
no byline or dates in the HTML a crawler reads without running JavaScript. For each
page in study_pages.json this writes one Caddy `handle` block that adds them.
The page facts (title, description, dates) are copied from Wiki.js into
study_pages.json; scripts/check_live.py fails when they no longer match the wiki.
Standard library only.
"""
from __future__ import annotations

import html
import json
import sys
from datetime import date
from pathlib import Path

PROXY = Path(__file__).resolve().parent
OUT = PROXY / "study_pages.caddy"
SITE = "https://biohackerwiki.com"
ORG = f"{SITE}/#organization"

# What each block looks for in the Wiki.js HTML. scripts/check_live.py fails when a
# page no longer gets an addition because Wiki.js stopped sending one of these.
HEAD_START, HEAD_END = "<head>", "</head>"
OG_IMAGE = '<meta property="og:image">'
CONTENT_START = '<template slot="contents"><div>'
# The <page> tag up to the article: $2 is the title, $3 the day of the last edit.
# Both are read from the response, so a wiki edit shows up without a change here.
PAGE_TAG = (r'(<page [^>]* title="([^"]*)"[^>]* updated-at="(\d{4}-\d\d-\d\d)T[^>]*>'
            + CONTENT_START + ")")

# The injected <h1> is the page title, so the copy Wiki.js draws in its own
# header (a <div>, never a heading) is hidden for everyone, but only on a page
# that has the <h1>: if Wiki.js changes its markup and the <h1> is not added,
# the wiki's own title stays.
STYLE = (
    "<style>"
    "body:has(h1.bw-h1) .page-header-section{display:none!important}"
    ".contents h1.bw-h1{font-size:34px!important;line-height:1.2!important;font-weight:650!important;"
    "letter-spacing:-.022em!important;margin:36px 0 14px!important}"
    "@media (max-width:600px){.contents h1.bw-h1{font-size:28px!important;margin-top:8px!important}}"
    ".contents p.bw-meta{font-size:13.5px;line-height:1.6;color:var(--mute,#9a9a9a)}"
    "</style>"
)


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def head_tags(page: dict) -> str:
    """The <title> and description exactly as Wiki.js sends them. The JSON-LD repeats both,
    so it is attached to this text: after a wiki edit to either, it is left out, not wrong."""
    e = html.escape
    return (f'<title>{e(page["title"])} | Biohacker Wiki</title>'
            f'<meta name="description" content="{e(page["description"])}">')


def invalid_link(page: dict) -> str:
    """Wiki.js marks the Study Browser link as a missing page; the proxy serves it."""
    return f'<a href="/studies/?topic={page["topic"]}" class="is-internal-link is-invalid-page">'


def json_ld(page: dict, cfg: dict, stats: dict) -> dict:
    url = SITE + page["path"]
    section, slug = page["path"].split("/")[1:3]
    listed = stats[page["topic"]]["listed"]
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": ORG,
                "name": "Biohacker Wiki",
                "url": SITE + "/",
                "logo": f"{SITE}/brand/logo.png",
                "description": "An open wiki that grades the human evidence on supplements, nootropics, "
                               "lifestyle protocols and drugs. It has no affiliate links or sponsored content.",
                "publishingPrinciples": f"{SITE}/about/evidence-levels",
                "sameAs": ["https://github.com/shep-analytics/biohackerwiki"],
            },
            {
                "@type": "BreadcrumbList",
                "@id": url + "#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "name": name, "item": item}
                    for i, (name, item) in enumerate((
                        ("Home", SITE + "/"),
                        (cfg["sections"][section], f"{SITE}/{section}"),
                        (page["name"], f"{SITE}/{section}/{slug}"),
                        ("Studies", url),
                    ), 1)
                ],
            },
            {
                "@type": "WebPage",
                "@id": url + "#webpage",
                "url": url,
                "name": page["title"],
                "description": page["description"],
                "inLanguage": "en",
                "datePublished": page["published"],
                "author": {"@id": ORG},
                "publisher": {"@id": ORG},
                "breadcrumb": {"@id": url + "#breadcrumb"},
                "mainEntity": {"@id": url + "#dataset"},
            },
            {
                "@type": "Dataset",
                "@id": url + "#dataset",
                "name": f"{page['name']}: scored PubMed study list",
                "description": f"{listed:,} human studies on {page['name']} from a PubMed search on "
                               f"{long_date(page['searched'])}, each scored 1 to 5 for study design.",
                "url": f"{SITE}/studies/?topic={page['topic']}",
                "isAccessibleForFree": True,
                "creator": {"@id": ORG},
            },
        ],
    }


def structured_data(page: dict, cfg: dict, stats: dict) -> str:
    # "</" cannot appear inside a <script>; JSON allows the escaped form.
    data = json.dumps(json_ld(page, cfg, stats), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'


def byline(page: dict) -> str:
    """The <h1> and the lines under it, as a regexp replacement for PAGE_TAG."""
    searched = page["searched"]
    return (
        # v-pre: Vue draws this text as it is, whatever a title contains.
        '$1<h1 class="bw-h1" v-pre>$2</h1>'
        '<p class="bw-meta" v-pre>Compiled by <a href="/about/how-to-contribute">Biohacker Wiki</a>, an open wiki with '
        'no affiliate links or sponsored content (<a href="/about/disclaimer">disclaimer</a>).<br>'
        f'Evidence last reviewed: <time datetime="{searched}">{searched}</time> (PubMed search) · '
        'Page last updated: <time datetime="$3">$3</time><br>'
        'How studies are graded: <a href="/about/study-scores">Study Scores (1 to 5)</a> and '
        '<a href="/about/evidence-levels">Evidence Levels</a> · '
        '<a href="/about/corrections">Suggest a correction</a></p>'
    )


def replacements(page: dict, cfg: dict, stats: dict) -> list[tuple[str, str, str]]:
    """(kind, search, replacement) for one page; kind is "re" for a regexp, else ""."""
    bad, tags = invalid_link(page), head_tags(page)
    return [
        ("", OG_IMAGE, f'<meta property="og:image" content="{SITE}/brand/og-card.png">'),
        ("", tags, tags + structured_data(page, cfg, stats)),
        # First in <head>: a script the wiki runs further down adds a canonical link
        # of its own unless it finds one.
        ("", HEAD_START, f'{HEAD_START}<link rel="canonical" href="{SITE}{page["path"]}">'),
        ("", HEAD_END, STYLE + HEAD_END),
        ("re", PAGE_TAG, byline(page)),
        ("", bad, bad.replace("is-invalid-page", "is-valid-page")),
    ]


def quote(s: str) -> str:
    """A Caddyfile string that Caddy reads as written: backquoted, so quotes and backslashes
    need no escape, and with braces escaped so JSON is never read as a placeholder."""
    assert "`" not in s and "\n" not in s, s
    return "`" + s.replace("{", "\\{").replace("}", "\\}") + "`"


def render(cfg: dict, stats: dict) -> str:
    out = ["# Generated by build_study_pages.py from study_pages.json. Do not edit.\n"]
    for page in cfg["pages"]:
        out.append(f"handle {page['path']} {{\n"
                   "\t# A plain body for replace to read, and no 304 for a copy cached before a rewrite changed.\n"
                   "\trequest_header -Accept-Encoding\n"
                   "\trequest_header -If-None-Match\n"
                   "\trequest_header -If-Modified-Since\n"
                   "\theader -ETag\n"
                   "\t# GET only: on a HEAD request replace has no body and would send Content-Length: 0.\n"
                   "\t# HEAD sends no length at all, because the wiki's own would be too short.\n"
                   "\t@get method GET\n"
                   "\t@head method HEAD\n"
                   "\theader @head -Content-Length\n"
                   "\t# One replace per rule: in a shared one, a long replacement that is not the last\n"
                   "\t# makes the module fail the whole page with a 500. Only a 200 is rewritten, so an\n"
                   "\t# error page from the wiki is passed on as it is.\n")
        for kind, a, b in replacements(page, cfg, stats):
            if kind == "re":  # in a regexp { and } must stay as written, and the replacement has none
                assert "{" not in b and "}" not in b and "`" not in a + b
                rule = f"re `{a}` `{b}`"
            else:
                rule = f"{quote(a)} {quote(b)}"
            out.append("\treplace @get {\n\t\tmatch {\n\t\t\tstatus 200\n\t\t}\n" f"\t\t{rule}\n" "\t}\n")
        out.append("\timport wikijs\n}\n")
    return "".join(out)


def load() -> tuple[dict, dict]:
    cfg = json.loads((PROXY / "study_pages.json").read_text())
    stats = json.loads((PROXY / "studies/studies.json").read_text())["stats"]
    return cfg, stats


def main() -> int:
    text = render(*load())
    if sys.argv[1:] == ["--check"]:
        if not OUT.exists() or OUT.read_text() != text:
            print("error: proxy/study_pages.caddy is out of date; run python3 proxy/build_study_pages.py")
            return 1
        return 0
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
