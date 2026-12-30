<div align="center">

<img src="docs/logo-animated.webp" alt="The Magic Key" width="720">

# The Magic Key

**Select text in any Windows program, press F9, and it changes in place.**

### [⬇ Download for Windows](https://github.com/Rivka1417/MagicKey/releases/latest/download/MagicKey.exe)

Free. One file. Nothing to install.

</div>

## Getting started

1. **[Download MagicKey.exe](https://github.com/Rivka1417/MagicKey/releases/latest/download/MagicKey.exe)** and save it in a permanent folder.
2. **Double-click it.** The window opens in Hebrew or English.
3. **Try it:** type `250*1.18` in any program, select it and press **F9**.

> [!NOTE]
> Windows may show a warning the first time, because the file is not digitally signed. To continue, choose **More info** and then **Run anyway**.

## What it can do

| You select | You get |
|---|---|
| `250*1.18` | `295` |
| `2^4=` | `2⁴=16` |
| `log2(8)=` | `log₂(8)=3` |
| `3x+5=8` | `3x + 5 = 8 \| x = 1` |
| `x^2+8x+15=0` | `x² + 8x + 15 = 0 \| x₁ = -5, x₂ = -3` |
| `-2x<=6` | `-2x ≤ 6 \| x ≥ -3` |
| `10/3=~2` | `10/3=3.33`, rounded to 2 digits |
| `30/12/2026` | The Hebrew date |
| `today`, in English or Hebrew | The full date |
| `now`, in English or Hebrew | The time |
| A number, alone or with a Hebrew noun | The number in Hebrew words, masculine or feminine |
| A sum in shekels, such as 12.50 | Shekels and agorot in Hebrew words |
| A Hebrew acronym | The full phrase, and the other way round |
| A Hebrew paragraph | Aligned to the right |
| An English paragraph | Aligned to the left |

**Whole texts get both at once.** Select a paragraph or a document and press F9: the text is aligned by its language, and every exercise, sum, number and acronym inside it is converted. Everything else stays as it was.

## Good to know

- **Undo:** wait a second and press F9 again, without selecting anything. This works for 8 seconds.
- **It keeps running:** closing the window leaves the program next to the clock. To quit, use the **Quit** button.
- **Your own acronyms:** click **Edit the acronym list** in the window.
- **Privacy:** your text is processed on your computer only. The program has no code that connects to the internet.

<details>
<summary><b>Calculator syntax</b></summary>

<br>

| Write | Meaning |
|---|---|
| `+` `-` `*` `/` `( )` | Basic arithmetic |
| `2^4`, `2^-1`, `2^(3+1)`, `e^-0.3` | Powers |
| `log(100)` | Logarithm, base 10 |
| `log2(8)` | Logarithm, any base |
| `ln(5)` | Natural logarithm |
| `e` | Euler's number, 2.718282 |
| `=~2` at the end | Round to 2 digits after the point. Any number of digits works |

With `=` at the end, the exercise stays and the result is added. Without it, the result replaces the exercise. Powers and logarithms without `=` first get a nicer form, and selecting that form again solves them.

**Equations and inequalities** may have one unknown, in any letter except *e*, and use `=`, `<`, `>`, `<=` or `>=`. Linear and quadratic ones are always solved, higher powers only when their solutions are simple fractions or whole numbers. `x^2+8x+16=` means equals zero. `∈ ∅` means there is no real solution, and `∈ ℝ` means every number is a solution. Inside a whole text, an equation is solved when it is alone on its line.

</details>

<details>
<summary><b>Known limitations</b></summary>

<br>

- Windows only.
- Hebrew dates follow the daytime. After sunset the next Hebrew day has already begun, and the program does not account for that.
- Dates are read as day/month/year, for the years 1900 to 2200.
- After a conversion, only text is restored to the clipboard. A copied picture or file is not.

</details>

---

## For developers

You only need this part to change the program. To use it, [download it](https://github.com/Rivka1417/MagicKey/releases/latest).

### Run from source

Requires Windows and [Python 3](https://www.python.org/downloads/).

```
git clone https://github.com/Rivka1417/MagicKey.git
cd MagicKey
run.bat
```

| Task | How |
|---|---|
| Build the EXE | Run `build_exe.bat`. The result is `dist\MagicKey.exe` |
| Run the tests | `python -m unittest discover tests` |
| Change the key or turn off alignment | Edit `settings.py` before building |

### How it works

```mermaid
flowchart LR
    A[F9 pressed] --> B[Copy the selection] --> C[Find the right tool] --> D[Paste the result]
```

### Project structure

```
MagicKey/
├── main.py                  Entry point
├── settings.py              The key, and alignment on or off
├── run.bat                  Runs from source
├── build_exe.bat            Builds the EXE
├── requirements.txt         Required packages
│
├── acronyms.txt             Acronym list
├── hebrew.json              Hebrew words used by the tools
├── window_text.json         Window text in both languages
├── assets/                  Logo
├── docs/                    Animated logo for this page
│
├── magickey/
│   ├── app.py               Starts the program, one copy at a time
│   ├── window.py            Main window and the icon next to the clock
│   ├── language.py          Hebrew or English window
│   ├── logo.py              Cuts the logo out of the picture
│   ├── drawn_logo.py        Backup logo
│   │
│   ├── hotkey.py            Listens for F9 in the background
│   ├── magic.py             Copy, align, convert, paste, undo
│   ├── keyboard.py          Sends key presses to Windows
│   ├── converter.py         Chooses the right tool
│   ├── fulltext.py          Converts inside a whole text
│   │
│   ├── calculator.py        Exercises, powers, logarithms
│   ├── equations.py         Equations and inequalities
│   ├── hebrew_numbers.py    Numbers and money to Hebrew words
│   ├── hebrew_date.py       Hebrew dates, "today" and "now"
│   ├── acronyms.py          Opens and shortens acronyms
│   └── hebrew.py            Loads hebrew.json
│
└── tests/                   Automatic tests, examples in cases.json
```

On-screen text and Hebrew vocabulary are kept in JSON files, separate from the code, so wording can be changed without programming.

### Add a tool

1. Write a function that receives the selected text and returns the result, or `None` if the text is not meant for it.
2. Add it to `CONVERTERS` in `magickey/converter.py`. The first tool that returns a result wins.
3. Add examples to `tests/cases.json`.
