# Study browser (/studies)
Static page served by the proxy, no Outline involved.
Update data: `cp /workspace/bw-studies/studies.json proxy/studies/studies.json && git commit && git push` (Railway redeploys).
Format: {generated, definition, stats:{topic:{found,listed}}, studies:[{topic, pmid, title, first_author, year, journal, design, n, studies_pooled, design_n, score 1-5, score_reason, finding, url}]}.
`summary.json` (study and topic counts plus `generated`) is generated at build time from `studies.json` by the Dockerfile and used by the home page counts.

## Load files (`data/v1/`)
The page does not download `studies.json`. The Dockerfile runs `proxy/build_study_browser.py`, which splits it into `first.json` (default first page and filter options), `t/<topic>.json` (one topic) and `all.json` (every row, by column), each with a `.br` copy. They are not committed; updating `studies.json` is still the only step. The build fails if a value in them differs from `studies.json`.
- `studies.json` keeps its URL and format, and the page falls back to it when `data/v1/` is missing.
- If the page starts showing a new field, add it to `PLAIN` or `INDEXED` in the script. If the file layout changes, use a new `data/v2/` path so pages already cached in browsers keep working.
- Local copy: `python3 proxy/build_study_browser.py proxy/studies/studies.json proxy/studies/data/v1` (git-ignored).
