"""Loads every Hebrew word the program needs from hebrew.json, so the code itself has none."""
import json
import sys
from pathlib import Path

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))   # _MEIPASS: inside the EXE
HEBREW = json.loads((ROOT / "hebrew.json").read_text(encoding="utf-8-sig"))

PREFIXES = HEBREW["letter_prefixes"]    # one-letter prefixes such as "and", "in", "the"
LETTERS = "\u05d0-\u05ea"               # alef to tav, for use inside a regex [ ]
SHEKEL_SIGN = "\u20aa"
