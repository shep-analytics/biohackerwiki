# Slop audit, 2026-12-24 (pass 1 of 5)

Base commit: `92ab2e0`. Branch: `holiday-audit/1-slop-audit`. Line numbers below refer to the base commit.

## Summary

- The repo is small and mostly free of junk. The worst cruft is in the docs: the README still described an unlaunched Outline site, and the article template and contributor rules no longer match the live wiki.
- The Caddyfile had one directive that did nothing, with a comment explaining it backwards, and 13 copy-pasted handler bodies. It also had a quoting style that `caddy fmt` turns into an invalid config. All are fixed, and Caddy compiles the old and new files to identical JSON.
- One file was deleted: `proxy/studies/logo.svg`, the retired logo. **This is the one intended change to live URLs:** `/studies/logo.svg` returns 200 today and will return 404 after a deploy.
- There are no tests and no `.github/workflows`, so there were no fake tests to find. Nothing checks a change before Railway deploys it.
- `studies.json` was not touched.

## Method

Every tracked file was read, except `studies.json`, which was checked with `jq` queries. File references were mapped across the Dockerfile, Caddyfile, `index.html`, sitemap and four live pages (`/`, `/supplements/creatine`, `/supplements/creatine/studies`, `/about/how-to-contribute`). The live site was only read, with GET and HEAD requests.

Caddy v2.11.9 came from `caddyserver.com/api/download` with the replace-response module. `caddy build-info` shows module commit `80962887e4c6`, the commit the Dockerfile pins.

## Findings: fixed

| # | Finding | Evidence | Confidence |
|---|---|---|---|
| 1 | README said "Coming soon — hosted on Outline" and gave Outline deploy steps. | `README.md:7`, `README.md:24-33`; the Caddyfile proxies to `wikijs.railway.internal` (`proxy/Caddyfile:18`) and the site is live. | High |
| 2 | `order replace before encode` had no effect, and its comment was backwards. The module already registers its own order (`After, "encode"` in its `caddyfile.go`). In this file `encode` is at site level and `replace` is inside a `handle`, so `replace` is always inside `encode`. | `proxy/Caddyfile:3-6`. Removing it leaves the compiled JSON identical. In a flat test config, "before" failed to rewrite the title for a gzip client and "after" worked. | High |
| 3 | The `og:title` rewrite used backtick quotes, which `caddy fmt` (v2.11.9) splits across lines. The formatted base file fails to load with "wrong argument count". Now uses escaped double quotes. | `proxy/Caddyfile:259` | High |
| 4 | 11 handlers repeated `rewrite` + `import brand`; robots and sitemap repeated the same four lines. Now two snippets, `icon` and `seo`. | `proxy/Caddyfile:149-160`, `183-236` | High |
| 5 | Six named matchers held a single path and were used once. Now inline. | `proxy/Caddyfile:183,188,193,198,207,254` | High |
| 6 | Retired hexagon logo, not referenced by anything checked. Its last use was removed in `db010a0`. | `proxy/studies/logo.svg` | High |
| 7 | Leftover CSS for a "SAMPLE DATA" banner whose element is gone, an unused `id="scoreLink"`, and a mobile `th{top:56px}` that repeats the base rule. | `proxy/studies/index.html:20,44,50` | High |
| 8 | `loc_for()` had an unreachable home-page branch: its only caller skips empty and `home` paths first. Inlined. | `proxy/build_sitemap.py:50-53`, caller at `73-75` | High |
| 9 | Study Browser README mentioned Outline and a copy command using one machine's `/workspace` path. | `proxy/studies/README.md:2-3` | High |

## Findings: reported, not changed

| # | Finding | Evidence | Confidence | Why it was left |
|---|---|---|---|---|
| 10 | The repo's article template contradicts the live one. It has dosing and timing sections, "User Experiences" and emoji ratings. The live template bans recommendations and emoji. | `templates/article-template.md:3,44-54,82-88`; `/about/article-template` | High | Editorial policy. The README now links the live pages as the current rules. |
| 11 | CONTRIBUTING says to create an account with Google. Live registration is disabled, and the live guide says editors may be invited. | `CONTRIBUTING.md:9`; `/register` returns 500 "Registration is disabled" | High | Same |
| 12 | GOVERNANCE uses a three-level emoji evidence scale. The live site uses four levels: Strong, Moderate, Limited, Very limited. | `GOVERNANCE.md:30-33`; `/about/evidence-levels` | High | Same |
| 13 | `studies.json` carries fields the page does not need. All 26,684 `url` values can be built from `pmid`, and `studies_pooled` is never read by the page. | See sizes below | High | Data file, publicly downloadable |
| 14 | `studies.json` is pretty-printed. | See sizes below | High | Better done in the Dockerfile, as a performance change |
| 15 | `proxy/studies/README.md` is served publicly because the Dockerfile copies the whole folder. | `proxy/Dockerfile:16`; `/studies/README.md` returns 200 | High | Harmless; a one-line `.dockerignore` fixes it |
| 16 | `brand/logo.svg` and `brand/logo.png` are not referenced in the repo or on the pages checked. | Reference search | Medium | Current branding; may be used in email or social profiles |
| 17 | `/images/*` icon routes and `/static/manifest.webmanifest` look like Outline leftovers. Wiki.js links `/_assets/manifest.json`, and only our own unlinked manifest points at `/images/icon-*`. | `proxy/Caddyfile:207-236` | Medium | Old bookmarks or installed apps may still request them; check access logs |
| 18 | 39 legacy redirects appear twice, as `/s/<section>/doc/<slug>` and `/doc/<slug>`, always with the same target. | `proxy/Caddyfile:52-129` | High | Merging needs a regex that would match more URLs than today |
| 19 | `header_up Host {host}` probably repeats Caddy's default. | `proxy/Caddyfile:20` | Medium | `{host}` drops any port, so it is not strictly identical |
| 20 | The analytics snippet skips admin paths, but this page is only served under `/studies/`, so the check never matches. | `proxy/studies/index.html:3` | High | Appears to be a copy of the wiki's snippet; harmless |

Not junk, though it looks like it: the `/favicon.ico` rewrite to `/favicon.ico`. Caddy path matching ignores case, so the rewrite is what makes `/FAVICON.ICO` work.

### Bugs noticed along the way (not fixed)

- Topic, Design and Finding column headers look clickable, but clicking one only reverses the current sort (`proxy/studies/index.html:94`).
- `/_assets/favicons/safari-pinned-tab.svg` returns a PNG, because the catch-all icon route answers it (`proxy/Caddyfile:198`).
- Wiki.js's own `/_assets/manifest.json` still names the app "Wiki.js".

### `studies.json` sizes

| Version | Command | Bytes | Piped through `gzip -c` |
|---|---|---:|---:|
| As committed | `wc -c` | 21,364,693 | 4,492,992 |
| Minified | `jq -c .` | 19,205,727 | 4,382,128 |
| Minified, without the two fields | `jq -c '.studies\|=map(del(.url,.studies_pooled))'` | 17,301,743 | 4,172,159 |

After compression the saving is small.

## Verification

| Check | Result |
|---|---|
| `caddy adapt` on the old and new Caddyfile, both saved under the same path, then `jq -S .` and `cmp` | Identical, 71,753 bytes. This is the equivalence proof: Caddy runs the compiled JSON. |
| `caddy validate --config proxy/Caddyfile --adapter caddyfile` | Valid configuration |
| `caddy fmt proxy/Caddyfile` compared with the file | No changes needed |
| Old and new config run side by side against a stub upstream: 129 paths, each with identity and gzip, comparing status, headers (except Date) and body | 258 comparisons, 0 differences |
| Study Browser before and after in headless Chrome, 1280 and 390 px wide, creatine filter | Screenshots byte-identical |
| Inline scripts in `index.html` | Unchanged; `node --check` passes on both |
| Old and new `build_sitemap.py` on 104 made-up page records | Same output |
| `python3 -m py_compile`, `sh -n` on both shell scripts, `jq empty` on both JSON files | Pass |
| Dockerfile COPY sources and icon files named in the Caddyfile | All exist |

To repeat the main check:

```sh
mkdir -p /tmp/c && for r in 92ab2e0 HEAD; do git show $r:proxy/Caddyfile > /tmp/c/Caddyfile
caddy adapt --config /tmp/c/Caddyfile --adapter caddyfile | jq -S . | sha256sum; done
```

Not run: the Docker image build (no Docker here), `shellcheck` (not installed), and `relay.sh` against a database (syntax check only; the file is unchanged). The runtime comparison used local folders for `/srv` and the stub in place of Wiki.js and Umami.

## Risks

- `/studies/logo.svg` will return 404. An external page linking to it directly would lose the image.
- The Dockerfile uses the floating `caddy:2` tags, so a deploy may use a different Caddy version than the one tested. That is already true today.

## Recommended follow-ups

1. Decide whether the repo's template, CONTRIBUTING and GOVERNANCE should be rewritten to match the live pages or replaced with links (10-12).
2. Add a small CI workflow: build the image, run `caddy validate`, `sh -n`, `py_compile` and `jq empty`.
3. Fix the column headers that do not sort.
4. Check access logs for `/images/*`, `/static/*` and `/brand/logo.*`, then remove what is unused (16-17).
5. Add a `.dockerignore` for `studies/README.md` (15), and consider minifying the JSON at build time (14).
