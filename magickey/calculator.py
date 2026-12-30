"""Calculator: solves an exercise written as text, including powers, log, ln and e."""
import ast
import math
import operator
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}
ROUND_TO = re.compile(r"\s*=?\s*~\s*(\d{1,2})$")      # =~2 asks for 2 digits after the point
MAX_DIGITS = 50                          # refuse 9^9^9, which would freeze the program

RAISED = dict(zip("0123456789+-nxe", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿˣᵉ"))
PLAIN = {high: low for low, high in RAISED.items()}
DOT = "\u00b7"                           # Unicode has no small raised decimal point, so this stands in for it
SMALL = "[" + "".join(PLAIN) + "]"
PLAIN[DOT], RAISED["."] = ".", DOT
RAISED_RUN = f"{SMALL}+(?:{DOT}{SMALL}+)*"
# ^4, ^-2, ^n or ^(3+1), after a number, a bracket or a single letter. ^0.3 only after a letter,
# because after a number the raised point would be displayed in the wrong order in Hebrew lines
POWER = re.compile(r"(?<=[\dA-Za-z)])(?<![A-Za-z]{2})\^"
                   r"(?:(?<=[A-Za-z]\^)(?:\((-?\d+\.\d+)\)|(-?\d+\.\d+)(?!\.?\d|\^))|\(([\d+\-nxe]+)\)|(-?\d+)(?!\.?\d|\^)|(-?[nxe])(?![\w^]))")

LOWERED = "₀₁₂₃₄₅₆₇₈₉"
LOG_BASE = re.compile(r"(?<![A-Za-z_.])(log)_?(\d+) ?(?=\()", re.IGNORECASE)
LOG_BARE = re.compile(r"(?<![A-Za-z_.])(log_?\d+) (\d+(?:\.\d+)?)(?![\w.(])", re.IGNORECASE)      # log2 8


def plain_signs(text):
    """Signs copied from formulas and web pages become the ones on the keyboard."""
    text = text.replace("\u2212", "-").replace("\u22c5", "*")
    return re.sub(f"(?<!{SMALL}){DOT}|{DOT}(?!{SMALL})", "*", text)


def tidy(text):
    """Nicer writing: a small raised 4 in 2^4, and a small lowered 2 in log2(8)."""
    text = LOG_BARE.sub(r"\1(\2)", text)
    text = LOG_BASE.sub(lambda m: m[1].lower() + "".join(LOWERED[int(c)] for c in m[2]), text)
    return POWER.sub(lambda m: "".join(RAISED[c] for c in next(filter(None, m.groups()))), text)


ATOM = rf"(?:\d+(?:\.\d+)?e?|e)(?:\^(?:\([^()]*\)|-?\d+|e)|{RAISED_RUN})?"


def tidy_logs(text):
    """Writes logarithms in full: log 2 becomes log(2) with a small lowered 10."""
    body = text.rstrip("= ")
    ending = text[len(body):]
    body += ")" * (body.count("(") - body.count(")"))            # forgive a missing last bracket
    body = LOG_BARE.sub(r"\1(\2)", body)
    body = re.sub(rf"(log|ln) *({ATOM})(?! ?\(|[\w.^])", r"\1(\2)", body)
    return re.sub(r"log *\(", "log₁₀(", body) + ending


def pretty(text):
    """Nicer powers in an expression that cannot be solved, such as x^2+3x."""
    if "\n" in text or re.search(r"[^\W\d_]{2}", text):      # words: a sentence, not an expression
        return None
    result = tidy(text)
    return result if result != text else None


def power(a, b):
    if abs(a) > 1 and b * math.log10(abs(a)) > MAX_DIGITS:
        raise OverflowError
    result = a ** b
    if isinstance(result, complex):      # such as the square root of a negative number
        raise ValueError
    return result


def to_python(expr):
    """Rewrites the exercise in the form Python can parse."""
    expr = re.sub(RAISED_RUN, lambda m: "^(" + "".join(PLAIN[c] for c in m[0]) + ")", expr)
    expr = expr.replace("^", "**")
    expr = re.sub(r"log_?(\d+) ?\(", r"logb(\1,", expr)        # log2(8), log_2(8)
    return re.sub(r"(?<=[\d)])\s*(?=e|l)", "*", expr)        # 2e, 3ln(5)


def evaluate(n):
    if isinstance(n, ast.Constant): return n.value
    if isinstance(n, ast.Name) and n.id == "e": return math.e
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -evaluate(n.operand)
    if isinstance(n, ast.BinOp):
        a, b = evaluate(n.left), evaluate(n.right)
        if isinstance(n.op, ast.Pow): return power(a, b)
        if type(n.op) in OPS: return OPS[type(n.op)](a, b)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
        args = [evaluate(a) for a in n.args]
        if n.func.id == "ln" and len(args) == 1: return math.log(args[0])
        if n.func.id == "logb" and len(args) == 2: return math.log10(args[1]) if args[0] == 10 else math.log(args[1], args[0])
    raise ValueError


def round_to(n, digits):
    """The number with this many digits after the point."""
    exact = Decimal(n.numerator) / Decimal(n.denominator) if isinstance(n, Fraction) else Decimal(repr(n))
    if abs(exact) >= 10**15:
        return show(n if isinstance(n, int) else float(n))
    rounded = exact.quantize(Decimal(1).scaleb(-min(digits, 12)), ROUND_HALF_UP)
    text = f"{rounded:f}"
    text = text.rstrip("0").rstrip(".") if "." in text else text
    return "0" if text == "-0" else text


def show(n):
    if isinstance(n, int): return str(n)
    if n and abs(n) < 0.000001:          # too small for 6 digits: 9.31323×10⁻¹⁰
        digits, exponent = f"{n:.5e}".split("e")
        return tidy(f"{digits.rstrip('0').rstrip('.')}×10^{int(exponent)}")
    return f"{n:.6f}".rstrip("0").rstrip(".")


def calc(text):
    text = plain_signs(text)
    original = text.strip().lower()
    rounding = ROUND_TO.search(text.strip())
    if rounding:
        text = text.strip()[:rounding.start()] + "="
    text = text.replace("\u00a0", " ").strip().lower()   # Word's non-breaking space
    if text.startswith("="):             # the = sign was typed on the other side
        text = text.lstrip("= ").rstrip("= ") + "="
    solve = text.endswith("=")
    if "log" in text or "ln" in text:
        text = tidy_logs(text)
    expr = text.rstrip("= ").replace("×", "*").replace("÷", "/")
    expr = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", expr)      # 1,250 but not log(2,3)
    expr = re.sub(f"log([{LOWERED}]+)", lambda m: "log_" + "".join(str(LOWERED.index(c)) for c in m[1]), expr)
    if not re.fullmatch(rf"(?:[\d.+\-*/()^ ]|{RAISED_RUN}|log_?|ln|e)+", expr):
        return None
    has_e = "e" in expr
    if not (re.search(rf"(?:[\de)]|{RAISED_RUN})\s*[+\-*/^]|{RAISED_RUN}|log|ln", expr) or (solve and has_e) or rounding):
        return None
    if re.fullmatch(r"\d+([/.\-])\d+\1\d+", expr):   # a date, not an exercise
        return None
    if re.search(r"\de[+\-]?\d", expr) or (not solve and re.fullmatch(r"e *[+\-*/] *\d+", expr)):
        return None                      # 2e3 is unclear, and E-5 may be a room or a model
    if "**" in expr or "//" in expr:
        return None
    try:
        number = evaluate(ast.parse(to_python(expr).strip(), mode="eval").body)
        if rounding:
            return tidy(text) + round_to(number, int(rounding[1]))
        result = show(number)
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError, TypeError):
        return None
    if solve:
        return tidy(text) + result
    nicer = tidy(text)           # without =, 2^4 and log2(8) only get a nicer form
    return nicer if nicer != original else result
