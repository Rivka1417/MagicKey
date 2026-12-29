"""Reads hotkey names and sends key presses in Windows."""
import ctypes
import time

CTRL, C, V, Z = 0x11, 0x43, 0x56, 0x5A
LEFT_SHIFT, RIGHT_SHIFT = 0xA0, 0xA1
MODIFIERS = {"alt": 1, "ctrl": 2, "shift": 4}
MODIFIER_KEYS = (0x10, 0x11, 0x12)      # Shift, Ctrl, Alt


def parse_hotkey(text):
    """Turns "ctrl+alt+m" or "f9" into Windows codes."""
    *mods, key = text.lower().replace(" ", "").split("+")
    if any(m not in MODIFIERS for m in mods):
        raise ValueError(f"Bad hotkey: {text}")
    flags = sum(MODIFIERS[m] for m in set(mods))
    if key.startswith("f") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12:
        return flags, 0x6F + int(key[1:])
    if len(key) == 1 and key.isascii() and key.isalnum() and flags & 3:
        return flags, ord(key.upper())
    raise ValueError(f"Bad hotkey: {text}")


EXTENDED, KEY_UP = 1, 2


def _send(key, flags):
    user32 = ctypes.windll.user32
    scan = user32.MapVirtualKeyW(key, 0)
    if key == RIGHT_SHIFT:              # otherwise Windows takes it for the left Shift
        scan, flags = 0x36, flags | EXTENDED
    user32.keybd_event(key, scan, flags, 0)


def press(*keys):
    for k in keys:
        _send(k, 0)
    time.sleep(0.02)
    for k in reversed(keys):
        _send(k, KEY_UP)


def active_window():
    return ctypes.windll.user32.GetForegroundWindow()


def wait_for_release(timeout=2):
    """Waits until Ctrl/Alt/Shift are released, so they do not mix with the copy."""
    end = time.time() + timeout
    while time.time() < end:
        if not any(ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000 for k in MODIFIER_KEYS):
            return
        time.sleep(0.02)
