# Study browser (/studies)
Static page served by the proxy, no Outline involved.
Update data: `cp /workspace/bw-studies/studies.json proxy/studies/studies.json && git commit && git push` (Railway redeploys).
Format: {generated, definition, stats:{topic:{found,listed}}, studies:[{topic, pmid, title, first_author, year, journal, design, n, studies_pooled, design_n, score 1-5, score_reason, finding, url}]}.
`studies.json` is the source and the public format. `../build_studies.py` runs in the Docker build and derives the rest (do not commit its output):
- `summary.json`: study and topic counts plus `generated`, used by the home page counts.
- `studies.json.gz` / `.zst`: precompressed copies served by Caddy.
- `data/<version>/`: compact files for the Study Browser (first page, all rows, rows per topic). Internal, not a public format. The version is a content hash, so they are cached for a year.

`index.html` also works unbuilt; it then loads `studies.json` directly.
