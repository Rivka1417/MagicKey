"""Tests undo by a second press, with a fake keyboard and clipboard."""
import json
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.modules.setdefault("pyperclip", types.ModuleType("pyperclip"))
from magickey import magic as m

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))["undo"]


class UndoTest(unittest.TestCase):
    def press(self, selected, window=1, now=0):
        """Returns the keys the program pressed."""
        keys = []
        with mock.patch.object(m, "copy_selection", lambda: selected), \
                mock.patch.object(m, "time", mock.Mock(monotonic=lambda: now)), \
                mock.patch.object(m, "pyperclip", mock.Mock()), \
                mock.patch.object(m, "threading", mock.Mock()), \
                mock.patch.multiple(m.kb, wait_for_release=lambda: None,
                                    active_window=lambda: window,
                                    press=lambda *k: keys.append(k[-1])):
            m.magic()
        return keys

    def setUp(self):
        m._last = None
        self.assertEqual(self.press("258+3"), [m.kb.V])

    def test_second_press_undoes_once(self):
        self.assertEqual(self.press("", now=2), [m.kb.Z])
        self.assertEqual(self.press("", now=3), [])

    def test_double_press_does_not_undo(self):
        self.assertEqual(self.press("", now=0.3), [])
        self.assertEqual(self.press("261\r\n", now=0.5), [])
        self.assertEqual(self.press("", now=2), [m.kb.Z])

    def test_clipboard_is_restored_safely(self):
        for current, old, restored in (("16", "mine", True), ("copied later", "mine", False), ("16", "", False)):
            clip = mock.Mock(paste=lambda: current)
            with mock.patch.object(m, "pyperclip", clip):
                m.bring_back("16", old)
            self.assertEqual(clip.copy.called, restored)

    def test_quick_second_conversion_keeps_the_real_clipboard(self):
        timer = mock.Mock()
        m._restore = (timer, "mine")
        self.assertEqual(m.clipboard_text(), "mine")
        timer.cancel.assert_called_once()

    def test_no_undo_when_late_or_other_window(self):
        self.assertEqual(self.press("", now=20), [])
        self.press("258+3")
        self.assertEqual(self.press("", window=2, now=1), [])

    def test_new_selection_converts(self):
        self.assertEqual(self.press("261", now=2), [m.kb.V])

    def test_code_editor_line(self):
        self.assertEqual(self.press("261\r\n", now=2), [m.kb.Z])

    def test_whole_text_aligns_then_pastes(self):
        self.assertEqual(self.press(CASES["children"], now=1), [m.kb.RIGHT_SHIFT, m.kb.V])
        self.assertEqual(self.press("", now=2), [m.kb.Z])

    def test_whole_text_returns_to_original(self):
        text = CASES["short"]
        opened = m.convert_whole(text)
        self.assertEqual(opened, CASES["opened"])
        self.assertEqual(m.convert_whole(opened + "\r\n"), text)
        self.assertEqual(m.convert_whole(text), opened)
        self.assertIsNone(m.convert_whole(CASES["unchanged"]))


if __name__ == "__main__":
    unittest.main()
