"""Negative-path tests for gpt_review (in-process, provider mocked)."""
import contextlib
import hashlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts"))
import gpt_review
from process_runner import ProcessResult

OK = ["--consent-to-send"]


class NegativeTests(unittest.TestCase):
    def invoke(self, args, content=b"+ synthetic diff\n", result=None, which=sys.executable):
        stdout, stderr = io.StringIO(), io.StringIO()
        raw = content if isinstance(content, bytes) else content.encode()
        stdin = io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8")
        runner = patch("gpt_review.run_process", return_value=result or ProcessResult("ok", "F"))
        with patch.object(sys, "stdin", stdin), runner as run, \
             patch("gpt_review.shutil.which", return_value=which) as finder, \
             contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                code = gpt_review.main(args)
            except SystemExit as exit_:
                code = exit_.code
        return code, stdout.getvalue(), stderr.getvalue(), run, finder

    def test_invalid_arguments_never_reach_the_provider(self):
        cases = [["--effort", "xhigh"], ["--bogus"], ["--model"], ["--timeout", "abc"]]
        for extra in cases:
            with self.subTest(extra=extra):
                code, _, _, run, _ = self.invoke(OK + extra)
                self.assertEqual(code, 2)
                run.assert_not_called()

    def test_timeout_bounds(self):
        for value in ("0", "0.5", "601", "-1", "nan", "inf"):
            with self.subTest(value=value):
                code, _, _, run, _ = self.invoke(OK + ["--timeout", value])
                self.assertEqual(code, 2)
                run.assert_not_called()
        for value in ("1", "600"):
            with self.subTest(value=value):
                self.assertEqual(self.invoke(OK + ["--timeout", value])[0], 0)

    def test_invalid_model_is_rejected_before_provider_runs(self):
        for model in ("a b", "x;touch y", "$(id)", "é", "a" * 81):
            with self.subTest(model=model):
                code, _, _, run, _ = self.invoke(OK + ["--model", model])
                self.assertNotEqual(code, 0)
                run.assert_not_called()

    def test_invalid_utf8_is_a_clean_rejection(self):
        code, out, err, run, _ = self.invoke(OK, b"+ caf\xe9\n")
        self.assertEqual(code, 2)
        self.assertIn("UTF-8", err)
        self.assertNotIn("Traceback", err)
        run.assert_not_called()

    def test_nul_byte_is_rejected(self):
        code, _, _, run, _ = self.invoke(OK, b"+ a\x00b\n")
        self.assertEqual(code, 2)
        run.assert_not_called()

    def test_size_limit_is_exact(self):
        line = b"+" + b"a" * 100 + b"\n"
        exact = (line * 700)[:65536]
        self.assertEqual(self.invoke(OK, exact)[0], 0)
        code, _, _, run, _ = self.invoke(OK, exact + b"a")
        self.assertEqual(code, 2)
        run.assert_not_called()

    def test_crlf_is_preserved(self):
        _, _, _, run, _ = self.invoke(OK, b"+ a\r\n+ b\r\n")
        self.assertTrue(run.call_args.args[1].endswith("+ a\r\n+ b\r\n"))

    def test_snapshot_hash_binding(self):
        diff = b"+ approved\n"
        good = hashlib.sha256(diff).hexdigest()
        self.assertEqual(self.invoke(OK + ["--expect-sha256", good], diff)[0], 0)
        self.assertEqual(self.invoke(OK + ["--expect-sha256", good.upper()], diff)[0], 0)
        code, _, err, run, _ = self.invoke(OK + ["--expect-sha256", good], b"+ altered\n")
        self.assertEqual(code, 2)
        self.assertIn("snapshot hash", err)
        run.assert_not_called()

    def test_empty_or_malformed_expected_hash_fails_closed(self):
        for bad in ("", "abc", "g" * 64, "a" * 63, "a" * 65):
            with self.subTest(bad=bad):
                code, _, err, run, _ = self.invoke(OK + ["--expect-sha256", bad])
                self.assertEqual(code, 2)
                self.assertIn("64 hexadecimal", err)
                run.assert_not_called()

    def test_invalid_model_exits_2_before_any_workspace_or_provider(self):
        with patch("gpt_review.tempfile.TemporaryDirectory") as workspace:
            code, _, _, run, finder = self.invoke(OK + ["--model", "x;touch y"])
        self.assertEqual(code, 2)
        workspace.assert_not_called()
        run.assert_not_called()

    def test_provider_failures_are_reported_once_without_retry_or_output(self):
        for status in ("timeout", "unavailable", "error"):
            with self.subTest(status=status):
                code, out, err, run, finder = self.invoke(
                    OK, result=ProcessResult(status, "detail"))
                self.assertEqual(code, 3)
                self.assertEqual(out, "")
                self.assertIn(status, err)
                self.assertEqual(run.call_count, 1)
                finder.assert_called_once_with("codex")  # no other provider is looked up


if __name__ == "__main__":
    unittest.main()
