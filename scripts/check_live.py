#!/usr/bin/env python3
"""Crawl the pages in sitemap.xml on the live site. GET only, 4 at a time.

Fails on: a sitemap URL that errors or redirects, an internal link in article
text that errors, a link to a missing #anchor
(including a [N] citation with no reference N), a linked article missing from the
sitemap, sitemap lastmod older than the page's own update date, em dashes in article text,
and a study page whose title, description or dates in proxy/study_pages.json no longer
match the wiki, or whose server HTML lacks what the proxy adds (see study_page_problems).
Needs network, takes under a minute. Not part of check_all.sh.
Exit codes: 0 pass, 1 fail, 2 could not run.
"""
import argparse, collections, functools, html, json, re, sys, urllib.error, urllib.parse, urllib.request
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_sitemap as sm
from check_text import around

SKIP = re.compile(r"/(a|e|h|i|p|s|login|logout|register|verify|graphql|_assets)(/|$)")  # robots.txt


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(path):
    """(status, body). Status 0 means the request itself failed twice."""
    req = urllib.request.Request(sm.HOME + urllib.parse.quote(path, safe="/%?=&"),
                                 headers={"User-Agent": "wiki-link-check"})
    for attempt in (1, 2):
        try:
            with OPENER.open(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get("Location") or ""
        except OSError as e:
            err = str(e)
    return 0, err


def article(body):
    """The article HTML Wiki.js puts in its contents slot, or "" for other pages."""
    m = re.search(r'<template slot="contents">(.*?)</template>', body, re.S)
    return m.group(1) if m else ""


@functools.lru_cache(maxsize=None)
def anchors(body):
    """Element ids on a page, plus the ref-N ids a page script gives the References list."""
    ids = {html.unescape(i) for i in re.findall(r'\bid="([^"]+)"', body)}
    refs = re.search(r'<h2 id="references".*?<ol\b([^>]*)>(.*?)</ol>', body, re.S)
    if refs:
        start = re.search(r'start="(\d+)"', refs[1])
        first = int(start[1]) if start else 1
        ids |= {f"ref-{first + i}" for i in range(len(re.findall(r"<li\b", refs[2])))}
    return ids


def study_page_problems(page, body):
    """What is wrong with one page of proxy/study_pages.json, given its live HTML.

    The proxy copies these facts into the JSON-LD and the date line, and leaves the
    JSON-LD out once the title or description differs, so a wiki edit that changes
    one must be copied into study_pages.json.
    """
    out = []
    m = re.search(r'<page\b[^>]*?\btitle="([^"]*)" description="([^"]*)"[^>]*?'
                  r'\bcreated-at="(\d{4}-\d\d-\d\d)', body)
    if not m:
        return ["no <page> tag with title, description and dates; the wiki markup may have changed"]
    wiki = dict(zip(("title", "description", "published"), map(html.unescape, m.groups())))
    out += [f"{k} is {wiki[k]!r} in the wiki, {page[k]!r} in study_pages.json" for k in wiki if wiki[k] != page[k]]
    text = html.unescape(re.sub(r"<[^>]+>", "", article(body)))
    d = date.fromisoformat(page["searched"])
    if f"PubMed search on {d:%B} {d.day}, {d.year}" not in text:
        out.append(f"the article does not say its PubMed search was on {page['searched']}")
    for what, pattern in (("<h1>", r"<h1\b"), ("canonical <link>", r'<link rel="canonical"'),
                          ("JSON-LD block", r'<script type="application/ld\+json">')):
        n = len(re.findall(pattern, body))
        if n != 1:
            out.append(f"{n} {what} in the server HTML, expected 1 (not deployed, or Wiki.js changed the text the proxy replaces)")
    card = '<meta property="og:image" content="https://biohackerwiki.com/brand/og-card.png">'
    link = f'<a href="/studies/?topic={page["topic"]}" class="is-internal-link is-valid-page">'
    out += [f"not in the server HTML: {s}" for s in (card, link) if s not in body]
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
        try:
            names = [x.get("name") for x in json.loads(block)["@graph"] if x["@type"] == "WebPage"]
        except (ValueError, KeyError, TypeError, AttributeError):
            names = None
        if names != [wiki["title"]]:
            out.append("the JSON-LD does not parse or does not name this page")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    lastmod = {u[len(sm.HOME):]: m for u, m in sm.read((sm.ROOT / "proxy/sitemap.xml").read_text())}
    out, links, stale = [], collections.defaultdict(set), []
    with ThreadPoolExecutor(4) as pool:
        pages = dict(zip(lastmod, pool.map(get, lastmod)))
        if all(status == 0 for status, _ in pages.values()):
            print(f"error: site unreachable: {next(iter(pages.values()))[1]}", file=sys.stderr)
            return 2
        articles = 0
        for path, (status, body) in pages.items():
            if status != 200:
                out.append(f"sitemap URL {path}: {status} {body[:80]}")
                continue
            text = article(body)
            articles += bool(text)
            out += [f"em dash on {path}: ...{s}..." for s in around(html.unescape(re.sub(r"<[^>]+>", "", text)))]
            m = re.search(r'\bupdated-at="(\d{4}-\d\d-\d\d)', body)
            if m and lastmod[path] < m[1]:
                stale.append((path, lastmod[path], m[1]))
            for href in re.findall(r'<a\b[^>]*?\bhref="([^"]+)"', text):
                url = urllib.parse.urlsplit(urllib.parse.urljoin(sm.HOME + path, html.unescape(href)))
                if f"{url.scheme}://{url.netloc}" == sm.HOME and not SKIP.match(url.path):
                    links[url.path or "/", url.fragment].add(path)
        extra = sorted({p for p, _ in links} - pages.keys())
        pages.update(zip(extra, pool.map(get, extra)))
    if not articles:
        print("error: no article text found; the page markup may have changed", file=sys.stderr)
        return 2
    hidden = sm.excluded_paths()
    for (path, frag), sources in sorted(links.items()):
        status, body = pages[path]
        where = f"(on {len(sources)} pages, e.g. {min(sources)})"
        if status != 200 and path not in lastmod:
            out.append(f"link {path}: {status} {body[:80]} {where}")
        elif status == 200 and path not in lastmod and article(body) and path not in hidden:
            out.append(f"page missing from sitemap {path} {where}")
        elif status == 200 and frag and article(body):
            ids = anchors(body)
            if frag not in ids and urllib.parse.unquote(frag) not in ids:
                out.append(f"missing anchor {path}#{frag} {where}")
    out += [f"stale lastmod {p}: sitemap {a}, page updated {b}" for p, a, b in stale]
    for page in json.loads((sm.ROOT / "proxy/study_pages.json").read_text())["pages"]:
        status, body = pages.get(page["path"]) or get(page["path"])
        problems = study_page_problems(page, body) if status == 200 else [f"{status} {body[:80]}"]
        out += [f"study page {page['path']}: {p}" for p in problems]
    for p in out:
        print("FAIL", p)
    print(f"live: {len(out)} failures ({articles} articles, {len(links)} distinct internal links, {len(stale)} stale lastmod)")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
