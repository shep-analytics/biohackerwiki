#!/usr/bin/env python3
"""Prove the checks in scripts/ catch the failures this repo has actually had.

Replays real rows (fixtures/studies_cases.json) and seeded defects, and asserts
which rules fire. A clean input must stay clean. Offline, stdlib only.
Exit codes: 0 all cases pass, 1 a case failed.
"""
import copy, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "scripts"))
import check_links as links, check_live as live, check_sitemap as sitemap, check_studies as studies, check_text as text

results = []


def case(name, got, want):
    results.append(got == want)
    print("ok  " if got == want else "FAIL", name, "" if got == want else f"\n       want {want}\n       got  {got}")


def dataset(rows):
    stats = {}
    for r in rows:
        listed = sum(x["topic"] == r["topic"] for x in rows)
        stats[r["topic"]] = {"found": listed, "listed": listed}
    return {"generated": "2026-12-08", "definition": "fixture", "stats": stats, "studies": rows}


def rules(data):
    return sorted({p[0] for p in studies.check(data)})


# 1. Real rows, before and after each correction commit.
cases = json.loads((HERE / "fixtures/studies_cases.json").read_text(encoding="utf-8"))
for c in cases:
    case(f"studies: {c['name']}", rules(dataset(c["rows"])), c["expect"])

# 2. One seeded defect at a time in a clean row.
clean = next(c["rows"][0] for c in cases if not c["expect"] and c["rows"][0]["design"] == "RCT")


def seeded(**change):
    r = copy.deepcopy(clean)
    for k, v in change.items():
        if v is KeyError:
            del r[k]
        else:
            r[k] = v
    return rules(dataset([r]))


case("studies: missing field", seeded(journal=KeyError), ["schema"])
case("studies: renamed field", seeded(sample_size=60), ["schema"])
case("studies: number stored as text", seeded(n=str(clean["n"])), ["schema"])
case("studies: url for another PMID", seeded(url="https://pubmed.ncbi.nlm.nih.gov/1/"), ["schema"])
case("studies: n edited alone", seeded(n=5000), ["score-stale", "size-label"])
case("studies: score edited alone", seeded(score=clean["score"] % 5 + 1), ["score-sum"])
case("studies: duplicate row", rules(dataset([clean, copy.deepcopy(clean)])), ["duplicate"])
bad = dataset([clean])
bad["stats"][clean["topic"]]["listed"] = 7
case("studies: stats out of date", rules(bad), ["stats"])
case("studies: not a dataset", rules([]), ["schema"])


# 3. Sitemap.
def smap(*rows, topics=("zinc",), changed="2026-12-01"):
    xml = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{sitemap.HOME}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in rows) + "</urlset>"
    return [m.split(":")[0] for m in sitemap.check(xml, set(topics), changed, {"/about/article-template"}, "2026-12-24")]


D = "2026-12-01"
good = [("/", D), ("/studies/", D), ("/supplements/zinc", D), ("/supplements/zinc/studies", D)]
case("sitemap: clean", smap(*good), [])
case("sitemap: new topic not added", smap(*good, topics=("zinc", "saffron")), ["dataset topic has no studies page"])
case("sitemap: data newer than lastmod", smap(*good, changed="2026-12-24"), ["stale lastmod"])
case("sitemap: duplicate", smap(good[0], *good), ["duplicate URL"])
case("sitemap: future lastmod", smap(("/", "2027-01-01"), *good[1:]), ["lastmod in the future"])
case("sitemap: excluded page and /en URL", smap(good[0], ("/about/article-template", D), ("/en/x", D), *good[1:]),
     ["excluded page listed", "redirecting /en URL"])
case("sitemap: truncated file", [m.split(":")[0] for m in sitemap.check("<urlset>", set(), D, set(), D)],
     ["not well-formed XML"])

# 4. Links.
known, globs = {"/", "/supplements/zinc"}, {"/apple-touch-icon*.png"}
case("links: known page, anchor, icon", list(links.check_site("f", ["/supplements/zinc#dose", "/?a=1", "/apple-touch-icon-1.png"], known, globs)), [])
case("links: moved page", len(list(links.check_site("f", ["/supplement/zinc", sitemap.HOME + "/gone"], known, globs))), 2)
case("links: Markdown", len(list(links.check_md("README.md", "[a](./CONTRIBUTING.md) [b](./GONE.md) [c](https://x.y) [d](#z)"))), 1)

# 5. Text and live-page parsing.
case("text: em dash and entity", len(text.around("a \u2014 b &mdash; c")), 2)
case("text: hyphen and en dash allowed", text.around("double-blind, 5\u201310 g"), [])
page = '<h2 id="references">References</h2>\n<ol><li>a</li><li>b</li></ol>'
case("live: citation N needs reference N", live.anchors(page), {"references", "ref-1", "ref-2"})

print(f"evals: {results.count(False)} failures of {len(results)} cases")
sys.exit(0 if all(results) else 1)
