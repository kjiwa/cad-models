#!/usr/bin/env python3
"""Print the OpenSCAD flags that select the Manifold backend, or nothing if unsupported."""

import subprocess
import sys


def detect_backend_flag(*command):
    """command is the OpenSCAD invocation, one word per argument; it defaults to openscad."""
    # Older OpenSCAD builds (e.g. the apt package on Ubuntu) support neither --backend
    # nor --enable=manifold, so probe --help rather than assuming Manifold.
    try:
        result = subprocess.run([*(command or ("openscad",)), "--help"], capture_output=True, text=True)
    except OSError:
        return []
    help_text = result.stdout + result.stderr
    if "--backend" in help_text:
        return ["--backend=Manifold"]
    if "manifold" in help_text:
        return ["--enable=manifold"]
    return []


if __name__ == "__main__":
    print(" ".join(detect_backend_flag(*sys.argv[1:])))
