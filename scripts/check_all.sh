#!/bin/sh
# Run every offline check and the evals in parallel, then print each result.
# Exit 0 if all pass, 1 if any fail. Arguments go to check_studies.py:
#   scripts/check_all.sh --since origin/main --strict
cd "$(dirname "$0")/.." || exit 2
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1

run() {
	name=$1
	shift
	"$@" >"$tmp/$name.out" 2>&1
	echo $? >"$tmp/$name.code"
}

run studies python3 scripts/check_studies.py "$@" &
run sitemap python3 scripts/check_sitemap.py &
run links python3 scripts/check_links.py &
run text python3 scripts/check_text.py &
run evals python3 evals/run.py &
wait

status=0
for name in studies sitemap links text evals; do
	code=$(cat "$tmp/$name.code")
	echo "== $name (exit $code)"
	cat "$tmp/$name.out"
	[ "$code" = 0 ] || status=1
done
exit $status
