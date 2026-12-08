#!/bin/sh
# Installs the pinned OpenSCAD snapshot and Xvfb, and puts openscad on PATH.
set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
readonly SCRIPT_DIR
readonly INSTALL_DIR="$HOME/openscad-snapshot"
readonly APPIMAGE="openscad.AppImage"

_install_packages() {
  sudo apt-get update
  sudo apt-get install -y --no-install-recommends xvfb libegl1 libopengl0 libgl1 libglu1-mesa libxkbcommon0 libfontconfig1 libdbus-1-3 libharfbuzz0b
}

_download_appimage() {
  curl -fsSL --max-time 300 -o "$APPIMAGE" "https://files.openscad.org/snapshots/OpenSCAD-${OPENSCAD_VERSION}-x86_64.AppImage"
  printf '%s  %s\n' "$OPENSCAD_SHA256" "$APPIMAGE" | sha256sum -c -
  chmod +x "$APPIMAGE"
}

_extract_appimage() {
  mkdir -p "$INSTALL_DIR"
  (cd "$INSTALL_DIR" && "$OLDPWD/$APPIMAGE" --appimage-extract >/dev/null)
  rm "$APPIMAGE"
  cp "$SCRIPT_DIR/openscad.sh" "$INSTALL_DIR/openscad"
}

main() {
  : "${OPENSCAD_VERSION:?}" "${OPENSCAD_SHA256:?}" "${GITHUB_PATH:?}"
  _install_packages
  _download_appimage
  _extract_appimage
  printf '%s\n' "$INSTALL_DIR" >> "$GITHUB_PATH"
  "$INSTALL_DIR/openscad" --version
}

main "$@"
