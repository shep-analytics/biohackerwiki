#!/usr/bin/env python3
"""Run the real proxy config against a stub wiki and check what it serves.

  python3 checks/smoke.py --image IMAGE   the built proxy image (Linux, Docker)
  python3 checks/smoke.py --caddy PATH    a caddy binary with replace-response

Contacts nothing but localhost. Standard library only.
"""
from __future__ import annotations

import argparse
import gzip
import html
import http.client
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

PROXY = Path(__file__).resolve().parent.parent / "proxy"
# Padded past 512 bytes: Caddy does not compress anything smaller.
HOME = (b'<html><head><title>Biohacker Wiki | Biohacker Wiki</title>'
        b'<meta property="og:title" content="Biohacker Wiki"></head>'
        b'<body><h1>Biohacker Wiki</h1>' + b'<p>text</p>' * 100 + b'</body></html>')


sys.path.insert(0, str(PROXY))
import build_study_pages as sp  # noqa: E402


EDITED = "2026-12-24"


def study_page(page: dict, title: str | None = None) -> bytes:
    """A study page the way Wiki.js sends it: no <h1>, no canonical link, an empty og:image."""
    e = html.escape
    title = e(title or page["title"])
    return (f'<html><head><title>{title} | Biohacker Wiki</title>'
            f'<meta name="description" content="{e(page["description"])}">{sp.OG_IMAGE}</head>'
            f'<body><div id="root"><page locale="en" path="{page["path"][1:]}" title="{title}" '
            f'description="{e(page["description"])}" created-at="{page["published"]}T10:00:00.000Z" '
            f'updated-at="{EDITED}T22:00:00.000Z" author-name="Administrator">{sp.CONTENT_START}<blockquote><p>'
            f'{sp.invalid_link(page)}<strong>All studies</strong></a></p></blockquote>'
            + "<p>text</p>" * 100 + "</div></template></page></div></body></html>").encode()


STUDY_PAGES = {p["path"]: study_page(p) for p in sp.load()[0]["pages"]}
# The same page after a wiki editor renamed it, and a page the wiki no longer has.
RENAMED, GONE = 'Renamed & "quoted" title', b"<html><head><title>Not found</title></head><body>gone</body></html>"


class Wiki(http.server.BaseHTTPRequestHandler):
    """Stands in for Wiki.js: the home page everywhere but the study pages, gzipped if asked."""

    def do_GET(self):
        path, _, query = self.path.partition("?")
        body, zipped = STUDY_PAGES.get(path, HOME), "gzip" in self.headers.get("Accept-Encoding", "")
        if self.headers.get("If-None-Match"):
            self.send_response(304)
            self.end_headers()
            return
        if query == "renamed":
            body = study_page(next(p for p in sp.load()[0]["pages"] if p["path"] == path), RENAMED)
        elif query == "gone":
            body = GONE
        self.send_response(404 if query == "gone" else 200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("ETag", 'W/"stub"')
        if zipped:
            body = gzip.compress(body)
            self.send_header("Content-Encoding", "gzip")
        self.send_header("X-Stub-Path", self.path)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)

    do_HEAD = do_GET

    def log_message(self, *a):
        pass


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--image")
    mode.add_argument("--caddy")
    args = ap.parse_args()

    wiki = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Wiki)
    threading.Thread(target=wiki.serve_forever, daemon=True).start()
    port = free_port()
    env = {"PORT": str(port), "UPSTREAM": f"127.0.0.1:{wiki.server_port}"}
    failures = []

    def get(path, host="biohackerwiki.com", method="GET", **headers):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request(method, path, headers={"Host": host, **headers})
        r = c.getresponse()
        return r.status, r.headers, r.read()

    def expect(what, got, want):
        if got != want:
            failures.append(f"{what}: expected {want!r}, got {got!r}")

    with tempfile.TemporaryDirectory() as tmp:
        if args.image:
            name = f"bw-smoke-{os.getpid()}"
            cmd = ["docker", "run", "--rm", "--name", name, "--network", "host",
                   *(f"--env={k}={v}" for k, v in env.items()), args.image]
        else:
            # Point the image's /srv paths at the checkout.
            conf = (PROXY / "Caddyfile").read_text()
            for src, dest in (("/srv/brand", "brand"), ("/srv/studies", "studies"), ("/srv/seo", "")):
                conf = conf.replace(f"root * {src}\n", f'root * "{PROXY / dest}"\n')
            Path(tmp, "Caddyfile").write_text(conf)
            shutil.copy(PROXY / "study_pages.caddy", tmp)
            env |= {"XDG_DATA_HOME": tmp, "XDG_CONFIG_HOME": tmp}
            cmd = [args.caddy, "run", "--config", f"{tmp}/Caddyfile", "--adapter", "caddyfile"]
        log = open(Path(tmp, "log"), "w+")
        proc = subprocess.Popen(cmd, env={**os.environ, **env}, stdout=log, stderr=log)
        try:
            deadline = time.monotonic() + 30
            while True:
                try:
                    get("/robots.txt")
                    break
                except OSError:
                    if proc.poll() is not None or time.monotonic() > deadline:
                        log.seek(0)
                        print("error: proxy did not start\n" + log.read()[-4000:])
                        return 1
                    time.sleep(0.05)
            run_checks(get, expect, bool(args.image))
        finally:
            if args.image:
                subprocess.run(["docker", "stop", "-t", "2", name], capture_output=True)
            proc.terminate()
            proc.wait(30)
            log.close()

    for f in failures:
        print(f"error: {f}")
    print("FAIL smoke" if failures else "ok   smoke")
    return 1 if failures else 0


def run_checks(get, expect, image: bool) -> None:
    for path, status, location in (
        ("/en", 301, "/"),
        ("/en/?a=1", 301, "/?a=1"),
        ("/en/supplements/zinc?a=%2F", 301, "/supplements/zinc?a=%2F"),
        ("/s/supplements/doc/creatine-KV6RNhZuqn", 301, "/supplements/creatine"),
        ("/s/supplements", 301, "/supplements"),
        ("/peptides-research-compounds/bpc-157", 301, "/research-peptides-compounds/bpc-157"),
        ("/studies", 308, "/studies/"),
    ):
        got, headers, _ = get(path)
        expect(path, (got, headers["Location"]), (status, location))
    got, headers, _ = get("/a?b=1", host="www.biohackerwiki.com")
    expect("www /a", (got, headers["Location"]), (301, "https://biohackerwiki.com/a?b=1"))
    # No open redirect: a Location of //host or /\host would leave the site.
    for path in ("/en//evil.example", "/en/\\evil.example", "/en/%5Cevil.example", "/en/%2Fevil.example"):
        location = get(path)[1]["Location"] or "/"
        expect(f"{path} stays on the site", location[:1] == "/" and location[1:2] not in ("/", "\\"), True)

    # Homepage title: rewritten, for clients that accept gzip too.
    title = b"<title>Biohacker Wiki: Evidence-graded"
    og = b'<meta property="og:title" content="Biohacker Wiki: Evidence-graded'
    for enc in ("identity", "gzip"):
        _, headers, body = get("/", **{"Accept-Encoding": enc})
        if headers["Content-Encoding"] == "gzip":
            body = gzip.decompress(body)
        expect(f"/ title ({enc})", (title in body, og in body, b"<h1>Biohacker Wiki</h1>" in body),
               (True, True, True))
    expect("/supplements body is untouched", get("/supplements")[2], HOME)

    # Study pages: the server HTML carries what Wiki.js only adds in the browser, or not at all.
    cfg, stats = sp.load()
    for page in cfg["pages"]:
        path = page["path"]
        for enc in ("identity", "gzip"):
            status, headers, raw = get(path, **{"Accept-Encoding": enc, "If-None-Match": 'W/"stub"'})
            body = (gzip.decompress(raw) if headers["Content-Encoding"] == "gzip" else raw).decode()
            what = f"{path} ({enc})"
            expect(f"{what} encoding", headers["Content-Encoding"], "gzip" if enc == "gzip" else None)
            expect(f"{what} status, ETag", (status, headers["ETag"]), (200, None))
            if headers["Content-Length"]:
                expect(f"{what} Content-Length", headers["Content-Length"], str(len(raw)))
            expect(f"{what} h1", re.findall(r"<h1[^>]*>(.*?)</h1>", body), [html.escape(page["title"])])
            expect(f"{what} canonical", re.findall(r'<link rel="canonical" href="([^"]*)">', body),
                   ["https://biohackerwiki.com" + path])
            found = re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S)
            expect(f"{what} JSON-LD", [json.loads(x) for x in found], [sp.json_ld(page, cfg, stats)])
            expect(f"{what} dates", re.findall(r'<time datetime="([^"]*)">([^<]*)</time>', body),
                   [(page["searched"], page["searched"]), (EDITED, EDITED)])
            expect(f"{what} byline, methods, og:image, browser link",
                   [s in body for s in ("Compiled by", 'href="/about/study-scores"', 'href="/about/evidence-levels"',
                                        '<meta property="og:image" content="https://biohackerwiki.com/brand/og-card.png">',
                                        sp.invalid_link(page).replace("is-invalid-page", "is-valid-page"))],
                   [True] * 5)
            expect(f"{what} leftovers", [s in body for s in (sp.OG_IMAGE, "is-invalid-page", "\\{", "\\}", "$1")], [False] * 5)
        # After a rename in the wiki the <h1> follows, and the JSON-LD, which would name the old title, is left out.
        body = get(path + "?renamed")[2].decode()
        expect(f"{path} renamed", (re.findall(r"<h1[^>]*>(.*?)</h1>", body), "application/ld+json" in body),
               ([html.escape(RENAMED)], False))
        status, _, body = get(path + "?gone")
        expect(f"{path} gone", (status, body), (404, GONE))
        status, headers, _ = get(path, method="HEAD")
        expect(f"{path} HEAD", (status, headers["Content-Length"]), (200, None))
    expect("a page next to a study page is untouched", get("/lifestyle-protocols/pilates")[2], HOME)

    _, headers, _ = get("/supplements/zinc")
    expect("canonical", headers["Link"], '<https://biohackerwiki.com/supplements/zinc>; rel="canonical"')
    expect("page robots tag", headers["X-Robots-Tag"], None)
    _, headers, _ = get("/t/sleep")
    expect("tag page", (headers["X-Robots-Tag"], headers["Link"]), ("noindex, follow", None))

    for path, ctype, source in (
        ("/robots.txt", "text/plain; charset=utf-8", "robots.txt"),
        ("/sitemap.xml", "application/xml; charset=utf-8", "sitemap.xml"),
        ("/studies/", "text/html; charset=utf-8", "studies/index.html"),
        ("/studies/studies.json", "application/json", "studies/studies.json"),
        ("/static/manifest.webmanifest", "application/manifest+json", "brand/manifest.webmanifest"),
        ("/brand/mark.svg", "image/svg+xml", "brand/mark.svg"),
        ("/brand/og-card.png", "image/png", "brand/og-card.png"),
        ("/brand/logo.png", "image/png", "brand/logo.png"),
        ("/favicon.ico", None, "brand/favicon.ico"),
        ("/_assets/favicons/favicon-16x16.png", "image/png", "brand/mark-16.png"),
        ("/_assets/favicons/favicon-32x32.png", "image/png", "brand/mark-32.png"),
        ("/_assets/favicons/apple-touch-icon.png", "image/png", "brand/mark-180.png"),
        ("/_assets/favicons/android-chrome-192x192.png", "image/png", "brand/mark-192.png"),
        ("/images/favicon-16.png", "image/png", "brand/mark-16.png"),
        ("/images/favicon-32.png", "image/png", "brand/mark-32.png"),
        ("/apple-touch-icon.png", "image/png", "brand/mark-180.png"),
    ):
        status, headers, body = get(path)
        expect(path, (status, body == (PROXY / source).read_bytes()), (200, True))
        if ctype:
            expect(f"{path} type", headers["Content-Type"], ctype)
    # Every icon the web manifest names must be one of ours, not the wiki's.
    for icon in json.loads((PROXY / "brand/manifest.webmanifest").read_text())["icons"]:
        size = icon["sizes"].split("x")[0]
        expect(icon["src"], get(icon["src"])[2] == (PROXY / f"brand/mark-{size}.png").read_bytes(), True)
    _, headers, _ = get("/studies/studies.json", **{"Accept-Encoding": "gzip"})
    expect("studies.json is compressed", headers["Content-Encoding"], "gzip")

    if image:  # these files are generated by the Dockerfile
        for enc in ("gzip", "zstd"):
            _, headers, body = get("/studies/studies.json", **{"Accept-Encoding": enc})
            # Compressing on the fly drops Content-Length; a prebuilt copy keeps it.
            expect(f"studies.json prebuilt {enc}",
                   (headers["Content-Encoding"], headers["Content-Length"], headers["Content-Type"]),
                   (enc, str(len(body)), "application/json"))
            if enc == "gzip":
                expect("studies.json gzip content", gzip.decompress(body) == (PROXY / "studies/studies.json").read_bytes(), True)
        data = json.loads((PROXY / "studies/studies.json").read_text())
        for name, rows in (("first", 100), ("all", len(data["studies"])), ("t/creatine", data["stats"]["creatine"]["listed"])):
            path = f"/studies/data/v1/{name}.json"
            status, headers, body = get(path)
            expect(path, (status, headers["Content-Type"], json.loads(body)["count"]), (200, "application/json", rows))
            status, headers, body = get(path, **{"Accept-Encoding": "gzip, deflate, br, zstd"})
            expect(f"{path} prebuilt br", (status, headers["Content-Encoding"], headers["Content-Length"]),
                   (200, "br", str(len(body))))
        expect("unknown topic file", get("/studies/data/v1/t/nope.json")[0], 404)
        want = {"studies": len(data["studies"]), "topics": len(data["stats"]), "generated": data["generated"]}
        expect("/studies/summary.json", json.loads(get("/studies/summary.json")[2]), want)


if __name__ == "__main__":
    sys.exit(main())
