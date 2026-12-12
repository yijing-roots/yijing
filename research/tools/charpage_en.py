"""English for the blocks that charpage.py fills in (@FORMS@, @ZHOUYI@, @TEXTS@).

charpage.py writes those blocks in Portuguese; for an English page (template research/charmanual/C.en.md,
page content/chinese/C.en.md) every block line goes through to_en(). The table below covers the fixed
phrases of charpage.py and ancientuses.py (periods, sites, headings, counts); a new Portuguese phrase there
needs its English here. leftover(line) lists the Portuguese words still in a line, so that charpage.py can warn.
"""
import re

ORD = {'I': '1st', 'II': '2nd', 'III': '3rd', 'IV': '4th', 'V': '5th', 'VI': '6th', 'VII': '7th', 'VIII': '8th',
       'IX': '9th', 'X': '10th', 'XI': '11th', 'XII': '12th'}

def _cent(m):
    a, b, era = m.group(1), m.group(2), m.group(3)
    return (f'{ORD[a]}-{ORD[b]}' if b else ORD[a]) + ' c.' + (f' {era}' if era else '')

# (pattern, replacement), applied in order: the longer phrases first
RULES = [
    # headings and sentences of the blocks
    (r'Formas com referência no \[\[CUHK Lexis\]\]: ', 'Forms with a reference in the [[CUHK Lexis]]: '),
    (r'Não aparece no texto recebido\.', 'Does not appear in the received text.'),
    (r'(\d+) vez(?:es)? no texto recebido, em (\d+) trechos?\.',
     lambda m: f'{m.group(1)} time{"s" if m.group(1) != "1" else ""} in the received text, in {m.group(2)} passage{"s" if m.group(2) != "1" else ""}.'),
    (r'Expressões mais frequentes: ', 'Most frequent expressions: '),
    (r'Variantes registradas pelo \[\[Wang Huaping 2020\]\] em textos que não transcrevemos por inteiro \(edições antigas, comentários e citações; veja a seção "Variantes" de cada linha\):',
     'Variants recorded by [[Wang Huaping 2020]] in texts we have not transcribed in full (old editions, commentaries and quotations; see the "Variants" section of each line):'),
    (r'aparece como variante \(em vez do texto recebido\), segundo o \[\[Wang Huaping 2020\]\]:',
     'appears as a variant (instead of the received text), according to [[Wang Huaping 2020]]:'),
    (r'Quantas vezes aparece nos textos antigos que temos \(edições do Wikisource\): ',
     'How many times it appears in the old texts we have (Wikisource editions): '),
    (r'\bcitação\b', 'quotation'),
    # the form bullets
    (r'Tiras de bambu e seda de Chu', 'Chu bamboo and silk slips'), (r'Tiras de bambu de Qin', 'Qin bamboo slips'),
    (r'Tiras de bambu de Han', 'Han bamboo slips'), (r'tiras de bambu de Chu', 'Chu bamboo slips'),
    (r'tiras de bambu de Qin', 'Qin bamboo slips'), (r'tiras de bambu de Han', 'Han bamboo slips'),
    (r'Ossos oraculares', 'Oracle bones'), (r'ossos oraculares', 'oracle bones'),
    (r'Formas transmitidas', 'Transmitted forms'), (r'forma transmitida', 'transmitted form'),
    (r'dicionários e inscrições posteriores', 'later dictionaries and inscriptions'),
    (r'tiras de (Chu|Qin|Han)', r'\1 slips'),
    (r'\(forma de ', '(form of '),
    (r'\bforma de ', 'form of '),
    (r'\bdinastia (Song|Tang|Han|Ming|Qing|Yuan|Jin|Sui|Zhou|Shang)\b', r'\1 dynasty'),
    (r'\bHan do Leste\b', 'Eastern Han'), (r'\bHan do Oeste\b', 'Western Han'),
    (r'todas as (\d+) formas', r'all \1 forms'), (r'(\d+) de (\d+) formas', r'\1 of \2 forms'),
    (r'(\d+) formas? do \[\[', lambda m: f'{m.group(1)} form{"s" if m.group(1) != "1" else ""} from the [['),
    (r'\b1 forma\b', '1 form'), (r' do \[\[(Xiaoxuetang|Zi Tools)\]\]', r' from the [[\1]]'),
    # periods and dates
    (r'Zhou do Oeste, período (inicial|médio|final)', lambda m: {'inicial': 'early', 'médio': 'middle', 'final': 'late'}[m.group(1)] + ' Western Zhou'),
    (r'Primaveras e Outonos, período (inicial|médio|final)', lambda m: {'inicial': 'early', 'médio': 'middle', 'final': 'late'}[m.group(1)] + ' Spring and Autumn'),
    (r'Reinos Combatentes, período (inicial|médio|final)', lambda m: {'inicial': 'early', 'médio': 'middle', 'final': 'late'}[m.group(1)] + ' Warring States'),
    (r'(Zhou do Oeste|Primaveras e Outonos|Reinos Combatentes) (inicial|médio|final)',
     lambda m: {'inicial': 'early', 'médio': 'middle', 'final': 'late'}[m.group(2)] + ' ' + m.group(1)),
    (r'Zhou do Oeste', 'Western Zhou'), (r'Zhou do Leste', 'Eastern Zhou'), (r'Primaveras e Outonos', 'Spring and Autumn'),
    (r'Reinos Combatentes', 'Warring States'), (r'depois dos Han', 'after the Han'), (r'Shang e Zhou', 'Shang and Zhou'),
    (r'early (Western Zhou|Spring and Autumn|Warring States)', r'early \1'),
    (r'reinados de (\S+) e (\S+)', r'reigns of \1 and \2'), (r'reinado de ', 'reign of '),
    (r'entre os grupos (\S+) e (\S+)', r'between the \1 and \2 groups'), (r'inscrições de ', 'inscriptions of '),
    (r'grupo (\S+?)([,)]|$)', r'\1 group\2'),
    (r'túmulo do séc\.', 'tomb of the séc.'), (r'túmulo de ', 'tomb of '),
    (r'séc\. ([IVX]+)(?:-([IVX]+))?(?: (AEC|EC))?', _cent),
    (r'antes de (\d)', r'before \1'), (r'em diante', 'onwards'),
    (r'\bAEC\b', 'BCE'), (r'(?<![A-Z])EC\b', 'CE'),
]
RULES = [(re.compile(p), r) for p, r in RULES]

def to_en(line):
    for p, r in RULES: line = p.sub(r, line)
    return line

PT = re.compile(r'\b(não|são|também|vez|vezes|formas?|túmulo|séc|grupo|reinados?|entre|segundo|aparece|texto|recebido|trechos?|'
                r'tiras?|ossos|dicionários|inscrições|período|antes|depois|em|de|do|da|dos|das|no|na|com|uma?|é)\b')
def leftover(line):
    t = re.sub(r'\[\[[^\]]*\]\]|\([^()]*\.png\)|!\[[^\]]*\]', '', line)   # links and images are not text
    return PT.findall(t)
