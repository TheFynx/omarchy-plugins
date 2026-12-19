# TheFynx Omarchy plugins

Custom and forked Omarchy shell plugins used on TheFynx machines. This
repository is the source of truth for those plugins. `rwr-blueprints` installs
them through the shared Omarchy configuration.

## Plugins

| Folder | Id | Upstream | Notes |
|---|---|---|---|
| `plugins/levi.menu/` | `levi.menu` | Omarchy built-in `omarchy.menu` | Themed bar icon fork of the current stock menu. Declares `clonedFrom: omarchy.menu`, so Omarchy routes menu summons to it. |
| `plugins/quickshell.spotify/` | `quickshell.spotify` | `stappmus/Omarchy-Spotify` at `cb1bebf` | TheFynx Spotify. Open PR fixes merged. |
| `plugins/thefynx.security-center/` | `thefynx.security-center` | `tug-benson/omarchy-security-center` 0.1.0 | Manifest identity, layouts, UI safety, and tests. |
| `plugins/thefynx.theme-manager/` | `thefynx.theme-manager` | `mtolhuys/omarchy-theme-manager` 0.10.7 | Fork with the Omarchy 4.6 background-summon fix and palette support. |

Each plugin folder is a valid Omarchy plugin on its own. It must have its own
`manifest.json`, and the folder name must match the manifest `id`.

## Layout

```text
omarchy-plugins/
├── plugins/                  # one folder per plugin id
│   ├── levi.menu/
│   ├── quickshell.spotify/
│   ├── thefynx.security-center/
│   └── thefynx.theme-manager/
├── scripts/check.sh          # validation and test runner
└── Makefile                  # make check / make validate
```

## Checks

Run every manifest validation and plugin test:

```bash
./scripts/check.sh
# or
make check
```

Validate a single plugin:

```bash
omarchy plugin validate plugins/thefynx.security-center
```

The theme manager also has its upstream quality tooling. Its full
`npm run quality` needs `eslint`, `prettier`, `shellcheck`, `shfmt`, and
`qmllint` on `PATH`. The root check runs its Node tests, Python tests, and QML
lint when `qmllint` is installed.

The Spotify plugin has its own full test suite:

```bash
cd plugins/quickshell.spotify
./scripts/test.sh
```

It runs Rust tests and clippy when `cargo` is installed, QML lint and tests,
Python and shell tests, and the Quickshell integration suite. The root check
runs it when `qmllint` and the Quickshell tools are available.

## Local development

Symlink a plugin folder into the Omarchy plugins directory, then rescan:

```bash
ln -s "$PWD/plugins/thefynx.security-center" \
  ~/.config/omarchy/plugins/thefynx.security-center
omarchy-shell shell rescanPlugins
```

Never put symlinks inside a plugin folder. `omarchy plugin validate` rejects
them, because plugin folders are copied into the trusted plugins directory.

`rwr-blueprints` installs the plugins from `~/git/thefynx/omarchy-plugins/plugins/`.
`Common/git/git.cue` clones this repository there. The shared Omarchy
configuration points `source.path` at each plugin folder.

## Conventions

- Put shared behavior in the plugin folder that owns it. Keep each plugin
  installable on its own.
- Keep the upstream license and attribution inside every fork.
- Set `textFormat: Text.PlainText` on QML `Text` elements that display dynamic
  or untrusted text.
- Allow only HTTP(S) URLs from network data before passing them to `xdg-open`.
- Add a test when fixing a parser or safety check.
