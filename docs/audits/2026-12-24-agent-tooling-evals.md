# Agent tooling and evals audit (pass 5 of 5)

December 24, 2026. Branch `holiday-audit/5-agent-tooling-evals`, based on `92ab2e0`.

## Summary

- **The December 24 study-count fix left 167 rows with a wrong score.** It corrected `studies_pooled` but did not recompute `score`. All 167 are too high.
- **The fix covered one of several misparses.** 494 review rows still show 200 or more "studies pooled", and in a hand-read sample 24 of 28 were wrong. 34 rows still take a participant count from the name COVID-19.
- **Cause:** the extraction script was improved in November, but reviews in the first 36 topics were never run through it again. The script is not in this repo.
- 47 sitemap `lastmod` dates are older than the live pages. Internal links and citations on the live site are all fine.
- This branch adds five checks, 38 eval cases, `AGENTS.md` and `CLAUDE.md`, and corrects the README. **No data values were changed**, so the dataset, sitemap and text checks fail today.

## Method

- Read every Claude Code transcript under `~/.claude/projects/` that mentions the wiki, read-only.
- Compared `studies.json` before and after each correction commit.
- Recomputed scores from the rules at https://biohackerwiki.com/about/study-scores.
- Fetched 101 PubMed abstracts and compared them with stored counts in rows that looked wrong.
- Crawled the 107 sitemap URLs on the live site with GET requests.

## What the session history shows

**The history is thin.** Seven transcripts mention the project, and none covers earlier work on the wiki.

| Session | Content |
|---|---|
| `1f812c02-bcd9-4176-87ec-8a7315b7e645.jsonl`, `a2a3e489-b517-4f86-a0d7-3732ed06d50a.jsonl` | Smoke tests: "Reply with exactly: OPUS_OK" |
| `0201f7c9-bf35-42f0-8ba6-c63265a88510.jsonl` (pass 1), `25166510-248d-4e38-8210-fc83d4e41ad4.jsonl` (pass 2), `d1d7ffbf-17c9-4e35-9ba0-6ac801975b7c.jsonl` (pass 3), `58df21eb-e6b8-4ac5-ac08-8f1b83acbc84.jsonl` (pass 4) | Today's sibling audits, still running when read |
| `7bd208fe-6cd9-4535-9a80-a4749e038d35.jsonl` | This session |

Earlier data work was done elsewhere: `proxy/studies/README.md` points to `/workspace/bw-studies/`, which does not exist on this machine. Transcripts from other AI tools were out of scope. The git history is therefore the main evidence for recurring failures.

The four sibling sessions do show the same rediscovery each time:

- All four spent their first four calls reading the Caddyfile and probing for tools, for example `which caddy docker shellcheck node jq`.
- All four downloaded a custom Caddy build, because Caddy is not installed and the stock build lacks `replace-response`.
- All four wrote one-off scripts or queries to profile `studies.json`.
- Two hit `cat: .gitignore: No such file or directory`. There was no `.gitignore`, `CLAUDE.md`, test suite or CI on `main`.

## Findings

### 1. Counts were corrected but scores were not

`score_reason` contains `+large` for 15 or more studies or 5,000 or more participants, and `-few` for under 5 studies. Before `92ab2e0`, one row in the file broke those rules. After it, 168 do.

- 167 come from `92ab2e0`: 166 kept an unearned `+large`, and 21 lack `-few` (20 rows have both problems).
- The other is PMID 40056718, corrected by hand in `1c201a6`. It should gain `+large`.
- Example: PMID 37568063 went from 2023 studies to 3 but is still `MA +large`, 5 out of 5. The rules give 3.
- The Study Browser sorts by score by default, so these rows rank too high.

Command: `python3 scripts/check_studies.py --rule score-stale --limit 0`

### 2. More study counts are wrong than the fix covered

`92ab2e0` targeted values that look like years. Reading the abstracts for random samples:

| Stored `studies_pooled` | Rows sampled | Wrong |
|---|---|---|
| 500 or more | 14 | 13 |
| 200 to 499 | 14 | 11 |

Three separate parser errors:

- **Records retrieved:** PMID 38502519 stores 1759. The abstract says "From initially screened 1759 articles, 8 studies (557 individuals) were analysed."
- **Number cut at the thousands separator:** PMID 21365647 stores 661. The abstract says 2,661 articles.
- **Patients counted as studies:** PMID 32434488 stores 910. The abstract says 910 patients in 10 trials.

Smaller counts are affected too. Of 12 sampled between 100 and 199, several were records retrieved, such as PMID 41684077: "yielded 142 studies, of which 14 were included".

### 3. Participant counts in reviews were never re-extracted

Commit `26d9433` re-extracted `n` "for all RCTs". Reviews kept the old values:

- 34 rows have `n` of 19 or 2019 from "COVID-19" or "coronavirus disease 2019". All 10 sampled were wrong. 32 are reviews and 2 are RCTs.
- 123 reviews have fewer participants than studies, which is impossible. PMID 21205121 stores 11, and the abstract says 11 301.
- 16 more rows have `n` close to the publication year. With the 2 RCTs above, all 18 were read, and 17 were dates. PMID 34504643 really has 2019 patients.

### 4. The same paper has different values in different topics

37 PMIDs disagree with themselves. PMID 41664890 has `n` of 34 under semaglutide and 34367 under tirzepatide. This points to the cause, and the batches confirm it:

| Extraction batch | Reviews | `studies_pooled` of 200 or more |
|---|---|---|
| First 16 topics | 3,057 | 171 |
| November 3 | 4,816 | 321 |
| November 24 and later | 842 | 2 |

### 5. Sitemap dates are stale

- 47 pages were updated on December 24 but have older `lastmod` values.
- `/studies/` says December 15, and its data changed December 24.
- All 46 topics have a studies page listed, and no linked article is missing from the sitemap.

### 6. Smaller items

- `studies_pooled` is 0 in 2 rows (PMIDs 40576703 and 1824675). It should be null or a positive number.
- One finding contains an em dash (PMID 41915083).
- 41 RCT rows have 3 or fewer participants. Treat these as leads to check, not confirmed errors.
- `generated` still says December 8, and the Study Browser shows that as its update date.
- 24 non-randomized trials use the code `NRT` with a score of 1. The public scoring page does not list that code.
- README said the wiki was "Coming soon" on Outline.
- `CONTRIBUTING.md` and `GOVERNANCE.md` contain em dashes. They were left alone, and the text check does not cover them.

In total, 807 of 26,684 rows break a rule or need a look, not counting cross-topic disagreements.

## Changes made

- `AGENTS.md`: file map, guardrails, tested commands, and the Caddy download that every session had to rediscover. `CLAUDE.md` imports it, so there is one copy.
- `scripts/`: `check_studies.py`, `check_sitemap.py`, `check_links.py`, `check_text.py`, `check_live.py`, and `check_all.sh` to run the offline ones together.
- `evals/`: 38 cases that replay real rows from before and after each fix, plus seeded defects. `evals/README.md` explains how to run and extend them.
- `proxy/studies/README.md`: which fields depend on `n` and `studies_pooled`, and how to correct a count.
- `README.md`: Outline instructions replaced with the real setup, em dashes removed.
- `.gitignore`: Python cache files.

There is no list of accepted failures. `--since origin/main` compares against git and shows only the problems a change adds.

## Verification

| Command | Result |
|---|---|
| `python3 evals/run.py` | Pass, 38 of 38 |
| `python3 scripts/check_studies.py` | **Fail**: 391 failures, 551 suspects |
| `python3 scripts/check_sitemap.py` | **Fail**: 1 (`/studies/` date) |
| `python3 scripts/check_links.py` | Pass |
| `python3 scripts/check_text.py` | **Fail**: 1 (PMID 41915083) |
| `python3 scripts/check_live.py` | **Fail**: 47 stale dates. 106 articles and 2,761 distinct internal links, 0 broken. 29 seconds |
| `python3 scripts/check_studies.py --since origin/main --strict` | Pass, this branch adds no problems |
| Same command on a copy with a search year, a duplicate row and a wrong type added | Fails as intended, 5 new failures |
| `python3 scripts/check_studies.py --file <92ab2e0^ data>` | 303 year-like counts, against 0 now |
| `caddy validate --config proxy/Caddyfile --adapter caddyfile` (custom build) | Valid configuration |
| `python3 -m http.server 8765 -d proxy/studies`, then `curl` | Page and data both return 200 |
| `sh -n`, `jq empty`, Python syntax check for 3.9 | Pass |

Not run: `shellcheck` and Docker, which are not installed here. The Study Browser was not opened in a browser, and this branch does not change it.

## Risks

- `check_all.sh` fails until the data is corrected. As a CI gate, use `check_studies.py --since origin/main`. The sitemap and text checks have no such option.
- Suspect rules flag some correct rows, so read the abstract before changing one.
- `check_live.py` depends on Wiki.js page markup. It exits 2 if it finds no article text.
- The score check copies the published rules. If those change, update both.
- Merging to `main` may trigger a Railway redeploy even though no served behavior changes.

## Recommended follow-ups

1. Re-run the current extraction script on reviews in the first 36 topics, recompute scores, then regenerate the affected wiki studies pages. This removes findings 1 to 4 at the source. If it has to wait, the 168 scores can be recomputed now without reading any abstracts.
2. Move the extraction and scoring script into this repo, so a corrected count cannot skip rescoring.
3. Rebuild the sitemap from a fresh Wiki.js page list.
4. Decide whether `generated` means the search date or the last correction, and add `NRT` to the public scoring page.
5. Have the CI from pass 4 call these scripts, and drop any overlap.
6. Merge pass 1 first. Both branches edit `README.md` and `proxy/studies/README.md`, so expect a small conflict there.
7. Check the separate open dataset (v1.1.0) for the same errors. It was not examined here.
