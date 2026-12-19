#!/bin/bash
# Apply a derived palette to the surfaces you can see, and only those.
#
# Usage: apply-palette.sh <theme-slug> <wallpaper>
#
# Omarchy's full theme refresh regenerates every app template, which recolours
# the browser and terminals too. This copies the theme's shell and window
# colours into the live theme directory instead, so the bar and the window
# borders follow the wallpaper while apps keep their own dark theme.

set -euo pipefail

theme="$1"
wallpaper="$2"
themes="$HOME/.config/omarchy/themes/$theme"
state="$HOME/.local/state/omarchy/current/theme"

for name in shell.toml hyprland.lua; do
  if [[ -f "$themes/$name" ]]; then
    cp -f "$themes/$name" "$state/$name"
  fi
done

hyprctl reload >/dev/null 2>&1 || true
omarchy-theme-bg-set "$wallpaper" >/dev/null 2>&1 || true
# Reload the shell's config in place. Restarting the shell from inside a
# plugin's own child process kills the shell before it can relaunch, and the
# session is left with no bar and no keybinds.
# Repaint every shell surface, not just the config: the bar, popups, menus
# and tooltips read their colours at load, so a detached restart is scheduled
# after this script exits, never from inside the shell's own child process.
systemd-run --user --quiet --on-active=1 omarchy-restart-shell >/dev/null 2>&1 || true
