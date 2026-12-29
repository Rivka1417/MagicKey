"""On-screen text in Hebrew or English. The user's choice is remembered."""
import ctypes
import json
import os
from pathlib import Path

from .hebrew import ROOT

TEXTS = json.loads((ROOT / "window_text.json").read_text(encoding="utf-8-sig"))
SAVED = Path(os.environ.get("APPDATA", Path.home())) / "MagicKey" / "language.txt"
WINDOWS_HEBREW = 0x0D


def current():
    """The saved language. The first time: Hebrew if Windows is in Hebrew, otherwise English."""
    try:
        saved = SAVED.read_text(encoding="utf-8").strip()
        if saved in TEXTS:
            return saved
    except (OSError, UnicodeDecodeError):   # nothing saved yet
        pass
    return "he" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == WINDOWS_HEBREW else "en"


def text():
    return TEXTS[current()]


def switch():
    """Moves to the other language and returns its texts."""
    other = "en" if current() == "he" else "he"
    try:
        SAVED.parent.mkdir(exist_ok=True)
        SAVED.write_text(other, encoding="utf-8")
    except OSError:                         # cannot save: the switch lasts until the program closes
        pass
    return TEXTS[other]
