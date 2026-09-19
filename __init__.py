"""Editor toolbar tools: horizontal rule, full-width space, end styles, inline code."""

from aqt import gui_hooks
from aqt.utils import tooltip

from .buttons import add_editor_buttons


STATUS_MESSAGES = {
    "line-end-required": "Place the cursor at the end of a line with no text selected.",
    "selection-required": "Select the characters to format as inline code.",
    "single-line-required": "Select text within a single line for inline code.",
    "failed": "The editor could not apply this action.",
}


def _on_js_message(handled, message: str, context):
    if not isinstance(message, str):
        return handled
    if message.startswith("editor_tools:"):
        status = message.rsplit(":", 1)[-1]
        if status in STATUS_MESSAGES:
            tooltip(STATUS_MESSAGES[status])
        return (True, None)
    if message.startswith("insert_hr:"):
        return (True, None)
    return handled


gui_hooks.webview_did_receive_js_message.append(_on_js_message)
gui_hooks.editor_did_init_buttons.append(add_editor_buttons)
