#!/usr/bin/env python3
"""Print the OpenSCAD flags that select the Manifold backend, or nothing if unsupported."""

import subprocess
import sys


def detect_backend_flag(openscad="openscad"):
    # Older OpenSCAD builds (e.g. the apt package on Ubuntu) support neither --backend
    # nor --enable=manifold, so probe --help rather than assuming Manifold.
    result = subprocess.run([openscad, "--help"], capture_output=True, text=True)
    help_text = result.stdout + result.stderr
    if "--backend" in help_text:
        return ["--backend=Manifold"]
    if "manifold" in help_text:
        return ["--enable=manifold"]
    return []


if __name__ == "__main__":
    print(" ".join(detect_backend_flag(*sys.argv[1:2])))
