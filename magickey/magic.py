"""The magic itself: copies the selection, converts it and pastes the result."""
import re
import threading
import time

import pyperclip

import settings
from . import keyboard as kb
from .converter import convert
from .fulltext import convert_text
from .hebrew import LETTERS

UNDO_SECONDS = 8                        # how long after a conversion another press undoes it
DOUBLE_PRESS = 0.7                      # a press this soon after a conversion is accidental, not an undo
RESTORE_AFTER = 1.5                     # slow programs read the clipboard late, so do not restore it too soon
_originals = {}                         # converted whole text -> how it looked before
_last = None                            # (result, window, time) of the last conversion
_restore = None                         # (timer, clipboard text to bring back)


def copy_selection():
    pyperclip.copy("")
    kb.press(kb.CTRL, kb.C)
    for _ in range(20):
        time.sleep(0.03)
        text = pyperclip.paste()
        if text:
            return text
    return ""


def should_undo(text):
    """A second press right after a conversion, in the same window, with nothing new selected."""
    if not _last:
        return False
    result, window, when = _last
    if time.monotonic() - when > UNDO_SECONDS or window != kb.active_window():
        return False
    whole_line = text.endswith("\n") and text.strip() == result.strip()     # code editors copy the whole line
    return not text.strip() or whole_line


def key(text):
    return " ".join(text.split())


def convert_whole(text):
    """Converts a whole text. If we already converted it and it did not change, restores the original."""
    if key(text) in _originals:
        return _originals.pop(key(text))
    result = convert_text(text)
    if result:
        _originals[key(result)] = text
        if len(_originals) > 30:
            del _originals[next(iter(_originals))]
    return result


def align(text):
    if not settings.ALIGN_TEXT:
        return
    if re.search(f"[{LETTERS}]", text):
        kb.press(kb.CTRL, kb.RIGHT_SHIFT)
    elif re.search("[A-Za-z]", text):
        kb.press(kb.CTRL, kb.LEFT_SHIFT)
    time.sleep(0.05)


def bring_back(result, old):
    """Restores the clipboard, unless the user copied something else in the meantime."""
    global _restore
    _restore = None
    try:
        if old and pyperclip.paste() == result:
            pyperclip.copy(old)
    except pyperclip.PyperclipException:    # clipboard busy: leave it as it is
        pass


def clipboard_text():
    """What the user had in the clipboard, even if our own result is still there."""
    global _restore
    if _restore:
        timer, old = _restore
        timer.cancel()
        _restore = None
        return old
    return pyperclip.paste()


def magic():
    global _last, _restore
    if _last and _last[1] == kb.active_window() and time.monotonic() - _last[2] < DOUBLE_PRESS:
        return
    kb.wait_for_release()
    old, result = clipboard_text(), None
    try:
        text = copy_selection()
        if should_undo(text):
            _last = None
            kb.press(kb.CTRL, kb.Z)
            return
        _last = None
        result = convert(text)
        if not result and text:             # whole text: align first, while it is still selected
            align(text)
            result = convert_whole(text)
        if result:
            pyperclip.copy(result)
            kb.press(kb.CTRL, kb.V)
            time.sleep(0.1)
            _last = (result, kb.active_window(), time.monotonic())
    finally:
        if result:
            timer = threading.Timer(RESTORE_AFTER, bring_back, (result, old))
            timer.daemon = True
            _restore = (timer, old)
            timer.start()
        else:
            pyperclip.copy(old)
