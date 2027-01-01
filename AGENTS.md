# Biohacker Wiki: notes for AI agents

This repo is the Caddy proxy in front of https://biohackerwiki.com plus the Study Browser dataset.
Article text is in Wiki.js, not here.

## Where things are

| Path | What |
|---|---|
| `proxy/Caddyfile` | Redirects, canonical headers, homepage title rewrite, static routes |
| `proxy/studies/index.html` | Study Browser UI, one file, no build step. Loads `data/v1/`, or `studies.json` if that is missing |
| `proxy/build_study_browser.py`, `proxy/build_studies.py` | Run by the Dockerfile: per-topic browser files, and `summary.json` plus compressed `studies.json` |
| `proxy/studies/studies.json` | 26,000+ study rows, 21 MB. Query it, never print or open it whole |
| `proxy/studies/README.md` | Data format and how to correct a count. Read before editing data |
| `proxy/study_pages.json`, `proxy/build_study_pages.py` | Study pages that get an `<h1>`, canonical link, JSON-LD, byline and dates in the server HTML. The script writes `proxy/study_pages.caddy`; rerun it after editing the JSON and commit both |
| `proxy/sitemap.xml` | Built by `proxy/build_sitemap.py` from a Wiki.js page list |
| `proxy/relay.sh`, `proxy/RELAY.md` | Emails wiki comments to the corrections inbox |
| `scripts/`, `evals/` | Checks, and proof that they work: `evals/README.md` |
| `checks/` | What CI runs on every pull request: `static.py` (offline) and `smoke.py` (real proxy config, stub wiki) |

## Guardrails

- **A push to `main` deploys to production.** Work on a branch and open a PR.
- Never invent or guess a study value. Counts come from the PubMed abstract for that PMID.
- `n` and `studies_pooled` drive `design_n`, `score_reason` and `score`. Change them together, in every topic that lists the PMID.
- Do not change data only to turn a check green. Report failures you did not cause.
- No em dashes in published text.
- Do not write to the live site or Wiki.js without explicit approval. GET requests are fine.

## Commands

```sh
scripts/check_all.sh                                  # all offline checks and evals, a few seconds
scripts/check_all.sh --since origin/main --strict     # dataset part: only problems you added
python3 checks/static.py                              # CI's offline checks
python3 checks/smoke.py --caddy /tmp/caddy-bw         # CI's proxy checks, with the Caddy build described below
python3 scripts/check_live.py                         # live links, citations, lastmod (GET only, under a minute)

jq -c '.studies[] | select(.pmid == "40056718")' proxy/studies/studies.json
jq '.stats.creatine' proxy/studies/studies.json

python3 -m http.server 8765 -d proxy/studies          # Study Browser at http://localhost:8765
```

As of December 25, 2026 the dataset check passes, with 22 suspects that were read and are correct. The sitemap check
still fails on existing data; see `docs/audits/2026-12-24-agent-tooling-evals.md`. Use `--since origin/main` to see only your own.

## Validating the Caddyfile

Stock Caddy rejects it: it uses the `replace-response` module. Without Docker, download a build that has it:

```sh
curl -fsSL -o /tmp/caddy-bw 'https://caddyserver.com/api/download?os=linux&arch=amd64&p=github.com/caddyserver/replace-response'
chmod +x /tmp/caddy-bw
/tmp/caddy-bw validate --config proxy/Caddyfile --adapter caddyfile
```

## Verified means

- Study Browser or data change: load the page locally and look at the changed rows.
- Caddyfile change: validate it, run it, and `curl -sI` the affected paths.
- Sitemap change: `scripts/check_sitemap.py`, then `scripts/check_live.py`.
