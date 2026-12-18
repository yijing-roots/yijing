#!/usr/bin/env python3
"""Writes content/symbols/*.md from the data below and the index page:
X.md (the titles), X.pt-br.md (from S and china.py) and X.en.md (from en.py, the English of the same items).
S: per symbol, the characters whose drawings show it and our notes on the drawings; china.py: "Na China antiga",
from the books on early China. (Until 2026-12-18 the pages also summarised three symbol dictionaries, Cirlot,
Chevalier & Gheerbrant and Chetwynd; removed by Cauê's decision: we do not use them.)
Run: python3 research/symbols/pages.py"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'symbols')

S = [
('Tree', 'Árvore', [('乘', 'a pessoa em cima da árvore 木'), ('困', 'a árvore dentro do cercado')],
 ['乘: nos ossos, a pessoa está em cima da árvore, e o sentido é "subir, montar".',
  '困: a árvore presa no cercado; se a árvore é a vida que cresce, o desenho mostra essa vida contida, sem espaço (mas para 俞樾 o desenho é a trave da porta, veja [[Door]]).']),

('Horse', 'Cavalo', [('馬', 'o cavalo de perfil, com a crina'), ('乘', 'nas tiras de Chu, subir ao carro de cavalos')],
 []),

('Woman', 'Mulher', [('女', 'a mulher ajoelhada, com as mãos cruzadas'), ('如', 'a mulher e a boca'), ('婚', 'a mulher e o sol que se põe'), ('媾', 'a mulher e os peixes'), ('婦', 'a mulher e a vassoura')],
 ['Nos ossos, 女 é sempre a mulher ajoelhada: o desenho fixa uma postura, a do rito e do trabalho em casa.']),

('Child', 'Criança', [('子', 'a criança de cabeça grande, agitando os braços'), ('字', 'a criança sob o teto')],
 []),

('Cauldron', 'Caldeirão', [('貞', 'nos primeiros ossos, o caldeirão de bronze 鼎, usado pelo som')],
 ['O 鼎 era o vaso dos sacrifícios e das oferendas aos ancestrais, e um sinal do poder legítimo. Se 貞 foi escrito com o 鼎 só pelo som, o símbolo não diz nada sobre a palavra; mas o caldeirão onde a matéria se transforma sob o fogo é uma imagem forte para pensar o 貞 (interpretação nossa, a discutir).']),

('Moon', 'Lua', [('恆', 'a lua entre duas linhas (亙)'), ('夙', 'a pessoa com as mãos estendidas para a lua'), ('有', 'para o 說文, a lua (o [[CUHK Lexis]] diz que é a carne)')],
 ['恆: o 說文 cita o Shijing, "如月之恆", "como a lua constante". A lua é constante justamente porque muda e volta sempre.',
  '夙: a pessoa diante da lua, ainda de noite; para 趙誠, um sacrifício à lua.']),

('Bird', 'Pássaro e ninho', [('西', 'o ninho (ou o pássaro sobre o ninho, para o 說文)'), ('不', 'para o 說文, o pássaro que sobe e não desce')],
 ['西: o pássaro que volta ao ninho ao pôr do sol (o 說文) une dois símbolos: o oeste como fim do dia (veja [[Sun]]) e o ninho como o abrigo para onde se volta.']),

('Arrow', 'Flecha', [('疾', 'a pessoa atingida pela flecha 矢 (ou a flecha veloz)')],
 ['疾: as duas leituras do desenho (a flecha veloz, ou a pessoa ferida pela flecha) são os dois lados da flecha: a rapidez e o golpe que penetra. A doença (o outro 疾) vem de fora, de repente, como uma flecha (interpretação nossa).']),

('Broom', 'Vassoura', [('婦', 'a vassoura 帚; nos ossos, 帚 sozinho já é 婦')],
 ['婦: nos ossos oraculares, as 婦 são as esposas do rei, que dirigiam ritos e até campanhas; a vassoura pode ser a do templo (a limpeza ritual) e não só a da casa (interpretação nossa, a discutir).']),

('Flag', 'Bandeira', [('旅', 'o mastro com a bandeira 㫃, com as pessoas embaixo')],
 ['旅: a gente reunida sob o estandarte do clã; o 旅 seria a viagem feita sob a proteção do estandarte.']),

('Fish', 'Peixe', [('媾', 'em 冓, dois peixes boca contra boca (孫雍長)')],
 []),

('House', 'Casa e teto', [('字', 'a criança sob o teto 宀'), ('寇', 'a pessoa atacada dentro de casa'), ('亨', 'o templo sobre a plataforma'), ('復', 'em 复, a casa escavada com as entradas')],
 ['字: a criança sob o teto é "gerar, criar"; 寇: a violência dentro de casa é o "salteador". O mesmo teto é abrigo num caractere e lugar da agressão no outro.']),

('Jade', 'Jade', [('班', 'duas peças de jade 玨, com a faca no meio'), ('吉', 'para alguns, a placa de jade 圭 sobre a boca')],
 ['班: o jade de sinal cortado em dois, cada metade com uma das partes, é um pacto. O jade, duro e durável, partido de propósito, torna-se a prova de um laço que dura.']),

('Basket', 'Cesto e peneira', [('其', 'a peneira de bambu 𠀠, para joeirar o grão'), ('匪', 'o cesto 匚'), ('僕', 'o servo que segura o cesto de lixo')],
 ['其: a peneira que separa o grão da palha é a escolha. É curioso que este desenho tenha virado 其, a palavra que aponta, "esse, aquele", que destaca uma coisa das outras (interpretação nossa).']),

('Knife', 'Faca e lâmina', [('利', 'a faca 刀 que corta o grão'), ('解', 'nas tiras de Chu, a faca que separa o chifre do boi'), ('班', 'a faca entre os dois jades'), ('童', 'a lâmina 辛 sobre o olho'), ('僕', 'a lâmina 辛 sobre a cabeça')],
 ['利, 解, 班: nos três, a faca separa (o grão do pé, o chifre do boi, as duas metades do jade). Em 童 e 僕, a lâmina é outra coisa: a marca da punição.']),

('Ox', 'Boi e chifre', [('解', 'as mãos (ou a faca) que tiram o chifre 角 do boi 牛')],
 ['解: tirar o chifre do boi, a força e o poder do animal, é "desfazer, soltar". O boi era a vítima dos grandes sacrifícios; o desenho pode ser o do corte da vítima (interpretação nossa).']),

('Wheat', 'Trigo e grão', [('來', 'o pé de trigo'), ('年', 'a pessoa que leva o grão colhido'), ('利', 'o grão 禾 cortado pela faca')],
 ['來: o trigo que "vem" (do céu, ou do oeste) é o alimento como dádiva: o mesmo desenho dá "vir".']),

('Hand', 'Mão', [('得', 'a mão que pega a concha'), ('有', 'a mão que segura a carne'), ('丈', 'a mão com o bastão ou a medida'), ('夙', 'as mãos estendidas para a lua'), ('寇', 'a mão com o bastão'), ('其', 'nos bronzes, as mãos que seguram a peneira'), ('僕', 'as mãos com o cesto')],
 ['Nos desenhos chineses, a mão quase sempre segura alguma coisa: é o que ela segura (a concha, a carne, o bastão, a peneira) que faz o sentido. É a mão como ação.']),

('Shell', 'Concha', [('得', 'a concha 貝 na mão'), ('資', 'a concha 貝, os bens'), ('貞', 'o 貝 de hoje, que vem do caldeirão 鼎')],
 []),

('Eye', 'Olho', [('德', 'o olho com a linha reta em cima (直)'), ('童', 'o olho atingido pela lâmina'), ('懷', 'o olho com lágrimas, envolvido pela roupa')],
 ['德: o olho e a linha reta, "olhar reto", no caminho, e depois com o coração: o ver que se torna conduta. 童: o olho ferido (ou cego), o contrário do ver; o 瞳 "pupila", "a criança do olho", lembra a pupila-criança de Jung (interpretação nossa).']),

('Heart', 'Coração', [('恆', 'o coração 心 ao lado da lua'), ('懷', 'o coração ao lado do olho em lágrimas'), ('德', 'nos bronzes, o coração sob o "olhar reto"')],
 ['O 心 entra em 德 e 恆 só nos bronzes, como se a palavra passasse do gesto visível (o olhar reto, a lua constante) para o interior (interpretação nossa).']),

('Crossroads', 'Caminho e encruzilhada', [('德', 'o 彳 (metade da encruzilhada 行)'), ('往', 'o 彳 dos bronzes'), ('復', 'o 彳, o caminho de ir e voltar'), ('得', 'o 彳, o caminho onde se obtém')],
 ['行 é a encruzilhada vista de cima; 彳 é a sua metade. Nos caracteres, ela quer dizer "caminho, andar". 德 tem o olhar reto no meio da encruzilhada: o lugar onde se escolhe o caminho (interpretação nossa).']),

('Foot', 'Pé', [('往', 'o pé 止 sobre 王'), ('咎', 'o pé que desce sobre a pessoa'), ('復', 'o pé 夂 sob a casa')],
 ['Nos desenhos, o pé diz a direção: virado para cima é ir (往), virado para baixo é vir ou chegar (各, 咎). Em 咎, o pé que vem sobre a pessoa é a desgraça que "chega".']),

('Abyss', 'Cova e abismo', [('凶', 'a cova 凵 com algo cruzado caído dentro')],
 ['凶: o desenho mostra o lado de baixo do abismo, a cova onde se cai; o 說文 explica 凶 como "o mau" por essa queda.']),

('Door', 'Porta', [('所', 'a porta de uma folha 戶, com o machado'), ('困', 'para 俞樾, a moldura da porta com a trave')],
 ['所: o machado guardado à porta é o "lugar" (所) da casa, o que é próprio dela. 困: a porta trancada pela trave; a passagem fechada.']),

('Axe', 'Machado', [('所', 'o machado 斤 junto à porta'), ('吉', 'para alguns, o machado 士 sobre a boca')],
 ['吉: o machado de jade era o sinal do poder do chefe (o 王 também é, nos bronzes, uma lâmina de machado). Um machado sobre a boca ou o recipiente pode ser a palavra com autoridade, ou a oferta guardada (interpretação nossa).']),

('Mouth', 'Boca e língua', [('言', 'a língua que sai da boca (ou a flauta)'), ('如', 'a boca junto à mulher'), ('吉', 'a boca, ou o recipiente, 口'), ('咎', 'o 口 de 各')],
 ['言: a língua saindo da boca é a palavra que "sai" (鄭樵); para 郭沫若, a boca que sopra a flauta. Nas duas leituras, a boca é o sopro que se torna som.']),

('Skeleton', 'Ossos e esqueleto', [('死', 'a pessoa diante dos ossos descarnados 歺')],
 ['死: a pessoa ajoelhada diante dos ossos é quem fica (o enterro em dois tempos: primeiro a carne se desfaz, depois os ossos são recolhidos). A morte, no desenho, é vista por quem a cuida.']),

('Temple', 'Templo', [('亨', 'o templo dos ancestrais 亯, sobre a plataforma alta')],
 ['亨 / 享: o templo é onde se oferece e onde os ancestrais "aceitam" a oferta (o 說文: 祭則鬼亯之). O templo como lugar onde o céu e a terra se encontram dá um sentido a 亨 como comunicação (interpretação nossa, a discutir em [[元亨利貞]]).']),

('Bell', 'Sino', [('南', 'o instrumento oco, pendurado, de boca para baixo')],
 ['南: um instrumento oco e pendurado deu nome ao sul.']),

('Mountain', 'Monte', [('師', 'o pequeno monte de terra 𠂤, onde as tropas acampam')],
 ['師: o monte aqui é baixo, um morro de terra onde o exército acampa. É o monte como lugar de reunião e de defesa, não de ascensão.']),

('Head', 'Cabeça', [('元', 'a pessoa com a cabeça marcada'), ('寇', 'a pessoa de cabeça destacada (元), atacada')],
 ['元: a cabeça é o alto e o começo do corpo; o 說文 explica 元 como "o começo".']),

('Clothes', 'Roupa', [('懷', 'a roupa 衣 que envolve o olho em lágrimas')],
 ['懷: a roupa que guarda o olho em lágrimas, o choro guardado junto ao peito: "trazer no seio", "sentir falta". A roupa é o que separa o dentro do fora, e aqui guarda o que está dentro (interpretação nossa).']),

('Sun', 'Sol, aurora e crepúsculo', [('婚', 'em 昏, o sol que desce abaixo da pessoa: o entardecer'), ('邅', 'em 亶, 旦, o sol sobre o horizonte: a aurora'), ('西', 'o oeste, onde o sol se põe')],
 ['婚: pelo rito, a noiva era recebida ao entardecer (昏), e a mulher é yin (o 說文). O crepúsculo, passagem de um estado a outro, cabe no casamento (interpretação nossa).']),

('Seed', 'Semente e broto', [('屯', 'para o 說文, o broto que fura a terra'), ('不', 'para alguns, as raízes sob o chão')],
 ['屯: o broto que faz força para sair da terra, "com dificuldade" (o 說文). É a semente no momento em que deixa de ser escondida (o [[Hex03]]: o começo difícil).']),

('Flower', 'Flor', [('不', 'para alguns, o cálice da flor 柎')],
 ['不: se o desenho é o cálice sem a flor (a base que a segura), a palavra "não" seria a flor que ainda não está (interpretação nossa).']),

('Chariot', 'Carro', [('旅', 'em alguns bronzes, o carro 車 sob a bandeira'), ('乘', 'nas tiras de Chu, subir ao carro')],
 []),

('Water', 'Água', [('攸', 'para o 說文, a água que corre (para 劉釗, só enfeite)')],
 []),

('Staff', 'Bastão', [('攸', 'a mão com o bastão 攴 junto à pessoa'), ('寇', 'a mão com o bastão'), ('丈', 'para 奚世榦, a mão que segura o bastão 杖')],
 ['攸, 寇: o bastão é o que bate (punição, violência); 丈: o bastão é o apoio e a medida do homem feito (丈夫). Os dois lados do bastão, o golpe e o apoio, aparecem em caracteres diferentes.']),

('Dance', 'Dança', [('无', 'em 無, a pessoa que dança segurando algo')],
 ['無: a mesma figura é "dançar" (舞) e "não haver" (無). A dança ritual (para a chuva, 雩) invocava o que falta; daí, talvez, a ligação (interpretação nossa, a discutir).']),

('Plough', 'Arado', [('利', 'para 屈萬里, a lâmina do arado 犁 e os torrões')],
 ['利: se o desenho é o arado (屈萬里), 利 é a terra aberta para dar fruto: o "benéfico" seria o que é fecundo (interpretação nossa).']),

('Vase', 'Vaso', [('即', 'a pessoa ajoelhada diante do vaso de grãos 皀')],
 ['即: chegar ao vaso cheio de comida, "ir até, estar junto". Nos ritos, a comida no vaso era também a oferta aos ancestrais.']),
]

import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import srcnames

def write(fn, en, pt, body, body_en=None):
    with open(os.path.join(OUT, fn + '.md'), 'w') as f:
        f.write(f'---\ntitle:\n  en: {en}\n  pt-br: {pt}\n---\n')
    with open(os.path.join(OUT, fn + '.pt-br.md'), 'w') as f:
        f.write(f'---\ntitle: {pt}\n---\n' + srcnames.convert(body))  # 說文 -> [[Shuowen Jiezi]]…  # without front matter the generator skips the file
    if body_en is not None:
        with open(os.path.join(OUT, fn + '.en.md'), 'w') as f:
            f.write(f'---\ntitle: {en}\n---\n' + srcnames.convert(body_en))

def english(fn, chars, ours, cn):
    """the English body of a symbol page, from en.py (the same items as the Portuguese, in the same order)"""
    e = EN[fn]
    for k, pt_items in (('chars', chars), ('ours', ours), ('cn', cn)):
        assert len(e[k]) == len(pt_items), f'en.py {fn}.{k}: {len(e[k])} items, the Portuguese has {len(pt_items)}'
    b = ['In the drawings: ' + '; '.join(f'{c} ({d})' for (c, _), d in zip(chars, e['chars'])) + '.']
    if e['cn']:
        b += ['', '## In ancient China', 'From the books on ancient China (the quotations of the Shijing, the Shangshu and the Zuozhuan were checked in the downloaded texts).', '']
        b += [f'* {x}' for x in e['cn']]
    if e['ours']:
        b += ['', '## With the drawings', '']
        b += [f'* {x}' + ('' if 'our interpretation' in x else ' (our interpretation)') for x in e['ours']]
    return '\n'.join(b) + '\n'

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from china import CN
from en import EN
for fn, pt, chars, ours in S:
    b = ['Nos desenhos: ' + '; '.join(f'{c} ({d})' for c, d in chars) + '.']
    if CN.get(fn):
        b += ['', '## Na China antiga', 'Dos livros sobre a China antiga (as citações do Shijing, do Shangshu e do Zuozhuan foram conferidas nos textos baixados).', '']
        b += [f'* {x}' for x in CN[fn]]
    if ours:
        b += ['', '## Com os desenhos', '']
        b += [f'* {x}' + ('' if 'interpretação nossa' in x else ' (interpretação nossa)') for x in ours]
    write(fn, EN[fn]['title'], pt, '\n'.join(b) + '\n', english(fn, chars, ours, CN.get(fn) or []))

idx = ['Os desenhos dos caracteres antigos mostram coisas (a árvore, o pé, a lua, a concha…). Cada página reúne os caracteres cujo desenho mostra uma delas, o que dizem os livros sobre a China antiga ([[Granet 1919]], [[Rutt]], [[Chang 1983]], [[Eberhard]], [[Wang Xiaodun]], [[Ye Shuxian]], [[Allan 1991]], [[Allan 1997]], [[Benebell Wen]], [[Wen Yiduo]]) e os poemas do Shijing onde a mesma imagem aparece, e as nossas notas sobre os desenhos.',
       '', 'São leituras, não fatos sobre o desenho: ajudam a pensar o que um desenho pode evocar, ao lado das leituras dos estudiosos chineses, que ficam na página de cada caractere.', '', '## Símbolos', '']
idx += [f'* [[{fn}]]: ' + ' '.join(c for c, _ in chars) for fn, pt, chars, *_ in sorted(S, key=lambda x: x[1])]
idx_en = ['The drawings of the old characters show things (the tree, the foot, the moon, the shell…). Each page gathers the characters whose drawing shows one of them, what the books on ancient China say ([[Granet 1919]], [[Rutt]], [[Chang 1983]], [[Eberhard]], [[Wang Xiaodun]], [[Ye Shuxian]], [[Allan 1991]], [[Allan 1997]], [[Benebell Wen]], [[Wen Yiduo]]) and the poems of the Shijing where the same image appears, and our notes on the drawings.',
       '', 'They are readings, not facts about the drawing: they help to think about what a drawing may evoke, beside the readings of the Chinese scholars, which are on the page of each character.', '', '## Symbols', '']
idx_en += [f'* [[{fn}]]: ' + ' '.join(c for c, _ in chars) for fn, pt, chars, *_ in sorted(S, key=lambda x: EN[x[0]]['title'])]
write('index', 'Symbols', 'Símbolos', '\n'.join(idx) + '\n', '\n'.join(idx_en) + '\n')
print(len(S), 'symbols')
