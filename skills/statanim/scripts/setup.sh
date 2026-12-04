#!/usr/bin/env bash
# Idempotent environment setup for the statanim skill.
#
#   bash scripts/setup.sh            # installs manim + a statanim that has `statanim.quick`
#   PYTHON=/path/to/python bash scripts/setup.sh
#
# statanim comes from the first source that gives a version >= the bundled wheel:
#   1. PyPI   2. GitHub main   3. the wheel bundled in assets/wheels (always works offline from PyPI/GitHub)
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON:-python3}"
log() { echo "[statanim-setup] $*"; }

WHEEL="$(ls "$HERE"/assets/wheels/statanim-*.whl 2>/dev/null | sort | tail -1 || true)"
WHEEL_VERSION=""
[ -n "$WHEEL" ] && WHEEL_VERSION="$(basename "$WHEEL" | sed -E 's/^statanim-([^-]+)-.*/\1/')"

pipi() {  # pip install with automatic retry for "externally managed" system Pythons
  local err; err="$(mktemp)"
  if "$PY" -m pip install -q "$@" 2>"$err"; then rm -f "$err"; return 0; fi
  if grep -qi "externally-managed" "$err"; then
    "$PY" -m pip install -q --break-system-packages "$@" 2>>"$err" && { rm -f "$err"; return 0; }
  fi
  tail -n 3 "$err" >&2; rm -f "$err"; return 1
}

current_enough() {  # statanim importable, has quick, and is not older than the bundled wheel
  "$PY" - "$WHEEL_VERSION" <<'PYEOF' 2>/dev/null
import sys
from importlib.metadata import version
from packaging.version import Version
import manim                      # noqa: F401
from statanim import quick        # noqa: F401
need = sys.argv[1]
sys.exit(0 if (not need or Version(version("statanim")) >= Version(need)) else 1)
PYEOF
}

if current_enough; then
  log "ready: statanim $("$PY" -c 'import statanim; print(statanim.__version__)'), manim $("$PY" -c 'import manim; print(manim.__version__)')"
  exit 0
fi

# 1) system libraries Manim needs (best effort; skipped when not possible)
if ! "$PY" -c "import manim" 2>/dev/null; then
  SUDO=""
  if [ "$(id -u)" != "0" ] && command -v sudo >/dev/null 2>&1; then SUDO="sudo -n"; fi
  if command -v apt-get >/dev/null 2>&1; then
    log "installing system libraries (ffmpeg, cairo, pango) ..."
    $SUDO apt-get update -qq >/dev/null 2>&1
    $SUDO apt-get install -y -qq ffmpeg libcairo2-dev libpango1.0-dev pkg-config build-essential >/dev/null 2>&1 \
      || log "WARN: apt-get failed; continuing (pip wheels may be enough)"
  elif command -v brew >/dev/null 2>&1; then
    log "installing system libraries with Homebrew ..."
    brew install cairo pango pkg-config ffmpeg >/dev/null 2>&1 || log "WARN: brew install failed; continuing"
  else
    log "NOTE: no apt-get/brew found; make sure ffmpeg, cairo and pango are installed"
  fi
  log "installing manim ..."
  pipi manim packaging || { log "ERROR: could not install manim (see messages above)"; exit 1; }
fi
"$PY" -c "import packaging" 2>/dev/null || pipi packaging

# 2) statanim
if ! current_enough; then log "trying PyPI ...";  pipi -U statanim >/dev/null 2>&1; fi
if ! current_enough; then log "trying GitHub ..."; pipi -U "git+https://github.com/rishabhbhartiya/STATANIM.git" >/dev/null 2>&1; fi
if ! current_enough && [ -n "$WHEEL" ]; then
  log "using the bundled wheel ($WHEEL_VERSION)"
  pipi --force-reinstall --no-deps "$WHEEL"
fi

if current_enough; then
  log "ready: statanim $("$PY" -c 'import statanim; print(statanim.__version__)'), manim $("$PY" -c 'import manim; print(manim.__version__)')"
  exit 0
fi
log "ERROR: could not install a statanim version that provides statanim.quick"
exit 1
