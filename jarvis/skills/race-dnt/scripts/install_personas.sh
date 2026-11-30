#!/usr/bin/env bash
# Copy the nine race-dnt agent personas into OpenJarvis's persona folder,
# so `jarvis ask --persona sam` (and the wake listener) can use them.
set -euo pipefail

JARVIS_HOME="${OPENJARVIS_HOME:-$HOME/.openjarvis}"
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$SKILL_DIR/assets/personas"
DEST="$JARVIS_HOME/personas"

if [ ! -d "$SRC" ]; then
  echo "Persona folder not found: $SRC" >&2
  exit 1
fi

mkdir -p "$DEST"
for dir in "$SRC"/*/; do
  name="$(basename "$dir")"
  mkdir -p "$DEST/$name"
  cp "$dir/SOUL.md" "$DEST/$name/SOUL.md"
  echo "Installed persona: $name"
done
echo "Done. Try: jarvis ask --persona sam \"Sam, tell the RACE story\""
