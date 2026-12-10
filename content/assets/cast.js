// The cast page. The casting is the team's code, unchanged (three coins per line, one line per click,
// `lookup` / `changedLookup` as the hexagram before / after the changing lines, Fu Xi order mapped to King Wen).
// Only the state is kept differently: in the URL fragment (#l=…&c=…&d=…&q=…), which the browser never sends
// to the server, so a result can be copied or bookmarked and still stays on the reader's device.
(function () {
  const root = document.getElementById('cast');
  if (!root) return;
  const DATA = JSON.parse(document.getElementById('cast-data').textContent);
  const lang = DATA.lang;
  // [num, name, line labels (comma-separated, from the bottom), our translation of the name, line pages (bits),
  // 用九/用六 page]
  const pad = (n) => (n < 10 ? '0' : '') + n;
  const byNum = {};
  for (const [n, name, labels, meaning, lines, all] of DATA.hex) {
    const stem = DATA.base + 'Hex' + pad(n);
    byNum[n] = {
      name, meaning, url: stem + '.html',
      labels: labels.split(','),
      lines: [0, 1, 2, 3, 4, 5].map((i) => (lines >> i) & 1 ? stem + 'L' + (i + 1) + '.html' : null),
      all: all ? stem + '_ALL.html' : null,
    };
  }

  // ---- the team's code ----
  function toIsoString(date) {
    var tzo = -date.getTimezoneOffset(),
        dif = tzo >= 0 ? '+' : '-',
        pad = function(num) {
            return (num < 10 ? '0' : '') + num;
        };

    return date.getFullYear() +
        '-' + pad(date.getMonth() + 1) +
        '-' + pad(date.getDate()) +
        'T' + pad(date.getHours()) +
        ':' + pad(date.getMinutes()) +
        ':' + pad(date.getSeconds()) +
        dif + pad(Math.floor(Math.abs(tzo) / 60)) +
        ':' + pad(Math.abs(tzo) % 60);
  }

  const fuXiToKingWen = [ 2, 23, 8, 20, 16, 35, 45, 12, 15, 52, 39, 53, 62, 56, 31, 33, 7, 4, 29, 59, 40, 64, 47, 6, 46, 18, 48, 57, 32, 50, 28, 44, 24, 27, 3, 42, 51, 21, 17, 25, 36, 22, 63, 37, 55, 30, 49, 13, 19, 41, 60, 61, 54, 38, 58, 10, 11, 26, 5, 9, 34, 14, 43, 1];
  let currentLine = 0;
  let lookup = 0;
  let changedLookup = 0;
  let date = "";

  function castNextLine() {
    if (currentLine < 6) {
      var value =
        ((Math.floor(Math.random() * 2)) == 0 ? 2 : 3) +
        ((Math.floor(Math.random() * 2)) == 0 ? 2 : 3) +
        ((Math.floor(Math.random() * 2)) == 0 ? 2 : 3);
      const j = 5 - currentLine;
      switch (value)
      {
        case 6:
          changedLookup |= (1 << j);
          break;
        case 8:
          break;
        case 9:
          lookup |= (1 << j);
          break;
        case 7:
          lookup |= (1 << j);
          changedLookup |= (1 << j);
          break;
      }
      currentLine++;
      if (currentLine === 6) finish();
      render();
    }
  }
  // ---- end of the team's code ----

  const $ = (s) => root.querySelector(s);
  const fig = $('.cast-fig'), zhi = $('.zhi'), small = $('.hexfig.small');
  const names = $('.cast-names'), linesP = $('.cast-lines'), questionP = $('.cast-question');
  const ask = $('.cast-ask'), after = $('.cast-after'), code = $('.cast-code');
  const question = document.getElementById('question');
  const btn = document.getElementById('cast-btn'), btnLabel = btn.textContent;

  const isYang = (v, i) => ((v >> (5 - i)) & 1) === 1;           // i: 0 = the bottom line
  const changing = (i) => isYang(lookup, i) !== isYang(changedLookup, i);
  const changedLines = () => [0, 1, 2, 3, 4, 5].filter(changing);   // 0-based
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

  /** the six bars, top (6) to bottom (1); `cur(i)` lights a line; `upto` hides the lines not cast yet;
   * with `num`, each line links to its page in that hexagram */
  function bars(box, value, cur, upto, num) {
    box.textContent = '';
    const h = num && byNum[num];
    for (let i = 5; i >= 0; i--) {
      const url = h && h.lines[i];
      const line = el(url ? 'a' : 'span', 'hexline ' + (isYang(value, i) ? 'yang' : 'yin') + (cur(i) ? ' cur' : '') + (i >= upto ? ' uncast' : ''));
      if (url) { const tip = h.name + ' ' + h.labels[i]; line.href = url; line.dataset.tooltip = tip; line.setAttribute('aria-label', tip); }
      line.append(el('span'), el('span'));
      box.append(line);
    }
  }

  function hexLink(n, arrow) {
    const h = byNum[n];
    const a = el('a', 'cast-hex');
    a.href = h ? h.url : '#';
    a.append(el('span', 'num', String(n)), ' ', el('span', 'zh', h ? h.name : ''));
    const span = el('span', 'cast-name');
    if (arrow) span.append(el('span', 'cast-arrow', '→'));
    span.append(a);
    if (h && h.meaning) span.append(' ', el('span', 'cast-title', h.meaning));
    return span;
  }

  function render() {
    const done = currentLine === 6;
    const ch = done ? changedLines() : [];
    // while casting: the lines so far, bright; once cast: like a line page (the changing lines bright) or,
    // with no changing line, like a hexagram page (all bright)
    const from = fuXiToKingWen[lookup], to = fuXiToKingWen[changedLookup];
    bars(fig, lookup, (i) => !done || ch.length === 0 || ch.includes(i), currentLine, done && from);
    // the button says how many lines are left, once the casting has begun
    btn.textContent = currentLine > 0 && !done ? btnLabel + ' · ' + (6 - currentLine) : btnLabel;
    fig.classList.toggle('done', done);
    ask.hidden = done;
    after.hidden = !done;
    names.hidden = linesP.hidden = !done;
    zhi.hidden = !(done && ch.length);
    if (!done) return;

    fig.setAttribute('aria-label', String(from));
    names.textContent = '';
    names.append(hexLink(from));
    linesP.textContent = '';
    if (ch.length) {
      names.append(' ', hexLink(to, true));
      bars(small, changedLookup, (i) => ch.includes(i), 6, to);
      const h = byNum[from];
      if (h && h.all && ch.length === 6) {
        const a = el('a', null, from === 2 ? '用六' : '用九'); a.href = h.all; linesP.append(a);
      } else {
        ch.forEach((i, k) => {
          if (k) linesP.append(' · ');
          const label = (h && h.labels[i]) || String(i + 1);
          if (h && h.lines[i]) { const a = el('a', null, label); a.href = h.lines[i]; linesP.append(a); }
          else linesP.append(label);
        });
      }
    }
    const q = question.value.trim();
    questionP.hidden = !q;
    questionP.textContent = q;
    $('.cast-ext').href = 'https://www.jamesdekorne.com/GBCh/hex' + from + '.htm';

    // the team's code text
    const nums = ch.map((i) => i + 1);
    let c = nums.length
      ? "[Hex:: " + from + "]." + nums.join('.') + " [-> Hex:: " + to + "]"
      : "[HEX:: " + from + "]";
    code.textContent = `${DATA.t.question}: ${q || DATA.t.noQuestion}\n${c}\n${DATA.t.date}: ${date}`;
  }

  /** the state goes into the fragment only: replaceState never reaches the server */
  function finish() {
    date = toIsoString(new Date());
    const p = new URLSearchParams({ l: lookup, c: changedLookup, d: date });
    if (question.value.trim()) p.set('q', question.value.trim());
    history.replaceState(null, '', location.pathname + '#' + p.toString());
  }

  function load() {
    let p = new URLSearchParams(location.hash.slice(1));
    // the links of the old page kept the result in the query (?lines=&changing=&date=&question=): read them,
    // then drop the query from the address, so it is not shared further
    const old = new URLSearchParams(location.search);
    if (old.get('lines') && old.get('changing')) {
      p = new URLSearchParams({ l: old.get('lines'), c: old.get('changing'), d: old.get('date') || '' });
      if (old.get('question')) p.set('q', old.get('question'));
      history.replaceState(null, '', location.pathname + '#' + p.toString());
    }
    const l = parseInt(p.get('l')), c = parseInt(p.get('c'));
    if (l >= 0 && l < 64 && c >= 0 && c < 64) {
      lookup = l; changedLookup = c; currentLine = 6;
      date = p.get('d') || '';
      question.value = p.get('q') || '';
    } else {
      lookup = changedLookup = currentLine = 0; date = ''; question.value = '';
    }
    render();
  }

  btn.addEventListener('click', castNextLine);
  document.getElementById('copy-code').addEventListener('click', (ev) => {
    navigator.clipboard.writeText(code.textContent).then(() => {
      const b = ev.target, old = b.textContent; b.textContent = DATA.t.copied; setTimeout(() => { b.textContent = old; }, 1200);
    }).catch((err) => console.error('Clipboard copy failed', err));
  });
  $('.cast-new').addEventListener('click', (ev) => {
    ev.preventDefault();
    history.replaceState(null, '', location.pathname);
    load();
    question.focus();
  });
  window.addEventListener('hashchange', load);
  load();
})();
