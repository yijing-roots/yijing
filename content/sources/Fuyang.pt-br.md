---
title: Han Ziqiang 2004 (Fuyang)
---
韓自強《阜陽漢簡〈周易〉研究》, 上海古籍出版社, 2004.

O livro do editor das tiras de bambu de Fuyang (阜陽, túmulo do marquês de 汝陰, c. 165 AEC), com fotos e desenhos à mão (摹本) de todas as tiras (pp.3-44 do livro; p.14 do PDF em diante), a transcrição (釋文, pp.45-86; p.57 do PDF em diante, numerada por tira) e um estudo (pp.87 em diante). Está em `srcmat/阜阳汉简《周易》研究.pdf` (só imagens).

## O nosso `fu`
Até 2026-12-09, o nosso `fu` era copiado de [[Unearthing the Changes]] (Shaughnessy, 2014). Em 2026-12-09 ele foi refeito a partir do 釋文 deste livro, tira por tira (tiras 1-221, as que o editor põe sob uma linha). A nossa leitura do 釋文 está em `srcmat/fuyang/hzq.txt` e as notas em `srcmat/fuyang/notes.txt`. O valor de cada linha é montado por `srcmat/fuyang/build.py`:

* Cada tira é um pedaço: entre duas tiras, e antes ou depois de uma tira quebrada, escrevemos … (texto perdido). □ do editor (um caractere perdido) vira �.
* Seguimos a atribuição do editor (a nota 今本與帛書 depois de cada tira). Quando ele diz (按) que a tira poderia ir em outra linha, a nossa nota registra isso: tiras 3, 12, 45, 46, 159, 166, 188, 194, 195, 196, 218.
* O ponto redondo de tinta antes de cada título de linha (爻題前均有圓墨點間隔, p.46 do livro) é escrito ・. A figura do hexagrama no alto da tira que começa um hexagrama é escrita com o caractere do hexagrama (䷍, ䷒, ䷕, ䷛, ䷝).
* 〔X〕 do editor (um caractere que estava na tira e se perdeu na limpeza, como o 十 da tira 134) é escrito X.
* Os textos de adivinhação (卜…) que seguem as linhas fazem parte das tiras e foram mantidos.
* As tiras 222 em diante, que o editor não conseguiu pôr em nenhuma linha (pp.70-76 do livro), não foram usadas.

O que mudou em relação a Shaughnessy (exemplos): ele completava trechos com o texto recebido (Hex03L4 inteiro, 于叢棘 no Hex29L6, 遯尾厲勿用有攸往 no Hex33L1, 勝說 no Hex33L2, 革 e 征 no Hex49L6), normalizava formas (悔 onde as tiras têm 𠧩, 攸 onde têm 卣, 凶 onde têm 兇, 終 onde têm 冬, 匪 onde têm 非, 師 onde têm 帀, 幹 onde têm 榦, 隨 onde têm 隋) e às vezes punha a tira em outra linha (其父 no Hex31L5; o editor: Hex31L6). Formas novas com página: [[蠪-fu]], [[⿸厂瓜-fu]], [[⿹戈正-fu]].

O que não foi conferido: a leitura do 釋文 foi feita nas imagens do PDF (uns 25 pixels por caractere), comparando as formas parecidas com zoom; as fotos e os desenhos das tiras são pequenos demais para conferir cada caractere, e só foram olhados para 蠪, ⿸厂瓜, ⿹戈正 e 卣. As notas de rodapé ①-⑧ do 釋文 não foram lidas. Os nomes dos hexagramas (`name`) ainda são os de Shaughnessy.
