// The cast page. The casting is the team's code, unchanged (three coins per line, one line per click,
// `lookup` / `changedLookup` as the hexagram before / after the changing lines, Fu Xi order mapped to King Wen).
// Only the state is kept differently: in the URL fragment (#l=…&c=…&d=…&q=…), which the browser never sends
// to the server, so a result can be copied or bookmarked and still stays on the reader's device.
(function () {
  const root = document.getElementById('cast');
  if (!root) return;
  const DATA = JSON.parse(document.getElementById('cast-data').textContent);
  const lang = DATA.lang;
  // [num, name, line labels (comma-separated, from the bottom), line pages (bits), 用九/用六 page]
  const pad = (n) => (n < 10 ? '0' : '') + n;
  const byNum = {};
  for (const [n, name, labels, lines, all] of DATA.hex) {
    const stem = DATA.base + 'Hex' + pad(n);
    byNum[n] = {
      name, url: stem + '.html',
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

  const hexagramTitles = [
    { number: 1, gbch: "The Dynamic", orienta: "A Iniciativa" },
    { number: 2, gbch: "The Magnetic", orienta: "A Conformidade" },
    { number: 3, gbch: "Difficulty", orienta: "Começando com contratempos" },
    { number: 4, gbch: "Inexperience", orienta: "Superando a ignorância" },
    { number: 5, gbch: "Waiting", orienta: "Esperando sem inquietar-se" },
    { number: 6, gbch: "Stress", orienta: "Disputando inutilmente" },
    { number: 7, gbch: "Discipline", orienta: "Liderando com experiência" },
    { number: 8, gbch: "Holding Together", orienta: "Aproximando-se mutuamente" },
    { number: 9, gbch: "Passive Restraint", orienta: "Contido pelo pequeno" },
    { number: 10, gbch: "Cautious Advance", orienta: "Andando com cuidado" },
    { number: 11, gbch: "Harmony", orienta: "Fluindo harmonicamente" },
    { number: 12, gbch: "Divorcement", orienta: "Paralisado pela incompatibilidade" },
    { number: 13, gbch: "Union of Forces", orienta: "Integrando pessoas com suavidade" },
    { number: 14, gbch: "Wealth", orienta: "Manifestando-se com grandeza" },
    { number: 15, gbch: "Temperance", orienta: "Cedendo com modéstia" },
    { number: 16, gbch: "Enthusiasm (Self-Deception)", orienta: "Prevenindo excessos" },
    { number: 17, gbch: "Following", orienta: "Acompanhando as circunstâncias" },
    { number: 18, gbch: "Repair", orienta: "Endireitando o deteriorado" },
    { number: 19, gbch: "Approach", orienta: "Observando de perto" },
    { number: 20, gbch: "Contemplation", orienta: "Observado de longe" },
    { number: 21, gbch: "Discernment", orienta: "Mordendo para unir" },
    { number: 22, gbch: "Persona", orienta: "Enfeitando com requinte" },
    { number: 23, gbch: "Disintegration", orienta: "Desgastando-se perigosamente" },
    { number: 24, gbch: "Return", orienta: "Ressurgindo positivamente" },
    { number: 25, gbch: "Innocence", orienta: "Agindo sem se esforçar" },
    { number: 26, gbch: "Controlled Power", orienta: "Contido pelo grande" },
    { number: 27, gbch: "Nourishment", orienta: "Nutrindo-se adequadamente" },
    { number: 28, gbch: "Critical Mass", orienta: "Excedendo-se sendo grande" },
    { number: 29, gbch: "Danger", orienta: "Treinando no abismo" },
    { number: 30, gbch: "Clarity", orienta: "Aderindo como o fogo" },
    { number: 31, gbch: "Initiative (Influence)", orienta: "Estimulando-se mutuamente" },
    { number: 32, gbch: "Consistency", orienta: "Navegando na tormenta" },
    { number: 33, gbch: "Retreat", orienta: "Recolhendo-se num refúgio" },
    { number: 34, gbch: "Great Power", orienta: "Fortalecendo o grande" },
    { number: 35, gbch: "Advance of Consciousness", orienta: "Progredindo paulatinamente" },
    { number: 36, gbch: "Clouded Perception", orienta: "Abafando sua luz" },
    { number: 37, gbch: "The Family", orienta: "Organizando uma família" },
    { number: 38, gbch: "Mutual Alienation", orienta: "Divergindo construtivamente" },
    { number: 39, gbch: "Impasse", orienta: "Obstruído pelas dificuldades" },
    { number: 40, gbch: "Liberation", orienta: "Liberando tensões" },
    { number: 41, gbch: "Compensating Sacrifice", orienta: "Diminuindo o supérfluo" },
    { number: 42, gbch: "Increase", orienta: "Aumentando as responsabilidades" },
    { number: 43, gbch: "Resoluteness", orienta: "Afastando com determinação" },
    { number: 44, gbch: "Temptation", orienta: "Esbarrando na tentação" },
    { number: 45, gbch: "Gathering Together", orienta: "Agrupando pelo exemplo" },
    { number: 46, gbch: "Pushing Upward", orienta: "Crescendo suavemente" },
    { number: 47, gbch: "Oppression", orienta: "Oprimido pela conjuntura" },
    { number: 48, gbch: "The Well", orienta: "Sustentando como um poço" },
    { number: 49, gbch: "Metamorphosis", orienta: "Renovando radicalmente" },
    { number: 50, gbch: "The Sacrificial Vessel", orienta: "Transformando-se profundamente" },
    { number: 51, gbch: "Shock/Thunder", orienta: "Assustado por um abalo" },
    { number: 52, gbch: "Keeping Still", orienta: "Controlando seus impulsos" },
    { number: 53, gbch: "Gradual Progress", orienta: "Desenvolvendo-se gradualmente" },
    { number: 54, gbch: "Propiety (Making-Do)", orienta: "Comprometendo-se precipitadamente" },
    { number: 55, gbch: "Abundance (Expansion of Awareness)", orienta: "Lidando com a abundância" },
    { number: 56, gbch: "Transition", orienta: "Viajando pelo exílio" },
    { number: 57, gbch: "Penetration", orienta: "Obedecendo docilmente" },
    { number: 58, gbch: "Joy (Self-indulgence)", orienta: "Satisfazendo-se positivamente" },
    { number: 59, gbch: "Expansion (Dispersion)", orienta: "Dispersando a rigidez", wujyh: "Disperção" },
    { number: 60, gbch: "Restrictive Regulations", orienta: "Limitando equilibradamente" },
    { number: 61, gbch: "Inner Truth", orienta: "Confiando Intimamente" },
    { number: 62, gbch: "Small Powers", orienta: "Excedendo-se sendo pequeno" },
    { number: 63, gbch: "Completion", orienta: "Após ter atravessado" },
    { number: 64, gbch: "Unfinished Business", orienta: "Ainda Não Atravessado" }
  ];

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

  const isYang = (v, i) => ((v >> (5 - i)) & 1) === 1;           // i: 0 = the bottom line
  const changing = (i) => isYang(lookup, i) !== isYang(changedLookup, i);
  const changedLines = () => [0, 1, 2, 3, 4, 5].filter(changing);   // 0-based
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const title = (n) => { const t = hexagramTitles[n - 1]; return lang === 'pt' ? t.orienta : t.gbch; };

  /** the six bars, top (6) to bottom (1); `cur(i)` lights a line; `upto` hides the lines not cast yet */
  function bars(box, value, cur, upto) {
    box.textContent = '';
    for (let i = 5; i >= 0; i--) {
      const line = el('span', 'hexline ' + (isYang(value, i) ? 'yang' : 'yin') + (cur(i) ? ' cur' : '') + (i >= upto ? ' uncast' : ''));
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
    span.append(a, ' ', el('span', 'cast-title', title(n)));
    return span;
  }

  function render() {
    const done = currentLine === 6;
    const ch = done ? changedLines() : [];
    // while casting: the lines so far, bright; once cast: like a line page (the changing lines bright) or,
    // with no changing line, like a hexagram page (all bright)
    bars(fig, lookup, (i) => !done || ch.length === 0 || ch.includes(i), currentLine);
    fig.classList.toggle('done', done);
    ask.hidden = done;
    after.hidden = !done;
    names.hidden = linesP.hidden = !done;
    zhi.hidden = !(done && ch.length);
    if (!done) return;

    const from = fuXiToKingWen[lookup], to = fuXiToKingWen[changedLookup];
    fig.setAttribute('aria-label', String(from));
    names.textContent = '';
    names.append(hexLink(from));
    linesP.textContent = '';
    if (ch.length) {
      names.append(' ', hexLink(to, true));
      bars(small, changedLookup, (i) => ch.includes(i), 6);
      zhi.href = byNum[to] ? byNum[to].url : '#';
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

  document.getElementById('cast-btn').addEventListener('click', castNextLine);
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
