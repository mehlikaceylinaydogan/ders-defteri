#!/usr/bin/env bash
# Copy the Omarchy plugin into the shell's plugin folder.
#
# Omarchy only loads plugins from real directories under its plugins path and
# rejects symlinked folders, so the repo stays the source and this script is
# the one-way install. Re-run it after editing any QML.
set -euo pipefail

src="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
dest="${1:-$HOME/.config/omarchy/plugins/semihmutlu.ders-defteri}"

mkdir -p "$dest"
rsync -a --delete \
  --exclude 'test/' \
  --exclude 'preview*.png' \
  --exclude '__pycache__/' \
  "$src/omarchy/" "$dest/"

mkdir -p "$dest/core"
# The QML runs the same CLI as every other platform; keep a copy beside the
# plugin so the launcher does not depend on the repo still existing.
install -m 644 "$src/core/dd.py" "$dest/core/dd.py"

echo "installed -> $dest"
