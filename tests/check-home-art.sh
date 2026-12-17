#!/usr/bin/env bash
# @spec specs/journal-projects.md#featured-projects
set -euo pipefail
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
jar=$dir/tla2tools.jar
if [[ -n "${TLA2TOOLS:-}" ]]; then
  cp "$TLA2TOOLS" "$jar"
else
  curl -fsSL --retry 3 -o "$jar" https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar
fi
echo "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88  $jar" | sha256sum -c -
cp specs/models/HomeArt.{cfg,tla} "$dir"
cd "$dir"
tlc() {
  java -XX:+UseParallelGC -cp "$jar" tlc2.TLC -metadir "$(mktemp -d "$dir/states.XXXXXX")" -workers 1 -config "$1" HomeArt
}
for rule in $(sed -n 's/^INVARIANT //p' HomeArt.cfg); do
  sed "s/^INVARIANT .*/INVARIANT Not$rule/" HomeArt.cfg > witness.cfg
  result=0
  tlc witness.cfg > trace 2>&1 || result=$?
  cat trace
  test "$result" = 12
  grep -Fq "Invariant Not$rule is violated" trace
  grep -Eq 'State 1:|violated by the initial state:' trace
done
tlc HomeArt.cfg
