"""Run browser behavior tests with PyQt6.QtWebEngineCore (no Anki collection)."""

import importlib.util
import json
import sys
from pathlib import Path

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineCore import QWebEnginePage


PROJECT = Path(__file__).resolve().parents[1]


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


utils = load_module("utils")
actions = load_module("actions")
scripts = {
    key: utils.build_script(key, body, 0)
    for key, body in {
        "hr": actions.INSERT_HR,
        "sp": actions.INSERT_SPACE,
        "ed": actions.END_STYLES,
        "cd": actions.INLINE_CODE,
    }.items()
}
cases_path = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / "tests" / "browser_cases.js"
test_js = cases_path.read_text(encoding="utf-8")
test_js = test_js.replace("SCRIPTS", json.dumps(scripts), 1)
app = QApplication(["editor-tools-tests"])
page = QWebEnginePage()
exit_code = 1


def completed(value):
    global exit_code
    if not value:
        print("FAIL: browser returned no test results", flush=True)
    else:
        results = json.loads(value)
        failures = [row for row in results if not row["ok"]]
        for failure in failures:
            print(json.dumps(failure, ensure_ascii=False, indent=2), flush=True)
        print(f"{len(results) - len(failures)}/{len(results)} browser cases passed", flush=True)
        exit_code = int(bool(failures))
    app.quit()


def loaded(ok):
    if ok:
        page.runJavaScript(test_js, completed)
    else:
        print("FAIL: browser test page failed to load", flush=True)
        app.quit()


page.loadFinished.connect(loaded)
page.setHtml("<!doctype html><html><body></body></html>")
QTimer.singleShot(20000, app.quit)
app.exec()
raise SystemExit(exit_code)
