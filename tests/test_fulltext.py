"""Tests for whole texts: what changes, and what must stay the same."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from magickey.fulltext import convert_text

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


class Tests(unittest.TestCase):
    def test_changed(self):
        for text, expected in CASES["text_changed"].items():
            with self.subTest(text):
                self.assertEqual(convert_text(text), expected)

    def test_same(self):
        for text in CASES["text_same"]:
            with self.subTest(text):
                self.assertIsNone(convert_text(text))


if __name__ == "__main__":
    unittest.main()
