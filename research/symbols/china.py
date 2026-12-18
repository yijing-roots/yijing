# "Na China antiga": facts and readings from books on early China, per symbol (used by pages.py).
# E = Eberhard, R = Rutt (printed page = PDF page - 14), K = K. C. Chang (printed page = PDF page - 13), G = Granet (song numbers).
# Shijing / Shangshu / Zuozhuan quotes were checked in research/texts.
E, R, K, G = '[[Eberhard]]', '[[Rutt]]', '[[Chang 1983]]', '[[Granet 1919]]'
A, AW = '[[Allan 1991]]', '[[Allan 1997]]'  # Allan 1991: printed page = PDF - 14; 1997: printed pages in the text
BW, WY = '[[Benebell Wen]]', '[[Wen Yiduo]]'  # WY: printed page = OCR file - 12  # PDF pages
W1 = '[[Wang Xiaodun]] (上册)'  # printed page = OCR file - 9
W, Y = '[[Wang Xiaodun]]', '[[Ye Shuxian]]'  # W: printed page = OCR file page + 530; Y: cited by chapter
CN = {
'Tree': [
f'{A} (pp. 27-30): o 說文 chama o 扶桑 de "árvore divina, de onde sai o sol"; nos ossos oraculares, 桑 (amoreira) é desenhado como uma árvore com muitas bocas entre os galhos, imagem boa para a árvore em que pousam muitos sóis. No estandarte funerário do túmulo 1 de Mawangdui (início dos Han), nove sóis estão nos galhos de uma árvore de tronco torcido, como a amoreira; o do alto tem um pássaro negro.',
f'{A} (pp. 41-42): os descendentes dos Shang, no Estado de 宋, faziam as oferendas no 桑林, o "bosque de amoreiras"; foi ali que 湯, o fundador dos Shang, se ofereceu em sacrifício para acabar com uma grande seca, e a chuva veio (conferido no Wikisource: o 呂氏春秋, 季秋紀, 順民, conta que 湯 「以身禱於桑林」, cortou o cabelo, se ofereceu como vítima, e 「雨乃大至」; o 墨子, 兼愛下, traz a prece de 湯 na seca, oferecendo-se como vítima, mas sem nomear o 桑林; o 墨子, 明鬼下, diz 「宋之有桑林」, um dos lugares onde homens e mulheres se reuniam). Allan lê o 桑林 como o altar do sol dos Shang.',
f'{AW} (p. 56 e cap. 4): 孟子 compara a natureza humana às árvores do monte 牛山, que eram belas antes de os machados as cortarem e o gado as pastar (告子上: "牛山之木嘗美矣"; conferido).',

f'{W} (p. 542): o sol mora numa árvore: 扶桑 a leste, 若木 a oeste; a árvore de bronze de 三星堆 (3,84 m) seria uma dessas árvores dos sóis (p. 543).',
f'{E} (PDF p.378): a amoreira oca 扶桑, no leste, onde o sol nasce, era ao mesmo tempo árvore e montanha; nela pousavam os pássaros que eram os dez sóis, até que 羿 abateu nove deles.',
         f'{R} (p. 8): na Idade do Bronze, as amoreiras eram plantadas junto às casas, para a seda; as árvores não ficavam nos campos lavrados.',
         f'{G}: as amoreiras do vale baixo (隰桑, Shijing: "隰桑有阿，其葉有難") são o lugar do encontro com o amado; para Granet, as imagens de plantas dos cantos vêm das festas das estações no campo.'],
'Horse': [f'{R} (p. 331): no [[Hex38]] (喪馬勿逐，自復), os cavalos perdidos e reencontrados eram uma imagem comum de aflição, também no Shijing.',
          f'{E} (PDF p.184): no Yi, o dragão (macho) e a égua (fêmea) representam os dois sexos (o [[Hex02]] fala do 牝馬之貞, "o 貞 da égua"); havia um culto antigo ao "cavalo ancestral".'],
'Woman': [f'{R} (p. 316, nas notas do [[Hex22]], onde está 匪寇婚媾): o Shijing descreve a noiva de 齊 que parte ao entardecer, com a escolta (載驅: "齊子發夕").',
          f'{G}: os cantos de casamento do Shijing (鵲巢, 桃夭) comparam a noiva a pássaros e flores; o casamento se fazia entre linhagens, que trocavam mulheres (também {K}, p. 30, sobre os Zhou).'],
'Child': [
f'{WY} (p. 71): as tradições ligam o nome de clã ao modo da concepção: a mãe de 禹 engoliu uma semente de 薏苡, a de 契 (Shang, clã 子) um ovo de andorinha, a de 棄 (Zhou, clã 姬) pisou a pegada do grande homem.',

f'{W} (p. 728): os mitos de concepção (感生: a mulher concebe ao pisar uma pegada, ao engolir algo, ou ao encontrar um ser estranho) vêm dos ritos de 高禖, o sacrifício para ter filhos no dia em que chegam as andorinhas (玄鳥至之日, no meio da primavera). Ele cita o 呂氏春秋 (仲春紀) e o 禮記 (月令) com o comentário de 鄭玄: diante do 高禖, dava-se arco e flechas à mulher que o rei visitara, "sinal de pedir um filho homem" (求男之祥) (o 月令 conferido no 禮記 do Wikisource: 「玄鳥至。至之日，以大牢祠于高禖…授以弓矢于高禖之前」; o 仲春紀 do 呂氏春秋 falta na nossa cópia, ; a nota de 鄭玄, conferida no 禮記正義 do Wikisource: 「帶以弓韣，授以弓矢，求男之祥也」, e as mulheres são as do rei 「今有娠者」, "que agora estão grávidas").',
f'{G} e o Shijing (生民): a mãe dos Zhou, 姜嫄, concebeu ao pisar na pegada do deus; o Shijing (玄鳥) diz que o céu mandou o pássaro negro descer e gerar os Shang ("天命玄鳥，降而生商"). Granet: para conceber, a mulher podia engolir um ovo, pisar numa pegada, receber uma flor ou uma semente.',
          f'{E} (PDF p.76): no Shijing (斯干), o adivinho interpreta o sonho: ursos são sinal de filho homem, serpentes de filha ("維熊維羆，男子之祥。維虺維蛇，女子之祥").'],
'Cauldron': [
f'{BW} (PDF p. 79): vê no 貞 dos ossos oraculares um caldeirão com fumaça subindo de dentro, o caldeirão das oferendas aos deuses e ancestrais (veja a página [[元亨利貞]]).',

f'{A} (p. 42): no relato da prece de 湯 no 桑林, a oferenda ia num 鼎 de três pés e era negra (玄), o que lembra o pássaro negro de três pés da amoreira do sol.',
f'{R} (p. 342, [[Hex50]]): o 鼎 é um vaso de bronze dos banquetes e dos sacrifícios, sinal do poder real legítimo; os nove 鼎 passavam de dinastia a dinastia. Rutt prefere não traduzir "caldeirão", que sugere um panelão grosseiro.',
             f'{K} (pp. 63-64 e 96): o 左傳 (宣公 3) conta que o rei de 楚 perguntou o peso dos 鼎 dos Zhou, e ouviu: "在德不在鼎", "o que conta é a virtude, não o 鼎"; os 鼎 foram fundidos com as figuras das coisas de todas as regiões, "para o povo conhecer os espíritos bons e maus" (鑄鼎象物…使民知神姦).'],
'Moon': [
f'{A} (p. 17): no mito, os Xia eram o inverso dos Shang: os Shang, o sol e os pássaros; os Xia, a lua, a água e os dragões.',
f'{E} (PDF p.241): a lua é yin; a lua nova aparece primeiro no oeste; o oeste e o outono são femininos, e o outono era o tempo das execuções.',
         f'{R} (p. 47): o calendário era lunar, e os ritos e trabalhos seguiam as luas (ritos e agricultura na primavera, punições no outono).'],
'Bird': [
f'{W1} (pp. 288-291): o 說文 separa 隹, "pássaros de cauda curta", e 鳥, "de cauda longa"; desde o neolítico, os pássaros desenhados no leste da China têm cauda curta, e os do oeste, cauda longa. A volta das aves migratórias na primavera acompanha a volta do sol, e o pássaro, que voa pelo céu como o sol, seria pensado como o sol encarnado. Para ele, o 玄鳥 dos Shang não seria a andorinha, mas aves de força geradora como a coruja (os túmulos Shang têm muitos vasos em forma de coruja, como o de 婦好, e nenhum de andorinha); e nos ossos oraculares o nome do ancestral 王亥 às vezes é escrito com um pássaro sobre 亥 (胡厚宣).',

f'{A} (pp. 27 e 41): os sóis eram pássaros; o 帝嚳 do mito do 玄鳥 seria o mesmo 帝俊, pai dos dez sóis: o pássaro do sol seria também o que gerou os Shang.',

f'{W} (pp. 544 e 646): o povo Shang venerava o sol e tinha o pássaro negro (玄鳥) como totem; o 帝嚳 do mito de 玄鳥 seria o deus-sol desse povo. No rito de 高禖, o dia do sacrifício era o da volta das andorinhas (p. 728).',
f'Shijing (玄鳥): "天命玄鳥，降而生商", o pássaro negro, enviado pelo céu, está na origem dos Shang. {G} (IX, 鵲巢): "維鵲有巢……之子于歸", o ninho da pega, onde vem morar a pomba, é a casa que recebe a noiva; e XXXIV (防有鵲巢).',
         f'{K} (p. 69): o xamã, em transe, voa como um pássaro para o mundo de cima; os animais dos bronzes seriam os seus ajudantes.',
         f'{R} (p. 192): uma leitura do 左傳 (昭公 5) do [[Hex36]] compara o sol a um pássaro que voa de asas caídas (明夷于飛，垂其翼).'],
'Arrow': [
f'{W1} (p. 295): 族, "clã", é uma flecha sob a bandeira (veja [[Flag]]).',

f'{W} (p. 728), citando o 禮記 (月令) e 鄭玄: no rito de 高禖, a mulher recebia arco e flechas (授以弓矢), "sinal de pedir um filho homem". O 月令 (仲春) diz: 「是月也，玄鳥至。至之日，以大牢祠于高禖…帶以弓韣，授以弓矢于高禖之前」 (conferido no 禮記 do Wikisource; a nota de 鄭玄, conferida no 禮記正義 do Wikisource, diz 「帶以弓韣，授以弓矢，求男之祥也」, e explica que as mulheres eram as do rei 「今有娠者」, "que agora estão grávidas").',
f'{E} (PDF p.57): arco e flechas anunciam o nascimento de um menino; no terceiro dia, atiravam-se flechas de artemísia com um arco de amoreira, para afastar os maus espíritos (o 禮記 conta o costume: no 內則, três dias depois do nascimento do filho do senhor, 「射人以桑弧蓬矢六，射天地四方」, "o arqueiro, com arco de amoreira e flechas de artemísia, atira seis vezes: ao céu, à terra e às quatro direções"; também no 射義: 「故男子生，桑弧蓬矢六，以射天地四方」. Conferido no Wikisource. O 禮記 não fala em afastar os maus espíritos: isso é de Eberhard).',
          f'{E} (PDF p.24): partir uma flecha ao meio selava um acordo.'],
'Broom': [f'{R} (p. 142): o Shijing (東山) liga a imagem da garça à da mulher que suspira em casa e varre: "鸛鳴于垤，婦歎于室". Rutt usa este poema para mostrar como as imagens do Zhouyi funcionam como as do Shijing.',
          f'{E} (PDF p.61): a deusa 掃晴娘, "a moça que varre (as nuvens)", traz o tempo bom (costume tardio).'],
'Flag': [
f'{W1} (p. 295): 族, "clã", desenha uma flecha sob a bandeira: a flecha para matar o inimigo e se defender, a bandeira para reunir a gente; o clã nasceria da vida militar (compare o 旅, a gente sob a bandeira).',
f'Shijing (無羊): o pastor sonha com estandartes, e o adivinho interpreta: a casa vai prosperar ("旐維旟矣，室家溱溱").',
         f'{K} (p. 100) e o 尚書 (牧誓): antes da batalha contra os Shang, o rei Wu "segura na mão esquerda o machado amarelo e na direita agita o estandarte branco de cauda de boi" ("王左杖黃鉞，右秉白旄以麾"): o machado é a sanção, a bandeira é a gente reunida.',
         f'{G}: nas festas de fim de ano havia a dança dos estandartes.'],
'Fish': [
f'{WY} (《說魚》, pp. 109-125): o peixe é, do Zhou do Leste até as canções populares de hoje (dos Han, dos Miao, dos Yao), a palavra escondida (隱語) para "par, amante"; pescar (打魚, 釣魚) é procurar par, cozinhar e comer o peixe é a união, e as aves e bichos que comem peixe (a garça, a lontra) são quem procura. Para ele, o 象 do Yi e o 興 do Shijing são a mesma coisa: imagens que escondem o que não se pode dizer às claras. O primeiro exemplo dele é o [[Hex23]] (六五: "貫魚，以宮人寵": o cardume enfiado é o grupo das mulheres do palácio); outros: o 左傳 (哀公 17, a resposta do oráculo ao senhor de 衛: "如魚竀尾，衡流而方羊"), o Shijing (汝墳: "魴魚赬尾，王室如燬"; 敝笱: "敝笱在梁，其魚魴鰥"; 新臺: "魚網之設，鴻則離之"). Todas essas citações foram conferidas.',
f'Shijing (無羊): o pastor sonha com peixes, e o adivinho interpreta: "衆維魚矣，實維豐年", "peixes: é ano de fartura". {E} (PDF p.131): 魚 tem o mesmo som que 餘, "sobra, fartura".',
         f'{G} (XXIV, 衡門): "豈其食魚，必河之魴……豈其取妻，必齊之姜", "para comer peixe, precisa ser a brema do rio? para tomar esposa, precisa ser uma princesa de 齊?": peixe e esposa na mesma rima.',
         f'{K} (p. 114): nos potes de 半坡 (neolítico), um rosto humano com um peixe em cada orelha, talvez um xamã.',
         f'{R} (p. 353): o 豚魚 do [[Hex61]], "leitões e peixes", talvez a oferta modesta (高亨); 聞一多 lê outra coisa.'],
'House': [f'{R} (pp. 14-15): na Idade do Bronze, os grandes edifícios ficavam sobre uma plataforma de terra batida, com degraus (compare o 亯 de 亨); a gente comum morava em casas redondas semi-enterradas, cobertas de palha (compare o 复 de 復).',
          f'{G}: as cerimônias do templo dos ancestrais mostram as relações da sociedade; é sob o olhar dos ancestrais que se fazem os casamentos e se obtêm filhos.'],
'Jade': [f'{R} (p. 294): o 含章 do [[Hex02]] seria "segurar o bastão de jade (璋) diante da boca", a etiqueta da audiência com o soberano; no [[Hex42]] (告公用圭), o bastão se chama 圭.',
         f'{E} (PDF p.191): punha-se uma peça de jade na boca do morto, para impedir a decomposição.'],
'Basket': [f'{R} (p. 349, [[Hex54]]): na última linha (女承筐无實，士刲羊无血), o cesto (筐) sem 實 e o carneiro (羊) sem sangue (血): o rito do casamento que falha.'],
'Knife': [f'{R} (p. 344, [[Hex52]]): o Shijing (信南山) descreve o sacrifício: "執其鸞刀，以啟其毛，取其血膋", "segura a faca de guizos, abre o pelo, tira o sangue e a gordura"; as linhas do [[Hex52]] sobem pelo corpo, do pé à cabeça, talvez o corte da vítima.'],
'Ox': [f'{K} (p. 51): metade dos ossos oraculares dos Shang são omoplatas de boi.',
       f'{R} (p. 331, [[Hex38]]): o 牛 do "boi puxado" (其牛掣) pode ser a mansão lunar 牛 (牽牛, "o homem que puxa o boi").',
       f'{E} (PDF p.279): o boi puxa o arado e simboliza a primavera, quando começava a lavra ritual.'],
'Wheat': [f'{R} (p. 328): o Shijing (碩鼠: "碩鼠碩鼠，無食我黍", "rato grande, rato grande, não coma o nosso milhete") e o rato do [[Hex35]].',
          f'{E} (PDF p.397): o trigo corresponde à madeira, à primavera, ao verde e ao carneiro (teoria das correspondências, mais tardia).',
          'O próprio 說文 diz que o 來 é o trigo "que veio do céu", dado aos Zhou como bom augúrio (veja 來).'],
'Eye': [f'{K} (p. 74): o 山海經 descreve 燭陰, o deus do monte 鍾: quando abre os olhos é dia, quando os fecha é noite.',
        f'{R} (p. 186): no 左傳 (成公 16), um adivinho tira o [[Hex24]] e prevê que o rei inimigo será ferido no olho; o rei de 楚 foi atingido por uma flecha no olho em 鄢陵.'],
'Heart': [
f'{AW} (pp. 87-90): o coração (心) é pensado como água: as emoções e as intenções se movem nele como a água corre; parado e claro, ele reflete as coisas como um espelho (o 鑒, a bacia de água onde se via o rosto). E é nele que crescem os brotos (端) do bem, como plantas (veja [[Seed]]).',
f'{R} (p. 144): como em muitas culturas, o coração (心) é a sede do pensamento e da vontade, e não só das emoções; o Zhouyi e o Shijing usam 心 do mesmo modo (我心不快, [[Hex56]]).',
          f'{K} (p. 41): o 禮記 diz que o rito "não vem de fora: nasce no coração".'],
'Crossroads': [
f'{A} (pp. 75-78): para os Shang, a terra teria a forma do caractere 亞, uma cruz: um quadrado no centro com quatro terras (四方) em volta; a mesma forma aparece em túmulos reais e em sinais de clã nos bronzes. Ela a liga ao "simbolismo do centro" de Mircea Eliade. (Compare o desenho de 行, a encruzilhada; a ligação é nossa.)',
f'{G} (XXXII, 遵大路): "ao longo da grande estrada, eu te pego pela mão": o caminho é o lugar do encontro e da separação.'],
'Foot': [
f'{WY} (《姜嫄履大人跡考》, pp. 68-73): o "履帝武敏歆" do 生民 seria uma dança do rito: o representante do deus (尸) vai à frente, 姜嫄 o segue pisando nas suas pegadas, e a dança imita a lavra do campo (象耕); depois, "攸介攸止", os dois descansam juntos num lugar afastado, e ela concebe. Ele lembra também que 止 é a forma antiga de 趾, "pé", e que 止 designava também a pegada.',

f'{W} (p. 728): pisar na "pegada do grande homem" (履大人之迹) era um dos atos do rito de 高禖 para pedir um filho; há pinturas rupestres de pegadas, que ele liga a esse rito.',
f'{G} e o Shijing (生民: "履帝武敏歆"): 姜嫄 pisa na pegada do deus e concebe; segundo a tradição, na festa de 高禖, nos arredores do sul.',
         f'{R} (p. 332): 聞一多 lê o 元夫 do [[Hex38]] como 兀, "de pés cortados", uma punição.'],
'Abyss': [
f'{W} (p. 737): a gruta é uma das coisas ocas do "culto da cavidade" (空腔崇拜), o ventre onde a vida se forma (veja [[Vase]]).',
f'{R} (p. 298 e p. 15, [[Hex05]]): o 穴 de 出自穴 / 入于穴 pode ser a cova da prisão, ou a casa semi-enterrada da gente comum.',
          f'{G}: segundo a explicação corrente dos ritos da chuva, que ele discute, os dragões, senhores da chuva, escondem-se nos abismos na estação seca e sobem ao céu na das chuvas.'],
'Door': [f'{G} (XXIX, 東門之池: "東門之池，可以漚麻。彼美淑姬，可與晤歌"): o fosso da porta do leste, onde se põe o cânhamo de molho, é o lugar onde se canta com a moça; o encontro "fora das portas" é um tema das festas.',
         f'{K} (p. 22): na capital ideal dos Zhou, todas as portas principais dos edifícios se abriam para o sul.'],
'Axe': [
f'{Y} (cap. 9, §§ 4-5, pp. 632-648): uma leitura ousada: no 伐柯 ("伐柯如何？匪斧不克。取妻如何？匪媒不得"), o machado seria um símbolo sexual, e o 媒 original não seria o casamenteiro, mas o chefe ou sacerdote que presidia ao rito de iniciação; o tema de "rachar a lenha" (析薪) e o de "amarrar a lenha" (束薪), frequentes nos cantos de casamento do Shijing, teriam o mesmo sentido. Ele liga ainda 析, nome do deus do leste nos ossos oraculares, a esse tema.',
f'{K} (p. 100) e o 尚書 (牧誓): o rei Wu segura o machado amarelo (黃鉞) na mão esquerda: o machado é a sanção do poder.',
        f'{R} (p. 351, [[Hex56]]): o 資斧 de 得其資斧 pode ser "o machado do viajante", para abrir caminho no mato, ou dinheiro em forma de machado; o machado é também símbolo de poder.',
        f'{G} (LXV, 伐柯): "伐柯如何？匪斧不克。取妻如何？匪媒不得": o machado e o casamenteiro.'],
'Mouth': [
f'{A} (p. 170): o 饕餮 dos bronzes, feito de animais e homens usados no sacrifício, tem a boca aberta: uma passagem para o outro mundo, comer, matar. Os temas da arte Shang seriam a morte e a transformação.',
f'{K} (p. 74): nos bronzes, a cabeça humana junto à boca aberta do animal mostra a proximidade entre o homem e o animal (o xamã e o seu ajudante), não um devorar.'],
'Skeleton': [
f'{A} (pp. 105 e 112): a tartaruga era um modelo do cosmos (o casco de cima, o céu; o plastrão, a terra; as quatro patas, as colunas do céu); ao queimar o casco de tartaruga, ou o osso do boi, o adivinho juntava as duas forças do cosmos, o fogo e a água.',
f'{K} (p. 51): os ossos de boi e os cascos de tartaruga eram queimados para a adivinhação dos Shang, e as rachaduras (卜) eram lidas.',
             f'{G}: na morte, chamava-se a alma pelo nome, para tentar uni-la de novo ao corpo.'],
'Temple': [f'{K} (pp. 40-41): os Zhou tinham templos dos ancestrais em níveis: o do fundador no centro, três de cada lado para o rei, dois para um senhor; o 禮記 diz que, de todos os ritos, o sacrifício é o mais importante.',
           f'{R} (p. 309): o Shijing (楚茨) descreve o sacrifício no templo: os bois e carneiros puros, a carne cozida e oferecida à porta do templo.'],
'Bell': [f'{E} (PDF p.45): os sinos de bronze, de início instrumentos de música, eram consagrados com o sangue de um animal (o 孟子, 梁惠王上: o boi levado "將以釁鐘", "para consagrar o sino com sangue"; conferido); {K} (p. 105): os sinos e vasos de um só túmulo nobre chegam a 200 kg.'],
'Mountain': [
f'{BW} (PDF p. 980): entre os oito deuses que os xamãs dos Shang invocavam estavam o Rio (河) e a Montanha (岳); os outros eram 帝, 社 (o solo), 風 (o vento), 旬 (a semana de dez dias), 東母 e 西母 (a Mãe do Leste e a do Oeste).',

f'{AW} (p. 56): o monte e a água juntos são o cosmos: a pintura de paisagem se chama 山水畫, "pintura de montes e águas"; 論語: "知者樂水，仁者樂山" (conferido).',
f'{G} e o Shijing (崧高: "維嶽降神，生甫及申"): "das montanhas sagradas desceram os espíritos que fizeram nascer os príncipes de 甫 e de 申"; montes e rios são intermediários do poder que ordena o país.',
             f'{G} (LIX, 草蟲): "陟彼南山，言采其蕨", "subo ao monte do sul a colher samambaia": subir o monte é um tema das festas e dos encontros.',
             f'{E} (PDF p.243): o culto dos cinco montes (五嶽), lugares de sacrifício desde a antiguidade.'],
'Head': [f'{R} (p. 17): a gente comum usava um pano dobrado e amarrado na cabeça; os jovens prendiam o cabelo em dois tufos; usavam-se grampos de osso (compare o grampo de 夫).'],
'Clothes': [f'{R} (p. 17): já nos Shang tecia-se uma espécie de damasco; a decoração ia nas bordas das roupas; as cores eram preto, branco, vermelho, azul, verde, amarelo e roxo.'],
'Sun': [
f'{A} (pp. 17 e 27): os Shang se ligavam ao sol, ao fogo, aos pássaros, à luz e à vida, e os Xia, no mito, eram o seu inverso: a água, os dragões, a lua, a escuridão e a morte. Os dez sóis, que saíam um por dia da árvore 扶桑, seriam os ancestrais dos reis Shang, cujos nomes de culto usam os dez dias da semana de dez dias (甲, 乙…).',

f'{W} (p. 542): os mitos do sol, registrados entre os Zhou do Leste e os Han, têm quatro temas: o sol se banha no 湯谷; mora numa árvore sagrada (扶桑 a leste, onde nasce; 若木 a oeste, onde se põe; um sol nos galhos de baixo, outro nos de cima); é filho de 羲和; e um herói abate os sóis a mais. Ele cita, entre as fontes, o 歸藏 (啓筮) através do comentário de 郭璞. Conferido: na nota de 郭璞 ao 山海經 (大荒南經, 卷15, no Wikisource), o 啓筮 diz 「空桑之蒼蒼，八極之既張，乃有夫羲和，是主日月，職出入，以為晦明」 e 「瞻彼上天，一明一晦，有夫羲和之子，出于湯谷」.',
f'Shijing (東方之日): "東方之日兮，彼姝者子，在我室兮……履我即兮", "o sol no leste: a bela moça está no meu quarto… pisa nos meus passos (即)". {G} (XLI) o lê como um canto de encontro.',
        f'{E} (PDF p.352): segundo Granet, um mito solar está nos fragmentos do 歸藏: 羲和, mãe dos sóis, que sobe pela amoreira oca no vale do nascer do sol (veja [[Tree]]).',
        f'{R} (p. 316): a noiva de 齊 parte ao entardecer (齊子發夕), a hora do 昏 de 婚.'],
'Seed': [
f'{AW} (pp. 99 ss.): 孟子 vê as virtudes como brotos (端) no coração: "惻隱之心，仁之端也", "a compaixão é o broto da humanidade" (公孫丑上; conferido). Todo ser vivo nasce, brota, floresce e dá fruto; 孔子: "苗而不秀者，有矣夫！秀而不實者，有矣夫！", "há o que brota e não floresce, há o que floresce e não dá fruto" (論語 子罕; conferido).',

f'{Y} (cap. 2, § 5): no 芣苢 ("采采芣苢"), colher a planta seria um encanto para conceber, por semelhança de som; a repetição do verso é a do encanto. {W} (p. 728): engolir algo (吞物) é um dos modos de conceber nos mitos.',
f'{G}: para conceber, uma mulher podia engolir um ovo ou uma semente, ou receber uma flor; o que contava era colhê-la ou recebê-la no lugar e no momento da festa.'],
'Flower': [
f'{Y} (cap. 2, § 5, "o encanto de amor e o tema da colheita"): os cantos do Shijing que repetem "colher" (采: 關雎, 卷耳, 芣苢, 采葛…) viriam de encantos: colher a planta era um ato mágico, para atrair o amado ou, no 芣苢, para conceber; ele compara com os ritos de amor das ilhas Trobriand descritos por Malinowski.',
f'{G} (I, 桃夭): "桃之夭夭，灼灼其華，之子于歸，宜其室家", "o pessegueiro em flor, brilhante: a moça vai se casar". As flores e as colheitas de plantas são temas das festas da primavera.'],
'Chariot': [f'{G} (XXXVI, 有女同車): "a moça sobe no mesmo carro", o carro do noivo que vem buscá-la; {K} (p. 108): o carro de madeira era a arma mais temível da Idade do Bronze; o bronze servia sobretudo ao rito e à guerra, "os dois grandes assuntos do Estado" (左傳, 成公 13: "國之大事，在祀與戎"; conferido).'],
'Water': [
f'{BW} (PDF pp. 494 e 981): os xamãs dos Shang invocavam o rio, 河, como um deus: os grandes rios eram a fonte da chuva, e 河 era invocado com 社, o deus do solo, pelas colheitas; as oferendas eram afundadas no rio. Ela cita um osso oracular: "禾于河，尞三牢，沉三牛", "[pedir] a colheita ao Rio: queimar três bois do curral, afundar três bois" (a inscrição existe: na descrição de uma foto de osso oracular na Wikimedia Commons, "Orakelknochen.JPG", o texto é 「辛未貞：𠦪禾于河，尞三牢，沉三牛，宜牢」, ao lado de 「𠦪禾于高且，尞五十牛」, "pedir a colheita ao ancestral 高祖: queimar cinquenta bois"; a fonte da transcrição e o número do osso não foram conferidos).',

f'{AW} (cap. 1 e 2): a água e as plantas seriam as "metáforas-raiz" do pensamento chinês antigo, de todas as escolas: a água que corre sempre da fonte, que segue o seu leito, que desce, que é mole e vence o duro, que parada fica clara e reflete. 孟子: "人性之善也，猶水之就下也", "a bondade da natureza humana é como a água que corre para baixo" (告子上; conferido).',
f'{AW} (p. 90): o 老子 fala de limpar o "espelho escuro" (玄鑒): o espelho de água, escuro como a água funda, é o coração, que deve ficar limpo e parado.',
f'{G} (L, 匏有苦葉: "濟有深涉，深則厲，淺則揭"): atravessar o vau, "na água funda, molhe a roupa; na rasa, levante-a": a travessia do rio é um dos grandes temas das festas da primavera (compare o 利涉大川 do Zhouyi).',
          f'{E} (PDF p.393): a água é yin, o norte, o preto; o 洪範 diz "水曰潤下", "a água umedece e desce".'],
'Staff': [f'{G} (apêndice, de fonte tardia): uma lenda conta que uma mulher concebeu no meio de um rio, tocada por um bastão que boiava.'],
'Dance': [
f'{WY} (《說舞》, p. 180): partindo de uma dança dos aborígines australianos, a dança primitiva teria quatro fins: pôr em movimento toda a vida do grupo, exprimir a vida pelo ritmo, afirmar a vida (a caça, a guerra, o amor) e protegê-la, unindo o grupo.',
f'{R} (p. 346): a dança 萬, com flautas e plumas de faisão (Shijing, 簡兮: "左手執籥，右手秉翟"), era uma cerimônia de sacrifício; e o Shijing (宛丘: "坎其擊鼓，宛丘之下，無冬無夏，值其鷺羽"), a dança com a pluma de garça. O [[Hex53]] diz das penas do ganso: "其羽可用為儀".',
          f'{K} (p. 47): os 巫, os xamãs da China antiga, dançavam para fazer descer os espíritos, e faziam chover.',
          f'{G}: os mestres de dança do 周禮 dirigiam a dança das plumas nas cerimônias da seca.'],
'Plough': [
f'{WY} (p. 70): a pegada de 姜嫄 seria uma dança que imita a lavra (象耕), feita no altar do sacrifício ao céu (veja [[Foot]]).',
f'{R} (p. 421): o 繫辭 diz que 神農 talhou a madeira para fazer o arado e ensinou a lavra, a partir do [[Hex42]].',
           f'{K} (p. 65): nos ossos oraculares, o caractere 物 (o animal de pelo mesclado, para o sacrifício) às vezes se confunde com 犁, "arado" (李孝定).',
           'O 籍, o campo que o rei lavra no rito da primavera, aparece já no 國語 (周語上): "宣王即位，不籍千畝", e 虢文公 censura o rei por isso (conferido no texto baixado).'],
'Shell': ['O cauri (貝) foi dinheiro e presente de prestígio nas dinastias Shang e Zhou; por isso 貝 aparece nos caracteres de riqueza (資, 財, 貨).'],
'Vase': [
f'{WY} (《伏羲考》, pp. 48-52): nos mitos do dilúvio dos povos do sul (Miao, Yao e outros), um irmão e uma irmã se salvam numa cabaça e depois geram a humanidade; a cabaça é o centro do mito, e os homens saem dela. Para ele, 伏羲 e 女媧 seriam a própria cabaça: o nome 包犧 seria 匏瓠, "cabaça", e 女媧 teria feito o 笙, o órgão de boca feito de cabaça.',

f'{W} (p. 737): chama de "culto da cavidade" (空腔崇拜) a veneração de coisas ocas: a gruta, a cabaça, a caixa de madeira, o pote, o barco, o tambor, o ovo, a amoreira oca (空桑). A cavidade seria o ventre que guarda o embrião; ele resume também os estudos sobre a cabaça como útero e o "universo em forma de pote" de 小南一郎.',
f'{K} (p. 101): 容庚 classificou os bronzes rituais dos Shang e dos Zhou em vasos de comida, de vinho, de água e instrumentos de música; havia muitos outros, de cerâmica, madeira, cestaria e laca.'],
}
