"""Browser-side actions for the HR, SP, ED, and CD editor buttons."""


INSERT_HR = r"""
const context = getContext();
const pm = context?.field.closest(".ProseMirror") ||
  document.querySelector(`[data-ord="${fld}"] .ProseMirror`) ||
  document.querySelector(`[data-field-ord="${fld}"] .ProseMirror`);
const view = pm?.pmViewDesc?.editorView;
const hrType = view?.state?.schema?.nodes?.horizontal_rule ||
  view?.state?.schema?.nodes?.horizontalRule;
if (hrType && view.dispatch) {
  view.dispatch(view.state.tr.replaceSelectionWith(hrType.create()).scrollIntoView());
  view.focus();
  return;
}
if (!context) return;
if (context.range.collapsed) {
  let node = context.range.startContainer;
  let offset = context.range.startOffset;
  let before = null;
  while (node?.parentNode) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (offset !== 0) break;
    } else if (isStyle(node) && node.isContentEditable) {
      const preceding = Array.from(node.childNodes).slice(0, offset);
      if (preceding.some(child => child.nodeType !== Node.TEXT_NODE || child.data !== "")) break;
      before = node;
    } else break;
    offset = childIndex(node);
    node = node.parentNode;
  }
  if (before && insertBeforeStyle(context, before, "hr")) return;
}
if (document.execCommand("insertHorizontalRule")) return;
if (typeof pasteHTML === "function") pasteHTML("<hr>");
else send("failed");
"""


INSERT_SPACE = r"""
const context = getContext();
if (!context) return;
if (!document.execCommand("insertText", false, "\u3000")) send("failed");
"""


END_STYLES = r"""
const context = getContext();
if (!context) return;
const {range, field} = context;
if (!range.collapsed) { send("line-end-required"); return; }
let container = lineContainer(range.startContainer, field);
const leftRange = document.createRange();
leftRange.selectNodeContents(container);
leftRange.setEnd(range.startContainer, range.startOffset);
const rightRange = document.createRange();
rightRange.selectNodeContents(container);
rightRange.setStart(range.startContainer, range.startOffset);
const left = leftRange.cloneContents();
const right = rightRange.cloneContents();
const result = stripLeadingBreaks(right);
if (!result.count && !result.empty) { send("line-end-required"); return; }
trimEmptyEnd(left);
const breakIndex = left.childNodes.length;
// Keep every existing break; add one only when the line has none.
for (let index = 0; index < Math.max(result.count, 1); index++) {
  left.appendChild(document.createElement("br"));
}
left.appendChild(right);
const html = serialize(left);
// An already normalized line does not need another undo entry.
if (container.innerHTML !== html) {
  const replacement = document.createRange();
  replacement.selectNodeContents(container);
  const last = container.lastChild;
  let tail = last;
  while (isStyle(tail) && tail.lastChild) tail = tail.lastChild;
  const styles = isStyle(last) && tail?.nodeName === "BR" ? [last] : [];
  if (styles.length && container !== field) {
    // Atomically deleting the only child can make Chromium remove its paragraph.
    // Preserve the complete block structure in the field-level replacement.
    const path = nodePath(container, field);
    const copy = field.cloneNode(true);
    atPath(copy, path).innerHTML = html;
    replacement.selectNodeContents(field);
    if (!insertHTML(context, replacement, copy.innerHTML, styles)) {
      send("failed"); return;
    }
    container = atPath(field, path);
  } else if (!insertHTML(context, replacement, html, styles)) {
    send("failed"); return;
  }
}
const br = container?.childNodes[breakIndex];
if (br?.nodeName === "BR") moveAfter(context, br);
"""


INLINE_CODE = r"""
const context = getContext();
if (!context) return;
const {range, field} = context;
if (range.collapsed) { send("selection-required"); return; }
const fragment = range.cloneContents();
if (lineContainer(range.startContainer, field) !== lineContainer(range.endContainer, field) ||
    /[\r\n]/.test(fragment.textContent) ||
    Array.from(fragment.querySelectorAll("*")).some(node =>
      node.nodeName === "BR" || blockTags.has(node.nodeName) ||
      node.getAttribute("contenteditable") === "false")) {
  send("single-line-required");
  return;
}
if (!fragment.textContent) { send("selection-required"); return; }
let common = range.commonAncestorContainer;
if (common.nodeType !== Node.ELEMENT_NODE) common = common.parentElement;
if (common.closest("code")) return;
// Applying CD again must not nest CODE tags inside one another.
for (const existing of fragment.querySelectorAll("code")) existing.replaceWith(...existing.childNodes);
const code = document.createElement("code");
code.appendChild(fragment);
if (!insertHTML(context, range, code.outerHTML)) send("failed");
"""
