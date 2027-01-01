#!/usr/bin/env python3
"""Fast offline checks for this repo. Standard library only.

  python3 checks/static.py

Exits 1 on any error. Known data defects are reported as warnings, each with a
ceiling: the count may fall but not rise (see KNOWN_DEFECTS). A missing external
tool is a skip locally and an error when CI is set.
"""
from __future__ import annotations

import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROXY = ROOT / "proxy"
SITE = "https://biohackerwiki.com"

# Defects this file has had before, all cleared on 2026-12-25. Raise a ceiling only
# after checking the new rows against their abstracts.
KNOWN_DEFECTS = {
    "studies_pooled over 1000 (usually records retrieved, not studies pooled)": 0,
    "studies_pooled is 0": 0,
    "same PMID has a different n under different topics": 0,
    "same PMID has a different studies_pooled under different topics": 0,
    "same PMID has a different score under different topics": 0,
}

STUDY_FIELDS = {
    "topic": str, "pmid": str, "title": str, "first_author": str, "year": str,
    "journal": str, "design": str, "n": (int, type(None)),
    "studies_pooled": (int, type(None)), "design_n": str, "score": int,
    "score_reason": str, "finding": str, "url": str,
}
# PubMed lists no author for some papers, so first_author may be blank.
MAY_BE_BLANK = {"first_author"}
REVIEWS = {"Meta-analysis", "Systematic review"}

errors: list[str] = []
warnings: list[str] = []
skips: list[str] = []


def error(msg: str) -> None:
    errors.append(msg)


def report(problem: str, rows: list[str]) -> None:
    """One error per problem, however many rows have it."""
    if rows:
        more = f" (+{len(rows) - 5} more)" if len(rows) > 5 else ""
        error(f"studies.json: {problem}: {', '.join(rows[:5])}{more}")


def tool(name: str) -> bool:
    if shutil.which(name):
        return True
    (errors if os.environ.get("CI") else skips).append(f"{name} is not installed")
    return False


def run(*cmd: str) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        error(f"{' '.join(cmd[:3])}: {(p.stdout + p.stderr).strip()}")


def check_studies() -> None:
    data = json.loads((PROXY / "studies/studies.json").read_text())
    missing = {"generated", "definition", "stats", "studies"} - data.keys()
    if missing:
        return error(f"studies.json: missing top-level keys {sorted(missing)}")
    stats, studies = data["stats"], data["studies"]
    # Journals date issues ahead, so a paper can carry next year's date.
    max_year = date.fromisoformat(data["generated"]).year + 1

    bad = collections.defaultdict(list)
    valid = []
    for i, s in enumerate(studies):
        wrong = [k for k, t in STUDY_FIELDS.items()
                 if not isinstance(s.get(k, ...), t) or isinstance(s[k], bool)
                 or (t is str and k not in MAY_BE_BLANK and not s[k].strip())]
        if wrong:
            bad["missing, blank or wrong-typed field"].append(f"row {i} {wrong}")
        else:
            valid.append(s)

    by_pmid = collections.defaultdict(list)
    seen = set()
    for s in valid:
        pmid, pooled, n = s["pmid"], s["studies_pooled"], s["n"]
        by_pmid[pmid].append(s)
        if (s["topic"], pmid) in seen:
            bad["PMID listed twice in one topic"].append(f"{s['topic']}/{pmid}")
        seen.add((s["topic"], pmid))
        if not 1 <= s["score"] <= 5:
            bad["score outside 1-5"].append(f"{pmid}={s['score']}")
        if not re.fullmatch(r"[1-9][0-9]{0,8}", pmid):
            bad["PMID is not a number"].append(repr(pmid))
        if s["url"] != f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/":
            bad["url is not the PubMed page for the PMID"].append(f"{pmid} {s['url']}")
        if not re.fullmatch(r"[0-9]{4}", s["year"]) or not 1900 <= int(s["year"]) <= max_year:
            bad["impossible publication year"].append(f"{pmid}={s['year']}")
        if n is not None and n < 1:
            bad["n below 1"].append(f"{pmid}={n}")
        if pooled is not None:
            if s["design"] not in REVIEWS:
                bad["studies_pooled set on a non-review"].append(pmid)
            if pooled < 0:
                bad["negative studies_pooled"].append(pmid)
            # Past bug: a literature-search year stored as the study count.
            if 1900 <= pooled <= max_year:
                bad["studies_pooled looks like a year; check the abstract"].append(f"{pmid}={pooled}")
        # design_n is the text readers see; it must agree with the numbers.
        shown = s["design_n"].replace(",", "")
        if (not shown.startswith(s["design"])
                or bool(pooled) != bool(re.search(r"\d stud", shown))
                or (pooled and not re.search(rf"(?<!\d){pooled}(?!\d)", shown))
                or (n is None) != ("n=" not in shown)
                or (n is not None and not re.search(rf"n={n}(?!\d)", shown))):
            bad["design_n disagrees with design, n or studies_pooled"].append(f"{pmid} {s['design_n']!r}")

    for problem, rows in bad.items():
        report(problem, rows)

    listed = collections.Counter(s.get("topic") for s in studies)
    report("stats.listed is not the number of rows",
           [f"{t}: {stats.get(t, {}).get('listed')} vs {listed[t]}" for t in sorted(stats.keys() | listed.keys(), key=str)
            if stats.get(t, {}).get("listed") != listed[t]])
    report("stats.found is missing or below stats.listed",
           [t for t, v in stats.items() if v.get("found", -1) < v.get("listed", 0)])

    def differing(field: str) -> int:
        return sum(len({r[field] for r in rows}) > 1 for rows in by_pmid.values())

    counts = dict(zip(KNOWN_DEFECTS, (
        sum((s["studies_pooled"] or 0) > 1000 for s in valid),
        sum(s["studies_pooled"] == 0 for s in valid),
        differing("n"), differing("studies_pooled"), differing("score"),
    ), strict=True))
    for problem, ceiling in KNOWN_DEFECTS.items():
        if counts[problem] > ceiling:
            error(f"studies.json: {problem}: {counts[problem]}, was {ceiling}")
        elif counts[problem]:
            warnings.append(f"studies.json: {problem}: {counts[problem]} (ceiling {ceiling})")

    check_sitemap(set(stats))


def check_sitemap(topics: set[str]) -> None:
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    root = ET.parse(PROXY / "sitemap.xml").getroot()
    if root.tag != f"{ns}urlset":
        error(f"sitemap.xml: root element is {root.tag}")
    locs = []
    for u in root:
        loc = u.findtext(f"{ns}loc") or ""
        locs.append(loc)
        if not re.fullmatch(re.escape(SITE) + r"/[a-z0-9/-]*", loc) or loc.startswith(f"{SITE}/en/"):
            error(f"sitemap.xml: bad URL {loc!r}")
        try:
            date.fromisoformat(u.findtext(f"{ns}lastmod") or "")
        except ValueError:
            error(f"sitemap.xml: bad lastmod for {loc}")
    for loc, count in collections.Counter(locs).items():
        if count > 1:
            error(f"sitemap.xml: {loc} listed {count} times")
    for required in (f"{SITE}/", f"{SITE}/studies/"):
        if required not in locs:
            error(f"sitemap.xml: {required} is missing")
    covered = {loc.split("/")[-2] for loc in locs if loc.endswith("/studies")}
    if topics - covered:
        error(f"sitemap.xml: no studies page for topics {sorted(topics - covered)}")
    if f"Sitemap: {SITE}/sitemap.xml" not in (PROXY / "robots.txt").read_text().splitlines():
        error("robots.txt: Sitemap line is missing")


def check_sitemap_builder() -> None:
    def page(path, published=True, private=False):
        return {"path": path, "isPublished": published, "isPrivate": private,
                "updatedAt": "2026-01-02T03:04:05.000Z"}
    pages = [page("home"), page("en/supplements/zinc"), page("supplements/zinc"),
             page("draft", published=False), page("secret", private=True),
             page("about/article-template")]
    with tempfile.TemporaryDirectory() as tmp:
        src, out = Path(tmp, "pages.json"), Path(tmp, "out.xml")
        src.write_text(json.dumps(pages))
        before = len(errors)
        run(sys.executable, str(PROXY / "build_sitemap.py"), str(src), str(out))
        if len(errors) > before:
            return
        got = [(u[0].text, u[1].text) for u in ET.parse(out).getroot()]
    want = [f"{SITE}/", f"{SITE}/studies/", f"{SITE}/supplements/zinc"]
    if [loc for loc, _ in got] != want:
        error(f"build_sitemap.py: expected {want}, got {got}")
    elif got[2][1] != "2026-01-02":
        error(f"build_sitemap.py: wrong lastmod {got[2]}")


def check_study_pages() -> None:
    run(sys.executable, str(PROXY / "build_study_pages.py"), "--check")
    cfg = json.loads((PROXY / "study_pages.json").read_text())
    stats = json.loads((PROXY / "studies/studies.json").read_text())["stats"]
    paths = [p["path"] for p in cfg["pages"]]
    if len(set(paths)) != len(paths):
        error("study_pages.json: a path is listed twice")
    for page in cfg["pages"]:
        section = page["path"].split("/")[1]
        if page["path"] != f"/{section}/{page['topic']}/studies" or section not in cfg["sections"]:
            error(f"study_pages.json: {page['path']} is not /<known section>/<topic>/studies")
        # Caddy reads {$...} as an environment variable, Vue reads {{...}} as code.
        for bad in ("{$", "{{", "`", "\u2014"):
            if bad in json.dumps(page, ensure_ascii=False):
                error(f"study_pages.json: {page['path']} contains {bad!r}")
        if page["topic"] not in stats:
            error(f"study_pages.json: topic {page['topic']} is not in studies.json")
        for key in ("published", "searched"):
            date.fromisoformat(page[key])


def check_dockerfile() -> None:
    for line in (PROXY / "Dockerfile").read_text().splitlines():
        if line.startswith("COPY ") and "--from=" not in line:
            for src in line.split()[1:-1]:
                if not (PROXY / src).exists():
                    error(f"Dockerfile: COPY source proxy/{src} does not exist")


def check_shell() -> None:
    scripts = [str(p) for p in sorted(PROXY.glob("*.sh"))]
    for s in scripts:
        run("sh", "-n", s)
    if tool("shellcheck"):
        run("shellcheck", *scripts)


def check_page_script() -> None:
    html = (PROXY / "studies/index.html").read_text()
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    if not scripts:
        return error("studies/index.html: no inline script found")
    if tool("node"):
        with tempfile.TemporaryDirectory() as tmp:
            for i, js in enumerate(scripts):
                f = Path(tmp, f"inline{i}.js")
                f.write_text(js)
                run("node", "--check", str(f))


def check_links() -> None:
    # templates/ is a fill-in form whose links are placeholders.
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if rel.parts[0] in ("templates", ".git"):
            continue
        text = re.sub(r"```.*?```|`[^`\n]*`", "", md.read_text(), flags=re.S)
        for target in re.findall(r"\]\(([^)\s]+)[^)]*\)", text):
            path = target.split("#")[0]
            if path and not re.match(r"[a-z]+:", path) and not (md.parent / path).exists():
                error(f"{rel}: broken link {target}")


def main() -> int:
    for check in (check_studies, check_sitemap_builder, check_study_pages, check_dockerfile,
                  check_shell, check_page_script, check_links):
        start, before = time.perf_counter(), len(errors)
        try:
            check()
        except Exception as e:  # a crash is a failure of this check, not of the run
            error(f"{check.__name__}: {type(e).__name__}: {e}")
        state = "FAIL" if len(errors) > before else "ok"
        print(f"{state:4} {check.__name__} ({time.perf_counter() - start:.2f}s)")
    for label, items in (("skip", skips), ("warning", warnings), ("error", errors)):
        for m in items:
            print(f"{label}: {m}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
