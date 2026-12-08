#!/bin/sh
# Installed as "openscad" beside the extracted AppImage; a caller may override HOME.
set -eu

main() {
  exec "${0%/*}/squashfs-root/AppRun" "$@"
}

main "$@"
