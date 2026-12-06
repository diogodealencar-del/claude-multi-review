import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts"))
import process_runner
from process_runner import run_process


class ProcessRunnerTests(unittest.TestCase):
    def run_fake(self, code, timeout=5):
        with tempfile.TemporaryDirectory() as directory:
            return run_process([sys.executable, "-c", code], "synthetic",
                               Path(directory), timeout)

    def test_stdin(self):
        result = self.run_fake("import sys; print(sys.stdin.read())")
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.output.strip(), "synthetic")

    def test_failure(self):
        self.assertEqual(self.run_fake("raise SystemExit(3)").status, "error")

    def test_empty(self):
        self.assertEqual(self.run_fake("pass").status, "error")

    def test_timeout(self):
        self.assertEqual(self.run_fake("import time; time.sleep(10)", 0.1).status,
                         "timeout")

    def test_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_process([directory + "/missing"], "synthetic", Path(directory))
        self.assertEqual(result.status, "unavailable")

    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            for argv, ws, timeout in (([], Path(directory), 1), (["relative"], Path(directory), 1),
                                      ([sys.executable], Path("relative"), 1),
                                      ([sys.executable], Path(directory) / "missing", 1),
                                      ([sys.executable], Path(directory), 0)):
                with self.subTest(argv=argv, ws=ws, timeout=timeout), self.assertRaises(ValueError):
                    run_process(argv, "x", ws, timeout)

    def test_kill_group_tolerates_permission_error(self):
        from unittest.mock import patch
        import process_runner
        with patch.object(process_runner.os, "killpg", side_effect=PermissionError):
            result = self.run_fake("import time; time.sleep(3)", 0.2)
        self.assertEqual(result.status, "timeout")

    def test_environment_allowlist(self):
        env = {"PATH": "/bin", "HOME": "/h", "LC_ALL": "C", "OPENAI_API_KEY": "k",
               "CODEX_HOME": "/c", "HTTPS_PROXY": "p", "AWS_SECRET_ACCESS_KEY": "x",
               "GITHUB_TOKEN": "y", "ANTHROPIC_API_KEY": "z", "SSH_AUTH_SOCK": "s"}
        self.assertEqual(sorted(process_runner.provider_env(env)),
                         ["CODEX_HOME", "HOME", "HTTPS_PROXY", "LC_ALL", "OPENAI_API_KEY", "PATH"])

    def test_child_does_not_see_unrelated_secrets(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"AWS_SECRET_ACCESS_KEY": "canary", "OPENAI_API_KEY": "kept"}):
            result = self.run_fake("import os; print(os.environ.get('AWS_SECRET_ACCESS_KEY'), os.environ.get('OPENAI_API_KEY'))")
        self.assertEqual(result.output.strip(), "None kept")

    def test_output_limit(self):
        result = self.run_fake("import sys; sys.stdout.write('x' * (2 << 20))", 20)
        self.assertEqual(result.status, "error")
        self.assertIn("size limit", result.output)

    def test_output_just_under_limit_is_returned(self):
        result = self.run_fake("import sys; sys.stdout.write('x' * ((1 << 20) - 1))", 20)
        self.assertEqual(result.status, "ok")
        self.assertEqual(len(result.output), (1 << 20) - 1)

    def test_large_prompt_roundtrip_and_no_stdin_deadlock(self):
        big = "é" * 32768  # 64 KiB, larger than a default pipe buffer
        with tempfile.TemporaryDirectory() as directory:
            ok = run_process([sys.executable, "-c", "import sys; sys.stdout.write(sys.stdin.read())"],
                             big, Path(directory), 10)
            stuck = run_process([sys.executable, "-c", "import time; time.sleep(5)"],
                                big * 4, Path(directory), 0.5)
        self.assertEqual((ok.status, ok.output), ("ok", big))
        self.assertEqual(stuck.status, "timeout")

    def test_stderr_is_not_returned(self):
        result = self.run_fake("import sys; sys.stderr.write('SECRET'); print('out')")
        self.assertEqual(result.status, "ok")
        self.assertNotIn("SECRET", result.output)
