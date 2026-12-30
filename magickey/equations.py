"""Solves equations and inequalities with one unknown, and writes them neatly."""
import ast
import math
import re
from fractions import Fraction

from .calculator import LOWERED, PLAIN, RAISED_RUN, ROUND_TO, plain_signs, round_to, tidy
from .hebrew import HEBREW

GAP = " | "                              # between the equation and its solution
MAX_POWER = 8
SIGNS = {"<=": "≤", ">=": "≥"}


# ---- Polynomials: [5, 3] is 3x + 5 ----

def trim(p):
    while len(p) > 1 and p[-1] == 0:
        p = p[:-1]
    return p


def add(p, q, sign=1):
    size = max(len(p), len(q))
    p, q = p + [Fraction(0)] * (size - len(p)), q + [Fraction(0)] * (size - len(q))
    return trim([a + sign * b for a, b in zip(p, q)])


def multiply(p, q):
    if len(p) + len(q) - 2 > MAX_POWER:
        raise ValueError
    result = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            result[i + j] += a * b
    return trim(result)


def value(p, x):
    total = 0
    for a in reversed(p):
        total = total * x + a
    return total


def polynomial(node):
    """Turns a parsed expression into a polynomial. Anything else raises ValueError."""
    if isinstance(node, ast.Constant): return [Fraction(repr(node.value))]
    if isinstance(node, ast.Name) and len(node.id) == 1: return [Fraction(0), Fraction(1)]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return multiply([Fraction(-1)], polynomial(node.operand))
    if not isinstance(node, ast.BinOp): raise ValueError
    p, q = polynomial(node.left), polynomial(node.right)
    if isinstance(node.op, ast.Add): return add(p, q)
    if isinstance(node.op, ast.Sub): return add(p, q, -1)
    if isinstance(node.op, ast.Mult): return multiply(p, q)
    if len(q) > 1: raise ValueError      # the unknown is in a denominator or an exponent
    if isinstance(node.op, ast.Div): return [a / q[0] for a in p]
    if isinstance(node.op, ast.Pow) and q[0].denominator == 1 and 0 <= q[0] <= MAX_POWER:
        result = [Fraction(1)]
        for _ in range(int(q[0])):
            result = multiply(result, p)
        return result
    raise ValueError


def parse(side, unknown):
    side = re.sub(RAISED_RUN, lambda m: "^(" + "".join(PLAIN[c] for c in m[0]) + ")", side)
    side = re.sub(rf"(?<=[\d){unknown}])\s*(?=[({unknown}])", "*", side)      # 3x, 2(x+1)
    return polynomial(ast.parse(side.replace("^", "**").strip(), mode="eval").body)


# ---- Finding the solutions ----

def exact_root(f):
    """The square root as a fraction, or None if it is not one."""
    a, b = math.isqrt(f.numerator), math.isqrt(f.denominator)
    return Fraction(a, b) if a * a == f.numerator and b * b == f.denominator else None


def divisors(n):
    n = abs(n)
    if n > 10**8: raise ValueError
    small = [d for d in range(1, math.isqrt(n) + 1) if n % d == 0]
    return small + [n // d for d in small]


def fraction_root(p):
    """One solution that is a fraction, or None."""
    if p[0] == 0: return Fraction(0)
    scale = math.lcm(*(a.denominator for a in p))
    first, last = int(p[0] * scale), int(p[-1] * scale)
    return next((s * Fraction(a, b) for a in divisors(first) for b in divisors(last) for s in (1, -1)
                 if value(p, s * Fraction(a, b)) == 0), None)


def roots(p):
    """All real solutions, from small to large. Fractions when exact, floats otherwise."""
    found = set()
    while len(p) > 3:                    # take out one solution at a time, until x^2 is left
        r = fraction_root(p)
        if r is None: raise ValueError
        found.add(r)
        rest = [p[-1]]
        for a in reversed(p[1:-1]):
            rest.append(rest[-1] * r + a)
        p = trim(rest[::-1])
    if len(p) == 2:
        found.add(-p[0] / p[1])
    if len(p) == 3:
        c, b, a = p
        inside = b * b - 4 * a * c
        if inside >= 0:
            root = exact_root(inside)
            if root is None: root = math.sqrt(inside)
            found |= {(-b - root) / (2 * a), (-b + root) / (2 * a)}
    return sorted(found)


# ---- Writing ----

def show(n, digits):
    if digits is not None:
        return round_to(n, digits)
    if isinstance(n, float):
        return round_to(n, 6)
    if (n * 10**6).denominator == 1 or n.denominator > 10**4:
        return round_to(n, 6)
    return f"{n.numerator}/{n.denominator}"


def write_side(side):
    side = tidy(re.sub(r"\s+", "", side))
    side = re.sub(r"(?<=\d)\*(?=[a-z(])", "", side)
    return re.sub(r"(?<=[\w)])([+\-])", r" \1 ", side)


def write_roots(found, x, digits):
    if not found: return f"{x} ∈ ∅"
    parts = []
    for i, n in enumerate(found, 1):
        name = x + "".join(LOWERED[int(d)] for d in str(i)) if len(found) > 1 else x
        parts.append(f"{name} = {show(n, digits)}")
    return ", ".join(parts)


def write_ranges(p, found, sign, x, digits):
    """Checks one point between every two solutions, and joins the parts that fit."""
    test = {"<": lambda v: v < 0, "≤": lambda v: v <= 0, ">": lambda v: v > 0, "≥": lambda v: v >= 0}[sign]
    ends = [found[0] - 1, *found, found[-1] + 1] if found else []
    middles = [(a + b) / 2 for a, b in zip(ends, ends[1:])] if found else [Fraction(0)]
    middles[0], middles[-1] = (ends[0], ends[-1]) if found else (middles[0], middles[0])
    fits = []                            # range, point, range, point ... range
    for i, middle in enumerate(middles):
        fits.append(test(value(p, middle)))
        if i < len(found): fits.append(sign in "≤≥")
    if all(fits): return f"{x} ∈ ℝ"
    if len(found) == 1 and fits == [True, False, True]: return f"{x} ≠ {show(found[0], digits)}"
    parts, start = [], None
    for i, fit in enumerate(fits + [False]):
        if fit and start is None: start = i
        if not fit and start is not None:
            last = i - 1
            low = None if start == 0 else show(found[(start - 1) // 2], digits)
            high = None if last == len(fits) - 1 else show(found[last // 2], digits)
            less_low, less_high = "≤" if start % 2 else "<", "≤" if last % 2 else "<"
            if start == last and start % 2: parts.append(f"{x} = {high}")
            elif low is None: parts.append(f"{x} {less_high} {high}")
            elif high is None: parts.append(f"{x} {'≥' if start % 2 else '>'} {low}")
            else: parts.append(f"{low} {less_low} {x} {less_high} {high}")
            start = None
    return f" {HEBREW['or']} ".join(parts) or f"{x} ∈ ∅"


def equation(text, in_text=False):
    """3x+5=8 becomes 3x + 5 = 8 and its solution. in_text is stricter, for a line inside a whole text."""
    text = plain_signs(text.replace("\u00a0", " ")).strip().lower()
    digits = None
    rounding = ROUND_TO.search(text)
    if rounding:
        digits, text = int(rounding[1]), text[:rounding.start()]
    if not re.fullmatch(rf"(?:[\d.+\-*/^() a-z<>=≤≥]|{RAISED_RUN})+", text) or "**" in text or "//" in text:
        return None
    parts = re.split(r"\s*(<=|>=|[<>=≤≥])\s*", text)
    if len(parts) == 1 and rounding: parts += ["=", ""]
    letters = set(re.findall("[a-z]", text))
    if len(parts) != 3 or len(letters) != 1 or letters == {"e"}:
        return None
    left, sign, right = parts
    if not right and sign == "=": right = "0"         # x^2+8x+16= means equals zero
    x, sign = letters.pop(), SIGNS.get(sign, sign)
    alone = (left == x and x not in right) or (right == x and x not in left)
    if alone and (in_text or re.fullmatch(r"-?[\d.]+", right if left == x else left)):
        return None                                   # x=5 is already solved
    try:
        p = add(parse(left, x), parse(right, x), -1)
        if len(p) == 1:
            if in_text: return None
            fits = {"=": p[0] == 0, "<": p[0] < 0, ">": p[0] > 0, "≤": p[0] <= 0, "≥": p[0] >= 0}[sign]
            solution = f"{x} ∈ {'ℝ' if fits else '∅'}"
        else:
            found = roots(p)
            solution = write_roots(found, x, digits) if sign == "=" else write_ranges(p, found, sign, x, digits)
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
        return None
    return f"{write_side(left)} {sign} {write_side(right)}{GAP}{solution}"
