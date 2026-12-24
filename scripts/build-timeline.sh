#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

if [ "$#" -eq 0 ]; then
    echo "Usage: $0 TRACK.md [TRACK.md ...]" >&2
    exit 1
fi

project=$(basename "$(dirname "$1")")
name=$(basename "$1" .md)

if [ "$#" -eq 1 ]; then
    suffix="timeline"
else
    name="Dub-Mixes"
    suffix="comparison"
fi

python3 scripts/timeline.py \
    -o "build/$project/$name-$suffix" \
    "$@"
