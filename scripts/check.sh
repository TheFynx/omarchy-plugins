#!/usr/bin/env bash
# Validate every plugin manifest and run the plugin test suites.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if ! command -v omarchy >/dev/null 2>&1; then
  echo "check.sh: omarchy is not on PATH" >&2
  exit 1
fi

failures=0

run_step() {
  local label="$1"
  shift
  echo "==> $label"
  if ! "$@"; then
    echo "FAIL: $label" >&2
    failures=$((failures + 1))
  fi
}

shopt -s nullglob
for dir in plugins/*/; do
  dir="${dir%/}"
  [ -f "$dir/manifest.json" ] || continue

  run_step "validate $dir" omarchy plugin validate "$dir"

  if compgen -G "$dir/tests/*.test.js" >/dev/null; then
    run_step "js tests $dir" bash -c 'cd "$1" && node --test tests/*.test.js' _ "$dir"
  fi

  if compgen -G "$dir/tests/*_test.py" >/dev/null; then
    run_step "py tests $dir" bash -c 'cd "$1" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "*_test.py"' _ "$dir"
  fi

  py_scripts=("$dir"/scripts/*.py)
  if ((${#py_scripts[@]} > 0)); then
    run_step "py syntax $dir" python3 - "${py_scripts[@]}" <<'PY'
import sys
for path in sys.argv[1:]:
    with open(path, "rb") as handle:
        compile(handle.read(), path, "exec")
PY
  fi
done

if [ -x /usr/lib/qt6/bin/qmllint ] || command -v qmllint >/dev/null 2>&1; then
  if [ -f plugins/thefynx.theme-manager/package.json ]; then
    run_step "qml lint plugins/thefynx.theme-manager" bash -c 'cd plugins/thefynx.theme-manager && npm run --silent lint:qml'
  fi
  if [ -x plugins/quickshell.spotify/scripts/test.sh ] \
      && command -v qs >/dev/null 2>&1 \
      && [ -x /usr/lib/qt6/bin/qmltestrunner ]; then
    run_step "spotify tests plugins/quickshell.spotify" bash -c \
      'cd plugins/quickshell.spotify && PATH="/usr/lib/qt6/bin:$PATH" CARGO_TARGET_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/omarchy-spotify/test-target" ./scripts/test.sh'
  fi
fi

if ((failures > 0)); then
  echo "$failures check(s) failed" >&2
  exit 1
fi
echo "All checks passed"
