# TheFynx fork

This plugin is our copy of `mtolhuys/omarchy-theme-manager` 0.10.7, taken at
upstream commit `b27ec27`. It lives in the `thefynx/omarchy-plugins` repository
under `plugins/thefynx.theme-manager/`. The upstream clone stays untouched in
`~/.config/omarchy/plugins/io.github.mtolhuys.theme-manager/`. This folder is
the one we run and edit.

## What we changed

- Manifest: id `thefynx.theme-manager`, name "TheFynx Theme Manager", author
  "TheFynx", repository points at this repository. `clonedFrom:
  omarchy.image-picker` stays, so Omarchy's picker summon still reaches this
  plugin.
- `v0200/ImagePicker.qml`: applied the fix from upstream PR #10. Omarchy 4.6
  summons the picker with `{"source":"backgrounds"}` for the Background menu,
  `SUPER+CTRL+SPACE` and `SUPER+CTRL+W`. Upstream 0.10.7 ignored that payload,
  so a click or Enter closed the picker and the wallpaper never changed. The
  picker now answers the summon by starting `omarchy-theme-bg-switcher`.
- Updated the contract test to expect the fork manifest id.
- The plugin's private state directory keeps the upstream
  `io.github.mtolhuys.theme-manager` namespace so existing favorites,
  collections, and sticky memory carry over.

## Why a copy

Upstream is unmaintained for Omarchy 4.6 (the PR is still open). The fork used
to live in the `rwr-blueprints` repository and now lives in
`thefynx/omarchy-plugins`.

## Verify after editing

```sh
node --test tests/*.test.js
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p '*_test.py'
omarchy plugin validate .
omarchy restart shell
```
