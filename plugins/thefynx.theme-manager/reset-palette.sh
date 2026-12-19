#!/bin/bash
# Put the theme's own palette back after Ctrl+P derived one from a wallpaper.
#
# Usage: reset-palette.sh <theme-slug> <wallpaper>
#
# Restores colors.toml, shell.toml and hyprland.lua from the backups the
# derivation wrote, removes those backups, and applies the restored files the
# same way the derivation applies its own: bar and window borders live, apps
# untouched.

set -euo pipefail

theme="$1"
wallpaper="$2"
themes="$HOME/.config/omarchy/themes/$theme"
state="$HOME/.local/state/omarchy/current/theme"

restored=0
for pair in "colors.base.toml:colors.toml" "shell.base.toml:shell.toml" "hyprland.base.lua:hyprland.lua"; do
  backup="${pair%%:*}"
  live="${pair##*:}"
  if [[ -f "$themes/$backup" ]]; then
    mv -f "$themes/$backup" "$themes/$live"
    restored=1
  fi
done

if [[ "$restored" == 0 ]]; then
  echo "no derived palette to reset" >&2
  exit 3
fi

for name in shell.toml hyprland.lua colors.toml; do
  [[ -f "$themes/$name" ]] && cp -f "$themes/$name" "$state/$name"
done

hyprctl reload >/dev/null 2>&1 || true
omarchy-theme-bg-set "$wallpaper" >/dev/null 2>&1 || true
omarchy-shell shell reloadConfig >/dev/null 2>&1 || true
