// Run against the same Chromium editing engine Anki uses, with and without Shadow DOM.
(() => {
  const scripts = SCRIPTS;
  const cases = [
    {name: "HR: reported example", action: "hr", html: '<span class="bg_yl">------------------</span><br><br>----------------<br><br><span class="bg_cy">---------------</span><br><br><br>', start: [".bg_cy", 0], expected: '<span class="bg_yl">------------------</span><br><br>----------------<br><br><hr><span class="bg_cy">---------------</span><br><br><br>'},
    {name: "HR: nested styles", action: "hr", html: '<span class="bg_cy"><b><code>abc</code></b></span>', start: ["code", 0], expected: '<hr><span class="bg_cy"><b><code>abc</code></b></span>'},
    {name: "HR: style attribute", action: "hr", html: '<span style="background:cyan">abc</span>', start: ["span", 0], expected: '<hr><span style="background:cyan">abc</span>'},
    {name: "HR: subscript", action: "hr", html: '<sub>abc</sub>', start: ["sub", 0], expected: '<hr><sub>abc</sub>'},
    {name: "HR: line boundary", action: "hr", html: '<span class="bg_cy">first<br><code>second</code></span>', start: ["code", 0], expected: '<span class="bg_cy">first<br><hr><code>second</code></span>'},
    {name: "HR: leading space", action: "hr", html: '<span class="bg_cy"> <code>abc</code></span>', start: ["code", 0], expected: '<span class="bg_cy"> <hr><code>abc</code></span>'},
    {name: "HR: mid-text", action: "hr", html: '<span class="bg_cy">abc</span>', start: ["span", 1], expected: '<span class="bg_cy">a<hr>bc</span>'},
    {name: "HR: element boundary", action: "hr", html: '<span class="bg_cy"><code>abc</code></span>', start: ["span", 0, true], expected: '<hr><span class="bg_cy"><code>abc</code></span>'},
    {name: "HR: selection", action: "hr", html: '<span class="bg_cy">abc</span>', start: ["span", 0], end: ["span", 2], expected: '<span class="bg_cy"><hr>c</span>'},
    {name: "SP: cursor", action: "sp", html: "abc", start: [null, 1], expected: "a\u3000bc"},
    {name: "SP: styled text", action: "sp", html: '<b>abc</b>', start: ["b", 1], expected: '<b>a\u3000bc</b>'},
    {name: "SP: selected text", action: "sp", html: "abc", start: [null, 0], end: [null, 2], expected: "\u3000c"},
    {name: "SP: empty field", action: "sp", html: "", start: [null, 0, true], expected: "\u3000"},
    {name: "ED: span then BR", action: "ed", html: '<span>abc</span><br>', start: ["span", 3], expected: '<span>abc</span><br>'},
    {name: "ED: nested spans then BR", action: "ed", html: '<span class="outer"><span class="inner">abc</span></span><br>', start: [".inner", 3], expected: '<span class="outer"><span class="inner">abc</span></span><br>'},
    {name: "ED: bold then BR", action: "ed", html: '<b>abc</b><br>', start: ["b", 3], expected: '<b>abc</b><br>'},
    {name: "ED: BR inside outer span", action: "ed", html: '<span class="outer"><span class="inner">abc</span><br></span>', start: [".inner", 3], expected: '<span class="outer"><span class="inner">abc</span></span><br>'},
    {name: "ED: nested final line", action: "ed", html: '<span class="bg_cy"><b><sub>abc</sub></b></span>', start: ["sub", 3], expected: '<span class="bg_cy"><b><sub>abc</sub></b></span><br>'},
    {name: "ED: plain final line", action: "ed", html: "abc", start: [null, 3], expected: "abc<br>"},
    {name: "ED: repeated breaks", action: "ed", html: '<span class="bg_cy">abc</span><br><br><br>next', start: ["span", 3], expected: '<span class="bg_cy">abc</span><br><br><br>next'},
    {name: "ED: breaks across styles", action: "ed", html: '<span class="outer"><b>abc<br><br></b><br></span><br>next', start: ["b", 3], expected: '<span class="outer"><b>abc</b></span><br><br><br><br>next'},
    {name: "ED: preserve next-line styles", action: "ed", html: '<span class="bg_cy">abc<br>next</span>', start: ["span", 3], expected: '<span class="bg_cy">abc</span><br><span class="bg_cy">next</span>'},
    {name: "ED: preserve previous breaks", action: "ed", html: 'before<br><br><b>abc<br><br></b>next', start: ["b", 3], expected: 'before<br><br><b>abc</b><br><br>next'},
    {name: "ED: middle of text", action: "ed", html: '<span>abc</span><br>', start: ["span", 1], expected: '<span>abc</span><br>', status: "line-end-required"},
    {name: "ED: later sibling text", action: "ed", html: '<b>abc</b>next<br>', start: ["b", 3], expected: '<b>abc</b>next<br>', status: "line-end-required"},
    {name: "ED: selected text", action: "ed", html: '<b>abc</b>', start: ["b", 1], end: ["b", 3], expected: '<b>abc</b>', status: "line-end-required"},
    {name: "ED: paragraph boundary", action: "ed", html: '<p><b>abc</b></p><p>next</p>', start: ["b", 3], expected: '<p><b>abc</b><br></p><p>next</p>'},
    {name: "ED: styled terminal BR in paragraph", action: "ed", html: '<p><span class="outer"><b>abc</b><br></span></p><p>next</p>', start: ["b", 3], expected: '<p><span class="outer"><b>abc</b></span><br></p><p>next</p>'},
    {name: "ED: terminal BR after previous lines", action: "ed", html: 'before<br><br><span class="outer"><b>abc</b><br></span>', start: ["b", 3], expected: 'before<br><br><span class="outer"><b>abc</b></span><br>'},
    {name: "ED: terminal BR in one span", action: "ed", html: '<span style="background:cyan">abc<br></span>', start: ["span", 3], expected: '<span style="background:cyan">abc</span><br>'},
    {name: "ED: final code", action: "ed", html: '<code>abc</code>', start: ["code", 3], expected: '<code>abc</code><br>'},
    {name: "ED: preserve spaces after a break", action: "ed", html: '<b>abc<br><br></b> next', start: ["b", 3], expected: '<b>abc</b><br><br> next'},
    {name: "ED: caret outside style", action: "ed", html: '<b>abc</b><br><br>', start: [null, 1, true], expected: '<b>abc</b><br><br>'},
    {name: "ED: preserve final nested breaks", action: "ed", html: '<span class="outer"><b>abc<br><br><br></b></span>', start: ["b", 3], expected: '<span class="outer"><b>abc</b></span><br><br><br>'},
    {name: "ED: empty field", action: "ed", html: '', start: [null, 0, true], expected: '<br>'},
    {name: "ED: image to the right", action: "ed", html: '<b>abc</b><img src="data:,x"><br>', start: ["b", 3], expected: '<b>abc</b><img src="data:,x"><br>', status: "line-end-required"},
    {name: "CD: selected characters only", action: "cd", html: 'abcdef', start: [null, 1], end: [null, 4], expected: 'a<code>bcd</code>ef'},
    {name: "CD: preserve surrounding style", action: "cd", html: '<span class="bg_cy">abcdef</span>', start: ["span", 1], end: ["span", 4], expected: '<span class="bg_cy">a<code>bcd</code>ef</span>'},
    {name: "CD: whole line", action: "cd", html: 'abc<br>next', start: [null, 0], end: [null, 3], expected: '<code>abc</code><br>next'},
    {name: "CD: no selection", action: "cd", html: 'abc', start: [null, 1], expected: 'abc', status: "selection-required"},
    {name: "CD: cross BR", action: "cd", html: '<span>abc<br>next</span>', start: ["span", 0, true], end: ["span", 3, true], expected: '<span>abc<br>next</span>', status: "single-line-required"},
    {name: "CD: cross paragraphs", action: "cd", html: '<p id="first">abc</p><p id="second">next</p>', start: ["#first", 1], end: ["#second", 2], expected: '<p id="first">abc</p><p id="second">next</p>', status: "single-line-required"},
    {name: "CD: already code", action: "cd", html: '<code>abc</code>', start: ["code", 1], end: ["code", 2], expected: '<code>abc</code>'},
    {name: "CD: partial existing code", action: "cd", html: '<code id="first">abc</code><span id="second">def</span>', start: ["#first", 1], end: ["#second", 2], check: field => field.textContent === 'abcdef' && !field.querySelector('code code') && Array.from(field.querySelectorAll('code')).some(code => code.textContent === 'bcde')},
    {name: "CD: literal newlines", action: "cd", html: 'abc\ndef', start: [null, 0], end: [null, 7], expected: 'abc\ndef', status: "single-line-required"},
    {name: "CD: literal HTML characters", action: "cd", html: '&lt;b&gt;&amp;', start: [null, 0], end: [null, 4], expected: '<code>&lt;b&gt;&amp;</code>'},
    {name: "CD: several inline styles", action: "cd", html: '<b id="first">abc</b><i id="second">def</i>', start: ["#first", 1], end: ["#second", 2], check: field => field.textContent === 'abcdef' && field.querySelectorAll('code').length === 1 && field.querySelector('code').textContent === 'bcde' && !field.querySelector('pre')},
  ];
  const results = [];
  for (const shadow of [false, true]) {
    for (const test of cases) {
      try {
        const host = document.createElement('div');
        document.body.replaceChildren(host);
        const root = shadow ? host.attachShadow({mode: 'open'}) : host;
        const field = document.createElement('div');
        field.contentEditable = 'true';
        field.innerHTML = test.html;
        root.append(field);
        field.focus();
        const point = ([selector, offset, element]) => {
          const target = selector ? field.querySelector(selector) : field;
          return [element ? target : target.firstChild, offset];
        };
        const range = document.createRange();
        range.setStart(...point(test.start));
        if (test.end) range.setEnd(...point(test.end));
        else range.collapse(true);
        const selection = shadow ? root.getSelection() : document.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        const messages = [];
        window.pycmd = message => messages.push(message);
        let inputs = 0;
        field.addEventListener('input', () => inputs++);
        const original = field.innerHTML;
        eval(scripts[test.action]);
        const output = field.innerHTML;
        const contentOK = test.check ? test.check(field) : output === test.expected;
        const statusOK = test.status ? messages.some(message => message.endsWith(':' + test.status)) : messages.length === 0;
        const changed = output !== original;
        const inputOK = !changed || inputs > 0;
        const undo = !changed || (document.execCommand('undo') && field.innerHTML === original);
        const redo = !changed || (document.execCommand('redo') && field.innerHTML === output);
        results.push({name: test.name, shadow, ok: contentOK && statusOK && inputOK && undo && redo, contentOK, statusOK, inputOK, undo, redo, output, messages});
      } catch (error) {
        results.push({name: test.name, shadow, ok: false, error: String(error)});
      }
    }
  }
  return JSON.stringify(results);
})();
