#!/usr/bin/env python3
"""make.py: the 歸藏 (Guicang) for each Zhouyi hexagram.

    python3 -I research/guicang/make.py              writes research/guicang/guicang.tsv
    python3 -I research/guicang/make.py --write [--skip FILE]
                                                     also writes the section "No Guicang (歸藏)" /
                                                     "In the Guicang (歸藏)" into content/yijing/context/HexNN+.pt-br.md
                                                     and .en.md (replaced if there, else put before
                                                     "## Comentários antigos" / "## Old commentaries");
                                                     FILE lists context files to leave alone (one path per line)

Sources (2026-12-17):
* Wangjiatai (王家台, Qin slips, tomb 15, 1993): the transcriptions of 王明欽 (simplified characters), as printed
  in Shaughnessy, Unearthing the Changes (2014), ch. 5 (pp.174-183) and Tables 4.1 (pp.167-169) and 5.1 (pp.172-173),
  read on the page images; compared with the transcription on the Wikisource page 歸藏/啟筮篇 (by the user 知北遊,
  research/texts/歸藏/啟筮篇.txt): the differences are in the `doubts` column.
* The transmitted Guicang: the list of names of 李過《西溪易說》 as given by 馬國翰 (research/texts/歸藏/輯校.txt,
  the Wikisource 傳本《歸藏》輯校, from 馬國翰 and 嚴可均), and the quotations with their first source as given by
  Shaughnessy's notes (pp.309-310) and the notes of 馬國翰 / 嚴可均. Not checked in the original books.
"""
import re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UTC = '[[Unearthing the Changes]]'

# source key -> (pt, en); {d} is the detail (chapter, page)
SRC = {
    'BTSC': ('[[Beitang Shuchao]] {d}', '[[Beitang Shuchao]] {d}'),
    'TY': ('[[Taiping Yulan]] {d}', '[[Taiping Yulan]] {d}'),
    'BWZ': ('[[Bowuzhi]] {d}', '[[Bowuzhi]] {d}'),
    'YWLJ': ('[[Yiwen Leiju]] {d}', '[[Yiwen Leiju]] {d}'),
    'YZBD': ('[[Yuzhu Baodian]] {d}', '[[Yuzhu Baodian]] {d}'),
    'SHJ': ('comentário de 郭璞 ao [[Shanhaijing]], {d}', '郭璞\'s commentary on the [[Shanhaijing]], {d}'),
    'MTZ': ('comentário de 郭璞 ao [[Mu Tianzi Zhuan]], {d}', '郭璞\'s commentary on the [[Mu Tianzi Zhuan]], {d}'),
    'ZL': ('subcomentário de 賈公彥 ao [[Zhouli]] (太卜){d}', '賈公彥\'s subcommentary on the [[Zhouli]] (太卜){d}'),
    'EY': ('subcomentário de 邢昺 ao [[Erya]] (釋獸), que o dá ao 齊母經; o comentário de 郭璞 cita só 兩壺兩羭',
           '邢昺\'s subcommentary on the [[Erya]] (釋獸), which gives it to the 齊母經; 郭璞\'s commentary quotes only 兩壺兩羭'),
    'HHS': ('o 靈憲 de 張衡, citado no comentário ao [[Hou Hanshu]] (天文志上); 嚴可均: "deve ser texto do Guicang"',
            '張衡\'s 靈憲, quoted in the commentary on the [[Hou Hanshu]] (天文志上); 嚴可均: "it must be a text of the Guicang"'),
}

# Each entry: n, received name, wj name ('' = none), wj items [(text, strip, UtC page)], wj note (pt, en) or None,
# ma = name in the 西溪易說 list ('' = not in it), ma note (pt, en) or None,
# tr items [(text, source key, detail)], doubts [(pt, en)], tsv-only notes
H = []
def h(n, re_, wj, wjitems=(), wjnote=None, ma='', manote=None, tr=(), doubts=(), notes=''):
    H.append(dict(n=n, re=re_, wj=wj, wjitems=list(wjitems), wjnote=wjnote, ma=ma, manote=manote,
                  tr=list(tr), doubts=list(doubts), notes=notes))

h(1, '乾', '天目', [('天目朝＝不利为草木賛＝偁下□…', '181', '174-175')],
  ma='', manote=('馬國翰 põe 乾 no começo, pelo 初經', '馬國翰 puts 乾 at its head, from the 初經'),
  tr=[('乾者積石風穴之琴亭之者弗亭終身不瘳', 'BTSC', '158')],
  notes='Wikisource (知北遊): 赞＝ for 賛＝; notes the 乾 hexagram picture at the head of the slip. 啟筮篇 page has 乾者積石風穴之翏翏.')
h(2, '坤', '寡', [('寡曰不仁昔者夏后启是以登天啻弗良而投之渊寅共工以□江□', '501', '174')],
  ma='', manote=('馬國翰 põe no começo, pelo 初經, [[unk-char-kun]], uma forma antiga de 坤: ver [[Guicang]]', '馬國翰 puts at its head, from the 初經, [[unk-char-kun]], an old form of 坤: see [[Guicang]]'),
  tr=[('帝堯降二女為舜妃', 'ZL', ', que o atribui ao 坤開筮 (= 坤 do 啟筮)|, which gives it to the 坤開筮 (= 坤 of the 啟筮)')],
  doubts=[('O primeiro caractere da tira 501 é uma forma rara: ler 寡 é proposta de 蔡運章, "de modo algum certa" para Shaughnessy (p.306, n.74).',
           'The first character of slip 501 is a rare form: reading it 寡 is 蔡運章\'s proposal, "by no means certain" for Shaughnessy (p.306, n.74).')],
  notes='Wikisource: 寡曰：不仁者夏后启是以登天啻弗良而投之渊寅共工队□江□ (no 昔, 队 for 以).')
h(3, '屯', '肫', [('□肫曰昔者效龙卜为上天而支…', '323', '175')], ma='屯',
  notes='李過 says the 屯膏 of the Zhouyi comes from the Guicang.')
h(4, '蒙', '', [('[蒙]曰昔者□□卜□…', '', '175')],
  wjnote=('o nome se perdeu; Shaughnessy o restitui pela figura do hexagrama', 'the name is lost; Shaughnessy restores it from the hexagram figure'),
  ma='蒙')
h(5, '需', '', ma='溽',
  notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17). Li Xueqin 2006 p.291 lists 溽 = 需 among the sound loans, but "in the transmitted collection" (辑本所见), not on the slips (checked on the page image, 2026-12-17).')
h(6, '訟', '讼', [('讼曰昔者□□卜讼启□□□…', '', '175')], ma='訟')
h(7, '師', '师', [('师曰昔者穆天子卜出师而支占□□□/(439)/龙降于天而□//远飞而中天苍/', '439', '175')], ma='師',
  tr=[('昔穆王天子筮出于西征不吉曰龍降于天而道里修遠飛而中天蒼蒼其羽', 'TY', '85'),
      ('昔穆王子筮卦于禺强', 'JDSW', '')],
  notes='Table 5.1 and our Hex07 page give the Wangjiatai name as 帀; ch.5 prints 师. 李過: 帥師 comes from the Guicang.')
h(8, '比', '比', [('比曰比之荣＝比之苍＝生子二人或司阴司阳不□姓□…', '216', '175'),
                  ('比曰比之筞＝比之苍＝生子二人或司阴司阳…', '563', '175')], ma='比',
  notes='Wikisource: 比之芣＝ (216). Two copies of the same text.')
h(9, '小畜', '少督', [('少督曰昔者□小子卜亓邦尚毋有吝而支…', '206', '176')], ma='小毒畜')
h(10, '履', '履', [('履曰昔者羿射陼比莊石上羿果射之曰履□…', '461', '176'),
                   ('□曰昔者羿卜毕十日羿果毕之思十日并出以…', '470', '176')], ma='履',
  tr=[('昔者羿善射彃十日果畢之', 'SHJ', '海外東經'), ('借者起射羿而賊其家久有其奴', 'YZBD', '1')],
  doubts=[('A tira 470 (sem nome) e a citação do [[Yuzhu Baodian]] estão aqui só pela semelhança com a tira 461 (Shaughnessy, notas 8 e 10).',
           'Slip 470 (no name) and the quotation of the [[Yuzhu Baodian]] are placed here only by their likeness to slip 461 (Shaughnessy, notes 8 and 10).')])
h(11, '泰', '柰', [('柰曰昔者𢎼龙卜□□而支占囷＝京＝占之曰不吉柰之□…', '2', '176')], ma='泰',
  doubts=[('A transcrição do [[Wikisource]] tem 考 no lugar de 𢎼, 不吉不柰之 e o número 11 para a tira.',
           'The [[Wikisource]] transcription has 考 for 𢎼, 不吉不柰之, and the number 11 for the slip.')])
h(12, '否', '㫘', [('㫘曰昔者□□□…', '', '176')], ma='否', notes='Wikisource: 否曰.')
h(13, '同人', '同人', [('同人曰昔者黄啻与炎啻战/(182)/□＝咸＝占之曰果哉而有吝□…', '182, 189', '176')], ma='同人',
  tr=[('昔黃神與炎神爭鬥涿鹿之野將戰筮于巫咸巫咸曰果哉而有咎', 'TY', '79')],
  notes='Wikisource: 同人曰黄啻与炎啻战 (no 昔者).')
h(14, '大有', '右', [('右曰昔者平公卜亓邦尚毋[有]咎而支占神＝老＝占曰吉有子亓□间𪤗四旁敬□风雷不…', '302', '176-177')], ma='大有',
  doubts=[('A transcrição do [[Wikisource]] tem 古 no lugar de 吉 e 漻 no lugar de 𪤗.', 'The [[Wikisource]] transcription has 古 for 吉 and 漻 for 𪤗.')])
h(15, '謙', '陵', [('陵曰昔者赤乌卜浴水通而见神为木出焉是啻…', '503', '180')], ma='兼',
  manote=('que 兼 seja 謙 é leitura de 黃宗炎, citado por 馬國翰', 'that 兼 is 謙 is 黃宗炎\'s reading, quoted by 馬國翰'),
  notes='Wikisource: 裕水; notes the 謙 picture at the head of the slip.')
h(16, '豫', '介', [('介曰北＝黄鸟杂彼秀虚有梺者□□有□□人民…', '207', '180')], ma='分',
  manote=('que 分 seja 豫 é leitura de 朱彝尊 (黃宗炎 pensava em 睽), citados por 馬國翰', 'that 分 is 豫 is 朱彝尊\'s reading (黃宗炎 thought of 睽), quoted by 馬國翰'),
  notes='Wikisource: 樷 for 梺; notes the 豫 picture.')
h(17, '隨', '', [('□曰昔者北敢夫＝逆女过而支占□…', '404', '182')],
  wjnote=('o nome se perdeu; Shaughnessy põe esta tira com a figura de 隨', 'the name is lost; Shaughnessy places this slip with the figure of 隨'),
  ma='',
  doubts=[('Nenhum nome da lista transmitida é claramente 隨: 朱彝尊 propõe 馬徒 (ou 馬徙, como em Shaughnessy p.173); a Tabela 4.1 de Shaughnessy (p.167) põe aqui 規, que 馬國翰 achava ser 夬.',
           'No name of the transmitted list is clearly 隨: 朱彝尊 proposes 馬徒 (or 馬徙, as in Shaughnessy p.173); Shaughnessy\'s Table 4.1 (p.167) puts 規 here, which 馬國翰 thought was 夬.')],
  notes='Wikisource lists slip 404 with no picture note.')
h(18, '蠱', '夜, 亦', [('亦曰昔者北□…', '343', '182'), ('夜曰昔者北□[敢]夫＝卜逆女…', '', '182')], ma='夜',
  doubts=[('Na lista transmitida, 夜 é 蠱 para Shaughnessy (p.173), mas 黃宗炎 lia 蜀 como 蠱 e 馬國翰 achava que 夜 era 姤.',
           'In the transmitted list, 夜 is 蠱 for Shaughnessy (p.173), but 黃宗炎 read 蜀 as 蠱 and 馬國翰 thought 夜 was 姤.')],
  notes='Wikisource notes the 蠱 picture on slip 343.')
h(19, '臨', '临 (臨)', [('临曰…', '', '178')], ma='林禍')
h(20, '觀', '灌', [('灌曰昔者夏后启卜⿰酉昜…', '', '178')], ma='觀',
  tr=[('昔夏后啟筮饗神于大陵而上鈞台枚占皋陶曰不吉', 'BTSC', '82')],
  doubts=[('Não é certo que esta citação seja do 灌 de Wangjiatai (Shaughnessy, n.14). ⿰酉昜 descreve um caractere que o Unicode não tem.',
           'It is not certain that this quotation belongs to the 灌 of Wangjiatai (Shaughnessy, n.14). ⿰酉昜 describes a character that Unicode lacks.')])
h(21, '噬嗑', '筮', [('筮曰筮□之□筮盍之□□…', '537', '182')], ma='',
  manote=None, doubts=[('O nome falta na lista transmitida; Shaughnessy o acrescenta pela tira de Wangjiatai (p.171).',
                        'The name is missing from the transmitted list; Shaughnessy adds it from the Wangjiatai slip (p.171).')])
h(22, '賁', '', [('[贲]曰昔…', '', '183')],
  wjnote=('o nome se perdeu; Shaughnessy o restitui pela figura do hexagrama', 'the name is lost; Shaughnessy restores it from the hexagram figure'),
  ma='岑[[𩃟-ma]]',
  doubts=[('岑𩃟 é 賁 para 黃宗炎 (e na Tabela 4.1 de Shaughnessy, p.168), mas 既濟 para 朱彝尊 (e na Tabela 5.1, p.173).',
           '岑𩃟 is 賁 for 黃宗炎 (and in Shaughnessy\'s Table 4.1, p.168), but 既濟 for 朱彝尊 (and in Table 5.1, p.173).')])
h(23, '剝', '', ma='僕', tr=[('剝良人得其玉小人得其粟', 'TY', '840')],
  notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17). Li Xueqin 2006 p.291 lists 仆 (simplified 僕) = 剝 among the sound loans, but "in the transmitted collection" (辑本所见), not on the slips (checked on the page image, 2026-12-17). Also 秘府略 (Japan) 粟: 剝：良人得其粟。其玉亦瘕，其粟亦沙 (Wikisource 輯校).')
h(24, '復', '复', [('复曰昔者陼王卜复白雉□…', '', '178')], ma='復')
h(25, '无妄', '毋亡', [('毋亡出入汤＝室安处而⿱予土安藏毋亡…', '471', '178')], ma='毋亡',
  doubts=[('⿱予土 descreve um caractere que o Unicode não tem (o [[Wikisource]] o descreve igual).', '⿱予土 describes a character that Unicode lacks (the [[Wikisource]] describes it the same way).')])
h(26, '大畜', '', ma='大毒畜', notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17).')
h(27, '頤', '亦', [('亦曰昔…', '', '177')], ma='頤')
h(28, '大過', '大过', [('大过曰昔者日月卜望□…', '', '177')], ma='大過')
h(29, '坎', '劳', [('劳曰昔者蚩尤卜铸五兵而支占赤□…', '536', '180')], ma='犖')
h(30, '離', '丽', [('丽曰昔者上…', '', '180')], ma='離')
h(31, '咸', '咸', [('[咸]曰…', '', '179'), ('□咸曰…', '', '179')], ma='欽',
  manote=('que 欽 seja 咸 é leitura de 朱彝尊 (黃宗炎 pensava em 旅), citados por 馬國翰', 'that 欽 is 咸 is 朱彝尊\'s reading (黃宗炎 thought of 旅), quoted by 馬國翰'))
h(32, '恆', '恒我', [('□恒我曰昔者女过卜作为缄而…', '476', '179')], ma='恒',
  tr=[('昔者女媧筮張雲幕而枚占神明占之曰吉昭昭九州日月代極平均土地和合萬國', 'BTSC', '132')])
h(33, '遯', '逯', [('逯曰逯𦬹以入为羽不高不下即利初事有利□…', '463', '182')], ma='[[𨔵-ma]]')
h(34, '大壯', '大□, 壮', [('大□曰昔者/(408)/隆卜将云雨而支占囷＝京＝占之曰吉大山之云…', '408, 196', '183'),
                         ('壮曰昔者丰隆…', '320', '183')], ma='',
  manote=('o nome falta na lista do [[Xixi Yishuo]]; o [[Wikisource]] o acrescenta no fim', 'the name is missing from the [[Xixi Yishuo]] list; the [[Wikisource]] adds it at the end'),
  tr=[('豐隆筮御雲得大莊卦遂為雲師', 'MTZ', '2'), ('昔者豐隆筮將雲氣而吉核之也', 'BTSC', '150')])
h(35, '晉', '[[unk-char-jin-2]]', [('[[unk-char-jin-2]]曰昔者//卜⿰酉昜帝[[unk-char-jin-2]]之虚作为□…', '', '181'),
                              ('[[unk-char-jin-2]]曰昔者夏后启卜⿰酉昜帝[[unk-char-jin-2]]…', '336', '181')], ma='晉',
  tr=[('昔者夏后啓筮享神于晉之墟作為璿臺於水之陽', 'YWLJ', '62')])
h(36, '明夷', '明夷', [('明夷曰昔者夏后启卜乘飞龙以登于天而支占□□…', '', '181')], ma='明夷',
  tr=[('明夷曰昔夏后莖乘飛龍而登于天而牧占四華陶陶曰吉', 'BWZ', '9'), ('夏后啓筮御飛龍登于天吉', 'SHJ', '海外西經, que o atribui ao 鄭母經|海外西經, which gives it to the 鄭母經')],
  doubts=[('O [[Bowuzhi]] escreve 莖 por 筮 e 牧 por 枚, e 四華陶陶 por 皋陶 (Shaughnessy p.174 e 181). A mesma viagem de 啟 está também no comentário de 郭璞 ao [[Mu Tianzi Zhuan]] (5) e no [[Taiping Yulan]] (82, atribuída ali ao [[Shiji]]).',
           'The [[Bowuzhi]] writes 莖 for 筮, 牧 for 枚, and 四華陶陶 for 皋陶 (Shaughnessy pp.174 and 181). The same journey of 啟 is also in 郭璞\'s commentary on the [[Mu Tianzi Zhuan]] (5) and in the [[Taiping Yulan]] (82, attributed there to the [[Shiji]]).')],
  notes='李過: 垂其翼 comes from the Guicang (輯校 lists 明，垂其翼). Wikisource: 卜成乘飞龙. Our Hex36 ma is 明𡰥. Wangjiatai name 明夷: unnumbered slip, Shaughnessy pp.142-143 (n.9) and p.181; the Wikisource transcription has it too. Li Xueqin 2006 p.291: 明𡰥 (𡰥 = old form of 夷) is the name in the transmitted collection, not on the slips. Added to Hex36 wj 2026-12-17.')
h(37, '家人', '散', [('散曰昔者//□卜□散实而支占大＝…', '', '179'), ('/□曰昔者禹卜食散实而支占大明占之曰不吉散其…', '333', '179')], ma='散家人')
h(38, '睽', '䂂', [('䂂曰昔者殷王贞卜亓□尚毋有咎…', '', '178')], ma='瞿',
  tr=[('瞿有瞿有魚瓜宵梁為酒尊于兩壺兩羭飲之二日後穌士有澤我取其魚', 'EY', '')],
  manote=('que 瞿 seja 睽 é leitura de 朱彝尊, citado por 馬國翰', 'that 瞿 is 睽 is 朱彝尊\'s reading, quoted by 馬國翰'),
  notes='Wikisource 啟筮篇 text: 瞿有瞿有䱄宵梁為酒尊于兩壺兩羭飲之三日然後穌士有澤我取其魚.')
h(39, '蹇', '', [('[蹇]□□…', '', '179')],
  wjnote=('só a figura do hexagrama (Shaughnessy, n.19)', 'only the hexagram figure (Shaughnessy, n.19)'), ma='蹇')
h(40, '解', '', ma='荔', notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17). Our Hex40 page writes 茘.')
h(41, '損', '损', [('损曰…', '', '179')], ma='員')
h(42, '益', '', ma='諴',
  manote=('que 諴 seja 益 é leitura de 朱彝尊 (黃宗炎: 咸), citados por 馬國翰; Shaughnessy marca a dúvida', 'that 諴 is 益 is 朱彝尊\'s reading (黃宗炎: 咸), quoted by 馬國翰; Shaughnessy marks it as doubtful'),
  notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17).')
h(43, '夬', '罽', [('罽曰昔者赤乌止木之遽初鸣曰鹊后鸣曰乌有夫取妻存归亓家…', '212', '180')], ma='',
  doubts=[('Nenhum nome da lista transmitida é claramente 夬; 馬國翰 pensava em 規.', 'No name of the transmitted list is clearly 夬; 馬國翰 thought of 規.')])
h(44, '姤', '', [('□曰昔者…', '5', '180')],
  wjnote=('o nome se perdeu', 'the name is lost'), ma='',
  doubts=[('A transcrição do [[Wikisource]] diz que a tira 5 tem a figura de 姤; Shaughnessy (p.180) a põe com 兌. Nenhum nome da lista transmitida é claramente 姤; 馬國翰 pensava em 夜.',
           'The [[Wikisource]] transcription says that slip 5 has the figure of 姤; Shaughnessy (p.180) places it with 兌. No name of the transmitted list is clearly 姤; 馬國翰 thought of 夜.')])
h(45, '萃', '卒', [('[卒]曰昔者□卜出云而支占□…', '', '178'), ('□卒曰昔者屳卜出云而支占囷＝京＝占之曰不吉卒…', '305', '178')], ma='萃')
h(46, '升', '升', [], wjnote=('sem texto publicado; o nome está nas Tabelas 4.1 e 5.1 de [[Unearthing the Changes]] (pp.169, 172)', 'no published text; the name is in Tables 4.1 and 5.1 of [[Unearthing the Changes]] (pp.169, 172)'), ma='稱')
h(47, '困', '囷', [('囷曰昔者夏后启卜亓邦尚毋有吝而支占…', '208', '177')], ma='困')
h(48, '井', '井', [('□井曰昔者夏后启贞卜…', '319', '177')], ma='井')
h(49, '革', '', ma='革', notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17).')
h(50, '鼎', '鼒', [('鼒曰昔者宋君卜封□而支占巫＝苍＝占之曰吉…', '214', '177')], ma='鼎',
  tr=[('鼎有黃耳利得鱣鯉', 'YWLJ', '99')],
  doubts=[('A tira continua com duas frases de 鼒之 e dois caracteres raros, lidos de modo diferente por Shaughnessy e pelo [[Wikisource]] (芲, 焠), e termina 初有吝后果述, com a marca de fim.',
           'The slip goes on with two phrases of 鼒之 and two rare characters, read differently by Shaughnessy and by the [[Wikisource]] (芲, 焠), and ends 初有吝后果述, with the end mark.')],
  notes='Our Hex50 page had wj: 鼑 (corrected to 鼒, 2026-12-17: Shaughnessy text and tables, the Wikisource transcription and Li Xueqin 2006 all have 鼒).')
h(51, '震', '', ma='釐', notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17).')
h(52, '艮', '', ma='佷', manote=('狠 no 初經, segundo 李過 e 黃宗炎', '狠 in the 初經, according to 李過 and 黃宗炎'), notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17). Li Xueqin 2006 p.291 lists 狠 = 艮 among the sound loans, but "in the transmitted collection" (辑本所见), not on the slips (checked on the page image, 2026-12-17). Our Hex52 page has ma: 狠.')
h(53, '漸', '渐', [('渐曰昔者殷王贞卜亓邦尚毋有咎而支占巫咸＝占之曰不吉不渐于…', '335', '181')], ma='漸',
  manote=('李過 diz que o 取女 do Zhouyi vem do Guicang', '李過 says that the 取女 of the Zhouyi comes from the Guicang'))
h(54, '歸妹', '归妹', [('□归妹曰昔者恒我窃毋死之[药]/(307)……奔月而支占□□□…', '307, 201', '180')], ma='歸妹',
  manote=('李過 diz que o 承筐 do Zhouyi vem do Guicang', '李過 says that the 承筐 of the Zhouyi comes from the Guicang'),
  tr=[('羿請不死之藥于西王母姮娥竊之以奔月將往枚筮之于有黃有黃占之曰吉翩翩歸妹獨將西行逢天晦芒毋驚毋恐後且大昌恒娥遂托身于月是為蟾蠩', 'HHS', '')])
h(55, '豐', '丰', [('丰曰昔者上帝卜处□□而支占大＝明＝占之曰不吉□臣體＝牝□雉＝…', '304', '177')], ma='豐')
h(56, '旅', '旅', [], wjnote=('sem texto publicado; o nome está nas Tabelas 4.1 e 5.1 de [[Unearthing the Changes]] (pp.169, 172)', 'no published text; the name is in Tables 4.1 and 5.1 of [[Unearthing the Changes]] (pp.169, 172)'), ma='旅')
h(57, '巽', '', ma='巽', notes='No Wangjiatai name published: none in Shaughnessy (text, Tables 4.1 and 5.1), in the Wikisource transcription or in Li Xueqin 2006 (checked 2026-12-17).')
h(58, '兌', '兑', [('□兑曰兑＝黄衣以生金日月并出兽□…', '334', '180')], ma='兌',
  doubts=[('Shaughnessy põe aqui também a tira 5 (「□曰昔者…」), que o [[Wikisource]] dá ao 姤.', 'Shaughnessy also places slip 5 here (「□曰昔者…」), which the [[Wikisource]] gives to 姤.')])
h(59, '渙', '涣', [('涣曰昔者高…', '328', '179')], ma='奐')
h(60, '節', '节', [('节曰昔者武王卜伐殷而支占老＝耆＝占曰吉□…', '194', '179')], ma='節',
  tr=[('武王伐殷而牧占蓍老蓍老曰吉', 'BWZ', '9'), ('節卦云殷王其國常毋若谷', 'ZL', '')],
  doubts=[('A citação do [[Bowuzhi]] não diz o nome do hexagrama: está aqui pela tira 194.', 'The quotation of the [[Bowuzhi]] does not give the hexagram name: it is placed here because of slip 194.')])
h(61, '中孚', '中[[unk-char-bao]]', [('中[[unk-char-bao]]曰啻□卜…', '317', '183')], ma='')
h(62, '小過', '大过', [('大过曰昔者□小臣卜逃唐而支占中＝虺＝占之曰不吉过亓门言者□…', '523', '177')], ma='小過',
  wjnote=('mas a tira tem a figura de 小過; para Shaughnessy (n.13), 大过 é erro de cópia', 'but the slip has the figure of 小過; for Shaughnessy (n.13), 大过 is a copying mistake'),
  notes='Wikisource also has slip 523 as 大过 (no picture note). Shaughnessy Table 5.1 (p.173): 大過 (?) under 小過. Added to Hex62 wj (大過, with source note slip 523) 2026-12-17.')
h(63, '既濟', '䖭', [('䖭曰昔者殷王贞卜亓邦尚毋有咎而支占巫咸＝占之曰不吉䖭亓席投之⿰亦谷䖭在北为牝□…', '213', '182')], ma='')
h(64, '未濟', '', [('[未济]□□□□□支卜□□□…', '', '182')], ma='未濟',
  notes='The name is lost: Shaughnessy restores [未济] from the hexagram figure; the Wikisource transcription notes the 未濟 figure and gives no name. Hex64 page: no wj.')

SRC['JDSW'] = ('[[Jingdian Shiwen]] (sobre o [[Zhuangzi]], 大宗師)', '[[Jingdian Shiwen]] (on the [[Zhuangzi]], 大宗師)')


def src(key, d, lang):
    i = 0 if lang == 'pt' else 1
    if '|' in d:
        d = d.split('|')[i]
    return SRC[key][i].replace('{d}', d)


def pages(items):
    ps = list(dict.fromkeys(it[2] for it in items))
    return ('pp.' if len(ps) > 1 or '-' in ps[0] else 'p.') + ', '.join(ps)


def section(e, lang):
    pt = lang == 'pt'
    L = ['## No Guicang (歸藏)' if pt else '## In the Guicang (歸藏)']
    # Wangjiatai
    head = '* **[[Wangjiatai]]:** '
    if e['wj'] or e['wjitems']:
        parts = []
        if e['wj']:
            parts.append(('o nome é ' if pt else 'the name is ') + e['wj'])
        if e['wjnote']:
            parts.append(e['wjnote'][0 if pt else 1])
        s = head + '; '.join(parts) + '.'
        items = e['wjitems']
        if items:
            s += (' Transcrição publicada, em caracteres simplificados ([[Unearthing the Changes]] %s):'
                  if pt else ' Published transcription, in simplified characters ([[Unearthing the Changes]] %s):') % pages(items)
            L.append(s)
            for text, strip, page in items:
                many = ',' in strip
                lab = (((('tiras ' if many else 'tira ') if pt else ('slips ' if many else 'slip ')) +
                        strip.replace(', ', ' e ' if pt else ' and ') + ': ') if strip else
                       ('tira sem número: ' if pt else 'unnumbered slip: '))
                L.append('    * ' + lab + '「' + text + '」')
        else:
            L.append(s)
    else:
        L.append(head + ('nenhuma tira deste hexagrama nas transcrições publicadas.' if pt else
                         'no slip of this hexagram in the published transcriptions.'))
    # transmitted
    s = '* **[[Guicang]] ' + ('transmitido:** ' if pt else '(transmitted):** ')
    if e['ma']:
        s += ('o nome é %s na lista do [[Xixi Yishuo]] (李過, dinastia Song), seguida por 馬國翰' if pt else
              'the name is %s in the list of the [[Xixi Yishuo]] (李過, Song dynasty), followed by 馬國翰') % e['ma']
    else:
        s += ('o nome não está na lista do [[Xixi Yishuo]] (李過, dinastia Song)' if pt else
              'the name is not in the list of the [[Xixi Yishuo]] (李過, Song dynasty)')
    if e['manote']:
        s += (' (' + e['manote'][0 if pt else 1] + ')') if e['ma'] else ('; ' + e['manote'][0 if pt else 1])
    s += '.'
    if e['tr']:
        s += (' Citações:' if pt else ' Quotations:') if len(e['tr']) > 1 else (' Citação:' if pt else ' Quotation:')
        L.append(s)
        for text, key, d in e['tr']:
            L.append('    * 「' + text + '」 (' + src(key, d, lang) + ')')
    else:
        L.append(s)
    for d in e['doubts']:
        L.append(('* **Dúvida:** ' if pt else '* **Doubt:** ') + d[0 if pt else 1])
    return utc('\n'.join(L) + '\n')


def utc(s):
    # Shaughnessy is the book [[Unearthing the Changes]]: link it once if the section does not already
    if '[[Unearthing the Changes]]' not in s:
        s = s.replace('Shaughnessy', 'Shaughnessy ([[Unearthing the Changes]])', 1)
    return s


def tsv():
    cols = ['hex', 'received', 'wj_name', 'wj_text', 'wj_slip', 'utc_page', 'xixi_name', 'xixi_note',
            'transmitted_text', 'transmitted_source', 'doubts', 'notes']
    rows = ['\t'.join(cols)]
    for e in H:
        wjt = ' ¦ '.join(t for t, _, _ in e['wjitems'])
        wjs = ' ¦ '.join(s or '-' for _, s, _ in e['wjitems'])
        wjp = ' ¦ '.join(p for _, _, p in e['wjitems'])
        wjname = e['wj'] + ((' (' + e['wjnote'][1] + ')') if e['wjnote'] else '')
        trt = ' ¦ '.join(t for t, _, _ in e['tr'])
        trs = ' ¦ '.join(re.sub(r'\[\[|\]\]', '', src(k, d, 'en')) for _, k, d in e['tr'])
        dbt = ' ¦ '.join(d[1] for d in e['doubts'])
        rows.append('\t'.join(['%02d' % e['n'], e['re'], wjname, wjt, wjs, wjp, e['ma'],
                               e['manote'][1] if e['manote'] else '', trt, trs, dbt, e['notes']]).replace('[[', '').replace(']]', ''))
    with open(os.path.join(ROOT, 'research/guicang/guicang.tsv'), 'w') as f:
        f.write('\n'.join(rows) + '\n')


def insert(path, sec, before):
    with open(path) as f:
        t = f.read()
    title = sec.split('\n', 1)[0]
    m = re.search(r'^' + re.escape(title) + r'\n.*?(?=^## |\Z)', t, re.S | re.M)
    if m:
        t = t[:m.start()] + sec + ('\n' if m.end() < len(t) else '') + t[m.end():]
    else:
        m = re.search(r'^' + re.escape(before) + r'\s*$', t, re.M)
        if m:
            t = t[:m.start()] + sec + '\n' + t[m.start():]
        else:
            t = t.rstrip('\n') + '\n\n' + sec
    with open(path, 'w') as f:
        f.write(t)


if __name__ == '__main__':
    tsv()
    if '--write' in sys.argv:
        skip = set()
        if '--skip' in sys.argv:
            with open(sys.argv[sys.argv.index('--skip') + 1]) as f:
                skip = {os.path.basename(l.strip()) for l in f if l.strip()}
        held = {re.match(r'(Hex\d\d)\+', s).group(1) for s in skip if re.match(r'Hex\d\d\+\.', s)}
        done, skipped = [], []
        for e in H:
            name = 'Hex%02d' % e['n']
            if name in held:        # one language held: leave both, so they stay the same
                skipped.append(name); continue
            for lang, ext, before in (('pt', 'pt-br', '## Comentários antigos'), ('en', 'en', '## Old commentaries')):
                p = os.path.join(ROOT, 'content/yijing/context/%s+.%s.md' % (name, ext))
                if os.path.exists(p):
                    insert(p, section(e, lang), before)
            done.append(name)
        print('written:', len(done), ' skipped (held):', ' '.join(skipped))
