"""Opens Hebrew acronyms, and shortens phrases back, using the list in acronyms.txt."""
import re
import shutil
import sys
from pathlib import Path

from .hebrew import LETTERS, PREFIXES

NAME = "acronyms.txt"


def user_file():
    """The file the user edits, next to the program."""
    if getattr(sys, "frozen", False):               # running as an EXE
        return Path(sys.executable).parent / NAME
    return Path(__file__).resolve().parent.parent / NAME


def ensure_user_file():
    """The EXE has the list packed inside. The first time, put a copy outside for editing."""
    path = user_file()
    if not path.exists() and hasattr(sys, "_MEIPASS"):
        shutil.copy(Path(sys._MEIPASS) / NAME, path)
    return path


def load():
    path = user_file()
    if not path.exists() and hasattr(sys, "_MEIPASS"):
        path = Path(sys._MEIPASS) / NAME
    if not path.exists():
        return {}
    table = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        short, sep, full = line.partition("=")
        if sep and full.strip() and not line.startswith("#"):
            table[normalize_quotes(short.strip())] = full.strip()
    return table


def normalize_quotes(text):
    """Word turns straight quotes into curly ones. Make them all the same."""
    return re.sub("[\u05f3’‘`]", "'", re.sub("[\u05f4“”„]|''", '"', text))


def acronym(text, table=None):
    if not re.fullmatch(rf"[{LETTERS}]+(\"[{LETTERS}]|')", text):
        return None
    table = load() if table is None else table
    for cut in range(3):                            # no prefix, one letter, two letters
        if text[cut:] in table and all(c in PREFIXES for c in text[:cut]):
            return text[:cut] + table[text[cut:]]
    return None


def shorten(text):
    """The other way round: a full phrase becomes its acronym."""
    if "\n" in text:
        return None
    text = " ".join(text.split())
    table = {}
    for short, full in load().items():
        table.setdefault(full, short)               # several acronyms, one meaning: the first wins
    for cut in range(3):
        if text[cut:] in table and all(c in PREFIXES for c in text[:cut]):
            return text[:cut] + table[text[cut:]]
    return None
