# TheFynx fork

This plugin is our copy of `tug-benson/omarchy-security-center` 0.1.0. It lives
in the `thefynx/omarchy-plugins` repository under
`plugins/thefynx.security-center/`.

## What we changed

- Manifest identity: id `thefynx.security-center`, name "TheFynx Security
  Center", author "TheFynx", repository points at this repository.
- QML module identity now matches the manifest in `BarWidget.qml` and
  `Panel.qml`.
- The Systemd card sizes to its own content instead of the RKHunter card's
  height, so its service list stays inside the box.
- All dynamic display text uses `Text.PlainText`.
- CVE links are limited to HTTP(S) URLs before they are handed to `xdg-open`.
- Added Node tests for `Model.js`.
- Integrated the aurbocop AUR audit report: AUR card, audit/remediate buttons,
  stale marker, and `aurbo` exceptions.
- Added missing-tool detection: cards for tools that are not installed are
  hidden by default and summarized in one line. Global score only counts
  installed tools.
- Added per-card view settings in the manifest and compact handling for cards
  that are turned off.
- Fixed the systemd-analyze binary check (`Path` import).
- Added Python tests for the aurbocop report parser.

The upstream scanner panels, CVE ticker, and exception format are otherwise
unchanged. The upstream MIT license and third-party notices remain in
`LICENSE` and `README.md`.
