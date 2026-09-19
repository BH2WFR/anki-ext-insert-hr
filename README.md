# Anki Addon - Editor Formatting Tools

Restart Anki after changing the add-on files.

| Button | Behavior |
| --- | --- |
| **HR** | Insert a **horizontal rule(line)**.<br/> At the start of styled text, place it before the enclosing inline styles. |
| **SP** | Insert one **full-width space** (U+3000), replacing a selection if present. |
| **ED** | At a logical line end, close inline styles before the line breaks.<br/> Preserve all existing breaks; add one `<br>` only if none is present. Preserve the text and styles of subsequent lines. |
| **CD** | Wrap the selected characters on one line in `<code>`. Do not add a `<pre>` block or a new line. |

`ED` requires a collapsed cursor at a logical line end, as defined by HTML line
breaks and block boundaries. A visual wrap caused by the editor width is not
an HTML line break. `CD` requires a nonempty selection within one logical line.
Invalid selections show an English tooltip and leave the field unchanged.

## Layout

- `__init__.py`: Anki hooks and feedback messages.
- `buttons.py`: toolbar registration, labels, and English tooltips.
- `actions.py`: browser scripts implementing each button.
- `utils.py`: script construction, callbacks, selection handling, and shared DOM helpers.
- `tests/`: Anki hook tests and QtWebEngine browser regression tests.

## Verification

Use a Python environment with PyQt6 and QtWebEngine available (the browser tests
can use Anki's bundled packages). No collection is opened or modified.

```sh
python -m unittest discover -s tests -p 'test_*.py'
QT_QPA_PLATFORM=offscreen python tests/run_browser_tests.py
```

The browser suite covers ordinary DOM and Shadow DOM selections, HTML results,
input events, and native undo/redo. Chromium may remove redundant, unstyled
`<span>` elements during native HTML insertion.
