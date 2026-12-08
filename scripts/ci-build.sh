#!/bin/sh
# Builds the models a CI run touched, or all of them when shared files changed.
set -eu

readonly PROGRAM="${0##*/}"
readonly NULL_SHA="0000000000000000000000000000000000000000"
readonly SHARED_PATHS='^(\.gitmodules|Makefile|common\.mk|scripts/|lib/|\.github/)'

_require_tools() {
  for _rt_tool in "$@"; do
    if ! command -v "$_rt_tool" >/dev/null 2>&1; then
      printf '%s: %s is required but not installed\n' "$PROGRAM" "$_rt_tool" >&2
      exit 1
    fi
  done
}

_base_ref() {
  if [ "${GITHUB_EVENT_NAME:-}" = "pull_request" ] && [ -n "${GITHUB_BASE_REF:-}" ] &&
    git rev-parse --verify "origin/${GITHUB_BASE_REF}" >/dev/null 2>&1; then
    printf '%s\n' "origin/${GITHUB_BASE_REF}"
  elif [ -n "${GITHUB_EVENT_BEFORE:-}" ] && [ "${GITHUB_EVENT_BEFORE}" != "$NULL_SHA" ] &&
    git rev-parse --verify "${GITHUB_EVENT_BEFORE}" >/dev/null 2>&1; then
    printf '%s\n' "${GITHUB_EVENT_BEFORE}"
  elif git rev-parse --verify HEAD~1 >/dev/null 2>&1; then
    printf '%s\n' "HEAD~1"
  fi
}

_changed_files() {
  git diff --name-only "$1"...HEAD
}

_touches_shared_paths() {
  grep -qE "$SHARED_PATHS" <<EOF
$1
EOF
}

_changed_models() {
  _cm_models=""
  while IFS= read -r _cm_file; do
    case "$_cm_file" in
    models/*)
      _cm_dir="${_cm_file#models/}"
      _cm_dir="${_cm_dir%%/*}"
      if [ -n "$_cm_dir" ] && [ -f "models/$_cm_dir/Makefile" ]; then
        _cm_models="${_cm_models:+$_cm_models
}$_cm_dir"
      fi
      ;;
    esac
  done <<EOF
$1
EOF
  sort -u <<EOF
$_cm_models
EOF
}

_build_all() {
  echo "Building all models..."
  xvfb-run -a make -j"$(nproc)" all
}

_build_models() {
  printf 'Building changed models: %s\n' "$1"
  # shellcheck disable=SC2086
  xvfb-run -a make -j"$(nproc)" $1
}

main() {
  _require_tools git xvfb-run make nproc
  _main_base=$(_base_ref)
  if [ -z "$_main_base" ]; then
    _build_all
    return
  fi
  _main_files=$(_changed_files "$_main_base") || exit 1
  if _touches_shared_paths "$_main_files"; then
    _build_all
    return
  fi
  _main_models=$(_changed_models "$_main_files") || exit 1
  if [ -n "$_main_models" ]; then
    _build_models "$_main_models"
  else
    echo "No CAD models changed. Skipping build."
  fi
}

main "$@"
