"""Toolbar labels, English tooltips, and button registration."""

from .actions import END_STYLES, INLINE_CODE, INSERT_HR, INSERT_SPACE
from .utils import make_callback


BUTTONS = (
    (
        "HR", "insert_hr", INSERT_HR,
        "Insert a horizontal rule at the cursor.\n"
        "At the start of styled text, insert it\n"
        "before the enclosing inline styles.",
    ),
    (
        "SP", "insert_fullwidth_space", INSERT_SPACE,
        "Insert one full-width space (U+3000).\n"
        "Replaces any selected text.",
    ),
    (
        "ED", "end_inline_styles", END_STYLES,
        "At line end, close all inline styles\n"
        "before the line breaks.\n"
        "Keep all breaks; add one if missing.\n"
        "Requires a cursor with no text selected.",
    ),
    (
        "CD", "wrap_inline_code", INLINE_CODE,
        "Format selected characters as inline code.\n"
        "Select text within a single line.\n"
        "No new line or code block is added.",
    ),
)


def add_editor_buttons(buttons, editor):
    for label, command, body, tooltip in BUTTONS:
        buttons.append(editor.addButton(
            icon=None,
            cmd=command,
            func=make_callback(editor, command, body),
            tip=tooltip,
            label=label,
        ))
