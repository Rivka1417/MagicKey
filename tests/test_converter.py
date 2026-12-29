"""Tests for a single selected item. Run from the project folder: python -m unittest discover tests"""
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from magickey.acronyms import load
from magickey.converter import convert
from magickey.fulltext import convert_text
from magickey.hebrew_date import today_word
from magickey.keyboard import parse_hotkey
from magickey.language import TEXTS

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


class Tests(unittest.TestCase):
    def test_convert(self):
        for text, expected in CASES["convert"].items():
            with self.subTest(text):
                self.assertEqual(convert(text), expected)

    def test_acronyms_both_ways(self):
        table = load()
        for short, full in table.items():
            with self.subTest(short):
                self.assertEqual(convert(short), full)
                self.assertEqual(table[convert(full)], full)

    def test_today(self):
        for word, expected in CASES["today"].items():
            with self.subTest(word):
                self.assertEqual(today_word(word, datetime(2026, 12, 31, 9, 5)), expected)
        word, expected = CASES["saturday"]
        self.assertEqual(today_word(word, datetime(2027, 1, 1)), expected)
        self.assertIsNone(convert_text(CASES["today_in_sentence"]))

    def test_both_languages_are_complete(self):
        self.assertEqual(TEXTS["he"].keys(), TEXTS["en"].keys())
        self.assertEqual(TEXTS["he"]["status"].keys(), TEXTS["en"]["status"].keys())

    def test_hotkey(self):
        self.assertEqual(parse_hotkey("f9"), (0, 0x78))
        self.assertEqual(parse_hotkey("ctrl+alt+m"), (3, 0x4D))
        for bad in ("m", "shift+m", "f13", "win+m", ""):
            with self.assertRaises(ValueError):
                parse_hotkey(bad)


if __name__ == "__main__":
    unittest.main()
