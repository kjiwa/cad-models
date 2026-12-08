"""Tests for scripts/link-libraries.sh and the setup-openscad wrapper."""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LINK_LIBRARIES = os.path.join(REPO_ROOT, "scripts", "link-libraries.sh")
WRAPPER = os.path.join(REPO_ROOT, ".github", "actions", "setup-openscad", "openscad.sh")
LIBRARIES = sorted(
    name for name in os.listdir(os.path.join(REPO_ROOT, "lib")) if os.path.isdir(os.path.join(REPO_ROOT, "lib", name))
)


def _target_dir(home):
    if os.uname().sysname == "Linux":
        return os.path.join(home, ".local", "share", "OpenSCAD", "libraries")
    return os.path.join(home, "Documents", "OpenSCAD", "libraries")


class LinkLibrariesTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name
        self.target = _target_dir(self.home)

    def _run(self):
        env = {"PATH": os.environ["PATH"], "HOME": self.home}
        return subprocess.run(["sh", LINK_LIBRARIES], env=env, capture_output=True, text=True)

    def test_links_every_library_and_is_repeatable(self):
        for _ in range(2):
            result = self._run()
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(os.listdir(self.target)), LIBRARIES)

    def test_dangling_link_does_not_stop_the_other_libraries(self):
        os.makedirs(self.target)
        os.symlink(os.path.join(self.home, "moved-away"), os.path.join(self.target, LIBRARIES[0]))
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(os.listdir(self.target)), LIBRARIES)


class OpenscadWrapperTestCase(unittest.TestCase):
    def test_runs_the_apprun_beside_it_whatever_home_is(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "squashfs-root"))
            apprun = os.path.join(tmp, "squashfs-root", "AppRun")
            with open(apprun, "w", encoding="utf-8") as f:
                f.write('#!/bin/sh\nprintf \'%s\\n\' "$*"\n')
            os.chmod(apprun, 0o755)
            wrapper = shutil.copy(WRAPPER, os.path.join(tmp, "openscad"))
            env = {"PATH": tmp + os.pathsep + os.environ["PATH"], "HOME": os.path.join(tmp, "elsewhere")}
            result = subprocess.run(["openscad", "-o", "out.stl"], env=env, capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "-o out.stl"), result.stderr)
        self.assertTrue(os.access(WRAPPER, os.X_OK), wrapper)


if __name__ == "__main__":
    unittest.main()
