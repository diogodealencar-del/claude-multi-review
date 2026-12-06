import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/multi-review/scripts"))
from coordinator import Result, select_providers, consolidate


class CoordinatorTests(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(select_providers("all"), ("gpt", "gemini"))
        self.assertEqual(select_providers("gpt"), ("gpt",))
        self.assertEqual(select_providers("gemini"), ("gemini",))

    def test_no_default(self):
        with self.assertRaises(ValueError):
            select_providers("")

    def test_partial(self):
        self.assertEqual(consolidate("all", [Result("gpt", "ok", "finding")]),
                         "gpt: ok\nfinding\n\ngemini: unavailable (no result)")

    def test_duplicate(self):
        r = Result("gpt", "ok", "finding")
        with self.assertRaises(ValueError):
            consolidate("all", [r, r])

    def test_no_fallback(self):
        with self.assertRaises(ValueError):
            consolidate("gpt", [Result("gemini", "ok", "finding")])

    def test_partial_failure_keeps_each_provider_separate(self):
        text = consolidate("all", [Result("gpt", "ok", "GPT-FINDING"),
                                   Result("gemini", "timeout", "Provider exceeded timeout")])
        gpt, gemini = text.split("\n\n")
        self.assertEqual(gpt, "gpt: ok\nGPT-FINDING")
        self.assertEqual(gemini, "gemini: timeout\nProvider exceeded timeout")
        self.assertNotIn("GPT-FINDING", gemini)

    def test_all_providers_failing_is_reported_not_hidden(self):
        text = consolidate("all", [Result("gpt", "error", "e1"), Result("gemini", "unavailable", "e2")])
        self.assertIn("gpt: error", text)
        self.assertIn("gemini: unavailable", text)

    def test_unknown_status_rejected(self):
        with self.assertRaises(ValueError):
            consolidate("gpt", [Result("gpt", "approved", "")])

    def test_missing_provider_is_never_substituted(self):
        self.assertEqual(consolidate("gemini", []), "gemini: unavailable (no result)")


if __name__ == "__main__":
    unittest.main()
