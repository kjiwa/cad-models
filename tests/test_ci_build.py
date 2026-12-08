"""Tests for scripts/ci-build.sh: which make targets CI builds for a given change."""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(REPO_ROOT, "scripts", "ci-build.sh")
SHELLS = [shell for shell in ("sh", "/bin/dash") if shutil.which(shell)]

STUBS = {
    "make": '#!/bin/sh\nprintf \'%s\\n\' "$*" >> "$STUB_LOG"\n[ -z "${STUB_MAKE_FAIL:-}" ]\n',
    "xvfb-run": '#!/bin/sh\n[ "$1" = "-a" ] && shift\nexec "$@"\n',
    "nproc": "#!/bin/sh\necho 4\n",
}
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}


class CiBuildTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = os.path.join(tmp.name, "repo")
        self.home = os.path.join(tmp.name, "home")
        self.stubs = os.path.join(tmp.name, "stubs")
        self.log = os.path.join(tmp.name, "make.log")
        for path in (self.repo, self.home, self.stubs):
            os.makedirs(path)
        for name, body in STUBS.items():
            self._write(os.path.join(self.stubs, name), body)
            os.chmod(os.path.join(self.stubs, name), 0o755)
        self._git("init", "-q", "-b", "main")
        self._commit({"models/a/Makefile": "", "models/b/Makefile": "", "README.md": "x"})

    def _write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def _env(self, **extra):
        env = {
            "PATH": self.stubs + os.pathsep + os.environ["PATH"],
            "HOME": self.home,
            "STUB_LOG": self.log,
            **GIT_ENV,
        }
        env.update(extra)
        return env

    def _git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self._env(), check=True, capture_output=True, text=True
        ).stdout.strip()

    def _commit(self, files, remove=()):
        for rel, text in files.items():
            self._write(os.path.join(self.repo, rel), text)
        for rel in remove:
            shutil.rmtree(os.path.join(self.repo, rel))
        self._git("add", "-A")
        self._git("commit", "-q", "-m", "c")

    def _run(self, shell, **env):
        if os.path.exists(self.log):
            os.remove(self.log)
        result = subprocess.run(
            [shell, SCRIPT], cwd=self.repo, env=self._env(**env), capture_output=True, text=True
        )
        calls = []
        if os.path.exists(self.log):
            with open(self.log, encoding="utf-8") as f:
                calls = f.read().splitlines()
        return result, calls

    def _each_shell(self, expected_calls, expected_rc=0, **env):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                result, calls = self._run(shell, **env)
                self.assertEqual(result.returncode, expected_rc, result.stderr)
                self.assertEqual(calls, expected_calls)

    def test_shared_file_change_builds_all(self):
        for path in ("Makefile", "common.mk", "scripts/x.py", "lib/y/z.scad", ".github/w.yml", ".gitmodules"):
            self._commit({path: path})
            self._each_shell(["-j4 all"])

    def test_single_model_change_builds_only_that_model(self):
        self._commit({"models/a/a.scad": "x"})
        self._each_shell(["-j4 a"])

    def test_two_models_build_both(self):
        self._commit({"models/a/a.scad": "x", "models/b/b.scad": "x"})
        self._each_shell(["-j4 a b"])

    def test_deleted_model_is_not_built(self):
        self._commit({}, remove=["models/b"])
        self._each_shell([])

    def test_directory_without_makefile_is_not_built(self):
        self._commit({"models/c/c.scad": "x"})
        self._each_shell([])

    def test_change_outside_models_runs_no_make(self):
        self._commit({"README.md": "y"})
        self._each_shell([])

    def test_no_base_ref_builds_all(self):
        shutil.rmtree(os.path.join(self.repo, ".git"))
        self._git("init", "-q", "-b", "main")
        self._commit({"models/a/Makefile": ""})
        self._each_shell(["-j4 all"])

    def test_pull_request_base_wins(self):
        self._commit({"models/a/a.scad": "x"})
        self._git("update-ref", "refs/remotes/origin/main", "HEAD")
        self._commit({"models/b/b.scad": "x"})
        self._commit({"README.md": "y"})
        self._each_shell(["-j4 b"], GITHUB_EVENT_NAME="pull_request", GITHUB_BASE_REF="main")

    def test_event_before_is_used(self):
        before = self._git("rev-parse", "HEAD")
        self._commit({"models/a/a.scad": "x"})
        self._commit({"README.md": "y"})
        self._each_shell(["-j4 a"], GITHUB_EVENT_BEFORE=before)

    def test_zero_event_before_falls_back_to_parent(self):
        self._commit({"models/b/b.scad": "x"})
        self._each_shell(["-j4 b"], GITHUB_EVENT_BEFORE="0" * 40)

    def test_failing_make_fails_the_script(self):
        self._commit({"Makefile": "x"})
        self._each_shell(["-j4 all"], expected_rc=1, STUB_MAKE_FAIL="1")

    def test_failing_git_diff_fails_the_script(self):
        head = self._git("rev-parse", "HEAD")
        self._git("checkout", "-q", "--orphan", "other")
        self._commit({"unrelated": "x"})
        unrelated = self._git("rev-parse", "HEAD")
        self._git("checkout", "-q", "main")
        self.assertNotEqual(head, unrelated)
        self._each_shell([], expected_rc=1, GITHUB_EVENT_BEFORE=unrelated)


if __name__ == "__main__":
    unittest.main()
