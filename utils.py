"""Shared script construction, editor selection, and undoable DOM operations."""

import json


JS_UTILS = r"""
const inlineTags = new Set([
  "SPAN", "CODE", "B", "STRONG", "I", "EM", "U", "S", "STRIKE",
  "SUB", "SUP", "SMALL", "BIG", "FONT", "MARK", "ABBR", "CITE",
  "KBD", "SAMP", "VAR", "A"
]);
const blockTags = new Set([
  "ADDRESS", "ARTICLE", "ASIDE", "BLOCKQUOTE", "DIV", "DL", "DT", "DD",
  "FIGURE", "FIGCAPTION", "FOOTER", "FORM", "H1", "H2", "H3", "H4",
  "H5", "H6", "HEADER", "HR", "LI", "MAIN", "NAV", "OL", "P", "PRE",
  "SECTION", "TABLE", "TBODY", "TD", "TH", "TR", "UL"
]);

function send(status) {
  const message = "editor_tools:" + action + ":" + status;
  if (typeof pycmd === "function") pycmd(message);
  else if (typeof bridgeCommand === "function") bridgeCommand(message);
}

function getContext() {
  let active = document.activeElement;
  while (active?.shadowRoot?.activeElement) active = active.shadowRoot.activeElement;
  const root = active?.getRootNode() || document;
  const selection = root.getSelection ? root.getSelection() : document.getSelection();
  if (!selection?.rangeCount) return null;
  const range = selection.getRangeAt(0).cloneRange();
  let field = range.startContainer.nodeType === Node.ELEMENT_NODE
    ? range.startContainer : range.startContainer.parentElement;
  if (!field?.isContentEditable) return null;
  while (field.parentElement?.isContentEditable) field = field.parentElement;
  if (!field.contains(range.endContainer)) return null;
  return {root, selection, range, field};
}

function selectRange(context, range) {
  context.selection.removeAllRanges();
  context.selection.addRange(range);
}

function childIndex(node) {
  return Array.prototype.indexOf.call(node.parentNode.childNodes, node);
}

function isStyle(node) {
  return node?.nodeType === Node.ELEMENT_NODE && inlineTags.has(node.tagName) &&
    !node.hasAttribute("contenteditable");
}

function lineContainer(node, field) {
  if (node.nodeType !== Node.ELEMENT_NODE) node = node.parentElement;
  while (node !== field && isStyle(node)) node = node.parentElement;
  return node;
}

function serialize(fragment) {
  const holder = document.createElement("div");
  holder.appendChild(fragment);
  return holder.innerHTML;
}

function insertHTML(context, range, html, atomicNodes = []) {
  // A terminal BR can make Chromium retain the old outer SPAN during a paste.
  // Treat fully replaced styles as atomic during the native edit. Restore the
  // attributes even on detached originals: undo reinserts those same nodes.
  const attributes = atomicNodes.map(node => [node, node.getAttribute("contenteditable")]);
  try {
    for (const [node] of attributes) node.setAttribute("contenteditable", "false");
    selectRange(context, range);
    return document.execCommand("insertHTML", false, html);
  } finally {
    for (const [node, value] of attributes) {
      if (value === null) node.removeAttribute("contenteditable");
      else node.setAttribute("contenteditable", value);
    }
  }
}

function moveAfter(context, node) {
  const caret = document.createRange();
  caret.setStartAfter(node);
  caret.collapse(true);
  selectRange(context, caret);
}

function outerStyle(node) {
  while (isStyle(node.parentElement)) node = node.parentElement;
  return node;
}

function nodePath(node, ancestor) {
  const path = [];
  while (node !== ancestor) {
    path.unshift(childIndex(node));
    node = node.parentNode;
  }
  return path;
}

function atPath(node, path) {
  for (const index of path) node = node?.childNodes[index];
  return node;
}

// Native insertHTML keeps Anki's input events and the browser undo history.
// Replacing the enclosing style also prevents Chromium from absorbing an HR
// into a span, or discarding an outer span that contains only leading spaces.
function insertBeforeStyle(context, before, tagName) {
  const wrapper = outerStyle(before);
  const path = nodePath(before, wrapper);
  const fragment = document.createElement("div");
  fragment.appendChild(wrapper.cloneNode(true));
  atPath(fragment.firstChild, path).before(document.createElement(tagName));
  const range = document.createRange();
  range.selectNode(wrapper);
  const container = range.startContainer;
  const index = range.startOffset;
  if (!insertHTML(context, range, fragment.innerHTML)) {
    selectRange(context, context.range);
    return false;
  }
  const inserted = atPath(container.childNodes[index], path);
  if (inserted?.nodeName === tagName.toUpperCase()) moveAfter(context, inserted);
  return true;
}

function trimEmptyEnd(fragment) {
  while (fragment.lastChild) {
    const node = fragment.lastChild;
    if (isStyle(node)) {
      trimEmptyEnd(node);
      if (node.childNodes.length) break;
    } else if (node.nodeType !== Node.TEXT_NODE || node.data !== "") break;
    node.remove();
  }
}

// Consume BRs through nested styles, but never consume text, spaces, media,
// noneditable nodes, or the next block. This operates only on cloned content.
function stripLeadingBreaks(fragment) {
  let count = 0;
  while (fragment.firstChild) {
    const node = fragment.firstChild;
    if (node.nodeName === "BR") {
      count++;
    } else if (isStyle(node)) {
      const result = stripLeadingBreaks(node);
      count += result.count;
      if (!result.empty) return {count, empty: false};
    } else if (node.nodeType !== Node.TEXT_NODE || node.data !== "") {
      return {count, empty: false};
    }
    node.remove();
  }
  return {count, empty: true};
}
"""


def build_script(action, body, field):
    """Build a self-contained script without interpolating user field HTML."""
    return (
        "(() => {\n"
        f"const fld = {int(field)};\nconst action = {json.dumps(action)};\n"
        + JS_UTILS
        + "\ntry {\n"
        + body
        + '\n} catch (error) { console.error("Editor tools:", error); send("failed"); }\n})();'
    )


def make_callback(editor, action, body):
    def on_click(*args, **kwargs):
        field = getattr(editor, "currentField", None)
        if field is not None:
            editor.web.eval(build_script(action, body, field))

    return on_click
