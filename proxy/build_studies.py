#!/usr/bin/env python3
"""Build summary.json and precompressed copies of studies/studies.json.

Runs in the Docker build. studies.json stays the only source and the public
data format; everything written here is derived and never committed.

Usage:
  python3 build_studies.py studies/ out/

Writes to out/:
  summary.json            study/topic counts (used by the wiki home page)
  studies.json.gz/.zst    precompressed copies, served by Caddy
"""
from __future__ import annotations

import gzip
import json
import subprocess
import sys
from pathlib import Path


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
    src, out = Path(argv[1]) / "studies.json", Path(argv[2])
    data = json.loads(src.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    compress(src, out / "studies.json")
    summary = {
        "studies": len(data["studies"]),
        "topics": len(data["stats"]),
        "generated": data["generated"],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
