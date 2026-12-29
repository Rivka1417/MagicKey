"""Listens for the hotkey in the background and runs the magic."""
import ctypes
import threading

import settings
from . import keyboard as kb
from .magic import magic

WM_HOTKEY, WM_TOGGLE, NO_REPEAT = 0x0312, 0x8001, 0x4000


class HotkeyListener(threading.Thread):
    """on_status receives "on", "off", "busy" or "error"."""

    def __init__(self, on_status):
        super().__init__(daemon=True)
        self.on_status = on_status
        self.active = False
        self.thread_id = None

    def toggle(self):
        if self.thread_id:
            ctypes.windll.user32.PostThreadMessageW(self.thread_id, WM_TOGGLE, 0, 0)

    def _register(self):
        flags, key = kb.parse_hotkey(settings.HOTKEY)
        self.active = bool(ctypes.windll.user32.RegisterHotKey(None, 1, flags | NO_REPEAT, key))
        self.on_status("on" if self.active else "busy")

    def _unregister(self):
        ctypes.windll.user32.UnregisterHotKey(None, 1)
        self.active = False
        self.on_status("off")

    def run(self):
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        try:
            self._register()
        except ValueError:              # bad hotkey in settings.py
            self.on_status("error")
            return
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
        self.thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_TOGGLE:
                self._unregister() if self.active else self._register()
            elif msg.message == WM_HOTKEY:
                try:
                    magic()
                except Exception:       # clipboard busy for a moment: just press again
                    pass
