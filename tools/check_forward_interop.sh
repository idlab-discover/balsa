#!/usr/bin/env bash
set -euo pipefail

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mojo build -I src tools/compatibility_worker.mojo -o "$tmp/worker"
python -m venv "$tmp/env"
for version in 4.6.1 4.7.0 4.7.1 4.7.2 4.8.0 4.8.1; do
    "$tmp/env/bin/python" -m pip install --quiet --only-binary=:all: "treelite==$version"
    "$tmp/env/bin/python" tools/forward_interop.py "$version" "$tmp/worker"
done
