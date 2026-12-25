#!/usr/bin/env python3
"""Validate proxy/sitemap.xml against the dataset and git history. Offline, read-only.

Fails on: bad XML, duplicate or unsorted URLs, wrong host, /en/ URLs, excluded
pages, bad or future lastmod, a dataset topic with no article or studies page,
a studies page with no dataset topic, and a /studies/ lastmod older than the
last change to studies.json.

Wiki page lastmod can only be compared with the live site: scripts/check_live.py.
Exit codes: 0 pass, 1 fail, 2 could not run.
"""
import argparse, datetime as dt, importlib.util, json, re, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = "https://biohackerwiki.com"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
DATA = "proxy/studies/studies.json"


def excluded_paths():
    spec = importlib.util.spec_from_file_location("build_sitemap", ROOT / "proxy/build_sitemap.py")
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return {"/" + p for p in mod.EXCLUDE_PATHS}


def read(xml):
    """[(url, lastmod)] in file order."""
    return [(u.findtext(NS + "loc") or "", u.findtext(NS + "lastmod") or "")
            for u in ET.fromstring(xml).iter(NS + "url")]


def data_changed():
    """UTC date studies.json last changed: today if it has uncommitted edits."""
    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout.strip()
    if git("status", "--porcelain", "--", DATA):
        return dt.datetime.now(dt.timezone.utc).date().isoformat()
    ts = git("log", "-1", "--format=%ct", "--", DATA)
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).date().isoformat()


def check(xml, topics, data_date, excluded, today):
    try:
        rows = read(xml)
    except ET.ParseError as e:
        return [f"not well-formed XML: {e}"]
    if not rows:
        return ["no URLs"]
    out, urls = [], [u for u, _ in rows]
    out += [f"duplicate URL: {u}" for u in sorted({u for u in urls if urls.count(u) > 1})]
    if urls != sorted(urls):
        out.append("URLs are not sorted; rebuild with proxy/build_sitemap.py")
    paths = {}
    for u, mod in rows:
        if not u.startswith(HOME + "/"):
            out.append(f"wrong host: {u}")
            continue
        p = u[len(HOME):]
        paths[p] = mod
        if re.match(r"/en(/|$)", p):
            out.append(f"redirecting /en URL: {p}")
        if p in excluded:
            out.append(f"excluded page listed: {p}")
        try:
            dt.date.fromisoformat(mod)
            if mod > today:
                out.append(f"lastmod in the future: {p} {mod}")
        except ValueError:
            out.append(f"bad lastmod: {p} {mod!r}")
    listed = {p.split("/")[2]: p for p in paths if re.fullmatch(r"/[^/]+/[^/]+/studies", p)}
    out += [f"dataset topic has no studies page: {t}" for t in sorted(topics - listed.keys())]
    out += [f"studies page has no dataset topic: {listed[t]}" for t in sorted(listed.keys() - topics)]
    out += [f"studies page has no parent article: {p}" for p in sorted(listed.values())
            if p.removesuffix("/studies") not in paths]
    if "/studies/" not in paths:
        out.append("missing /studies/")
    elif paths["/studies/"] < data_date:
        out.append(f"stale lastmod: /studies/ says {paths['/studies/']}, studies.json changed {data_date}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    try:
        xml = (ROOT / "proxy/sitemap.xml").read_text(encoding="utf-8")
        topics = set(json.loads((ROOT / DATA).read_text(encoding="utf-8"))["stats"])
        today = dt.datetime.now(dt.timezone.utc).date().isoformat()
        out = check(xml, topics, data_changed(), excluded_paths(), today)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for p in out:
        print("FAIL", p)
    print(f"sitemap: {len(out)} failures ({xml.count('<loc>')} URLs, {len(topics)} topics)")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
