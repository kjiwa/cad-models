#!/bin/sh
# Symlinks each directory in lib/ into the user's OpenSCAD libraries directory.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
readonly ROOT

_target_dir() {
  if [ "$(uname -s)" = "Linux" ]; then
    printf '%s\n' "$HOME/.local/share/OpenSCAD/libraries"
  else
    printf '%s\n' "$HOME/Documents/OpenSCAD/libraries"
  fi
}

_link_library() {
  _ll_name="${1##*/}"
  _ll_link="$2/$_ll_name"
  if [ -e "$_ll_link" ] || [ -L "$_ll_link" ]; then
    printf '%s already exists in %s\n' "$_ll_name" "$2"
  else
    ln -s "$1" "$_ll_link"
    printf 'Linked %s into %s\n' "$_ll_name" "$2"
  fi
}

main() {
  _main_target=$(_target_dir)
  mkdir -p "$_main_target"
  for _main_lib in "$ROOT"/lib/*; do
    if [ -d "$_main_lib" ]; then
      _link_library "$_main_lib" "$_main_target"
    fi
  done
}

main "$@"
