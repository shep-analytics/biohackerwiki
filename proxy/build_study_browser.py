#!/usr/bin/env python3
"""Build the Study Browser's load files from studies.json.

studies.json stays the source of truth and stays published at its own URL.
The browser page does not need all of it to show a first screen, so this
writes smaller views of the same rows:

  first.json      header data (definition, stats, totals, filter options) and
                  the first 100 rows of the default view (score, descending)
  t/<topic>.json  every row of one topic, for /studies/?topic=<topic>
  all.json        every row, for search and filters across topics

Rows are stored by column; columns with few distinct values are stored as a
value list plus indexes. Values are copied unchanged. Fields the page never
shows (studies_pooled, searched) are left out, and url is left out when it is
the PubMed address the page already derives from pmid. Each file is decoded
again and compared with studies.json, so a mismatch fails the build.

Usage: python3 build_study_browser.py studies/studies.json OUT_DIR
"""
from __future__ import annotations

import json, re, sys
from pathlib import Path

PER_PAGE = 100  # keep equal to PER in studies/index.html
PLAIN = ("pmid", "title", "first_author", "n", "design_n", "finding")
INDEXED = ("topic", "year", "journal", "design", "score", "score_reason")


def pubmed(s: dict) -> str:
    return f"https://pubmed.ncbi.nlm.nih.gov/{s['pmid']}/"


def pack(rows: list[dict]) -> dict:
    cols = {k: [s[k] for s in rows] for k in PLAIN}
    if any(s["url"] != pubmed(s) for s in rows):
        cols["url"] = [s["url"] for s in rows]
    indexed = {}
    for k in INDEXED:
        pos: dict = {}
        idx = [pos.setdefault(s[k], len(pos)) for s in rows]
        indexed[k] = [list(pos), idx]
    return {"count": len(rows), "cols": cols, "indexed": indexed}


def check(packed: dict, rows: list[dict]) -> None:
    assert packed["count"] == len(rows)
    for i, s in enumerate(rows):
        for k, col in packed["cols"].items():
            assert col[i] == s[k], (k, s["pmid"])
        for k, (values, idx) in packed["indexed"].items():
            assert values[idx[i]] == s[k], (k, s["pmid"])
        assert "url" in packed["cols"] or s["url"] == pubmed(s), s["pmid"]


def write(path: Path, rows: list[dict], head: dict | None = None) -> None:
    data = {**(head or {}), **pack(rows)}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    check(json.loads(text), rows)
    path.write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    src, out = Path(argv[1]), Path(argv[2])
    data = json.loads(src.read_text(encoding="utf-8"))
    studies = data["studies"]
    for s in studies:
        # The page's default order relies on numeric scores.
        assert type(s["score"]) is int, s["pmid"]
    topics: dict[str, list[dict]] = {}
    for s in studies:
        topics.setdefault(s["topic"], []).append(s)

    (out / "t").mkdir(parents=True, exist_ok=True)
    # sorted() is stable, like Array.prototype.sort in the page.
    first = sorted(studies, key=lambda s: -s["score"])[:PER_PAGE]
    write(out / "first.json", first, {
        "generated": data.get("generated"),
        "definition": data.get("definition"),
        "stats": data.get("stats"),
        "total": len(studies),
        "topics": list(topics),
        "designs": list(dict.fromkeys(s["design"] for s in studies)),
    })
    for topic, rows in topics.items():
        assert re.fullmatch(r"[a-z0-9-]+", topic), topic
        write(out / "t" / f"{topic}.json", rows)
    write(out / "all.json", studies)
    print(f"wrote {out}: {len(studies)} studies, {len(topics)} topics")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
