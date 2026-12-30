"""Whole text: finds the exercises, sums, numbers and acronyms in it and converts only those."""
import re

from .acronyms import acronym, load, normalize_quotes
from .calculator import LOWERED, RAISED_RUN, calc, tidy
from .equations import equation
from .hebrew import HEBREW, LETTERS, PREFIXES, SHEKEL_SIGN
from .hebrew_numbers import money, number, words

H = HEBREW["text"]
Q, G = "(?:[\"\u05f4“”„]|'')", "['\u05f3’‘`]"     # every kind of double and single quote
NUM = r"(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?"
UNITS = "|".join(Q.join(pair) for pair in H["measure_units"])
SHEKELS = "|".join([Q.join(H["shekel_short"]), SHEKEL_SIGN, *H["shekel_words"]])
PLURALS, SINGLE = "|".join(H["plural_endings"]), "|".join(H["single_nouns"])

NAMES = rf"(?:log(?:_?\d+|[{LOWERED}]+)?|ln|e)(?![A-Za-z_])"
EXERCISE = re.compile(rf"(?<![\w.,:/+*=\-^])\(*(?:\d|{NAMES})(?:[\d.,+\-\u2212*/×÷^() ]|{RAISED_RUN}|{NAMES})*(?:= *~ *\d{{1,2}}(?!\w)|= *-?\d?)?",
                      re.IGNORECASE)
LINE = re.compile(r"(?m)^([ \t]*(?:\d+[.)][ \t]+)?)([^\r\n]+?)([ \t]*)(?=\r|$)")
AMOUNT = re.compile(rf"(?<![\w.,:/+*=\-\"'])([{PREFIXES}]{{0,2}})([-\u05be]?)({SHEKEL_SIGN}?)({NUM})([ \u00a0]?)"
                    rf"({SHEKELS}|{UNITS}|[{LETTERS}]+(?:{PLURALS})|{SINGLE}|)(?![\w\"\u05f4”'])")
ACRONYM = re.compile(rf"(?<![\w\"\u05f4”'\u05f3’])[{LETTERS}]+(?:{Q}[{LETTERS}]|{G})(?!\w)")

# After these words (page, room, year...) the number is a name or a place, not an amount
LABELS = set(H["labels"])


def fix_exercise(m):
    run = m[0]
    if re.search(r"= *-?\d$", run):                   # already solved
        return run
    if "~" in run:                                  # asks for rounding: 10/3=~2
        return calc(run) or run
    core = run.rstrip(" ,.+-\u2212*/×÷^")
    while core.count(")") > core.count("("):        # a bracket that belongs to the sentence
        core = core[:core.rindex(")")].rstrip()
    while core.count("(") > core.count(")") and core.startswith("("):
        core = core[1:]
    start = run.index(core)
    # 10-20 and 3/4 are usually a range or a fraction, so they need an = sign
    # Powers, log and e also need one. Without it, they only get a nicer form, in convert_text
    if not core.endswith("=") and (not re.search(r"[+*×÷]", core) or re.search(rf"[A-Za-z^]|{RAISED_RUN}", core)):
        return run
    result = calc(core)
    return run[:start] + result + run[start + len(core):] if result else run


def fix_amount(m):
    prefix, dash, sign, num, _, unit = m.groups()
    if (dash and not prefix) or not (unit or sign) or re.match(r"0\d", num):
        return m[0]
    before = m.string[max(0, m.start() - 40):m.start()].split()
    label = normalize_quotes(before[-1]).strip('(,:') if before else ""
    if label in LABELS or (label[:1] in tuple(PREFIXES) and label[1:] in LABELS):
        return m[0]
    clean = normalize_quotes(unit)
    if re.fullmatch(UNITS, clean):
        result = None if "." in num else f"{words(int(num.replace(',', '')), False)} {clean}"
    else:
        result = money(f"{sign}{num} {clean}".strip()) or number(f"{num} {clean or SHEKEL_SIGN}")
    return prefix + result if result else m[0]


def fix_line(m):
    """A line that is only an equation, with or without a number such as 1. before it."""
    solved = equation(m[2], in_text=True)
    return m[1] + solved + m[3] if solved else m[0]


def convert_text(text):
    """Returns the converted text, or None if there is nothing to change."""
    text = re.sub("[\u200e\u200f\u202a-\u202e]", "", text)
    table = load()
    fixed = LINE.sub(fix_line, text)
    fixed = EXERCISE.sub(fix_exercise, fixed)
    fixed = tidy(fixed)
    fixed = AMOUNT.sub(fix_amount, fixed)
    fixed = ACRONYM.sub(lambda m: acronym(normalize_quotes(m[0]), table) or m[0], fixed)
    return fixed if fixed != text else None
