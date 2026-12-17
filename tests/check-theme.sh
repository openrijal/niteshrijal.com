#!/usr/bin/env bash
# @spec JRN-002
set -euo pipefail
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cp specs/models/Theme.{cfg,tla} "$scratch"
cd "$scratch"

if [[ -n "${TLA2TOOLS:-}" ]]; then
  cp "$TLA2TOOLS" tla2tools.jar
else
  curl -fsSL --retry 3 -o tla2tools.jar https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar
fi
echo '936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88  tla2tools.jar' | sha256sum -c -

tlc() {
  java -XX:+UseParallelGC -cp tla2tools.jar tlc2.TLC -workers 1 -metadir "$(mktemp -d "$scratch/states.XXXXXX")" -config "$1" Theme
}

# Each negated witness must fail with its own trace before the real run.
grep -q '^INVARIANT ' Theme.cfg
for rule in $(awk '$1 == "INVARIANT" {print $2}' Theme.cfg); do
  sed '/^INVARIANT /d' Theme.cfg > witness.cfg
  echo "INVARIANT Not$rule" >> witness.cfg
  status=0
  tlc witness.cfg > trace 2>&1 || status=$?
  cat trace
  test "$status" = 12
  grep -Fq "Invariant Not$rule is violated" trace
  grep -Eq 'State 1:|violated by the initial state:' trace
done

tlc Theme.cfg
