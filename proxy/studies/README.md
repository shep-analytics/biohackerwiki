# Study browser (/studies)

Static page served by the proxy at `/studies/`; requests never reach Wiki.js.

## Format

`studies.json` is `{generated, definition, stats, studies}`:

- `stats`: `{topic: {found, listed}}`. `listed` must equal the number of rows for that topic.
- `studies[]`: `topic, pmid, title, first_author, year, journal, design, n, studies_pooled, design_n, score, score_reason, finding, url`, plus `searched` on topics added since November 3, 2026. `year` and `pmid` are strings. `n` and `studies_pooled` are positive integers or null.
- One paper can appear under several topics, one row each.

The Docker build runs `proxy/build_studies.py`, which derives these from `studies.json` (do not commit them):

- `summary.json`: study and topic counts plus `generated`, used by the home page.
- `studies.json.gz` and `studies.json.zst`: precompressed copies that Caddy serves to anyone downloading the dataset, and to the page if it has to fall back to the full file.

## Load files (`data/v1/`)

The page does not download `studies.json`. The Dockerfile runs `proxy/build_study_browser.py`, which splits it into `first.json` (default first page and filter options), `t/<topic>.json` (one topic) and `all.json` (every row, by column), each with a `.br` copy. They are not committed; updating `studies.json` is still the only step. The build fails if a value in them differs from `studies.json`.
- `studies.json` keeps its URL and format, and the page falls back to it when `data/v1/` is missing.
- If the page starts showing a new field, add it to `PLAIN` or `INDEXED` in the script. If the file layout changes, use a new `data/v2/` path so pages already cached in browsers keep working.
- Local copy: `python3 proxy/build_study_browser.py proxy/studies/studies.json proxy/studies/data/v1` (git-ignored).

## Updating data

The search and extraction script is not in this repo. It writes `/workspace/bw-studies/studies.json` in the environment that runs it, and that file is copied here.

`n` and `studies_pooled` feed three other fields. When you correct either one, also update, in every topic that lists the PMID:

1. `design_n`, the text shown in the Size column.
2. `score_reason`: `+large` is 15 or more studies or 5,000 or more participants, `-few` is under 5 studies, `+n200`, `-n<30` and `-n?` are for trials. Full rules: https://biohackerwiki.com/about/study-scores
3. `score`, the sum of `score_reason`, limited to 1 to 5.

Then run:

```sh
python3 scripts/check_studies.py --since origin/main --strict
```

It prints the expected score for any row that was missed. Read the abstract for each suspect.

Also run `python3 checks/static.py` from the repo root. CI runs it on every pull request.

A push to `main` redeploys the proxy.
