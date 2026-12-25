# summary.json and precompressed copies of studies.json
FROM alpine:3.20 AS studies
RUN apk add --no-cache python3 zstd
COPY build_studies.py /
COPY studies/studies.json /studies/studies.json
RUN python3 /build_studies.py /studies /out

# Official Caddy plus one module, replace-response, for the homepage <title>
# rewrite in the Caddyfile. Pinned to a commit (the module has no releases).
FROM caddy:2-builder-alpine AS caddy
RUN xcaddy build --with github.com/caddyserver/replace-response@80962887e4c680abfd1b11ce1403fa8cc0fdd3d6

FROM caddy:2-alpine
COPY --from=caddy /usr/bin/caddy /usr/bin/caddy
RUN apk add --no-cache postgresql16-client curl jq
COPY Caddyfile /etc/caddy/Caddyfile
COPY brand /srv/brand
COPY studies /srv/studies
COPY --from=studies /out /srv/studies
COPY sitemap.xml robots.txt /srv/seo/
COPY relay.sh start.sh /
RUN chmod +x /relay.sh /start.sh
CMD ["sh", "/start.sh"]
