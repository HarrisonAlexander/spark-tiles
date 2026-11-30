#!/usr/bin/env bash
# Install Spark Tiles (Forge + the spark-tiles command) on the Spark.
#   bash install.sh [--login-reset]
# Installs only. Tiling stays OFF until you run `spark-tiles on`.
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIP="$R/forge/forge@jmmaranan.com-v89.zip"
BIN="$HOME/.local/bin"

(cd "$R/forge" && sha256sum -c SHA256SUMS)

# Forge extension files (not enabled), then the Spark Tiles patches:
# manual split beats auto-split; SUPER+SHIFT+J/H open a terminal below/beside.
gnome-extensions install --force "$ZIP"
python3 "$R/forge/patch-manual-split.py"

# The on/off command, plus the old name as a symlink.
install -Dm755 "$R/spark-tiles" "$BIN/spark-tiles"
[[ -e $BIN/omarchy-tiling && ! -L $BIN/omarchy-tiling ]] && rm -f "$BIN/omarchy-tiling"
ln -sfn spark-tiles "$BIN/omarchy-tiling"

# Write Forge's keys now, so shortcut viewers show them while tiling is off.
# (Also migrates state from the old omarchy-tiling name.)
"$BIN/spark-tiles" prepare

# Optional: make every login start with tiling OFF.
AUTO="$HOME/.config/autostart"
if [[ ${1:-} == --login-reset || -e $AUTO/omarchy-tiling-reset.desktop ]]; then
  sed "s|@BIN@|$BIN|" "$R/spark-tiles-reset.desktop" | install -Dm644 /dev/stdin "$AUTO/spark-tiles-reset.desktop"
  rm -f "$AUTO/omarchy-tiling-reset.desktop"
  echo "Login reset installed."
fi

if gnome-extensions info forge@jmmaranan.com >/dev/null 2>&1; then
  echo "Done. Restart GNOME Shell once to load the Forge patches (Alt+F2, r, Enter on X11). Then: spark-tiles on"
else
  echo "Done. GNOME Shell must load Forge once: Alt+F2, type r, Enter (X11) or log out/in. Then: spark-tiles on"
fi
