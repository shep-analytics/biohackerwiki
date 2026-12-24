# Test and CI cleanup, 2026-12-24

Pass 4 of 5. Branch `holiday-audit/4-test-ci-cleanup`, based on `92ab2e0`.

## Summary

- The repo had no tests, no CI and no lint. There was nothing flaky or redundant to remove.
- Added two check scripts (standard library Python) and one GitHub Actions workflow.
- The checks found wrong numbers in the published study data. No evidence data was changed.

## Baseline

| Question | Result | Command |
|---|---|---|
| Workflows | none, no `.github` directory | `ls -a .github`, `gh workflow list` |
| Test files | none | `git ls-files` |
| Check time and flakiness | nothing to measure | |

Existing scripts, read for hidden checks:

- `Dockerfile`: `jq` fails the image build if `studies.json` is not valid JSON. This was the only check, and it ran at deploy time.
- `build_sitemap.py`: filters pages, validates nothing.
- `relay.sh`: guards its own environment, comment ids and HTTP status at run time. These are not tests.
- `start.sh`: restarts the relay if it exits. No checks.

## Findings

### 1. Review rows show records retrieved instead of studies pooled (live)

189 rows (181 distinct PMIDs) have `studies_pooled` over 1000. I compared a random 12 of the 181
with their PubMed abstracts, and all 12 hold the number of records searched. Examples:

| PMID | Dataset | Abstract |
|---|---|---|
| 26551407 | 1775 | "Of the 1775 identified studies, 10 were included in the meta-analysis" |
| 30239008 | 1444 | "Out of 1444 studies, nine met the inclusion criteria" |
| 32702250 | 1040 | "Of the 1040 screened studies, 50 studies met the inclusion criteria" |

All 189 rows carry `+large` in `score_reason`, so their scores may be too high as well. Values
under 1000 may have the same problem; I did not sample them. Commit `92ab2e0` fixed 309 rows, all
of which held a year-like number, so it did not reach these.

### 2. Participant counts cut off at a thousands space (live)

Six PMIDs have a different `n` under different topics. In all six the abstract writes the number
with a space, and one topic kept only the first part:

| PMID | Cut off | Abstract |
|---|---|---|
| 41664890 | 34 | 34 367 |
| 42670242 | 41 | 41 381 |
| 40189856 | 26 | 26 894 |
| 41071055 | 16 | 16 242 |
| 39761578 | 15 | 15 491 |
| 41424191 | 352 | 352 743 |

These were caught only because the paper appears under two topics. Papers listed once can have the
same error unseen.

### 3. The same paper disagrees with itself

31 PMIDs have a different `studies_pooled` under different topics, and 27 have a different score.
Example: 34407851 scores 3 under metformin and 5 under inositol and berberine.

### 4. Smaller points

- Two rows have `studies_pooled` 0 (40576703, 1824675). It should be a count or null.
- 12 rows have no first author. PubMed lists none for any of them, so blanks are allowed.
- One row has year 2027 (42924998). PubMed gives the same year, so next year's date is allowed.
- `/en/\x` does redirect, although a Caddyfile comment says it is not matched. Caddy encodes the
  backslash, so the result is `/%5Cx`, which stays on the site.
- The Caddyfile comment on `order replace before encode` is inaccurate. The title rewrite is inside
  a nested block, so compression wraps it with either order. Behavior is correct.
- `README.md` still says the wiki is "Coming soon" on Outline.

## Changes

- `checks/static.py`: offline checks.
  - Study data: keys, field types, score 1-5, PMIDs, URLs, years, duplicates, per-topic counts,
    displayed size against the numbers behind it, and no year in `studies_pooled`.
  - Sitemap: valid XML, URLs on `https://biohackerwiki.com`, no duplicates, a studies page for every topic.
  - `build_sitemap.py` leaves out private, unpublished and template pages.
  - Dockerfile `COPY` sources, `sh -n`, shellcheck, Study Browser script syntax, markdown links.
- `checks/smoke.py`: runs the real proxy config against a stub wiki. Covers redirects, open-redirect
  safety, the homepage title rewrite, canonical and robots headers, static files, icons and compression.
  With the built image it also checks `summary.json`.
- `.github/workflows/checks.yml`: both scripts on pull requests and pushes to `main`. Read-only
  token, actions pinned to commits, superseded runs cancelled, Docker layers cached. It never pushes
  an image or deploys.
- `proxy/studies/README.md`: one line on running the check before committing data.

### Why findings 1 to 3 warn instead of fail

Failing would block every pull request until the data is corrected, which is outside this pass.
Each known defect has a ceiling equal to today's count: the count can fall, but a new bad row
fails the check. Lower the ceilings in `KNOWN_DEFECTS` as rows are fixed. A year in
`studies_pooled` fails outright, because no such rows remain.

## Verification

| Check | Result |
|---|---|
| `CI=1 python3 checks/static.py` (shellcheck 0.12.0) | pass, 5 warnings |
| `python3 checks/smoke.py --caddy ./caddy` (Caddy 2.11.9) | pass |
| `caddy validate --adapter caddyfile --config proxy/Caddyfile` | valid |
| `actionlint` 1.7.12, `python3 -m py_compile`, `jq empty` | pass |
| Each script run 10 times | 0 failures |
| GitHub Actions, run 51679424591 (`gh pr checks`) | both jobs pass, including the built image |
| 35 deliberate breakages, one at a time | 34 caught |

The uncaught breakage was swapping the `replace`/`encode` order, which does not change behavior (finding 4).

### Timing

| | Before | After, local | After, GitHub |
|---|---|---|---|
| `static.py` | none | 3.0 to 6.5 s | 2 s (job 6 s) |
| `smoke.py` | none | 1.9 to 4.8 s | 1 s (job 3 min 41 s, of which 191 s is the first uncached image build) |

Local times are from 10 runs each on a shared machine under heavy load (load average over 100 on 12 cores).

## Run locally

```sh
python3 checks/static.py
docker build -t bw-proxy proxy && python3 checks/smoke.py --image bw-proxy
```

Without Docker, use a Caddy binary that includes `replace-response`:
`python3 checks/smoke.py --caddy ./caddy`. If node or shellcheck is missing, the check is reported
as skipped locally and fails in CI.

## Risks

- The proxy job needs Docker Hub, the Alpine mirror and, on a cold cache, GitHub and the Go module
  proxy. An outage there fails the job.
- The base images use moving tags (`caddy:2-alpine`), so a new Caddy release can change results
  without a commit. The deployed image has the same exposure.
- A real review pooling 1,900 to 2,027 studies would fail the year check. None exists today.

## Not done

- Correct the rows in findings 1 to 3 and rescore them; fix the extraction step that reads the abstracts.
- Sample `studies_pooled` values under 1000, and `n` on papers listed under one topic.
- Make the checks required on `main` (a repository setting).
- Test `relay.sh` against a real Postgres and a fake Resend endpoint. It has only syntax and lint coverage.
- Update the README and the two Caddyfile comments.
