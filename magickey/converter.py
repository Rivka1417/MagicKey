"""Decides what to do with the selected text. New tools are added here."""
import re

from .acronyms import acronym, normalize_quotes, shorten
from .calculator import calc, pretty
from .equations import equation
from .hebrew_date import hebrew_date, today_word
from .hebrew_numbers import money, number

CONVERTERS = [calc, equation, pretty, hebrew_date, today_word, money, number, acronym, shorten]


def convert(text):
    """For a single selected item. Whole texts are handled in fulltext.py."""
    text = re.sub("[\u200e\u200f\u202a-\u202e]", "", text)
    before, after = re.match(r"\s*", text)[0], re.search(r"\s*\Z", text)[0]
    core = normalize_quotes(text.strip())
    if not core:
        return None
    for converter in CONVERTERS:
        result = converter(core)
        if result:
            return before + result + after      # keep the selected spaces and line breaks
    return None
