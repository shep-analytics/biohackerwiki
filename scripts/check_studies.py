#!/usr/bin/env python3
"""Validate proxy/studies/studies.json. Read-only; Python stdlib only.

  python3 scripts/check_studies.py                          whole file
  python3 scripts/check_studies.py --since origin/main      only problems your change adds
  python3 scripts/check_studies.py --since origin/main --strict   also fail on new suspects
  python3 scripts/check_studies.py --file other.json --json

FAIL rules are contradictions: the row cannot be right as it stands.
SUSPECT rules are strong hints of a misparse that a few correct rows also
match. Read the abstract before changing or accepting one.

Exit codes: 0 clean, 1 problems found, 2 could not run.
"""
from __future__ import annotations

import argparse, collections, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = "proxy/studies/studies.json"

REVIEW = ("Meta-analysis", "Systematic review")
DESIGNS = {*REVIEW, "RCT", "Cohort", "Non-randomized trial", "Uncontrolled human study"}
STR = ("topic", "pmid", "title", "first_author", "year", "journal", "design",
       "design_n", "score_reason", "finding", "url")
REQUIRED = {*STR, "n", "studies_pooled", "score"}
OPTIONAL = {"searched"}

# Published at https://biohackerwiki.com/about/study-scores. NOABS and UNC fix the score at 1.
BASE = {"MA": 4, "SR": 3, "RCT": 3, "COH": 2, "NRT": 2}
ADJUST = {"+large": 1, "-few": -1, "-nonRCT": -1, "+blind": 1, "open": 0, "+n200": 1,
          "-n<30": -1, "-n?": -1, "-pilot": -1, "-acute": -1, "+n10k": 1, "-small": -1,
          "-industry": -1}
COVID = re.compile(r"covid|sars-cov", re.I)

FAIL = {
    "schema": "field missing, unknown, or of the wrong type",
    "duplicate": "same PMID listed twice in one topic",
    "stats": "stats block disagrees with the rows",
    "size-label": "design_n does not match n / studies_pooled",
    "score-sum": "score is not what score_reason adds up to",
    "score-stale": "score_reason does not match n / studies_pooled (count edited, score not recomputed)",
    "pooled-year": "studies_pooled looks like a publication or search year",
    "pooled-over-n": "review has fewer participants than studies",
    "n-covid": "n came from the name COVID-19 / coronavirus disease 2019",
    "cross-topic": "same PMID has different values in different topics",
}
SUSPECT = {
    "pooled-records": "studies_pooled >= 200: often records retrieved, or patients, not studies pooled",
    "n-year": "n is within 3 years of the publication year",
    "n-tiny": "RCT with 3 or fewer participants",
}


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def count_tokens(r):
    """The count-driven score tokens this row should carry, and the ones checked."""
    n, k = r["n"], r["studies_pooled"]
    if r["design"] in REVIEW:
        want = {"+large": (k or 0) >= 15 or (n or 0) >= 5000, "-few": k is not None and k < 5}
    elif r["design"] == "RCT":
        want = {"+n200": (n or 0) >= 200, "-n<30": n is not None and n < 30, "-n?": n is None}
    elif r["design"] == "Cohort":
        want = {"+n10k": (n or 0) >= 10000, "-small": n is None or n < 100}
    else:
        want = {}
    return {t for t, on in want.items() if on}, set(want)


def schema_errors(r):
    if not isinstance(r, dict):
        return ["row is not an object"]
    out = [f"missing {k}" for k in sorted(REQUIRED - r.keys())]
    out += [f"unknown field {k}" for k in sorted(r.keys() - REQUIRED - OPTIONAL)]
    out += [f"{k} is not a string" for k in STR if k in r and not isinstance(r[k], str)]
    out += [f"{k}={r[k]!r} is not a positive integer or null" for k in ("n", "studies_pooled")
            if k in r and r[k] is not None and not (is_int(r[k]) and r[k] > 0)]
    if "score" in r and not (is_int(r["score"]) and 1 <= r["score"] <= 5):
        out.append(f"score={r['score']!r} is not 1-5")
    if out:
        return out
    if r["design"] not in DESIGNS:
        out.append(f"unknown design {r['design']!r}")
    if not re.fullmatch(r"(19|20)\d\d", r["year"]):
        out.append(f"bad year {r['year']!r}")
    if r["url"] != f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/":
        out.append(f"url does not match pmid: {r['url']}")
    if not r["title"] or not r["finding"]:
        out.append("empty title or finding")
    return out


def check_row(r):
    n, k, year = r["n"], r["studies_pooled"], int(r["year"])

    # "RCT, n=60" / "Meta-analysis, 18 studies pooled (19 included), n=897"
    m = re.fullmatch(re.escape(r["design"]) + r"(?:, (\d+) studies(?: pooled \(\d+ included\))?)?"
                     r"(?:, n=([\d,]+))?", r["design_n"])
    label = m and tuple(int(g.replace(",", "")) if g else None for g in m.groups())
    if label != (k, n):
        yield "size-label", f"{r['design_n']!r} but n={n}, studies_pooled={k}"

    tokens = r["score_reason"].split()
    head, rest = tokens[0] if tokens else "", tokens[1:]
    if head in ("NOABS", "UNC"):
        expected = 1
    elif head in BASE and all(t in ADJUST for t in rest):
        expected = max(1, min(5, BASE[head] + sum(ADJUST[t] for t in rest)))
    else:
        expected = None
    # Non-randomized trials score 1 in the data; the published rules do not list NRT.
    if head == "NRT":
        expected = 1
    if expected is None:
        yield "score-sum", f"unknown token in {r['score_reason']!r}"
    elif expected != r["score"]:
        yield "score-sum", f"score={r['score']} but {r['score_reason']!r} gives {expected}"
    if head in BASE and head != "NRT":
        want, checked = count_tokens(r)
        have = set(rest) & checked
        if want != have:
            new = BASE[head] + sum(ADJUST.get(t, 0) for t in (set(rest) - checked) | want)
            diff = " ".join([f"drop {t}" for t in sorted(have - want)] + [f"add {t}" for t in sorted(want - have)])
            yield "score-stale", (f"n={n}, studies_pooled={k}, {r['score_reason']!r} score={r['score']}: "
                                  f"{diff}, expected score {max(1, min(5, new))}")

    if k is not None:
        if 1950 <= k <= year + 1:
            yield "pooled-year", f"studies_pooled={k}, published {year}"
        elif k >= 200:
            yield "pooled-records", f"studies_pooled={k}"
    if n is not None:
        covid = COVID.search(r["title"] + " " + r["finding"])
        if r["design"] in REVIEW and k is not None and n < k:
            yield "pooled-over-n", f"n={n}, studies_pooled={k}"
        if covid and (n == 2019 or (n == 19 and r["design"] in REVIEW)):
            yield "n-covid", f"n={n}"
        elif year - 3 <= n <= year + 1:
            yield "n-year", f"n={n}, published {year}"
        if r["design"] == "RCT" and n <= 3:
            yield "n-tiny", f"n={n}"


def check(data):
    """Return [(rule, topic, pmid, message)]."""
    if not isinstance(data, dict) or not isinstance(data.get("studies"), list) \
            or not isinstance(data.get("stats"), dict):
        return [("schema", "-", "-", "top level needs a studies list and a stats object")]
    out = [("schema", "-", "-", f"missing top-level {k}") for k in ("generated", "definition") if not data.get(k)]
    seen, by_pmid, per_topic = set(), collections.defaultdict(list), collections.Counter()
    for i, r in enumerate(data["studies"]):
        errs = schema_errors(r)
        if errs:
            row = r if isinstance(r, dict) else {}
            out += [("schema", str(row.get("topic", "-")), str(row.get("pmid", f"row {i}")), e) for e in errs]
        else:
            out += [(rule, r["topic"], r["pmid"], msg) for rule, msg in check_row(r)]
            by_pmid[r["pmid"]].append(r)
        if isinstance(r, dict):
            key = (r.get("topic"), r.get("pmid"))
            if key in seen:
                out.append(("duplicate", str(key[0]), str(key[1]), "listed more than once"))
            seen.add(key)
            per_topic[r.get("topic")] += 1
    for pmid, rows in by_pmid.items():
        for f in ("n", "studies_pooled", "design", "year", "score"):
            if len({r[f] for r in rows}) > 1:
                vals = ", ".join(f"{r['topic']}={r[f]}" for r in rows)
                out.append(("cross-topic", rows[0]["topic"], pmid, f"{f}: {vals}"))
    for t in sorted(set(per_topic) | set(data["stats"]), key=str):
        s = data["stats"].get(t)
        if not isinstance(s, dict) or not is_int(s.get("found")) or not is_int(s.get("listed")):
            out.append(("stats", str(t), "-", "no valid {found, listed} entry"))
        elif s["listed"] != per_topic[t] or s["found"] < s["listed"]:
            out.append(("stats", t, "-", f"found={s['found']} listed={s['listed']} but {per_topic[t]} rows"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", type=Path, default=ROOT / DATA)
    ap.add_argument("--since", metavar="REF", help="report only problems not already present at this git ref")
    ap.add_argument("--strict", action="store_true", help="suspects also fail")
    ap.add_argument("--rule", help="show only this rule")
    ap.add_argument("--limit", type=int, default=5, help="examples per rule, 0 for all (default 5)")
    ap.add_argument("--json", action="store_true", help="print every problem as one JSON object per line")
    a = ap.parse_args()
    if a.rule and a.rule not in FAIL and a.rule not in SUSPECT:
        ap.error(f"unknown rule {a.rule}; choose from {', '.join([*FAIL, *SUSPECT])}")
    try:
        data = json.loads(a.file.read_text(encoding="utf-8"))
        found = check(data)
        old = []
        if a.since:
            blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{a.since}:{DATA}"],
                                  capture_output=True, check=True).stdout
            old = check(json.loads(blob))
    except subprocess.CalledProcessError as e:
        print(f"error: {e.stderr.decode().strip()}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print(f"error: {a.file}: {e}", file=sys.stderr)
        return 2
    total = len(found)
    known = set(old)
    found = [p for p in found if p not in known and a.rule in (None, p[0])]
    fails = [p for p in found if p[0] in FAIL]
    if a.json:
        for p in found:
            print(json.dumps(dict(zip(("rule", "topic", "pmid", "message"), p)), ensure_ascii=False))
    else:
        groups = collections.defaultdict(list)
        for p in found:
            groups[p[0]].append(p)
        for rule, text in {**FAIL, **SUSPECT}.items():
            g = groups.get(rule)
            if not g:
                continue
            print(f"{'FAIL' if rule in FAIL else 'SUSPECT'} {rule}: {len(g)}  ({text})")
            shown = g if a.limit == 0 else g[:a.limit]
            for _, topic, pmid, msg in shown:
                print(f"    {topic} {pmid}: {msg}")
            if len(g) > len(shown):
                print(f"    ... {len(g) - len(shown)} more (--rule {rule} --limit 0)")
        print(f"studies: {len(fails)} failures, {len(found) - len(fails)} suspects"
              + (f" new since {a.since} ({total} problems in the whole file)" if a.since else ""))
    return 1 if fails or (a.strict and found) else 0


if __name__ == "__main__":
    sys.exit(main())
