#!/usr/bin/env python3
"""The Laozi (老子 / 道德經): the received text, the two Mawangdui silk copies, and the reading page.

usage:
  laozi.py fetch [--from DIR]   download from zh.wikisource (3 requests, a few seconds apart) and write
                                research/texts/道德經/01.txt … 81.txt (the received text, 王弼's edition, without
                                his notes) and research/excavated/老子帛書/甲本.txt, 乙本.txt (the silk copies, as
                                Wikisource transcribes them, in the silk's chapter order, one heading per chapter),
                                and research/excavated/老子帛書/rows.tsv (the columns of the silk where each chapter
                                starts and ends, as the Wikisource pages number them after 《集成》: 甲本 1, 2…,
                                乙本 1上, 1下…).
                                --from DIR: read the pages already downloaded in DIR (wb.txt = the raw wikitext of
                                "道德經 (王弼本)", jia.html / yi.html = the rendered html of "老子 (帛書甲本)" / "(帛書乙本)").
  laozi.py page                 write content/daodejing/Daodejing.pt-br.md and Daodejing.en.md from research/texts/道德經
                                (the index) and content/daodejing/Daodejing NN.md (one page per chapter, two digits:
                                [[Daodejing 05]], [[Daodejing 42]]; the section of the site since 2026-12-14): the
                                front matter has the text of each source under `text.sources` (re: the received text;
                                mw-a / mw-b: the silk copies A and B), the columns and the place on the silk under
                                `text.source_notes`, and an empty `text.translations`, like the hexagram pages.
  laozi.py check                how well the silk chapters match the received ones (the Wikisource division): for
                                each chapter and copy, the share of its characters found in the received chapter,
                                and whether its first and last words fit better in the neighbour chapters.
  laozi.py grep CHARS           every chapter (received text) with any of CHARS, the characters marked with ** **.

The silk texts on the pages (2026-12-14, see content/sources/Mawangdui Laozi): written as the Wikisource transcription
has them, chapter by chapter, the lines of the transcription joined (they are half-columns of the silk, not breaks
of the text). Only the marks are written as on our Zhouyi pages (MARKS): ﹦ → ＝ (the repetition mark), ‧ → ・ (the
dot), ∠ and ∟ → 乚 (the hook). □ stays one lost character each (the count is the editors'); ○ (10 times in 乙本)
stays: the transcription does not say what it is. The title and count that 乙本 writes after ch. 79 and ch. 37
(《德》三千𠦜一, 《道》二千四百廿六) go to the note of the chapter, not to its text.
"""
import sys, os, re, time, html, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEXT = os.path.join(ROOT, 'research', 'texts', '道德經')
SILK = os.path.join(ROOT, 'research', 'excavated', '老子帛書')
DIR = os.path.join(ROOT, 'content', 'daodejing')
PAGE = os.path.join(DIR, 'Daodejing')
UA = {'User-Agent': 'classics-text-reader/0.1'}

NUM = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}


def cn_num(s):
    """一 → 1, 十二 → 12, 四十二 → 42, 八十一 → 81"""
    if '十' not in s: return NUM[s]
    a, b = s.split('十')
    return (NUM[a] if a else 1) * 10 + (NUM[b] if b else 0)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode('utf8')


def raw(page):
    return get('https://zh.wikisource.org/wiki/' + urllib.parse.quote(page.replace(' ', '_')) + '?action=raw')


def render(page):
    return get('https://zh.wikisource.org/w/index.php?title=' + urllib.parse.quote(page.replace(' ', '_')) + '&action=render')


def received(wiki):
    """the 81 chapters of the 王弼 page: {n: [lines]}, without the notes (the lines that start with ':')"""
    out, n = {}, None
    for l in wiki.split('\n'):
        m = re.match(r'==\s*(\S+)章\s*==$', l)
        if m: n = cn_num(m.group(1)); out[n] = []; continue
        if l.startswith('='): n = None; continue     # 上篇 / 下篇, 跋, 經典釋文
        if n is None or l.startswith(':') or not l.strip(): continue
        l = re.sub(r'-\{([^{}]*)\}-', r'\1', l).strip()
        if '{{' in l or '[[' in l or '<' in l: raise SystemExit('markup left in chapter %d: %s' % (n, l))
        out[n].append(l)
    assert sorted(out) == list(range(1, 82)), sorted(out)
    return out


def silk(h):
    """the rendered html of a silk copy → text lines: '## 42' for each chapter heading, then its lines"""
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<br\s*/?>|</p>|</div>|</h\d>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h)).replace('​', '')
    out, on = [], False
    for l in t.split('\n'):
        l = l.strip()
        m = re.match(r'(\d+) - 章\S+$', l)
        if m: out.append('## ' + m.group(1)); on = True; continue
        if on and l and re.search(r'[一-鿿□]', l) and l not in ('德經', '道經'): out.append(l)
        elif on and l in ('德經', '道經'): out.append('# ' + l)
    return [l for l in out if not l.startswith('長沙馬王堆')]


def silk_rows(h):
    """the rendered html of a silk copy → [(chapter, first column, last column)], in the silk's order: the
    columns are the Wikisource page numbers (`data-page-number`, 1, 2… in 甲本, 1上, 1下… in 乙本, after 《集成》;
    a column split by a chapter heading is numbered 5-38 / 5-39: the part after - is dropped)"""
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<span[^>]*class="pagenum[^"]*"[^>]*data-page-number="([^"]+)"[^>]*>', lambda m: '\x00%s\x00' % m.group(1), h)
    h = re.sub(r'<br\s*/?>|</p>|</div>|</h\d>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h)).replace('\u200b', '')
    out, ch, row = [], None, None
    for part in re.split(r'(\x00[^\x00]*\x00|\n)', t):
        if part.startswith('\x00'): row = part.strip('\x00').split('-')[0]; continue
        m = re.match(r'\s*(\d+) - 章\S+\s*$', part)
        if m: ch = int(m.group(1)); out.append([ch, None, None]); continue
        if ch is None or part.strip() in ('德經', '道經') or part.strip().startswith('長沙馬王堆'): continue
        if re.search(r'[一-鿿□]', part):
            if out[-1][1] is None: out[-1][1] = row
            out[-1][2] = row
    return [tuple(x) for x in out]


def fetch(src):
    pages = {}

    def read(name, f):
        if name in pages: return pages[name]
        if src: pages[name] = open(os.path.join(src, name), encoding='utf8').read()
        else: time.sleep(5); pages[name] = f()
        return pages[name]
    wb = read('wb.txt', lambda: raw('道德經 (王弼本)'))
    os.makedirs(TEXT, exist_ok=True)
    for n, ls in received(wb).items():
        with open(os.path.join(TEXT, '%02d.txt' % n), 'w', encoding='utf8') as f: f.write('\n'.join(ls) + '\n')
    os.makedirs(SILK, exist_ok=True)
    rows = []
    for name, page, fn in (('甲本', '老子 (帛書甲本)', 'jia.html'), ('乙本', '老子 (帛書乙本)', 'yi.html')):
        ls = silk(read(fn, lambda: render(page)))
        with open(os.path.join(SILK, name + '.txt'), 'w', encoding='utf8') as f: f.write('\n'.join(ls) + '\n')
        print(name, sum(1 for l in ls if l.startswith('## ')), 'chapters')
        rows += ['%s\t%d\t%s\t%s' % ((name,) + r) for r in silk_rows(read(fn, None))]
    with open(os.path.join(SILK, 'rows.tsv'), 'w', encoding='utf8') as f:
        f.write('# copy\tchapter\tfirst column\tlast column (Wikisource page numbers, after 《集成》; silk order)\n' + '\n'.join(rows) + '\n')
    print('received: 81 chapters in', TEXT)


def chapters():
    return {int(f[:2]): ''.join(open(os.path.join(TEXT, f), encoding='utf8').read().split())
            for f in sorted(os.listdir(TEXT)) if re.match(r'\d\d\.txt$', f)}


INTRO = {
    'pt-br': ('Daodejing (老子): o texto recebido, 81 capítulos',
              'O texto recebido do [[Laozi]] (老子, também chamado 道德經), na edição de 王弼 (século III EC), '
              'sem as notas dele, tirado da edição do Wikisource. Não traduzimos os capítulos. '
              'Cada capítulo tem a sua página, para ser lido e citado assim: [[Daodejing 42]]; ela mostra também '
              'as duas cópias em seda de Mawangdui ([[Mawangdui Laozi]]), lado a lado com o texto recebido.\n\n'
              'Os caracteres que têm página no site estão ligados a ela. O que o Laozi tem em comum com o Yi '
              'está em [[Laozi and the Yi]].\n\n'
              'Capítulos 1-37: 道經 (o livro do caminho); 38-81: 德經 (o livro da virtude). '
              'Nas duas cópias em seda de Mawangdui, o 德經 vem primeiro.',
              'Daodejing, cap. %d'),
    'en': ('Daodejing (老子): the received text, 81 chapters',
           'The received text of the [[Laozi]] (老子, also called 道德經), in the edition of 王弼 (3rd c. CE), '
           'without his notes, from the Wikisource edition. We do not translate the chapters. '
           'Each chapter has its own page, to be read and cited like this: [[Daodejing 42]]; it also shows the two '
           'silk copies from Mawangdui ([[Mawangdui Laozi]]), side by side with the received text.\n\n'
           'The characters that have a page on the site are linked to it. What the Laozi shares with the Yi '
           'is in [[Laozi and the Yi]].\n\n'
           'Chapters 1-37: 道經 (the book of the way); 38-81: 德經 (the book of virtue). '
           'In the two silk copies from Mawangdui, the 德經 comes first.',
           'Daodejing, ch. %d'),
}


def first_clause(t):
    return re.split('[，。；：？！]', t)[0]


# the marks of the silk, written as on our Zhouyi pages (see the docstring and content/sources/Mawangdui Laozi)
MARKS = {'﹦': '＝', '‧': '・', '∠': '乚', '∟': '乚'}
COPIES = (('mw-a', '甲本'), ('mw-b', '乙本'))


def silk_chapters(name):
    """one silk copy → ({chapter: text}, [chapters in the silk's order], {chapter: what the silk writes after it})"""
    text, order, after, n = {}, [], {}, None
    for l in open(os.path.join(SILK, name + '.txt'), encoding='utf8').read().split('\n'):
        if l.startswith('## '): n = int(l[3:]); order.append(n); text[n] = ''; continue
        if l.startswith('#') or n is None or not l.strip(): continue
        if l.startswith('《'):   # 乙本's title and count of a book, after its last chapter
            after[n] = l.replace('《', '').replace('》', ''); continue
        text[n] += ''.join(MARKS.get(c, c) for c in l.strip())
    return text, order, after


def silk_rows_read():
    """{(copy, chapter): (first column, last column)} from rows.tsv"""
    out = {}
    for l in open(os.path.join(SILK, 'rows.tsv'), encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        c, n, a, b = l.rstrip('\n').split('\t')
        out[(c, int(n))] = (a, b)
    return out


def silk_note(lang, n, order, rows, after):
    """the note of a silk copy for chapter n: its columns, and its place when the silk's order differs"""
    pt = lang == 'pt-br'
    a, b = rows
    out = [('coluna %s' if pt else 'column %s') % a if a == b else ('colunas %s-%s' if pt else 'columns %s-%s') % (a, b)]
    i = order.index(n)
    prev = order[i - 1] if i > 0 and n not in (1, 38) else None
    nxt = order[i + 1] if i + 1 < len(order) and n not in (37, 79) else None
    if n == 38: out.append('o primeiro capítulo: na seda, o 德經 (38-81) vem antes do 道經' if pt else
                           'the first chapter: on the silk, the 德經 (38-81) comes before the 道經')
    if n == 1: out.append('o primeiro do 道經, depois do 德經 (38-81)' if pt else 'the first of the 道經, after the 德經 (38-81)')
    if (prev is not None and prev != n - 1) or (nxt is not None and nxt != n + 1):
        out.append(('na seda, entre os cap. %d e %d' if pt else 'on the silk, between ch. %d and %d') % (prev, nxt))
    if n in after: out.append(('depois do capítulo, a seda escreve %s' if pt else 'after the chapter the silk writes %s') % after[n])
    return ' · '.join(out)


def yaml_block(key, text, indent):
    pad = ' ' * indent
    return ['%s%s: |' % (pad, key)] + ['%s  %s' % (pad, l) for l in text.split('\n')]


def q(s):
    return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')


def page():
    """The index (one line per chapter, in each language) and one page per chapter: the front matter has the
    titles and the text of each source (the received text, the two silk copies), with notes, as on the hexagram
    pages; the body has the way to the chapters before and after. (A page for the whole text was too slow to open:
    Cauê, 2026-12-14.)"""
    ch = chapters()
    for lang, (title, intro, _) in INTRO.items():
        out = ['---', 'title: "%s"' % title, '---', intro, '']
        for n in range(1, 82):
            out.append('* [[Daodejing %02d|%d]]: %s…' % (n, n, first_clause(ch[n])))
        with open('%s.%s.md' % (PAGE, lang), 'w', encoding='utf8') as f: f.write('\n'.join(out) + '\n')
    silks = {key: silk_chapters(name) for key, name in COPIES}
    rows = silk_rows_read()
    os.makedirs(DIR, exist_ok=True)
    for n in range(1, 82):
        nav = ' · '.join(x for x in (
            '[[Daodejing %02d|← %d]]' % (n - 1, n - 1) if n > 1 else '',
            '[[Daodejing]]',
            '[[Daodejing %02d|%d →]]' % (n + 1, n + 1) if n < 81 else '') if x)
        out = ['---', 'title:', '  pt-br: "%s"' % (INTRO['pt-br'][2] % n), '  en: "%s"' % (INTRO['en'][2] % n),
               '# the text of each source, as on the hexagram pages (written by research/tools/laozi.py page:',
               '# re = the received text, 王弼\'s edition; mw-a / mw-b = the Mawangdui silk copies A (甲本) and B (乙本),',
               '# the Wikisource transcription, see [[Mawangdui Laozi]]; gd = Guodian, not yet)',
               'text:', '  sources:']
        # one paragraph, as on the hexagram pages (the lines of the Wikisource page follow 王弼's notes, not the text)
        out += yaml_block('re', ch[n], 4)
        for key, name in COPIES:
            text, order, after = silks[key]
            if n in text and text[n]: out += yaml_block(key, text[n], 4)
        out.append('  source_notes:')
        for key, name in COPIES:
            text, order, after = silks[key]
            if n not in text or not text[n]: continue
            out += ['    %s:' % key] + ['      %s: %s' % (l, q(silk_note(l, n, order, rows[(name, n)], after))) for l in ('pt-br', 'en')]
        out += ['  # translations: { pt-br: [...], en: [...] }, as on the hexagram pages (none yet)', '  translations: {}',
                '---', nav, '']
        with open(os.path.join(DIR, 'Daodejing %02d.md' % n), 'w', encoding='utf8') as f: f.write('\n'.join(out))
    print('wrote', PAGE + '.{pt-br,en}.md and', DIR + '/Daodejing NN.md (81)')


def check():
    """the silk chapters against the received ones: the share of characters found, and the boundaries"""
    ch = chapters()
    strip = lambda t: re.sub(r'[^一-鿿𠀀-𯿽]', '', t)
    for key, name in COPIES:
        text, order, _ = silk_chapters(name)
        for i, n in enumerate(order):
            t = strip(text[n])
            if not t: print(name, n, 'nothing legible'); continue
            share = sum(c in ch[n] for c in t) / len(t)
            flags = []
            if share < 0.75: flags.append('low share %.2f' % share)
            # the first / last legible characters: do they fit a neighbour chapter (in the silk's order) better?
            # (a share of characters, not exact words: the silk writes other characters for many words)
            fit = lambda w, m: sum(c in ch[m] for c in w) / len(w)
            near = [m for m in (order[i - 1] if i else None, order[i + 1] if i + 1 < len(order) else None) if m]
            for end, w in (('start', t[:8]), ('end', t[-8:])):
                if len(w) < 4: continue
                better = [m for m in near if fit(w, m) > fit(w, n) + 0.2]
                if better: flags.append('%s %s fits ch. %s better (%.2f, own %.2f)' % (end, w, better, fit(w, better[0]), fit(w, n)))
            if flags: print(name, n, '%.2f' % share, '; '.join(flags))


def grep(chars):
    for n, t in chapters().items():
        if any(c in t for c in chars):
            print('%2d' % n, re.sub('([%s])' % re.escape(chars), r'**\1**', t))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    if a[0] == 'fetch': fetch(a[a.index('--from') + 1] if '--from' in a else None)
    elif a[0] == 'page': page()
    elif a[0] == 'check': check()
    elif a[0] == 'grep': grep(''.join(a[1:]))
    else: raise SystemExit(__doc__)
