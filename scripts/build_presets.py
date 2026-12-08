#!/usr/bin/env python3
"""Build OpenSCAD presets defined in a JSON parameter file."""

import argparse
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

from customizer import preset_names  # noqa: E402


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_")
    return slug or "preset"


def _default_openscadpath() -> None:
    if "OPENSCADPATH" in os.environ:
        return
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    lib_dir = os.path.join(repo_root, "lib")
    if os.path.isdir(lib_dir):
        os.environ["OPENSCADPATH"] = lib_dir


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build OpenSCAD presets")
    parser.add_argument("--model", required=True, help="Model name")
    parser.add_argument("--scad", required=True, help="Path to .scad file")
    parser.add_argument("--json", required=True, help="Path to .json parameter file")
    parser.add_argument("--build-dir", default="build", help="Output directory")
    parser.add_argument("--openscad", default="openscad", help="OpenSCAD binary")
    parser.add_argument("--openscad-flags", default="--render", help="OpenSCAD render flags")
    parser.add_argument("--render-flags", default="", help="OpenSCAD preview render flags")
    parser.add_argument("--target", choices=["all", "stl", "3mf", "preview"], default="all")
    return parser.parse_args()


def _load_preset_names(json_path: str) -> list:
    try:
        return preset_names(json_path)
    except Exception as err:
        print(f"Error: could not parse {json_path}: {err}", file=sys.stderr)
        sys.exit(1)


def _check_collisions(names: list) -> None:
    names_by_slug = {}
    for name in names:
        names_by_slug.setdefault(slugify(name), []).append(name)
    collisions = {slug: group for slug, group in names_by_slug.items() if len(group) > 1}
    for slug, group in collisions.items():
        print(f"Error: preset names {group!r} collide on slug '{slug}'", file=sys.stderr)
    if collisions:
        sys.exit(1)


def _outputs(args: argparse.Namespace) -> list:
    """(target, label, file suffix, openscad flags) per output, in build order."""
    openscad_flags = shlex.split(args.openscad_flags)
    render_flags = shlex.split(args.render_flags) + ["--render"]
    return [
        ("stl", "STL", ".stl", openscad_flags),
        ("3mf", "3MF", ".3mf", openscad_flags),
        ("preview", "preview", "_preview.png", render_flags),
    ]


def _build(args: argparse.Namespace, name: str, label: str, suffix: str, flags: list) -> None:
    out_path = os.path.join(args.build_dir, f"{args.model}_{slugify(name)}{suffix}")
    print(f"==> Building preset {label} [{name}] -> {out_path}")
    cmd = [args.openscad] + flags + ["-p", args.json, "-P", name, "-o", out_path, args.scad]
    subprocess.run(cmd, check=True)


def main() -> None:
    _default_openscadpath()
    args = _parse_args()
    names = _load_preset_names(args.json)
    if not names:
        return
    _check_collisions(names)

    os.makedirs(args.build_dir, exist_ok=True)
    outputs = _outputs(args)
    for name in names:
        for target, label, suffix, flags in outputs:
            if args.target in ("all", target):
                _build(args, name, label, suffix, flags)


if __name__ == "__main__":
    main()
