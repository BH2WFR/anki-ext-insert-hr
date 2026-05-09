from aqt import gui_hooks


# 吃掉我们自己发的 insert_hr:... 消息，不做任何提示
def _on_js_message(handled, message: str, context):
    if isinstance(message, str) and message.startswith("insert_hr:"):
        return (True, None)
    return handled

gui_hooks.webview_did_receive_js_message.append(_on_js_message)


def add_hr_button(buttons, editor):
    def on_click(*args, **kwargs):
        fld = getattr(editor, "currentField", None)
        if fld is None:
            return

        js = f"""
(() => {{
  const fld = {int(fld)};

  function send(s) {{
    const msg = "insert_hr:" + s;
    try {{ if (typeof pycmd === "function") {{ pycmd(msg); return; }} }} catch (e) {{}}
    try {{ if (typeof bridgeCommand === "function") {{ bridgeCommand(msg); return; }} }} catch (e) {{}}
  }}

  try {{
    let pm = null;
    const ae = document.activeElement;
    if (ae) {{
      if (ae.classList && ae.classList.contains("ProseMirror")) pm = ae;
      else if (ae.closest) pm = ae.closest(".ProseMirror");
    }}
    if (!pm) {{
      pm = document.querySelector(`[data-ord="${{fld}}"] .ProseMirror`)
        || document.querySelector(`[data-field-ord="${{fld}}"] .ProseMirror`);
    }}
    if (!pm) pm = document.querySelector(".ProseMirror");

    const view = pm?.pmViewDesc?.editorView;

    if (view && view.state && view.dispatch) {{
      const hrType =
        view.state.schema?.nodes?.horizontal_rule ||
        view.state.schema?.nodes?.horizontalRule;

      if (hrType) {{
        const tr = view.state.tr.replaceSelectionWith(hrType.create()).scrollIntoView();
        view.dispatch(tr);
        view.focus();
        send("ok:prosemirror");
        return;
      }}
    }}

    // fallback
    try {{
      if (document.execCommand("insertHorizontalRule")) return;
    }} catch (e) {{}}

    try {{
      if (typeof pasteHTML === "function") {{
        pasteHTML("<hr>");
        return;
      }}
    }} catch (e) {{}}

    send("error:failed");
  }} catch (e) {{
    send("error:" + (e?.toString?.() || String(e)));
  }}
}})();
"""
        editor.web.eval(js)

    btn = editor.addButton(
        icon=None,
        cmd="insert_hr",
        func=on_click,
        tip="Insert horizontal rule",
        label="HR",
        keys="Ctrl+Alt+H",
    )
    buttons.append(btn)

gui_hooks.editor_did_init_buttons.append(add_hr_button)
