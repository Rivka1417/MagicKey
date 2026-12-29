# The Magic Key

**One key that transforms text in place, in any Windows program.**

Select some text, press **F9**, and it is replaced with the result: an exercise is solved, a number becomes Hebrew words, a date becomes a Hebrew date. There is nothing to copy, and no other window to open.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Customization](#customization)
- [Building an EXE](#building-an-exe)
- [How it works](#how-it-works)
- [Project structure](#project-structure)
- [Development](#development)
- [Privacy](#privacy)
- [Known limitations](#known-limitations)

## Features

| Tool | You select | You get |
|---|---|---|
| Calculator | `250*1.18` | `295` |
| Powers | `2^4=` | `2⁴=16` |
| Powers, no `=` sign | `2^4` or `x^2+3x` | `2⁴` or `x²+3x` |
| Logarithm with a base | `log2(8)=` | `log₂(8)=3` |
| Logarithms and *e* | `LOG(1000)=`, `ln(e^2)=`, `2e=` | `log₁₀(1000)=3`, `ln(e²)=2`, `2e=5.436564` |
| Numbers to words | A number, alone or with a Hebrew noun | Hebrew words, masculine or feminine to match the noun |
| Money to words | A sum in shekels, such as 12.50 | Shekels and agorot in Hebrew words |
| Acronyms | A Hebrew acronym, or its full phrase | The full phrase, or the acronym |
| Hebrew date | `30/12/2026` | The matching Hebrew date |
| Today | `today`, `tomorrow`, `yesterday`, `now` | `Wednesday, December 30, 2026`, or the time |
| Alignment | A Hebrew or English paragraph | Aligned to the right or to the left |

The words in the *Today* tool also work in Hebrew, and then the result includes the Hebrew date.

**Also included**

- **Whole texts:** select a paragraph or a document, and only the parts that need converting change.
- **Undo:** a second press restores the previous text.
- **Hebrew and English window:** switch with one click. The choice is remembered.
- **Runs quietly:** closing the window leaves the program next to the clock.

## Quick start

**Requirements:** Windows and [Python 3](https://www.python.org/downloads/). An [EXE](#building-an-exe) runs without Python.

1. Double-click `run.bat`. The first run installs the required packages.
2. Type `250*1.18` in any program and select it.
3. Press **F9**.

## Usage

| To do this | Do this |
|---|---|
| Convert | Select text and press F9 |
| Undo | Wait a second and press F9 again, within 8 seconds, without selecting anything |
| Restore a whole text | Select the converted text again and press F9 |
| Change the window language | Click the language name at the top of the window |
| Pause or quit | Use the window buttons, or right-click the icon next to the clock |

Dates and the word "today" are converted only when selected on their own, so a document that mentions them is never changed by surprise.

### Calculator syntax

| Write | Meaning |
|---|---|
| `+` `-` `*` `/` `( )` | Basic arithmetic. `×` and `÷` also work |
| `2^4`, `2^-1`, `2^(3+1)`, `2⁴` | Powers |
| `log(100)` or `log 100` | Logarithm, base 10 |
| `log2(8)`, `log_2(8)` or `log₂(8)` | Logarithm, any base |
| `ln(5)` or `ln 5` | Natural logarithm, base *e* |
| `e` or `E` | Euler's number, 2.718282 |

With `=` at the end, the exercise stays and the result is added. Without it, the result replaces the exercise, except for powers written with `^` and logarithms, which first get a nicer form. Select the nicer form again to solve it. Inside a whole text, powers, logarithms and *e* are solved only when they end with `=`.

## Customization

| What | Where |
|---|---|
| The key | `HOTKEY` in `settings.py`, for example `"f8"` or `"ctrl+alt+m"` |
| Automatic alignment | `ALIGN_TEXT` in `settings.py` |
| Acronyms | `acronyms.txt`, one per line. Changes apply immediately |
| Window text | `window_text.json` |
| Logo | A picture at least 1000 pixels wide, in 16:9, in the `assets` folder. The crop positions are in `magickey/logo.py` |

After changing anything except the acronyms, quit the program and start it again.

## Building an EXE

Double-click `build_exe.bat`. It creates `dist\MagicKey.exe`, a single file that runs on Windows computers without Python. Changes to `settings.py` must be made before building.

**Sharing it:** send only `MagicKey.exe`. There is nothing to install, a double-click starts it. The file is not digitally signed, so Windows may show a warning the first time.

## How it works

```
F9 pressed        hotkey.py      Windows reports the key press
     |
Copy              magic.py       copies the selection to the clipboard
     |
Convert           converter.py   tries each tool until one recognizes the text
     |            fulltext.py    if none does, looks for parts to convert inside it
     |
Paste             magic.py       pastes the result and restores the clipboard text
```

## Project structure

```
main.py                 entry point
settings.py             user settings
run.bat                 installs what is missing and starts the program
build_exe.bat           creates the EXE
requirements.txt        required packages
acronyms.txt            acronym list, editable
hebrew.json             Hebrew vocabulary used by the tools
window_text.json        window text in Hebrew and English
assets/                 logo picture
magickey/
    app.py              startup, single running copy
    window.py           main window and the icon next to the clock
    language.py         Hebrew or English window text
    logo.py             cuts the logo and icon out of the picture
    drawn_logo.py       backup logo when there is no picture
    hotkey.py           background key listener
    keyboard.py         sends key presses to Windows
    magic.py            copy, convert, paste, undo
    converter.py        chooses the right tool
    fulltext.py         converts inside whole texts
    calculator.py       calculator
    hebrew_numbers.py   numbers and money to words
    hebrew_date.py      Hebrew dates and "today"
    acronyms.py         opens and shortens acronyms
    hebrew.py           loads the Hebrew vocabulary
tests/                  automatic tests
```

The source code contains no Hebrew. All Hebrew text is kept in the data files.

## Development

Run the tests from the project folder:

```
python -m unittest discover tests
```

**Adding a tool**

1. Write a function that receives the selected text and returns the result, or `None` if the text is not meant for it.
2. Add the function to `CONVERTERS` in `magickey/converter.py`. The first tool that returns a result wins, so order matters.
3. Add examples to `tests/cases.json`.

## Privacy

Text is processed on your computer. The program itself has no code that connects to the internet, and does not save the text you convert. An internet connection is needed only to install packages.

## Known limitations

- Works on Windows only.
- Hebrew dates follow the daytime. After sunset the next Hebrew day has already begun, and the program does not account for that.
- Dates are read as day/month/year, for the years 1900 to 2200.
- Only text on the clipboard is restored after a conversion. A copied picture or file is not.
- Alignment and undo use the standard Windows shortcuts, so they depend on the program you are typing in.
