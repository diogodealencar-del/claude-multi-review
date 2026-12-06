import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts"
sys.path.insert(0, str(SCRIPTS))
import gpt_review
from process_runner import ProcessResult


class GptReviewTests(unittest.TestCase):
    def invoke(self, args, content="+ synthetic diff"):
        stderr, stdout = io.StringIO(), io.StringIO()
        raw = content if isinstance(content, bytes) else content.encode("utf-8")
        stdin = io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8")
        with patch.object(sys, "stdin", stdin), \
             contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(stdout):
            code = gpt_review.main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_consent_required(self):
        with patch("gpt_review.run_process") as runner:
            code, _, stderr = self.invoke([])
        self.assertEqual(code, 2)
        self.assertIn("consent", stderr)
        runner.assert_not_called()

    def test_empty_diff_rejected_before_provider(self):
        with patch("gpt_review.run_process") as runner:
            code, _, _ = self.invoke(["--consent-to-send"], " ")
        self.assertEqual(code, 2)
        runner.assert_not_called()

    def test_oversized_diff_rejected(self):
        with patch("gpt_review.run_process") as runner:
            code, _, _ = self.invoke(["--consent-to-send"], "a" * 65537)
        self.assertEqual(code, 2)
        runner.assert_not_called()

    def test_missing_executable(self):
        with patch("gpt_review.shutil.which", return_value=None):
            code, _, stderr = self.invoke(["--consent-to-send"])
        self.assertEqual(code, 3)
        self.assertIn("not found", stderr)

    def test_success(self):
        with patch("gpt_review.shutil.which", return_value=sys.executable), \
             patch("gpt_review.run_process", return_value=ProcessResult("ok", "Finding")) as runner:
            code, stdout, _ = self.invoke(["--consent-to-send"])
        self.assertEqual(code, 0)
        self.assertEqual(stdout, "Finding\n")
        self.assertIn("synthetic diff", runner.call_args.args[1])
        self.assertNotIn("synthetic diff", runner.call_args.args[0])

    def test_error_excludes_provider_stderr(self):
        with patch("gpt_review.shutil.which", return_value=sys.executable), \
             patch("gpt_review.run_process", return_value=ProcessResult("error", "Provider exited with status 1")):
            code, stdout, stderr = self.invoke(["--consent-to-send"])
        self.assertEqual(code, 3)
        self.assertEqual(stdout, "")
        self.assertIn("error", stderr.lower())
