#!/usr/bin/env bash
set -euo pipefail

# @spec WRITING-004
# TLA2TOOLS must point to an absolute path for the pinned TLC jar.
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$(dirname "$0")"/{ReaderMedia,StillZoom}.{tla,cfg} "$work/"
cd "$work"
tlc() {
  java -XX:+UseParallelGC -cp "${TLA2TOOLS:?Set TLA2TOOLS to tla2tools.jar}" tlc2.TLC \
    -workers 1 -fp 0 -config "$1" "$2"
}

check() {
  local module=$1
  shift
  for witness in "$@"; do
    grep -v '^INVARIANT ' "$module.cfg" > witness.cfg
    echo "INVARIANT $witness" >> witness.cfg
    status=0
    tlc witness.cfg "$module" > trace.log 2>&1 || status=$?
    cat trace.log
    test "$status" = 12
    grep -Fq "Invariant $witness is violated" trace.log
    grep -q '^State 2:' trace.log
  done
  tlc "$module.cfg" "$module"
}

check ReaderMedia NotPauseWitness NotZoomWitness
check StillZoom NotCurrentWitness NotPreviewWitness NotUpgradeWitness
