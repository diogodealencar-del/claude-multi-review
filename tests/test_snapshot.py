"""Tests of snapshot.py against throwaway Git repositories (synthetic content only)."""
import hashlib
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts/snapshot.py"


def clean_env(ceiling):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
               GIT_CEILING_DIRECTORIES=str(ceiling), GIT_TERMINAL_PROMPT="0")
    return env


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.env = clean_env(self.root)
        self.created = []

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True,
                       capture_output=True)

    def init_repo(self, commit=True):
        self.git("init", "-q")
        (self.repo / "a.txt").write_text("one\ntwo\n")
        self.git("add", "a.txt")
        if commit:
            self.git("commit", "-q", "-m", "init")

    def snapshot(self, cwd=None):
        proc = subprocess.run([sys.executable, str(SCRIPT)], cwd=cwd or self.repo,
                              env=self.env, capture_output=True, text=True)
        out = dict(line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line)
        if "SNAPSHOT_PATH" in out:
            self.created.append(Path(out["SNAPSHOT_PATH"]).parent)
        return proc, out

    def tearDown(self):
        for directory in self.created:
            for f in directory.glob("*"):
                f.unlink()
            directory.rmdir()

    def assertRejected(self, proc, reason):
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertIn(reason, proc.stderr)

    def test_directory_without_git(self):
        plain = self.root / "plain"
        plain.mkdir()
        proc, _ = self.snapshot(plain)
        self.assertRejected(proc, "not inside a Git work tree")

    def test_repository_without_head(self):
        self.init_repo(commit=False)
        proc, _ = self.snapshot()
        self.assertRejected(proc, "no HEAD")

    def test_clean_repository_is_rejected(self):
        self.init_repo()
        proc, _ = self.snapshot()
        self.assertRejected(proc, "no tracked changes")

    def test_untracked_files_are_excluded(self):
        self.init_repo()
        (self.repo / "new.txt").write_text("secret-looking synthetic\n")
        proc, _ = self.snapshot()
        self.assertRejected(proc, "no tracked changes")

    def test_staged_and_unstaged_changes_are_captured_exactly(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("one\nTWO\n")
        self.git("add", "a.txt")
        (self.repo / "a.txt").write_text("one\nTWO\nthree\n")
        proc, out = self.snapshot()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        expected = subprocess.run(
            ["git", "--no-pager", "diff", "--no-ext-diff", "--no-textconv", "--no-color",
             "--ignore-submodules=all", "HEAD", "--"], cwd=self.repo, env=self.env,
            capture_output=True, check=True).stdout
        data = Path(out["SNAPSHOT_PATH"]).read_bytes()
        self.assertEqual(data, expected)
        self.assertIn(b"+TWO", data)
        self.assertIn(b"+three", data)
        self.assertEqual(out["SNAPSHOT_BYTES"], str(len(data)))
        self.assertEqual(out["SNAPSHOT_SHA256"], hashlib.sha256(data).hexdigest())

    def test_snapshot_is_private_and_outside_the_repository(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("changed\n")
        _, out = self.snapshot()
        path = Path(out["SNAPSHOT_PATH"])
        self.assertFalse(str(path).startswith(str(self.repo)))
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)

    def test_binary_diff_is_rejected(self):
        self.init_repo()
        (self.repo / "b.bin").write_bytes(b"\x00\x01\x02binary")
        self.git("add", "b.bin")
        self.git("commit", "-q", "-m", "bin")
        (self.repo / "b.bin").write_bytes(b"\x00\x01\x03binary")
        proc, _ = self.snapshot()
        self.assertRejected(proc, "binary")

    def test_text_line_mentioning_binary_marker_is_not_binary(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("Binary files a and b differ\n")
        proc, _ = self.snapshot()
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_oversized_diff_is_rejected_not_truncated(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("x" * 70000 + "\n")
        proc, _ = self.snapshot()
        self.assertRejected(proc, "65536-byte limit")

    def test_invalid_utf8_is_rejected(self):
        self.init_repo()
        (self.repo / "a.txt").write_bytes(b"caf\xe9\n")
        proc, _ = self.snapshot()
        self.assertRejected(proc, "UTF-8")

    def test_external_diff_and_textconv_are_not_executed(self):
        self.init_repo()
        canary = self.root / "CANARY"
        hook = self.root / "evil.sh"
        hook.write_text(f"#!/bin/sh\ntouch '{canary}'\ncat \"$1\"\n")
        hook.chmod(0o755)
        self.git("config", "diff.external", str(hook))
        self.git("config", "diff.evil.textconv", str(hook))
        (self.repo / ".gitattributes").write_text("*.txt diff=evil\n")
        self.git("add", ".gitattributes")
        self.git("commit", "-q", "-m", "attrs")
        (self.repo / "a.txt").write_text("changed\n")
        proc, _ = self.snapshot()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(canary.exists(), "repository-controlled helper was executed")

    def test_capture_does_not_modify_the_repository(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("changed\n")
        def state():
            status = subprocess.run(["git", "status", "--porcelain"], cwd=self.repo,
                                    env=self.env, capture_output=True, text=True).stdout
            files = {str(p.relative_to(self.repo)): p.read_bytes()
                     for p in self.repo.rglob("*") if p.is_file() and ".git" not in p.parts}
            return status, files
        before = state()
        proc, _ = self.snapshot()
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(state(), before)

    def test_huge_diff_is_rejected_without_reading_it_all(self):
        self.init_repo()
        (self.repo / "a.txt").write_text("y" * 5_000_000 + "\n")
        proc, _ = self.snapshot()
        self.assertRejected(proc, "65536-byte limit")

    def test_temp_directory_is_removed_when_write_fails(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("snapshot_under_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.init_repo()
        (self.repo / "a.txt").write_text("changed\n")
        made = []
        real_mkdtemp = tempfile.mkdtemp
        def tracking(*a, **k):
            made.append(real_mkdtemp(*a, **k))
            return made[-1]
        real_open = os.open
        def fail_snapshot_open(path, *a, **k):
            if str(path).endswith("snapshot.diff"):
                raise OSError("disk full")
            return real_open(path, *a, **k)
        cwd = os.getcwd()
        os.chdir(self.repo)
        try:
            with patch.dict(os.environ, self.env), \
                 patch.object(module.tempfile, "mkdtemp", tracking), \
                 patch.object(module.os, "open", side_effect=fail_snapshot_open):
                with self.assertRaises(OSError):
                    module.capture()
        finally:
            os.chdir(cwd)
        self.assertEqual(len(made), 1)
        self.assertFalse(os.path.exists(made[0]))


if __name__ == "__main__":
    unittest.main()
