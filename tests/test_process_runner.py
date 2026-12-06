import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts"))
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
