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
