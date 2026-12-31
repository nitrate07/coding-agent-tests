#!/bin/sh
# Save every file Git can see before each Codex turn. Your branch and index stay as they are.
top=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
git rev-parse -q --verify HEAD >/dev/null || exit 0
cd "$top" || exit 0
export GIT_INDEX_FILE="$(mktemp -u)"
git add -A || { rm -f "$GIT_INDEX_FILE"; exit 1; }
tree=$(git write-tree) || exit 1
rm -f "$GIT_INDEX_FILE"
commit=$(git commit-tree "$tree" -p HEAD -m "Before Codex turn")
git update-ref "refs/codex/$(date +%Y%m%d-%H%M%S)" "$commit"
