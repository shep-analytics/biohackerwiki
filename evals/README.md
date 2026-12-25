# Checks and evals

Python 3.9+ standard library only. All read-only. Exit code 0 is a pass, 1 is a failure, 2 means the check could not run.

```sh
scripts/check_all.sh        # everything except check_live.py, in parallel
```

| Command | Catches |
|---|---|
| `scripts/check_studies.py` | Schema drift, duplicate rows, stale `stats`, search years or retrieved records stored as study counts, participant counts read from "COVID-19", scores not recomputed after a count was corrected, one paper with different values in two topics |
| `scripts/check_sitemap.py` | Dataset topics missing from the sitemap, duplicate, excluded or `/en` URLs, bad or future dates, `/studies/` older than the data |
| `scripts/check_links.py` | Broken links in Markdown, the Study Browser, the manifest and Caddyfile redirects |
| `scripts/check_text.py` | Em dashes in published text |
| `scripts/check_live.py` | On the live site: broken internal links and citations, linked pages missing from the sitemap, stale `lastmod`, em dashes in articles. Needs network |
| `evals/run.py` | Regressions in the checks themselves |

## FAIL and SUSPECT

`check_studies.py` reports two levels:

- **FAIL** is a contradiction, such as a review with fewer participants than studies. It always exits 1.
- **SUSPECT** is a likely misparse that a few correct rows also match, such as 200 or more pooled studies. It exits 1 only with `--strict`. Read the abstract.

There is no list of accepted failures. To see only what your change adds, compare with a git ref:

```sh
python3 scripts/check_studies.py --since origin/main --strict
python3 scripts/check_studies.py --rule score-stale --limit 0    # every row for one rule
python3 scripts/check_studies.py --json > /tmp/problems.jsonl
```

## Adding a case

`evals/run.py` replays real rows from `evals/fixtures/studies_cases.json`, taken from before and after each correction commit, plus one seeded defect per rule.
When a new kind of bad row turns up, add the row and the rules it should trigger, watch the eval fail, then add the rule.
