"""Tests for scripts/openscad_backend.py: the Manifold flag for a given OpenSCAD command."""

import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(REPO_ROOT, "scripts", "openscad_backend.py")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

from openscad_backend import detect_backend_flag  # noqa: E402


class OpenscadBackendTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def _stub(self, name, body):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n" + body + "\n")
        os.chmod(path, 0o755)
        return path

    def _cli(self, *command):
        return subprocess.run([sys.executable, SCRIPT, *command], capture_output=True, text=True)

    def test_backend_option_selects_manifold(self):
        self.assertEqual(detect_backend_flag(self._stub("new", "echo '  --backend arg'")), ["--backend=Manifold"])

    def test_enable_option_selects_manifold(self):
        self.assertEqual(detect_backend_flag(self._stub("mid", "echo '--enable arg: manifold' >&2")), ["--enable=manifold"])

    def test_old_build_gets_no_flag(self):
        self.assertEqual(detect_backend_flag(self._stub("old", "echo '--render'")), [])

    def test_command_of_several_words_probes_the_whole_command(self):
        openscad = self._stub("new", "echo '  --backend arg'")
        wrapper = self._stub("wrap", '[ "$1" = "-a" ] && shift\nexec "$@"')
        result = self._cli(wrapper, "-a", openscad)
        self.assertEqual(result.stdout.strip(), "--backend=Manifold")

    def test_missing_binary_prints_nothing_and_no_traceback(self):
        result = self._cli(os.path.join(self.dir, "absent"))
        self.assertEqual((result.returncode, result.stdout.strip(), result.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
