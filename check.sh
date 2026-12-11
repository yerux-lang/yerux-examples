#!/usr/bin/env bash
# Type-check, build and exercise every example against its locked dependencies.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C.UTF-8
export PYTHONPATH="$PWD/tools"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
passed=0
for app in shop chat blog dashboard tasks; do
  (
    cd "$app"
    yerux check --locked src/main.yx
    yerux build --locked --native src/main.yx -o "$out/$app"
    python3 tests/check.py "$out/$app"
  )
  passed=$((passed + 1))
  printf 'PASS %s\n' "$app"
done
printf '%d/5 examples passed\n' "$passed"
