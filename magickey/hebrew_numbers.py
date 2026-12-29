"""Turns numbers and sums of money into Hebrew words, masculine or feminine."""
import re

from .hebrew import HEBREW, LETTERS, SHEKEL_SIGN

H = HEBREW["numbers"]
FEM, MASC = H["feminine"].split(), H["masculine"].split()
TEENS_F, TEENS_M = H["teens_feminine"].split(), H["teens_masculine"].split()
TENS, THOUSANDS = H["tens"].split(), H["thousands"].split()
FEM_NOUNS, MASC_NOUNS = set(H["feminine_nouns"].split()), set(H["masculine_nouns"].split())
SHEKEL = {SHEKEL_SIGN, *H["shekel_names"]}


def is_fem(noun):
    if noun in FEM_NOUNS: return True       # exceptions first
    if noun in MASC_NOUNS: return False
    return noun.endswith(tuple(H["feminine_endings"]))


def join(parts):
    return " ".join(parts[:-1] + [H["and"] + parts[-1]]) if len(parts) > 1 else parts[0]


def small(n, fem):                          # 1 to 999
    p = []
    if n >= 100:
        h = n // 100
        p.append(H["hundred"] if h == 1 else H["two_hundred"] if h == 2 else f"{FEM[h]} {H['hundreds']}")
        n %= 100
    if n >= 20:
        p.append(TENS[n // 10 - 2]); n %= 10
    if n > 10:
        p.append(f"{TEENS_F[n - 11]} {H['teen_feminine']}" if fem else f"{TEENS_M[n - 11]} {H['teen_masculine']}")
    elif n:
        p.append((FEM if fem else MASC)[n])
    return p


def words(n, fem):
    if n == 0: return FEM[0]
    p, m, t = [], n // 1_000_000, n // 1000 % 1000
    if m:
        p.append(H["million"] if m == 1 else H["two_million"] if m == 2
                 else f"{join(small(m, False))} {H['million']}")
    if t > 10:
        p.append(f"{join(small(t, False))} {H['thousand']}")
    elif t:
        p.append(THOUSANDS[t - 1] + (f" {H['thousands_plural']}" if t > 2 else ""))
    return join(p + small(n % 1000, fem))


def counted(n, one, many, fem):             # one shekel, two shekels, three shekels
    if n == 1: return f"{one} {FEM[1] if fem else MASC[1]}"
    if n == 2: return f"{H['two_feminine'] if fem else H['two_masculine']} {many}"
    return f"{words(n, fem)} {many}"


def money(text):
    """A sum with agorot, such as 12.50 shekels."""
    m = re.fullmatch(rf"({SHEKEL_SIGN}?)\s*(\d{{1,3}}(?:,\d{{3}})+|\d+)\.(\d{{1,2}})\s*([^\d\s]*)", text)
    if not m or not (m[4] in SHEKEL or (m[1] and not m[4])): return None
    shekels, agorot = int(m[2].replace(",", "")), int(m[3].ljust(2, "0"))
    if shekels >= 10**9: return None
    if not agorot: return words(shekels, False)
    cents = counted(agorot, H["agora"], H["agorot"], True)
    return f"{counted(shekels, H['shekel'], H['shekels'], False)} {H['and']}{cents}" if shekels else cents


def number(text):
    """A whole number, alone or with the noun it counts."""
    m = re.fullmatch(r"(\d{1,3}(?:,\d{3})+|\d+)\s*([^\d\s.,:/\-]*)", text)
    if not m or int(m[1].replace(",", "")) >= 10**9: return None
    n, noun = int(m[1].replace(",", "")), m[2]
    if noun in SHEKEL or noun == H["masculine_mark"]: return words(n, False)
    if noun in ("", H["feminine_mark"]): return words(n, True)
    if not re.search(f"[{LETTERS}]", noun): return None
    return counted(n, noun, noun, is_fem(noun))
