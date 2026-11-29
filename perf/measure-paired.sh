#!/usr/bin/env bash
# Paired BEFORE/AFTER measurement for niteshrijal.com.
#
# Motivation: the measurement host is a shared dev box with intermittent
# background CPU load (other sessions' Android emulators and build daemons),
# which inflates Lighthouse's observed timings by up to ~0.2s for minutes at
# a time. Sequential phase runs can therefore compare a lucky phase against
# an unlucky one. This script interleaves the runs instead: both production
# builds (base commit and optimized commit) are served side by side, and for
# every page each BEFORE run is immediately followed by the AFTER run, so
# both phases sample the same ambient load.
#
# Prerequisites:
#   - Base commit built and previewed on port 4321 (run from its worktree):
#       pnpm preview --port 4321
#   - Optimized commit built and previewed on port 4322 (run from its worktree):
#       pnpm preview --port 4322
#
# Protocol per page: 3 x (BEFORE run, AFTER run), Lighthouse 13.6.0, mobile,
# simulated throttling, identical flags; median reported per phase.
# Known measurement-stack artifact: some runs report LCP = FCP + >=3s with no
# corresponding paint event in the trace (evidence: perf/lh-artifact-trace/).
# Such runs are marked PHANTOM by this script; if a page's median would rest
# on 2+ phantom runs in either phase, that page's triplet is re-run in full
# and the re-run is disclosed. Raw values of every attempt are kept.
#
# Usage: ./perf/measure-paired.sh [max-attempts]
set -euo pipefail

MAX_ATTEMPTS="${1:-3}"
LIGHTHOUSE_VERSION="13.6.0"
CHROME_FLAGS="--headless=new --no-sandbox"
BASE_BEFORE="http://localhost:4321"
BASE_AFTER="http://localhost:4322"

declare -a PAGES=(
  "home:/"
  "blog-index:/blog"
  "long-post:/blog/antigravity"
)

run_lh() { # url out
  npx --yes "lighthouse@$LIGHTHOUSE_VERSION" "$1" \
    --form-factor=mobile \
    --output=json \
    --output-path="$2" \
    --chrome-flags="$CHROME_FLAGS" \
    --only-categories=performance \
    --quiet
}

is_phantom() { # jsonfile
  node -e "
    const r = require('./$1')
    const lcp = r.audits['largest-contentful-paint'].numericValue
    const fcp = r.audits['first-contentful-paint'].numericValue
    process.exit(lcp - fcp >= 3000 ? 0 : 1)
  " 2>/dev/null && return 0 || return 1
}

for entry in "${PAGES[@]}"; do
  name="${entry%%:*}"
  path="${entry#*:}"
  for attempt in $(seq 1 "$MAX_ATTEMPTS"); do
    out_b="perf/runs-paired/before/$name-$attempt"
    out_a="perf/runs-paired/after/$name-$attempt"
    mkdir -p "$out_b" "$out_a"
    phantom_b=0
    phantom_a=0
    for i in 1 2 3; do
      echo ">>> [$name attempt $attempt run $i] before ..."
      run_lh "$BASE_BEFORE$path" "$out_b/run-$i.json"
      echo ">>> [$name attempt $attempt run $i] after ..."
      run_lh "$BASE_AFTER$path" "$out_a/run-$i.json"
      is_phantom "$out_b/run-$i.json" && phantom_b=$((phantom_b + 1)) || true
      is_phantom "$out_a/run-$i.json" && phantom_a=$((phantom_a + 1)) || true
    done
    echo ">>> [$name attempt $attempt] phantoms: before=$phantom_b after=$phantom_a"
    if [ "$phantom_b" -le 1 ] && [ "$phantom_a" -le 1 ]; then
      break
    fi
  done
done

echo "Paired runs complete under perf/runs-paired/"
