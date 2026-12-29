"""Turns a regular date into a Hebrew one, and words like "today" into a full date."""
import re
from datetime import date, datetime, timedelta

from .hebrew import HEBREW

H = HEBREW["dates"]
MONTHS = H["months"].split()
UNITS, TENS, HUNDREDS = H["letter_units"], H["letter_tens"], H["letter_hundreds"]
WEEKDAYS_EN = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS_EN = "January February March April May June July August September October November December".split()
DAY_WORDS_EN = {"yesterday": -1, "today": 0, "tomorrow": 1}
EPOCH = 1373427                         # lines up the Hebrew day count with Python's


def is_leap(year):
    return (7 * year + 1) % 19 < 7


def elapsed(year):
    """Days from the start of the count to the new year, including postponements."""
    months = (235 * year - 234) // 19
    parts = 12084 + 13753 * months
    day = 29 * months + parts // 25920
    return day + 1 if 3 * (day + 1) % 7 < 3 else day


def new_year(year):
    before, this, after = elapsed(year - 1), elapsed(year), elapsed(year + 1)
    fix = 2 if after - this == 356 else 1 if this - before == 382 else 0
    return this + fix - EPOCH


def months_of(year):
    """Month names and lengths, from Tishrei to Elul."""
    length = new_year(year + 1) - new_year(year)
    days = [30, 30 if length % 10 == 5 else 29, 29 if length % 10 == 3 else 30,
            29, 30, 29, 30, 29, 30, 29, 30, 29]
    table = list(zip(MONTHS, days))
    if is_leap(year):
        table[5:6] = zip(H["leap_adar"], (30, 29))
    return table


def letters(n):
    """A number written in Hebrew letters, with its quote marks."""
    text = H["letter_400"] * (n // 400) + HUNDREDS[n % 400 // 100].strip()
    n %= 100
    if n in (15, 16):                   # written as 9+6 and 9+7
        text += H["letter_9"] + UNITS[n - 9]
    else:
        text += (TENS[n // 10] + UNITS[n % 10]).replace(" ", "")
    return text + "'" if len(text) == 1 else text[:-1] + '"' + text[-1]


def to_hebrew(day):
    ordinal = day.toordinal()
    year = day.year + 3761
    if new_year(year) > ordinal:
        year -= 1
    left = ordinal - new_year(year)
    for name, days in months_of(year):
        if left < days:
            return f"{letters(left + 1)} {H['in']}{name} {letters(year % 1000)}"
        left -= days


def hebrew_date(text):
    m = re.fullmatch(r"(\d{1,2})([/.\-])(\d{1,2})\2(\d{4}|\d{2})", text)
    if not m:
        return None
    year = int(m[4])
    if len(m[4]) == 2:                  # 26 is 2026, 85 is 1985
        year += 2000 if year < 50 else 1900
    if not 1900 <= year <= 2200:
        return None
    try:
        return to_hebrew(date(year, int(m[3]), int(m[1])))
    except ValueError:                  # no such date, like 31/02
        return None


def today_word(text, now=None):
    """Today, tomorrow and yesterday become a full date, "now" becomes the time. Hebrew or English."""
    now = now or datetime.now()
    word = text.lower()
    if word in (H["now"], "now"):
        return f"{now:%H:%M}"
    if word in DAY_WORDS_EN:
        day = now.date() + timedelta(DAY_WORDS_EN[word])
        return f"{WEEKDAYS_EN[day.weekday()]}, {MONTHS_EN[day.month - 1]} {day.day}, {day.year}"
    if text not in H["day_words"]:
        return None
    day = now.date() + timedelta(H["day_words"][text])
    return f"{H['weekdays'][day.weekday()]}, {to_hebrew(day)} ({day.day}/{day.month}/{day.year})"
