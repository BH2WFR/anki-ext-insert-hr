"""Check Anki hook integration without opening or changing a collection."""

import importlib.util
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch


PROJECT = Path(__file__).resolve().parents[1]


class ToolbarTests(unittest.TestCase):
    def setUp(self):
        aqt = ModuleType("aqt")
        aqt.gui_hooks = SimpleNamespace(
            webview_did_receive_js_message=[], editor_did_init_buttons=[]
        )
        aqt_utils = ModuleType("aqt.utils")
        aqt_utils.tooltip = Mock()
        spec = importlib.util.spec_from_file_location(
            "editor_tools_test", PROJECT / "__init__.py",
            submodule_search_locations=[str(PROJECT)],
        )
        self.addon = importlib.util.module_from_spec(spec)
        self.modules = patch.dict(sys.modules, {
            "aqt": aqt, "aqt.utils": aqt_utils, "editor_tools_test": self.addon,
        })
        self.modules.start()
        self.addCleanup(self.modules.stop)
        spec.loader.exec_module(self.addon)
        self.hooks = aqt.gui_hooks
        self.tooltip = aqt_utils.tooltip
        self.editor = SimpleNamespace(currentField=2, web=SimpleNamespace(eval=Mock()))
        self.buttons = []
        self.editor.addButton = lambda **kwargs: kwargs
        self.hooks.editor_did_init_buttons[0](self.buttons, self.editor)

    def test_button_order_and_independent_callbacks(self):
        self.assertEqual([button["label"] for button in self.buttons], ["HR", "SP", "ED", "CD"])
        self.assertEqual(len({button["cmd"] for button in self.buttons}), 4)
        for button in self.buttons:
            with self.subTest(label=button["label"]):
                self.assertTrue(button["tip"].isascii())
                self.assertGreater(len(button["tip"]), 30)
                button["func"]()
                script = self.editor.web.eval.call_args.args[0]
                self.assertIn(f'const action = "{button["cmd"]}";', script)
                self.assertIn("const fld = 2;", script)
        self.editor.currentField = 3
        self.buttons[1]["func"]()
        self.assertIn("const fld = 3;", self.editor.web.eval.call_args.args[0])

    def test_no_current_field_does_nothing(self):
        self.editor.currentField = None
        for button in self.buttons:
            button["func"]()
        self.editor.web.eval.assert_not_called()

    def test_bridge_feedback_and_unrelated_messages(self):
        hook = self.hooks.webview_did_receive_js_message[0]
        self.assertEqual(hook((False, None), "editor_tools:end_inline_styles:line-end-required", None), (True, None))
        self.tooltip.assert_called_once_with(self.addon.STATUS_MESSAGES["line-end-required"])
        original = (True, "other addon")
        self.assertIs(hook(original, "unrelated", None), original)
        self.assertIs(hook(original, None, None), original)
        self.assertEqual(hook((False, None), "insert_hr:ok", None), (True, None))


if __name__ == "__main__":
    unittest.main()
