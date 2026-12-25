# Cost and performance audit, 2026-12-24

Pass 2 of 5. Branch `holiday-audit/2-cost-perf-audit`, based on `92ab2e0`. Nothing here is merged or deployed.

> **Merge note:** the Study Browser loading described here (`data/<content hash>/` files, the "Finding contains…" box,
> one-year caching) was not merged. The per-topic files from the
> 10x speedup pass (PR #5) replace it. What was merged from this pass: precompressed `studies.json`,
> the relay fix and one-day brand caching. The numbers below describe the original branch.

## Summary

The main waste was the Study Browser. Every first visit downloaded the whole dataset (4.5 MB compressed, 21.4 MB
raw) to show 100 rows, and the proxy recompressed those 21.4 MB on every request.

| | before | after |
|---|---|---|
| Study Browser first view, page + data transferred | 4,525,105 B | 23,576 B |
| Same, opened on one topic (`?topic=creatine`) | 4,525,105 B | 83,660 B |
| Same, opened on a search across all topics | 4,525,105 B | 2,680,112 B |
| `<option>` elements in the page | 25,547 | 64 |
| `studies.json`, zstd | 4,517,863 B | 2,970,652 B |
| `studies.json`, gzip | 4,754,218 B | 4,434,110 B |
| Proxy CPU per zstd `studies.json` request | about 320 ms | about 7 ms |
| Relay database connections per idle poll | 3 | 1 |
| Files under `/srv` in the image | 21.5 MB | 70.8 MB (cost of this change) |

"After" numbers are from a local Caddy, not production.

## Method

- Live site: GET/HEAD only, `curl` with different `Accept-Encoding` values, `-D -` for headers and
  `-w '%{size_download} %{time_starttransfer} %{time_total}'` for sizes and times.
- Local: the old and new Caddyfile side by side on ports 18301 and 18302, with a dummy Python upstream. The binary
  was Caddy v2.11.9 with replace-response, from caddyserver.com's download service. `/srv` paths were rewritten to a
  temporary directory.
- Browser: headless Chrome through Playwright; bytes are Chrome's `encodedDataLength` (headers included).
- The machine was busy (`uptime`: load average 120 on 12 cores), so local times are rough. Sizes are exact.

## Findings

### 1. The Study Browser downloaded everything (fixed)

`index.html` fetched `studies.json` on load, whatever the filters. It holds 26,684 rows in 46 topics.

### 2. The "Any finding" dropdown had about 25,500 entries (fixed)

It listed every distinct finding text. `jq '.studies|map(.finding)|unique|length'` gives 25,482. Those entries are whole
sentences, so the list was slow to build and not usable as a filter.

### 3. `studies.json` was compressed on every request (fixed)

Caddy's `encode` does this at a fast, low-ratio level. Twenty sequential zstd requests used 637 CPU ticks (6.37 s)
with the old config and 14 (0.14 s) with the new one, read from `/proc/<pid>/stat`.

| source | gzip | zstd |
|---|---|---|
| live (`encode`) | 4,754,218 | 4,517,863 |
| `gzip -9` / `zstd -17` | 4,430,120 | 2,970,652 |
| `zstd -19` | | 2,854,964 |

`zstd -19` used about twice the CPU of `-17` (26.7 s against 12.8 s) for 4% less, so the build uses 17.

Live medians of three requests: gzip 0.529 s, zstd 0.535 s, identity 0.766 s. Compression was already working on
HTML, JSON, sitemap and robots.

### 4. Caching (partly changed)

| path | live Cache-Control | revalidation |
|---|---|---|
| `/` (Wiki.js HTML) | none | 304 works |
| `/studies/`, `studies.json`, `summary.json` | `max-age=300` | 304 checked for the first two |
| `/sitemap.xml`, `/robots.txt` | `max-age=3600` | 304 checked for the sitemap |
| `/brand/*`, icons | `max-age=3600, must-revalidate` | ETag present |
| `/_assets/*` (Wiki.js) | `max-age=604800` | ETag present |
| `/stats/script.js` | `max-age=86400, must-revalidate` | ETag present |

- Caddy builds ETags from file time and size. If a deploy changes file times, returning visitors download
  `studies.json` again even when the data is the same. The new data files use a content hash in the URL instead.
- Brand icons rarely change but were revalidated hourly. They are now cached for a day.

### 5. Wiki.js upstream requests (no change needed)

- The homepage goes to Wiki.js on every view: median time to first byte 0.216 s over five requests. Single requests for
  static files the proxy serves itself took 0.20 to 0.22 s, so a proxy HTML cache would save little.
- The homepage is 88,689 B raw, 23,989 B gzip, 25,266 B zstd.
- The largest asset on a wiki page is Wiki.js's own `app.js`, 545,056 B gzip. It is cached for 7 days.
- The proxy asks Wiki.js for an uncompressed homepage so the title can be rewritten. This is needed.

### 6. Correction relay (fixed)

Each poll ran three `psql` processes: read the mail key, look for comments, move the watermark. At the default 60 s
that is 4,320 connections a day, nearly all idle. It now looks for comments first and stops if there are none.

### 7. Logs (no change needed)

The Caddyfile has no `log` directive, so there are no access logs. The relay logs only starts, sends and errors.

### 8. Brand assets (no change)

All files total about 74 KB. Re-encoding the PNGs with Pillow (`optimize=True`) saved 615 B, on `logo.png` only.

### 9. Image and build (not changed)

- The final stage starts from `caddy:2-alpine` and then copies a second Caddy binary over the first. The replaced
  binary still takes up space in the lower layer. The binary I tested with is 50,958,496 B, which suggests about 50 MB.
- `caddy:2-*` tags float, so a rebuild can pick up a different Caddy.

## Changes

- `proxy/build_studies.py` (new): runs in the Docker build. Writes `summary.json`, `.gz`/`.zst` copies of
  `studies.json`, and compact data files under `/studies/data/<content hash>/`.
- `proxy/Dockerfile`: the jq stage is replaced by a stage that runs that script. It adds python3 and zstd to the build
  stage only.
- `proxy/studies/index.html`: loads the first 100 rows, then one topic or all rows when the filters need them.
  Focusing a search box starts the download early. The finding dropdown is now a "Finding contains…" text box; old
  `?finding=` links still work.
- `proxy/Caddyfile`: serves the precompressed copies, caches versioned data for a year, caches brand files for a day.
- `proxy/relay.sh`: one query per idle poll.
- `proxy/studies/README.md`, `proxy/RELAY.md`: updated to match.

`studies.json` is unchanged in content, format and URL. No existing URL was removed.

## Verification

There is no test suite and no `.github/workflows` directory on main.

| check | result |
|---|---|
| `caddy validate --config proxy/Caddyfile` | Valid configuration |
| `caddy fmt --diff` | reports the homepage `replace` block, the same as on main; its suggestion would break that block, so it was not applied |
| `python3 -m py_compile`, `sh -n`, `jq empty`, inline JS parse | pass |
| `studies.json` through Caddy as zstd, gzip and identity, decoded and compared with `cmp` | identical to the source file |
| `all.json` and all 46 topic files compared with `studies.json`, field by field | match, 26,684 rows |
| New `summary.json` against the jq version | identical |
| Old and new page compared in Chrome: 14 filter URLs, 7 UI steps, 1 `?finding=` link | same rows, counts, paging and URL every time |
| Data files return 404 (page open during a deploy) | falls back to `studies.json` |
| Data request fails, then a new filter is chosen | shows an error, then recovers |
| Desktop and mobile screenshots | top of the page looks right |
| Relay, old and new, with stub `psql` and `curl` | same send; 3 queries down to 1 when idle |
| Homepage title rewrite, `/studies` and `/en/x` redirects | work |

**Not verified:** the Docker image build. Docker is not installed here. The build script, page and Caddyfile were run
outside a container. The relay was not run against a real database. `shellcheck` is not installed.

## Risks

- The new Dockerfile stage has not been built. Build it once before merging.
- The build takes longer: the script used 35 s of CPU here (146 s elapsed on the busy machine).
- The image grows by 49.4 MB, because Caddy needs the uncompressed file next to each compressed copy.
- A changed icon can take up to a day to reach returning visitors, instead of an hour.
- A missing Resend key is now logged only when a comment is waiting, not every minute.

## Follow-ups not done

1. Base the final image on plain Alpine plus the custom Caddy binary, to drop the duplicate. This needs a Docker build
   to test, and would offset about the size added here.
2. Pin the Caddy image versions.
3. Add CI that builds the image and runs `caddy validate`.
4. Self-host the Inter font. The Study Browser loads it from Google Fonts with a render-blocking stylesheet.
