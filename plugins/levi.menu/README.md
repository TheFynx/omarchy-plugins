# Levi Omarchy menu

Themed fork of the built-in `omarchy.menu` plugin. It keeps the same JSONC
menu definitions and adds a themed bar icon. For vector themes and Minecraft
themes it draws the active theme's `assets/menu.svg`, and otherwise it falls
back to the Omarchy menu glyph.

The plugin id is `levi.menu`. Its bar widget opens the menu with:

```bash
omarchy-shell shell toggle levi.menu '{"menu":"root"}'
```

## Status

Enabled in `rwr-blueprints` as the `omarchy.menu` clone. Its manifest declares
`omarchy.clonedFrom: omarchy.menu`, so Omarchy routes menu summons and menu
routes to this plugin while the stock `omarchy.menu` stays disabled.

## Install for development

```bash
ln -s /path/to/omarchy-plugins/plugins/levi.menu ~/.config/omarchy/plugins/levi.menu
omarchy-shell shell rescanPlugins
```

Disable `omarchy.menu` before enabling this plugin. Run the checks with:

```bash
node --test tests/*.test.js
omarchy plugin validate .
```

## License

MIT. Derived from Omarchy's built-in `omarchy.menu` plugin.
