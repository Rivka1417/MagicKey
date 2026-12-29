"""Starts the program: makes sure only one copy runs, and opens the window."""
import ctypes
import traceback

from .language import text

ALREADY_EXISTS = 183
INFO, ON_TOP, RIGHT_TO_LEFT = 0x40, 0x40000, 0x180000


def message(body):
    direction = RIGHT_TO_LEFT if text()["right_to_left"] else 0
    ctypes.windll.user32.MessageBoxW(None, body, text()["title"], INFO | ON_TOP | direction)


def run():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    lock = kernel32.CreateMutexW(None, False, "MagicKeySingleInstance")
    if ctypes.get_last_error() == ALREADY_EXISTS:
        message(text()["already_running"])
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)                  # sharp text
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MagicKey")
        from .window import App
        App().run()
    except Exception:
        message(text()["crashed"] + "\n\n" + traceback.format_exc())
