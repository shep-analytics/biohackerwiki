#!/usr/bin/env python3
"""Fail on em dashes in text this repo publishes. Offline, read-only.

Covers the Study Browser page, studies.json, the web manifest, the article
template and README.md. Live article text: scripts/check_live.py.
Exit codes: 0 pass, 1 fail, 2 could not run.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ("proxy/studies/index.html", "proxy/brand/manifest.webmanifest",
         "templates/article-template.md", "README.md")
DATA = "proxy/studies/studies.json"
EM_DASH = re.compile("\u2014|&mdash;|&#8212;|&#x2014;|\\\\u2014", re.I)


def around(text):
    return [text[max(0, m.start() - 40):m.end() + 40].replace("\n", " ") for m in EM_DASH.finditer(text)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    out = []
    try:
        for f in FILES:
            out += [f"{f}: ...{s}..." for s in around((ROOT / f).read_text(encoding="utf-8"))]
        data = json.loads((ROOT / DATA).read_text(encoding="utf-8"))
        out += [f"{DATA}: definition: ...{s}..." for s in around(data["definition"])]
        for r in data["studies"]:
            for k, v in r.items():
                if isinstance(v, str) and EM_DASH.search(v):
                    out += [f"{DATA}: {r['topic']} {r['pmid']} {k}: ...{s}..." for s in around(v)]
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for p in out:
        print("FAIL em dash in", p)
    print(f"text: {len(out)} failures")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
