#!/usr/bin/env python3
"""srcnames.py: in the prose of the pages, a source named only by its Chinese title (說文, 彖傳, 左傳…)
becomes the wikilink to its page in content/sources, whose name is in Latin letters ([[Shuowen Jiezi]]).
The person asked (2026-12-12): a Chinese title alone is confusing for a reader who does not read Chinese.

    srcnames.py [--dry] [--self PAGE] FILE...   convert the files (markdown: the front matter is kept)
    srcnames.py --list FILE...                  only list what would change

In Python: `convert(text)` (a whole page, front matter skipped), `convert_line(line)`.
The generators that write pt-br prose (compuse.py, the generator's blocks: generator/src/charblocks/srcnames.rs has a copy of the table,
research/symbols/pages.py, research/tsinghua/*.py) pass their output through it,
so a rebuild keeps the links.

What is left alone: the Chinese text itself. A name is converted only when it stands in the prose: not
touching a Chinese character or Chinese punctuation on either side (so 「…說文…」, 孔穎達引《子夏傳》 or
上博竹書三．周易 stay), not inside 「」『』“”, not inside a [[link]] or a (url). 《說文》 loses its 《》;
《說文》： becomes [[Shuowen Jiezi]]:. A name right after its own link in parentheses ([[Shuowen Jiezi]] (說文))
is a gloss and stays. Ambiguous names are not in the list (釋文 is also "the editors' transcription",
正義 / 集解 / 本義 are generic words, 春秋 is also the period, 周書 a part of the 尚書): convert them by hand.
"""
import re, sys

# Chinese title -> page in content/sources (longest names first in the regex); the generator has a copy of this table
# (generator/src/charblocks/srcnames.rs, for the blocks of the character pages): change both together
NAMES = {
    '說文解字注': 'Duanzhu Shuowen', '段注': 'Duanzhu Shuowen',
    '說文解字': 'Shuowen Jiezi', '說文': 'Shuowen Jiezi',
    '爾雅': 'Erya', '釋名': 'Shiming', '廣雅': 'Guangya', '方言': 'Fangyan', '玉篇': 'Yupian',
    '廣韻': 'Guangyun', '集韻': 'Jiyun', '康熙字典': 'Kangxi Zidian', '漢語大字典': 'Hanyu Da Zidian',
    '一切經音義': 'Yiqiejing Yinyi', '汗簡': 'Hanjian', '古文四聲韻': 'Guwen Sishengyun',
    '集篆古文韻海': 'Jizhuan Guwen Yunhai',
    '彖傳': 'Tuanzhuan', '象傳': 'Xiangzhuan', '繫辭傳': 'Xici', '繫辭': 'Xici', '說卦': 'Shuogua',
    '序卦': 'Xugua', '雜卦': 'Zagua', '文言': 'Wenyan', '十翼': 'Ten Wings',
    '二三子問': 'Ersanzi wen', '繆和': 'Miao He', '昭力': 'Zhao Li', '易之義': 'Yi zhi yi',
    '春秋左氏傳': 'Zuozhuan', '左氏傳': 'Zuozhuan', '左傳': 'Zuozhuan', '國語': 'Guoyu',
    '詩經': 'Shijing', '毛詩': 'Shijing', '毛傳': 'Mao Zhuan', '尚書': 'Shangshu', '周禮': 'Zhouli',
    '禮記': 'Liji', '儀禮': 'Yili', '史記': 'Shiji', '漢書': 'Hanshu', '後漢書': 'Hou Hanshu',
    '白虎通': 'Baihutong', '淮南子': 'Huainanzi', '莊子': 'Zhuangzi', '論語': 'Lunyu', '孟子': 'Mengzi',
    '荀子': 'Xunzi', '呂氏春秋': 'Lushi Chunqiu', '墨子': 'Mozi', '韓非子': 'Hanfeizi', '管子': 'Guanzi',
    '老子': 'Laozi', '道德經': 'Laozi', '公羊傳': 'Gongyang Zhuan', '穀梁傳': 'Guliang Zhuan',
    '戰國策': 'Zhanguo Ce', '晏子春秋': 'Yanzi Chunqiu', '說苑': 'Shuoyuan', '新序': 'Xinxu',
    '韓詩外傳': 'Hanshi Waizhuan', '春秋繁露': 'Chunqiu Fanlu', '鹽鐵論': 'Yantielun', '論衡': 'Lunheng',
    '法言': 'Fayan', '潛夫論': 'Qianfu Lun', '山海經': 'Shanhaijing', '楚辭': 'Chuci', '孝經': 'Xiaojing',
    '文選': 'Wenxuan',
    '周易正義': 'Zhouyi Zhengyi', '周易集解': 'Zhouyi Jijie', '周易本義': 'Zhouyi Benyi',
    '經典釋文': 'Jingdian Shiwen', '毛詩正義': 'Maoshi Zhengyi', '伊川易傳': 'Yichuan Yizhuan',
    '程傳': 'Yichuan Yizhuan', '歸藏': 'Guicang', '子夏傳': 'Zixia Zhuan', '九家易': 'Jiujia Yi',
}
# the Mawangdui commentaries, written "[[Mawangdui Yizhuan]] (二三子問)" by the older charpage.py
MWD = {'二三子問': 'Ersanzi wen', '繫辭': 'Mawangdui Xici', '衷': 'Yi zhi yi', '易之義': 'Yi zhi yi',
       '要': 'Yao', '繆和': 'Miao He', '昭力': 'Zhao Li'}

HAN = r'⺀-⿿々〇〡-〩〸-〻㐀-䶿一-鿿-豈-﫿\U00020000-\U0003ffff'
PUNCT = r'　-〄〆〈-〠〰-〷〼-〿＀-￯'   # 、。〈〉《》「」【】〔〕 and fullwidth forms
_alt = '|'.join(sorted(map(re.escape, NAMES), key=len, reverse=True))
NAME = re.compile(r'(《?)(' + _alt + r')(》?)')
BAD_PREV = re.compile('[' + HAN + PUNCT + ']')
BAD_NEXT = re.compile('[' + HAN + PUNCT + ']')
# spans never touched: [[links]], ](urls), `code`, <tags>, {quotation @BOOK chapter} (curated.md), Chinese quotations
MASK = re.compile(r'\[\[[^\]]*\]\]|\]\([^)]*\)|`[^`]*`|<[^>]*>|\{[^{}]*@[^{}]*\}|「[^」]*」|『[^』]*』|“[^”]*”')
MWDRE = re.compile(r'\[\[Mawangdui Yizhuan\]\] \((' + '|'.join(map(re.escape, MWD)) + r')\)')

def convert_line(line, self_page=None):
    line = MWDRE.sub(lambda m: f'[[{MWD[m.group(1)]}]]', line)
    # "說文 ([[Shuowen Jiezi]])" / "說文 ([[Shuowen Jiezi]], p.3)": the link was already there
    def redundant(m):
        p = NAMES[m.group(1)]
        if m.group(2) != p: return m.group(0)
        return f'[[{p}]]' if m.group(3) == ')' else f'[[{p}]] ('
    line = re.sub(r'(?<![' + HAN + PUNCT + r'])《?(' + _alt + r')》? \(\[\[([^\]|]+)\]\](\)|, )', redundant, line)
    masked = [(m.start(), m.end()) for m in MASK.finditer(line)]
    out, last = [], 0
    for m in NAME.finditer(line):
        s, e = m.start(), m.end()
        if any(a <= s < b for a, b in masked): continue
        if s < last: continue
        page = NAMES[m.group(2)]
        if page == self_page: continue
        prev = line[s - 1] if s else ''
        nxt = line[e] if e < len(line) else ''
        if prev and BAD_PREV.match(prev): continue
        if m.group(1) and not m.group(3): continue          # 《說文解字注》 seen as 《說文 ...
        colon = False
        if nxt == '：' and m.group(3): colon = True
        elif nxt and BAD_NEXT.match(nxt): continue
        if not m.group(1) and m.group(3): continue          # X》 without 《
        # the head of a commentary bullet, **子夏傳** (via [[Jingdian Shiwen]]): …: a label that research/oldcomm/zh.py reads
        if re.match(r'\s*[*-] \*\*$', line[:s]) and line[e:e + 2] == '**': continue
        # a gloss right after its own link: [[Shuowen Jiezi]] (說文)
        before = line[:s]
        if re.search(r'\[\[' + re.escape(page) + r'\]\]\*{0,2} \($', before): continue
        # a label right before its own link: **二三子問** ([[Ersanzi wen]], col. 3) (the reading is beside it)
        if re.match(r'\*{0,2} \(\[\[(' + re.escape(page) + r'|Mawangdui [^\]]*)\]\]', line[e:]): continue
        out.append(line[last:s]); out.append(f'[[{page}]]' + (': ' if colon else ''))
        last = e + (1 if colon else 0)
    out.append(line[last:])
    return ''.join(out)

def convert(text, self_page=None):
    """a whole page: the front matter is left as it is"""
    lines = text.split('\n')
    i = 0
    if lines and lines[0] == '---':
        i = 1
        while i < len(lines) and lines[i] != '---': i += 1
        i += 1
    return '\n'.join(lines[:i] + [convert_line(l, self_page) for l in lines[i:]])

def self_page_of(path):
    m = re.search(r'content/sources/([^/]+?)(\.[a-z-]+)?\.md$', path)
    return m.group(1) if m else None

if __name__ == '__main__':
    a = sys.argv[1:]
    dry = '--dry' in a or '--list' in a
    lst = '--list' in a
    files = [x for x in a if not x.startswith('--')]
    n = 0
    for f in files:
        t = open(f).read()
        u = convert(t, self_page_of(f))
        if u == t: continue
        n += 1
        if lst:
            for x, y in zip(t.split('\n'), u.split('\n')):
                if x != y: print(f'{f}\n  - {x}\n  + {y}')
        if not dry: open(f, 'w').write(u)
    print(f'{n} file(s) {"would change" if dry else "changed"}', file=sys.stderr)
