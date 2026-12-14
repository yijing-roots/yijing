#!/usr/bin/env python3
"""The Laozi (老子 / 道德經): the received text, the two Mawangdui silk copies, and the reading page.

usage:
  laozi.py fetch [--from DIR]   download from zh.wikisource (3 requests, a few seconds apart) and write
                                research/texts/道德經/01.txt … 81.txt (the received text, 王弼's edition, without
                                his notes) and research/excavated/老子帛書/甲本.txt, 乙本.txt (the silk copies, as
                                Wikisource transcribes them, in the silk's chapter order, one heading per chapter).
                                --from DIR: read the pages already downloaded in DIR (wb.txt = the raw wikitext of
                                "道德經 (王弼本)", jia.html / yi.html = the rendered html of "老子 (帛書甲本)" / "(帛書乙本)").
  laozi.py page                 write content/daodejing/Daodejing.pt-br.md and Daodejing.en.md from research/texts/道德經
                                (the index) and content/daodejing/Daodejing NN.md (one page per chapter, two digits:
                                [[Daodejing 05]], [[Daodejing 42]]; the section of the site since 2026-12-14).
  laozi.py grep CHARS           every chapter (received text) with any of CHARS, the characters marked with ** **.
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


def fetch(src):
    def read(name, f):
        if src: return open(os.path.join(src, name), encoding='utf8').read()
        time.sleep(5); return f()
    wb = read('wb.txt', lambda: raw('道德經 (王弼本)'))
    os.makedirs(TEXT, exist_ok=True)
    for n, ls in received(wb).items():
        with open(os.path.join(TEXT, '%02d.txt' % n), 'w', encoding='utf8') as f: f.write('\n'.join(ls) + '\n')
    os.makedirs(SILK, exist_ok=True)
    for name, page, fn in (('甲本', '老子 (帛書甲本)', 'jia.html'), ('乙本', '老子 (帛書乙本)', 'yi.html')):
        ls = silk(read(fn, lambda: render(page)))
        with open(os.path.join(SILK, name + '.txt'), 'w', encoding='utf8') as f: f.write('\n'.join(ls) + '\n')
        print(name, sum(1 for l in ls if l.startswith('## ')), 'chapters')
    print('received: 81 chapters in', TEXT)


def chapters():
    return {int(f[:2]): ''.join(open(os.path.join(TEXT, f), encoding='utf8').read().split())
            for f in sorted(os.listdir(TEXT)) if re.match(r'\d\d\.txt$', f)}


INTRO = {
    'pt-br': ('Daodejing (老子): o texto recebido, 81 capítulos',
              'O texto recebido do [[Laozi]] (老子, também chamado 道德經), na edição de 王弼 (século III EC), '
              'sem as notas dele, tirado da edição do Wikisource. Não traduzimos os capítulos. '
              'Cada capítulo tem a sua página, para ser lido e citado assim: [[Daodejing 42]].\n\n'
              'Os caracteres que têm página no site estão ligados a ela. O que o Laozi tem em comum com o Yi '
              'está em [[Laozi and the Yi]].\n\n'
              'Capítulos 1-37: 道經 (o livro do caminho); 38-81: 德經 (o livro da virtude). '
              'Nas duas cópias em seda de Mawangdui, o 德經 vem primeiro.',
              'Daodejing, cap. %d'),
    'en': ('Daodejing (老子): the received text, 81 chapters',
           'The received text of the [[Laozi]] (老子, also called 道德經), in the edition of 王弼 (3rd c. CE), '
           'without his notes, from the Wikisource edition. We do not translate the chapters. '
           'Each chapter has its own page, to be read and cited like this: [[Daodejing 42]].\n\n'
           'The characters that have a page on the site are linked to it. What the Laozi shares with the Yi '
           'is in [[Laozi and the Yi]].\n\n'
           'Chapters 1-37: 道經 (the book of the way); 38-81: 德經 (the book of virtue). '
           'In the two silk copies from Mawangdui, the 德經 comes first.',
           'Daodejing, ch. %d'),
}


def first_clause(t):
    return re.split('[，。；：？！]', t)[0]


def page():
    """The index (one line per chapter, in each language) and one page per chapter (a stub with the
    titles and the Chinese text, which is the same in every language; a page for the whole text was too
    slow to open: Cauê, 2026-12-14)."""
    ch = chapters()
    for lang, (title, intro, _) in INTRO.items():
        out = ['---', 'title: "%s"' % title, '---', intro, '']
        for n in range(1, 82):
            out.append('* [[Daodejing %02d|%d]]: %s…' % (n, n, first_clause(ch[n])))
        with open('%s.%s.md' % (PAGE, lang), 'w', encoding='utf8') as f: f.write('\n'.join(out) + '\n')
    os.makedirs(DIR, exist_ok=True)
    for n in range(1, 82):
        nav = ' · '.join(x for x in (
            '[[Daodejing %02d|← %d]]' % (n - 1, n - 1) if n > 1 else '',
            '[[Daodejing]]',
            '[[Daodejing %02d|%d →]]' % (n + 1, n + 1) if n < 81 else '') if x)
        out = ['---', 'title:', '  pt-br: "%s"' % (INTRO['pt-br'][2] % n), '  en: "%s"' % (INTRO['en'][2] % n),
               '---', ch[n], '', nav, '']
        with open(os.path.join(DIR, 'Daodejing %02d.md' % n), 'w', encoding='utf8') as f: f.write('\n'.join(out))
    print('wrote', PAGE + '.{pt-br,en}.md and', DIR + '/Daodejing NN.md (81)')


def grep(chars):
    for n, t in chapters().items():
        if any(c in t for c in chars):
            print('%2d' % n, re.sub('([%s])' % re.escape(chars), r'**\1**', t))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    if a[0] == 'fetch': fetch(a[a.index('--from') + 1] if '--from' in a else None)
    elif a[0] == 'page': page()
    elif a[0] == 'grep': grep(''.join(a[1:]))
    else: raise SystemExit(__doc__)
