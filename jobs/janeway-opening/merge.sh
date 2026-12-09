#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]]
for spec in reels/*.json; do
    id=$(basename "$spec" .json)
    for ext in mp4 srt jpg qa.jpg txt; do
        file="janeway-$id.$ext"
        test -s "$1/$file"
        cp "$1/$file" "$2/$file"
    done
done
