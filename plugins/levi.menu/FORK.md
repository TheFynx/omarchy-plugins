# Fork notes

This folder is a fork of the first-party Omarchy menu plugin shipped at
`/usr/share/omarchy/shell/plugins/menu/`. `Menu.qml` and `MenuModel.js` are
synced to the current Omarchy 4.6 stock copy. The manifest declares
`omarchy.clonedFrom: omarchy.menu`, so Omarchy routes menu summons and routes
to this plugin while the stock plugin stays disabled.

## Differences from the first-party plugin

- Manifest id is `levi.menu` with TheFynx as author.
- `BarWidget.qml` follows the active theme and draws
  `~/.local/state/omarchy/current/theme/assets/menu.svg` for vector and
  Minecraft themes. Other themes use the stock Omarchy glyph.
- The bar widget opens `levi.menu` directly instead of `omarchy.menu`.
- `Menu.qml` carries the same JSONC provider and app-library implementation as
  the copy it was forked from.

## Enablement

`rwr-blueprints` enables this plugin and disables the stock `omarchy.menu`.
The `clonedFrom` declaration makes `SUPER+SPACE`, `SUPER+CTRL+SPACE`, and menu
routes resolve to `levi.menu` instead of the first-party id.
