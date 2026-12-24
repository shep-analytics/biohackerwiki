#!/usr/bin/env python3
"""Build the Study Browser's derived files from studies/studies.json.

Runs in the Docker build. studies.json stays the only source and the public
data format; everything written here is derived and never committed.

Usage:
  python3 build_studies.py studies/ out/

Writes to out/:
  summary.json            study/topic counts (used by the wiki home page)
  index.html              studies/index.html with the data version filled in
  studies.json.gz/.zst    precompressed copies, served by Caddy
  data/<version>/first.json       metadata, filter options, first page of rows
  data/<version>/all.json         every row
  data/<version>/t/<topic>.json   the rows of one topic
  (plus .gz/.zst copies of each data file)

Row files are {"cols": [...], "rows": [[...], ...]} in studies.json order.
<version> is a hash of the data files, so their URLs can be cached forever.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PER_PAGE = 100  # must match PER in studies/index.html
COLS = ["topic", "pmid", "title", "first_author", "year", "journal", "design",
        "n", "design_n", "score", "score_reason", "finding", "url"]
VERSION_SLOT = "const DATA_VERSION='';"


def pubmed_url(pmid: str) -> str:
    return f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"


def row(study: dict) -> list:
    out = [study.get(c) for c in COLS]
    # The page derives the PubMed URL from the PMID; keep only other URLs.
    if study.get("pmid") and study.get("url") == pubmed_url(study["pmid"]):
        out[-1] = None
    return out


def dump(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()


def table(studies: list[dict]) -> dict:
    return {"cols": COLS, "rows": [row(s) for s in studies]}


def data_files(data: dict) -> dict[str, bytes]:
    studies = data["studies"]
    by_topic: dict[str, list[dict]] = {}
    for s in studies:
        if not re.fullmatch(r"[a-z0-9-]+", s["topic"]):
            raise SystemExit(f"topic is not a slug: {s['topic']!r}")
        by_topic.setdefault(s["topic"], []).append(s)

    # Same order as the page's default view: score descending, stable.
    top = sorted(studies, key=lambda s: -s["score"])[:PER_PAGE]
    files = {
        "first.json": dump({
            "generated": data.get("generated"),
            "definition": data.get("definition"),
            "stats": data.get("stats", {}),
            "total": len(studies),
            "topics": sorted(by_topic),
            "designs": sorted({s["design"] for s in studies if s.get("design")}),
            **table(top),
        }),
        "all.json": dump(table(studies)),
    }
    for topic, items in by_topic.items():
        files[f"t/{topic}.json"] = dump(table(items))
    return files


def compress(src: Path, dest: Path) -> None:
    """Write dest.gz and dest.zst for src."""
    # mtime=0 keeps the output reproducible.
    Path(f"{dest}.gz").write_bytes(gzip.compress(src.read_bytes(), 9, mtime=0))
    # Browsers only accept zstd windows up to 8 MB: no --ultra or --long.
    subprocess.run(["zstd", "-q", "-f", "-17", str(src), "-o", f"{dest}.zst"], check=True)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    src, out = Path(argv[1]), Path(argv[2])
    data = json.loads((src / "studies.json").read_text(encoding="utf-8"))
    files = data_files(data)

    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode() + b"\0" + files[name] + b"\0")
    version = digest.hexdigest()[:16]

    for name, body in files.items():
        path = out / "data" / version / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        compress(path, path)
    compress(src / "studies.json", out / "studies.json")

    (out / "summary.json").write_text(json.dumps({
        "studies": len(data["studies"]),
        "topics": len(data.get("stats", {})),
        "generated": data.get("generated"),
    }, indent=2) + "\n")

    html = (src / "index.html").read_text(encoding="utf-8")
    if html.count(VERSION_SLOT) != 1:
        raise SystemExit(f"index.html must contain {VERSION_SLOT!r} exactly once")
    (out / "index.html").write_text(
        html.replace(VERSION_SLOT, f"const DATA_VERSION='{version}';"), encoding="utf-8")
    print(f"data version {version}: {len(data['studies'])} studies, {len(files)} data files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
