# TheFynx Spotify fork

This folder is a fork of [stappmus/Omarchy-Spotify](https://github.com/stappmus/Omarchy-Spotify)
at commit `cb1bebf` (`1.1.0` plus one backend fix). It lives in
`thefynx/omarchy-plugins` under `plugins/quickshell.spotify/`. The plugin id
stays `quickshell.spotify` so existing Omarchy settings, login state, and
backend runtime paths keep working. The display name is TheFynx Spotify.

## Open PRs merged into this fork

| PR | Change |
|---|---|
| #121 | Keep the full player loaded between opens. |
| #128 | Reconnect the playback backend on resume and bound reconnect attempts. |
| #130 | Fix the `ReferenceError` in `mergeConnectDevices()` for an active remote device. |
| #131 | Add the `builtInReceiver` setting to stop auto-starting the local receiver. |
| #134 | Add the `showBarWidget` setting to hide the bar widget while keeping shortcuts. |
| #135 | Control remote Spotify Connect playback with desktop media keys. |
| #136 | Show saved-track state consistently across track rows and players. |
| #137 | Load remaining playlist pages in Add to playlist. |
| #138 | Recover after an interrupted Spotify Connect observer startup. |
| #140 | Hide the redundant Working button during setup. |
| #142 | Verify native credential cleanup before confirming sign-out. |

## Fork-only fixes

- Issue #129: setup now reports a missing Rust toolchain distinctly from a
  connection failure. `build-backend.sh` exits 31 when Cargo is missing.
  `setup.sh` and `DaemonManager.qml` map that to an explicit Rust 1.97.1
  message. The README documents the Rust prerequisite.
- Added regression tests for the missing-Cargo classification.

## Audio key error (issue #45, not #129)

The message "Spotify did not provide the audio key required to play this track
on this computer. Try another Spotify Connect device." is issue #45. It comes
from Spotify's server-side eSDK v1 phase-out, tracked in
[librespot#1649](https://github.com/librespot-org/librespot/issues/1649).
No open PR in this repository fixes the server rejection. The local receiver
cannot manufacture an audio key Spotify refuses.

Workarounds:

- Play on another Spotify Connect device.
- Use an external local receiver such as Spotify Soloist, and set
  **Built-in local receiver** to **Off** in Settings (#131). PRs #130 and #135
  also help Soloist work reliably as an active remote Connect device.

Issue #129 is a different bug: a fresh checkout built the backend locally and
blamed the network when Cargo was missing.

## Open PRs intentionally not merged

- #139 stops local playback when the full player closes. This changes a
  maintainer-decided distinction between dismissing the panel and quitting.
- #133 is a large queue-reordering feature that pins a separate librespot PR.
- #125 adds opt-in Avahi/zeroconf LAN discovery, which is a separate feature and
  network surface.
- #116 is already present in `main` (remote polling is 15 seconds).
- #105 is superseded by the host `omarchy plugin list --json` check in `main`.
- #92, #78, #59, #50, #37, and #26 are larger features, drafts, or older work
  that conflicts with current `main`.
