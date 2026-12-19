# AGENTS.md

## What this repository is

Source repository for TheFynx's custom Omarchy shell plugins. It is not an
application. Each plugin is a self-contained folder under `plugins/<id>/` with
its own `manifest.json`, `README.md`, and tests where practical.

`rwr-blueprints` consumes these plugins. It clones this repository to
`~/git/thefynx/omarchy-plugins` and points Omarchy configuration `source.path`
entries at `plugins/<id>`.

## Commands

```bash
./scripts/check.sh
make check
omarchy plugin validate plugins/<id>
```

Run plugin-specific checks from the plugin folder:

```bash
# security center
node --test tests/*.test.js

# levi.menu
node --test tests/*.test.js

# theme manager
node --test tests/*.test.js
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p '*_test.py'
npm run lint:qml

# quickshell.spotify
cd plugins/quickshell.spotify && ./scripts/test.sh
```

`npm run quality` in the theme manager also needs `eslint`, `prettier`,
`shellcheck`, and `shfmt` on `PATH`.

## Rules

- Do not add symlinks inside a plugin folder. The Omarchy validator rejects
  them.
- Keep manifest `id` equal to the folder name under `plugins/`.
- Do not change built-in `omarchy.*` ids.
- Keep upstream `LICENSE` files and third-party notices.
- Use `Text.PlainText` for dynamic display text in QML.
- Do not open network-supplied links unless the scheme is `http` or `https`.
- After QML edits, run `omarchy restart shell` to load them in the live shell.
