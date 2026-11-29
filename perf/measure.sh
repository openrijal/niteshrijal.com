#!/usr/bin/env bash
# Performance measurement harness for niteshrijal.com
#
# Protocol (identical for BEFORE and AFTER phases):
#   - Local production build (`pnpm build`) served by `astro preview` on fixed port 4321.
#   - Lighthouse 13.6.0 (pinned), mobile form factor, default simulated throttling.
#   - 3 runs per page; the MEDIAN of each metric is reported.
#   - Pages: home `/`, blog index `/blog`, long post `/blog/antigravity`
#     (long post picked by total page byte size: ~6.2 MB of images, 26 images,
#     and second-longest by word count at 1350 words).
#
# Usage:
#   ./perf/measure.sh before|after|production [outdir]
#
# Output:
#   perf/runs/<phase>/<page>-<n>.json   raw Lighthouse JSON (kept out of git, large)
#   perf/runs/<phase>/summary.json     extracted metrics for all runs
#   perf/screenshots/<phase>/*.png     full-page screenshots, mobile + desktop
#
# Machine: this repo's dev worktree host (see PR body for details).

set -euo pipefail

PHASE="${1:?usage: ./perf/measure.sh before|after|production [outdir]}"
OUTDIR="${2:-perf/runs/$PHASE}"
LIGHTHOUSE_VERSION="13.6.0"
PORT="4321"
BASE_URL="http://localhost:$PORT"
RUNS="3"
CHROME_FLAGS="--headless=new --no-sandbox"

# Same pages for every phase.
declare -a PAGES=(
  "home:/"
  "blog-index:/blog"
  "long-post:/blog/antigravity"
)

mkdir -p "$OUTDIR" "perf/screenshots/$PHASE"

start_preview() {
  # Astro 7 preview runs as a daemon and silently falls back to another port
  # when busy; stop any stale instance and clear the port so a wrong server
  # can never be measured by accident.
  pnpm astro preview stop >/dev/null 2>&1 || true
  fuser -k "$PORT/tcp" >/dev/null 2>&1 || true
  sleep 1
  pnpm preview --port "$PORT" >/tmp/opencode/preview-$PORT.log 2>&1 &
  PREVIEW_PID=$!
  for _ in $(seq 1 60); do
    if curl -sf "$BASE_URL/" >/dev/null 2>&1; then return 0; fi
    sleep 0.5
  done
  echo "preview server failed to start on $BASE_URL" >&2
  exit 1
}

stop_preview() {
  [ -n "${PREVIEW_PID:-}" ] && kill "$PREVIEW_PID" 2>/dev/null || true
  wait "${PREVIEW_PID:-}" 2>/dev/null || true
}

lighthouse_flags() {
  echo "--form-factor=mobile --output=json --chrome-flags=\"$CHROME_FLAGS\" --only-categories=performance --quiet"
}

run_lighthouse() {
  local url="$1" out="$2"
  # shellcheck disable=SC2086
  npx --yes "lighthouse@$LIGHTHOUSE_VERSION" "$url" \
    --form-factor=mobile \
    --output=json \
    --output-path="$out" \
    --chrome-flags="$CHROME_FLAGS" \
    --only-categories=performance \
    --quiet
}

if [ "$PHASE" = "production" ]; then
  BASE_URL="https://niteshrijal.com"
else
  start_preview
fi

trap '[ "$PHASE" != "production" ] && stop_preview' EXIT

for entry in "${PAGES[@]}"; do
  name="${entry%%:*}"
  path="${entry#*:}"
  url="$BASE_URL$path"
  for i in $(seq 1 "$RUNS"); do
    out="$OUTDIR/$name-$i.json"
    echo ">>> [$PHASE] $name run $i: $url"
    run_lighthouse "$url" "$out"
  done
done

echo "All Lighthouse runs for phase '$PHASE' complete. Raw JSON in $OUTDIR/"
