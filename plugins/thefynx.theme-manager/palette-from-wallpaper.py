#!/usr/bin/env python3
"""Derive an Omarchy theme palette from one wallpaper.

Usage: palette-from-wallpaper.py <wallpaper> <theme-slug>

Reads the wallpaper's dominant colours with ImageMagick, keeps every key an
Omarchy theme needs, backs the theme's own palette up once as colors.base.toml,
and writes colors.toml. The theme is re-applied by the caller.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

HOME = pathlib.Path.home()
THEMES = HOME / ".config" / "omarchy" / "themes"
HISTOGRAM = re.compile(r"^\s*(\d+):\s*\(([\d.]+),([\d.]+),([\d.]+)\)\s*#([0-9a-fA-F]{6})")


def luminance(rgb: tuple[int, int, int]) -> float:
    def channel(value: int) -> float:
        value = value / 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(value) for value in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def saturation(rgb: tuple[int, int, int]) -> float:
    high, low = max(rgb), min(rgb)
    return 0 if high == 0 else (high - low) / high


def scale(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(round(value * factor)))) for value in rgb)


def mix(first: tuple[int, int, int], second: tuple[int, int, int], weight: float) -> tuple[int, int, int]:
    return tuple(
        max(0, min(255, int(round(a * (1 - weight) + b * weight))))
        for a, b in zip(first, second)
    )


def lighten_until(rgb: tuple[int, int, int], background: tuple[int, int, int], target: float) -> tuple[int, int, int]:
    step = 0
    while contrast(rgb, background) < target and step < 40:
        rgb = mix(rgb, (255, 255, 255), 0.08)
        step += 1
    return rgb


def dominant(path: pathlib.Path) -> list[tuple[int, tuple[int, int, int]]]:
    command = [
        "/usr/bin/magick",
        f"{path}[0]",
        "-alpha", "off",
        "-thumbnail", "64x64^",
        "-gravity", "center",
        "-extent", "64x64",
        "-colorspace", "sRGB",
        "-depth", "8",
        "-colors", "8",
        "-format", "%c",
        "histogram:info:-",
    ]
    output = subprocess.run(command, capture_output=True, text=True, timeout=30, check=True).stdout
    colours: list[tuple[int, tuple[int, int, int]]] = []
    for line in output.splitlines():
        match = HISTOGRAM.match(line)
        if match:
            count, red, green, blue, _hex = match.groups()
            colours.append((int(count), (int(float(red)), int(float(green)), int(float(blue)))))
    return colours


def hex_of(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def read_base(theme_dir: pathlib.Path) -> dict[str, str]:
    source = theme_dir / "colors.base.toml"
    if not source.exists():
        source = theme_dir / "colors.toml"
    values: dict[str, str] = {}
    if source.exists():
        for line in source.read_text().splitlines():
            match = re.match(r'^([a-z_]+)\s*=\s*"([^"]*)"', line)
            if match:
                values[match.group(1)] = match.group(2)
    return values


def recolour_file(path: pathlib.Path, backup: pathlib.Path, base: dict[str, str], new: dict[str, str]) -> None:
    """Repoint a hand-written theme file at the derived palette.

    shell.toml and hyprland.lua are shaped per theme, so they are rewritten by
    colour value instead of regenerated: every base value that the derivation
    replaced becomes its new value, in #rrggbb, rgba(r) and rgb(r) notations.
    """
    if not path.exists():
        return
    if not backup.exists():
        backup.write_text(path.read_text())
    text = backup.read_text()
    for key in new:
        if key not in base or base[key] == new[key]:
            continue
        old, replacement = base[key], new[key]
        text = text.replace(old, replacement)
        old_rgb, new_rgb = old.lstrip("#"), replacement.lstrip("#")
        for alpha in ("ee", "cc", "aa", "ff", "dd", "bb", "88"):
            text = text.replace("rgba(%s%s)" % (old_rgb, alpha), "rgba(%s%s)" % (new_rgb, alpha))
            text = text.replace("rgba(%s, " % old_rgb, "rgba(%s, " % new_rgb)
        text = text.replace("rgb(%s)" % old_rgb, "rgb(%s)" % new_rgb)
    path.write_text(text)

def rewrite_borders(theme_dir: pathlib.Path, accent: tuple[int, int, int], secondary: tuple[int, int, int]) -> None:
    """Give the window border gradient the wallpaper's own colours.

    hyprland.lua and shell.toml each name the gradient as a colour list, so the
    lists are rebuilt from the derived palette instead of value-substituted:
    accent first, the second strongest hue second, the accent lightened last.
    """
    third = lighten_until(mix(accent, (255, 255, 255), 0.45), (0, 0, 0), 3.0)
    rgba = ["rgba(%s)" % (hex_of(colour)[1:] + alpha) for colour, alpha in
            ((accent, "ee"), (secondary, "ee"), (third, "cc"))]
    lua_list = ", ".join('"%s"' % value for value in rgba)
    toml_list = " ".join(rgba)
    lua = theme_dir / "hyprland.lua"
    if lua.exists():
        text = lua.read_text()
        head = "local active = { colors = { " + lua_list + " }, angle = 45 }"
        text = re.sub(r"^local active = \{ colors = \{[^\n]*$", head, text, count=1, flags=re.M)
        lua.write_text(text)
    shell = theme_dir / "shell.toml"
    if shell.exists():
        text = shell.read_text()
        text = re.sub(r'active-border = "[^"]*"', 'active-border = "%s 45deg"' % toml_list, text, count=1)
        fg = "rgba(%s) rgba(%s) 45deg" % (hex_of(accent)[1:] + "cc", hex_of(secondary)[1:] + "cc")
        text = re.sub(r'active-border-foreground = "[^"]*"', 'active-border-foreground = "%s"' % fg, text, count=1)
        shell.write_text(text)

def recolour_popups(path: pathlib.Path, popup: tuple[int, int, int]) -> None:
    """Give every popup surface the derived panel colour.

    shell.toml names its own panel colour per section (popups, tooltips,
    notifications, launcher, menu, polkit, lock). Those values are not theme
    palette keys, so the value substitution above cannot see them; rewriting
    the background of those sections is what makes the popups follow.
    """
    if not path.exists():
        return
    hex_popup = hex_of(popup)
    sections = ("popups", "tooltip", "notifications", "launcher", "menu", "polkit", "lock")
    text = path.read_text()
    for section in sections:
        pattern = re.compile(r"(\[%s\]\n(?:[^\[]|\[(?!/)*?)*?background\s*=\s*=\s*)\"#?[0-9a-fA-F]{6}\"" % re.escape(section))
        text = pattern.sub(lambda m: m.group(1) + '"%s"' % hex_popup, text, count=1)
    path.write_text(text)

BRIGHT_KEYS = [
    "red", "yellow", "orange", "green", "cyan", "blue", "magenta", "brown",
    "bright_red", "bright_yellow", "bright_green", "bright_cyan",
    "bright_blue", "bright_magenta",
]


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: palette-from-wallpaper.py <wallpaper> <theme-slug>", file=sys.stderr)
        return 2
    wallpaper = pathlib.Path(sys.argv[1])
    theme_dir = THEMES / sys.argv[2]
    if not wallpaper.exists() or not theme_dir.exists():
        print("missing wallpaper or theme", file=sys.stderr)
        return 1

    colours = dominant(wallpaper)
    if not colours:
        print("no colours sampled", file=sys.stderr)
        return 1
    total = sum(count for count, _ in colours)
    candidates = [(count, rgb) for count, rgb in colours if count / total >= 0.02]
    if not candidates:
        candidates = colours

    base = min((rgb for _, rgb in candidates), key=luminance)
    accent_pool = [rgb for _, rgb in candidates if luminance(rgb) > 0.02]
    accent = max(accent_pool, key=saturation) if accent_pool else candidates[0][1]
    secondary_pool = [rgb for rgb in accent_pool if rgb != accent]
    secondary = max(secondary_pool, key=saturation) if secondary_pool else mix(accent, (255, 255, 255), 0.3)

    background = base
    steps = 0
    while luminance(background) > 0.05 and steps < 24:
        background = scale(background, 0.85)
        steps += 1
    dark_background = scale(background, 0.7)
    darker_background = scale(background, 0.45)
    lighter_background = lighten_until(scale(background, 2.4), background, 1.15)
    accent = lighten_until(accent, background, 4.5)
    selection = mix(accent, background, 0.55)
    foreground = lighten_until(mix((235, 238, 245), accent, 0.05), background, 7.0)
    light_foreground = lighten_until(mix(foreground, background, 0.25), background, 5.0)
    bright_foreground = lighten_until(foreground, background, 10.0)
    dark_foreground = lighten_until(mix(foreground, background, 0.55), background, 3.0)
    muted = lighten_until(mix(dark_foreground, (128, 128, 128), 0.4), background, 3.0)

    original = read_base(theme_dir)
    backup = theme_dir / "colors.base.toml"
    if not backup.exists() and (theme_dir / "colors.toml").exists():
        backup.write_text((theme_dir / "colors.toml").read_text())

    lines: list[str] = []
    lines.append("# Palette derived from %s by TheFynx Theme Manager." % wallpaper.name)
    lines.append("# The theme's own palette is kept in colors.base.toml next to this file.")
    lines.append('mode = "dark"')
    lines.append("")
    ordered = [
        ("accent", accent), ("selection", selection), ("muted", muted),
        ("background", background), ("dark_background", dark_background),
        ("darker_background", darker_background), ("lighter_background", lighter_background),
        ("foreground", foreground), ("dark_foreground", dark_foreground),
        ("light_foreground", light_foreground), ("bright_foreground", bright_foreground),
    ]
    for key, rgb in ordered:
        lines.append('%s = "%s"' % (key, hex_of(rgb)))
    lines.append("")
    for key in BRIGHT_KEYS:
        value = original.get(key)
        if value:
            lines.append('%s = "%s"' % (key, value))
    lines.append("")
    cyan = original.get("cyan", "#5ad6ff")
    accent_hex = hex_of(accent)
    lines.append('hyprland_active_border = "rgba(%s) rgba(%s) rgba(%s) 45deg"' % (
        accent_hex[1:] + "ee", accent_hex[1:] + "ee", cyan[1:].ljust(6, "0")[:6] + "aa"))
    lines.append('hyprland_inactive_border = "rgba(%s)"' % (hex_of(scale(background, 3.0))[1:].ljust(8, "0")[:6] + "cc"))
    lines.append('selection_foreground = "%s"' % hex_of(bright_foreground))
    lines.append('selection_background = "%s"' % hex_of(selection))
    lines.append("")
    # colors.toml stays the theme's own palette: writing it makes Omarchy
    # regenerate every app theme, which recolours the browser. Only the shell
    # and window borders follow the wallpaper.
    derived = {key: hex_of(rgb) for key, rgb in ordered}
    recolour_file(theme_dir / "shell.toml", theme_dir / "shell.base.toml", original, derived)
    recolour_file(theme_dir / "hyprland.lua", theme_dir / "hyprland.base.lua", original, derived)
    rewrite_borders(theme_dir, accent, secondary)
    recolour_popups(theme_dir / "shell.toml", mix(background, accent, 0.16))
    print("accent %s from %s" % (accent_hex, wallpaper.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
