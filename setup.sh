#!/bin/sh
# Put `shop` on PATH from this checkout, then make sure the box has every tool
# the workshop needs (README "New box" is the list). Safe to re-run.
#   ~/workshop/setup.sh
# yadm bootstrap clones ~/workshop and runs this. Exits non-zero naming every
# tool still missing at the end; `shop doctor` shows the same for the CAD apps.
#
# Where a tool has an install script in scripts/, a missing one is installed by it.
# That is unattended, and install-orcaslicer-linux runs `sudo apt-get install` for
# libwebkit2gtk (it fails, and is reported, if sudo wants a password).
# WORKSHOP_NO_INSTALL=1 only reports; nothing is installed.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
PATH="$HOME/.local/bin:$PATH"
export PATH
command -v uv >/dev/null || { echo "setup.sh: uv not on PATH; install it first: https://docs.astral.sh/uv/" >&2; exit 1; }
uv tool install --quiet --force --editable "$here"

node_pkg=node magick_pkg=imagemagick
case "$(uname -s)" in
  Darwin) sfx=mac;  pm="brew install"
    if [ -x "${MACPORTS_PREFIX:-/opt/local}/bin/port" ]; then
      pm="sudo port install" node_pkg=nodejs22 magick_pkg=ImageMagick
    fi ;;
  Linux)  sfx=linux; pm="sudo apt install" node_pkg=nodejs ;;
  *)      sfx=;     pm="install" ;;
esac

missing=
note() { missing="$missing  $1  ($2)
"; }
doctor_has() { shop doctor | awk -v n="$1" '$1 == n && $2 == "yes" { f = 1 } END { exit !f }'; }
run_install() { # script name; false when it cannot run or fails
  [ -z "${WORKSHOP_NO_INSTALL:-}" ] && [ -x "$here/scripts/$1" ] && "$here/scripts/$1"
}

# name as `shop doctor` prints it, its install script, what to run by hand
ensure() {
  doctor_has "$1" && return 0
  if run_install "$2" && doctor_has "$1"; then return 0; fi
  note "$1" "scripts/$2"
}
# a tool the CLI calls by name: on PATH, not any install `shop doctor` finds
# (doctor also counts the Mac GUI app and the Windows exe, which slicing can't use)
ensure_cmd() { # command, label, install script
  command -v "$1" >/dev/null 2>&1 && return 0
  if run_install "$3" && command -v "$1" >/dev/null 2>&1; then return 0; fi
  note "$2" "scripts/$3"
}
# tools with no script: a command on PATH, or any of several
need_cmd() { # label, hint, command...
  label=$1; hint=$2; shift 2
  for c in "$@"; do command -v "$c" >/dev/null 2>&1 && return 0; done
  note "$label" "$hint"
}

need_cmd node "$pm $node_pkg; 20.10 or later" node
if [ "$sfx" = linux ]; then ensure_cmd openscad OpenSCAD install-openscad-linux; else ensure OpenSCAD "install-openscad-$sfx"; fi
ensure_cmd orca-slicer OrcaSlicer "install-orcaslicer-$sfx"
if command -v node >/dev/null 2>&1; then ensure SupportFins install-support-fins; else note SupportFins "needs node first"; fi
need_cmd ffmpeg "$pm ffmpeg" ffmpeg
need_cmd "montage (ImageMagick)" "$pm $magick_pkg" montage
need_cmd "kicad-cli or docker" "$pm kicad, or docker" kicad-cli docker

shop doctor
if [ -n "$missing" ]; then
  printf 'setup.sh: still missing:\n%s' "$missing" >&2
  exit 1
fi
