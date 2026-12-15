#!/usr/bin/env bash
# Install selected pack skills into ~/.config/opencode/skills/
set -euo pipefail
DEST="${HOME}/.config/opencode/skills"
SRC="$(cd "$(dirname "$0")" && pwd)/skills"
mkdir -p "$DEST"
if [ "$#" -gt 0 ]; then names=("$@"); else names=($(ls "$SRC")); fi
for n in "${names[@]}"; do
  if [ -e "$DEST/$n" ]; then echo "skip (exists): $n"; continue; fi
  cp -r "$SRC/$n" "$DEST/$n"
  echo "installed: $n"
done
# Shared tool helpers so installed skills can run output-qa.py / brand_guard.py.
TOOLS_SRC="$(cd "$(dirname "$0")" && pwd)/tools"
if [ -d "$TOOLS_SRC" ] && [ ! -d "$DEST/_pack-tools" ]; then
  cp -r "$TOOLS_SRC" "$DEST/_pack-tools"
  echo "installed: _pack-tools/"
fi
