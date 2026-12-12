#!/usr/bin/env python3
"""Writes content/symbols/*.md from the data below (summaries of the three symbol dictionaries,
made by reading srcmat/symbols/digest*.txt / research/tools/symdict.py), and the index page:
X.md (the titles), X.pt-br.md (from S and china.py) and X.en.md (from en.py, the English of the same items).
Run: python3 research/symbols/pages.py"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'symbols')
C, P, T = '[[Cirlot]]', '[[Chevalier Gheerbrant]]', '[[Chetwynd]]'

S = [
('Tree', 'Árvore', [('乘', 'a pessoa em cima da árvore 木'), ('困', 'a árvore dentro do cercado')],
 [(C, 'verbete tree', 'um dos símbolos tradicionais mais essenciais: a vida do cosmo, a sua consistência, crescimento e renovação. Muitos povos têm uma árvore sagrada (o carvalho dos celtas, o freixo dos escandinavos, a figueira da Índia), e muitos deuses têm a sua árvore.'),
  (P, 'p. 1025', 'segue Mircea Eliade: todas as leituras partem da ideia do cosmo vivo, que se regenera sem parar. A árvore liga os três níveis do mundo: as raízes no mundo de baixo, o tronco na terra, a copa no céu. É o símbolo da verticalidade, e também do ciclo de morte e renascimento (a árvore que perde e recupera as folhas).'),
  (T, 'PDF p.423', 'a força intermediária que une os três reinos. As raízes descem ao mundo de baixo, onde estão os mortos e o passado; o tronco é o Um de onde saem os Muitos galhos; os pássaros nos galhos podem ser os pensamentos conscientes. Subir na árvore é o meio mais antigo de subir: a ascensão degrau a degrau.')],
 ['Chevalier & Gheerbrant: na China, a árvore 建木 (Kien Mu) cresce no centro do mundo; ao meio-dia não faz sombra nem eco.'],
 ['乘: nos ossos, a pessoa está em cima da árvore, e o sentido é "subir, montar". É a imagem que Chetwynd descreve: subir na árvore como a forma mais antiga de ascensão.',
  '困: a árvore presa no cercado; se a árvore é a vida que cresce, o desenho mostra essa vida contida, sem espaço (mas para 俞樾 o desenho é a trave da porta, veja [[Door]]).']),

('Horse', 'Cavalo', [('馬', 'o cavalo de perfil, com a crina'), ('乘', 'nas tiras de Chu, subir ao carro de cavalos')],
 [(C, 'verbete horse', 'símbolo muito complexo. Eliade o liga aos ritos funerários; para outros, é o movimento cíclico do mundo, as forças cegas do caos primordial; Diel: os desejos e instintos intensos. Jung chegou a pensar que o cavalo representa a mãe, "a mãe dentro de nós": o lado mágico do homem, a compreensão intuitiva.'),
  (P, 'p. 515', 'em todo o mundo, o cavalo está ligado, no começo, às trevas e ao mundo subterrâneo, de onde sai galopando como o sangue nas veias; leva tanto a morte quanto a vida. Os analistas fizeram dele um símbolo da psique não humana, vizinho do arquétipo da Mãe. É também o guia das almas: na Ásia, o cavalo do morto era sacrificado para conduzir a alma do dono.'),
  (T, 'PDF p.224', 'a energia, em todos os níveis, da que move o cosmo à do motor de um carro. Os atributos do cavalo dizem de que energia se trata; a energia está em harmonia ou em conflito, por isso o cavalo é símbolo da relação certa ou da guerra.')],
 ['Chevalier & Gheerbrant: na tradição chinesa antiga, os candidatos à iniciação eram chamados de "cavalos novos".'],
 []),

('Woman', 'Mulher', [('女', 'a mulher ajoelhada, com as mãos cruzadas'), ('如', 'a mulher e a boca'), ('婚', 'a mulher e o sol que se põe'), ('媾', 'a mulher e os peixes'), ('婦', 'a mulher e a vassoura')],
 [(C, 'verbete woman', 'corresponde ao princípio passivo da natureza. Tem três aspectos: a sereia que desvia o homem do caminho; a mãe, a Grande Mãe, ligada às águas sem forma e ao inconsciente; e a amada desconhecida, a anima da psicologia de Jung. Jung diz que os antigos viam a mulher como Eva, Helena, Sofia ou Maria (o impulso, a emoção, o intelecto, a moral).')],
 [],
 ['Nos ossos, 女 é sempre a mulher ajoelhada: a postura do rito e do trabalho em casa, mais do que um tipo psicológico. Os dicionários de símbolos falam da mulher em geral; o desenho chinês fixa uma postura.']),

('Child', 'Criança', [('子', 'a criança de cabeça grande, agitando os braços'), ('字', 'a criança sob o teto')],
 [(C, 'verbete child', 'símbolo do futuro, oposto ao velho (o passado); mas também a simplicidade nova que o velho transformado alcança. Para Jung, as crianças dos sonhos e dos mitos são forças formadoras do inconsciente, benéficas e protetoras; a criança é o fruto da união do inconsciente com a consciência, e sonha-se com ela quando uma grande mudança interior se aproxima. A criança divina que resolve enigmas é uma figura arquetípica.'),
  (P, 'p. 189', 'a infância é a inocência, o estado anterior à queda, a espontaneidade: é o sentido que lhe dão os taoístas ("apesar da idade, você tem o frescor da infância", Zhuangzi, cap. 6).'),
  (T, 'PDF p.95', 'a criança é dependente e vulnerável, e pode guardar desejos primitivos que precisam ser transformados devagar à luz da consciência. Cada deus representado como criança é uma função da psique ainda em estado primordial.')],
 ['Chevalier & Gheerbrant citam o [[Zhuangzi]] (cap. 6) e o Laozi: o sábio volta a ser como a criança recém-nascida.'],
 []),

('Cauldron', 'Caldeirão', [('貞', 'nos primeiros ossos, o caldeirão de bronze 鼎, usado pelo som')],
 [(C, 'verbete cauldron', 'como o crânio, é o recipiente das forças de transmutação e germinação; mas, aberto em cima, mostra as forças da natureza. Os caldeirões míticos dos celtas ficam no fundo do mar ou dos lagos: o caldeirão se junta ao símbolo da água, veículo da vida.'),
  (P, 'p. 165', 'o grande recipiente de metal para ferver e cozinhar, e também das poções mágicas. Entre os celtas, é o caldeirão da abundância, que nunca se esvazia e é também conhecimento sem limite; e o caldeirão do renascimento, onde os mortos voltam à vida.')],
 [],
 ['O 鼎 era o vaso dos sacrifícios e das oferendas aos ancestrais, e um sinal do poder legítimo. Se 貞 foi escrito com o 鼎 só pelo som, o símbolo não diz nada sobre a palavra; mas o caldeirão onde a matéria se transforma sob o fogo é uma imagem forte para pensar o 貞 (interpretação nossa, a discutir).']),

('Moon', 'Lua', [('恆', 'a lua entre duas linhas (亙)'), ('夙', 'a pessoa com as mãos estendidas para a lua'), ('有', 'para o 說文, a lua (o [[CUHK Lexis]] diz que é a carne)')],
 [(C, 'verbete moon', 'símbolo amplo e complexo. A lua mede o tempo, ligada às marés e ao ciclo da mulher; ligada à noite, que é materna, envolvente, inconsciente, protetora e perigosa; a sua luz pálida só ilumina pela metade. As fases da lua (crescer, minguar, desaparecer) são o centro do símbolo.'),
  (P, 'p. 669', 'a lua não tem luz própria, reflete a do sol, e muda de forma: por isso é a dependência, o princípio feminino, a mudança periódica e a renovação. É o símbolo dos ritmos da vida: nasce, cresce, morre e volta.'),
  (T, 'PDF p.284', 'a luz mais suave, que une: a função sentimento e o inconsciente coletivo, os dois femininos; também a imaginação. Ao contrário da luz dura do sol, que separa, a luz da noite faz a mediação entre claro e escuro e reúne os elementos dispersos da personalidade.')],
 [],
 ['恆: o 說文 cita o Shijing, "如月之恆", "como a lua constante". A lua é constante justamente porque muda e volta sempre: o mesmo paradoxo que os dicionários descrevem (a lua como renovação periódica).',
  '夙: a pessoa diante da lua, ainda de noite; para 趙誠, um sacrifício à lua.']),

('Bird', 'Pássaro e ninho', [('西', 'o ninho (ou o pássaro sobre o ninho, para o 說文)'), ('不', 'para o 說文, o pássaro que sobe e não desce')],
 [(C, 'verbete bird', 'todo ser alado é símbolo de espiritualização. Para Jung, o pássaro é um animal benéfico: os espíritos ou anjos, a ajuda sobrenatural, os pensamentos e os voos da fantasia. Nos Upanishads, dois pássaros na mesma árvore: um come o fruto, o outro só olha (a alma individual e o espírito).'),
  (P, 'p. 85', 'pelo voo, os pássaros ligam o céu e a terra; em grego, a palavra "pássaro" também queria dizer presságio, mensagem do céu. No taoísmo, os imortais tomam a forma de pássaros, pela leveza.')],
 ['Chevalier & Gheerbrant: na literatura chinesa da época Han, os pássaros azuis são fadas, imortais e mensageiros do céu; o Caos (混沌) é um pássaro sem rosto, com seis pés e quatro asas; e, para os chineses antigos, o pássaro que destrói o próprio ninho anuncia desordem no império.'],
 ['西: o pássaro que volta ao ninho ao pôr do sol (o 說文) une dois símbolos: o oeste como fim do dia (veja [[Sun]]) e o ninho como o abrigo para onde se volta.']),

('Arrow', 'Flecha', [('疾', 'a pessoa atingida pela flecha 矢 (ou a flecha veloz)')],
 [(C, 'verbete arrow', 'a arma de Apolo e Diana, a luz do poder supremo; na Grécia e na América antiga, os raios do sol.'),
  (P, 'p. 43', 'como ferramenta, a flecha simboliza a penetração e a abertura; também o poder do pensamento que esclarece, e a rapidez.')],
 ['Chevalier & Gheerbrant ([[Sun]]): os chineses acreditavam que o calor excessivo do sol devia ser destruído a flechadas (a lenda de 羿, que abateu nove dos dez sóis).'],
 ['疾: as duas leituras do desenho (a flecha veloz, ou a pessoa ferida pela flecha) correspondem aos dois lados do símbolo: a rapidez e o golpe que penetra. A doença (o outro 疾) vem de fora, de repente, como uma flecha (interpretação nossa).']),

('Broom', 'Vassoura', [('婦', 'a vassoura 帚; nos ossos, 帚 sozinho já é 婦')],
 [(P, 'p. 125', 'embora seja um objeto humilde da casa, a vassoura é sinal de um poder sagrado: nos templos antigos, varrer era um ato de culto, e só quem tinha as mãos puras podia limpar o chão.')],
 [],
 ['婦: nos ossos oraculares, as 婦 são as esposas do rei, que dirigiam ritos e até campanhas; a vassoura pode ser a do templo (a limpeza ritual que Chevalier & Gheerbrant descrevem) e não só a da casa (interpretação nossa, a discutir).']),

('Flag', 'Bandeira', [('旅', 'o mastro com a bandeira 㫃, com as pessoas embaixo')],
 [(C, 'verbete flag', 'a bandeira vem dos emblemas totêmicos. O que importa não é a figura, mas que está sempre no alto de um mastro: elevar a figura acima do nível comum é exaltá-la.'),
  (P, 'p. 65', 'todas as sociedades organizadas têm os seus estandartes, sempre num lugar alto; são o sinal da autoridade e o ponto de reunião. No taoísmo, as bandeiras chamam os espíritos e os elementos e protegem.')],
 ['Chevalier & Gheerbrant: na China antiga, os estandartes não eram só emblemas dos grupos ou dos chefes, mas possuíam o espírito deles; nas sociedades secretas, as bandeiras substituíam os ancestrais.'],
 ['旅: a gente reunida sob o estandarte do clã. Se o estandarte trazia o espírito do clã (Chevalier & Gheerbrant), o 旅 é a viagem feita sob essa proteção.']),

('Fish', 'Peixe', [('媾', 'em 冓, dois peixes boca contra boca (孫雍長)')],
 [(C, 'verbete fish', 'o peixe é um ser psíquico, um movimento que penetra nas coisas de baixo, no inconsciente. Pela ligação entre o mar e a Grande Mãe, alguns povos o tiveram por sagrado. É também a fertilidade.'),
  (P, 'p. 383', 'símbolo da água, onde vive; do nascimento e do renascimento.'),
  (T, 'PDF p.169', 'o conteúdo mais precioso da vida, que só se alcança pelas emoções (o mar) ou pela intuição (a água doce); os peixes são os tesouros das águas, que simbolizam a psique e o inconsciente.')],
 ['Chevalier & Gheerbrant: na China, os peixes eram símbolo de sorte, e, com as garças (a longevidade), de felicidade. [[Cirlot]]: o peixe como fertilidade aparece entre os babilônios, os fenícios, os assírios e os chineses.',
  '聞一多 (citado no [[CUHK Lexis]], na página de 媾) mostrou que o peixe é a imagem do par amoroso no Shijing e nas canções populares.'],
 []),

('House', 'Casa e teto', [('字', 'a criança sob o teto 宀'), ('寇', 'a pessoa atacada dentro de casa'), ('亨', 'o templo sobre a plataforma'), ('復', 'em 复, a casa escavada com as entradas')],
 [(C, 'verbete house', 'a casa é ligada ao corpo e ao pensamento humano, como confirmaram os psicanalistas: nos sonhos, a casa representa as camadas da psique; o porão é o inconsciente e os instintos, a cozinha é o lugar da transformação.'),
  (P, 'p. 529', 'como as cidades e os templos, a casa está no centro do mundo e é uma imagem do universo.')],
 ['Chevalier & Gheerbrant: a casa tradicional chinesa (明堂) era quadrada, com a entrada a leste e o quarto do dono virado para o sul, como o imperador no palácio, com um buraco no teto e uma cisterna no chão: um eixo que atravessa os três mundos.'],
 ['字: a criança sob o teto é "gerar, criar"; 寇: a violência dentro de casa é o "salteador". O mesmo teto é abrigo num caractere e lugar da agressão no outro.']),

('Jade', 'Jade', [('班', 'duas peças de jade 玨, com a faca no meio'), ('吉', 'para alguns, a placa de jade 圭 sobre a boca')],
 [(C, 'verbete jade', 'na tradição chinesa, o jade tem por natureza a qualidade da imortalidade; aparece nos ritos desde o terceiro milênio antes da nossa era. O 周禮 lista seis objetos rituais de jade (璧, 琮, 琥, 璜, 圭, 璋); o 璧, o disco furado, é o céu.'),
  (P, 'p. 547', 'como o ouro, o jade é carregado de yang, a energia cósmica: daí as suas qualidades solares, imperiais e indestrutíveis. Na ordem social, era a soberania e o poder; na medicina, uma panaceia; para os taoístas, garantia a imortalidade; por isso o seu lugar nos enterros.')],
 ['As duas obras falam da China. [[Cirlot]] data o 周禮 do século XII AEC, o que não se sustenta: o texto é bem posterior (Reinos Combatentes ou Han).'],
 ['班: o jade de sinal cortado em dois, cada metade com uma das partes, é um pacto. O jade "indestrutível" (Chevalier & Gheerbrant), partido de propósito, torna-se a prova de um laço que dura.']),

('Basket', 'Cesto e peneira', [('其', 'a peneira de bambu 𠀠, para joeirar o grão'), ('匪', 'o cesto 匚'), ('僕', 'o servo que segura o cesto de lixo')],
 [(C, 'verbete basket', 'para Jung, o cesto é o corpo materno. Sêmele, grávida de Baco, foi posta num cesto e lançada ao rio.'),
  (P, 'p. 69 e p. 1117', 'o cesto é sinal de senhorio no hieróglifo egípcio, e os mortos eram postos em cestos (Ísis junta os pedaços de Osíris num cesto). A peneira de joeirar separa o grão bom da palha: é o símbolo da escolha, do julgamento ("ele tem a pá na mão, limpará a sua eira", Lucas 3:17), da iniciação e da predestinação.')],
 [],
 ['其: a peneira que separa o grão da palha é a escolha (Chevalier & Gheerbrant). É curioso que este desenho tenha virado 其, a palavra que aponta, "esse, aquele", que destaca uma coisa das outras (interpretação nossa).']),

('Knife', 'Faca e lâmina', [('利', 'a faca 刀 que corta o grão'), ('解', 'nas tiras de Chu, a faca que separa o chifre do boi'), ('班', 'a faca entre os dois jades'), ('童', 'a lâmina 辛 sobre o olho'), ('僕', 'a lâmina 辛 sobre a cabeça')],
 [(C, 'verbete knife', 'o contrário da espada: a lâmina curta é a força dos instintos, a longa a altura espiritual. Ligada à vingança e à morte, mas também ao sacrifício.'),
  (P, 'p. 573', 'como toda ferramenta de corte, o princípio ativo que transforma a matéria passiva.')],
 ['Chevalier & Gheerbrant: na China, as facas eram emblemas da lua, por serem curvas e porque "cortam" como a lua minguante.'],
 ['利, 解, 班: nos três, a faca separa (o grão do pé, o chifre do boi, as duas metades do jade); é o princípio ativo que transforma a matéria (Chevalier & Gheerbrant). Em 童 e 僕, a lâmina é outra coisa: a marca da punição.']),

('Ox', 'Boi e chifre', [('解', 'as mãos (ou a faca) que tiram o chifre 角 do boi 牛')],
 [(C, 'verbete ox', 'o boi é o símbolo das forças cósmicas; e também do sacrifício, do sofrimento, da paciência e do trabalho. Na Grécia e em Roma, atributo da agricultura e da fundação.'),
  (P, 'p. 729 e p. 513', 'em contraste com o touro, o boi é bondade, tranquilidade, força pacífica, o poder do trabalho e do sacrifício. O chifre é eminência, elevação: o poder do animal que o tem.')],
 ['Chevalier & Gheerbrant: os bois eram montaria dos sábios, como Laozi na viagem para o oeste; na China antiga, um boi de barro, figura do frio (yin), era jogado para fora de casa na primavera para renovar a natureza (o 土牛 dos ritos da primavera).'],
 ['解: tirar o chifre do boi, a força e o poder do animal, é "desfazer, soltar". O boi era a vítima dos grandes sacrifícios; o desenho pode ser o do corte da vítima (interpretação nossa).']),

('Wheat', 'Trigo e grão', [('來', 'o pé de trigo'), ('年', 'a pessoa que leva o grão colhido'), ('利', 'o grão 禾 cortado pela faca')],
 [(P, 'p. 1097', 'o trigo é antes de tudo o alimento; com o vinho e o óleo, era oferenda ritual entre os israelitas. A semente que morre para dar fruto ("se o grão de trigo não morrer…") é o ciclo da vida e da morte (veja [[Seed]]).')],
 ['Chevalier & Gheerbrant: os chineses antigos rezavam a 后稷 (Hou Ji), o Príncipe das Colheitas, pelo trigo e pela cevada.',
  'O próprio 說文 diz que o 來 é o trigo "que veio do céu", dado aos Zhou como bom augúrio (veja 來).'],
 ['來: o trigo que "vem" (do céu, ou do oeste) é o alimento como dádiva: o mesmo desenho dá "vir".']),

('Hand', 'Mão', [('得', 'a mão que pega a concha'), ('有', 'a mão que segura a carne'), ('丈', 'a mão com o bastão ou a medida'), ('夙', 'as mãos estendidas para a lua'), ('寇', 'a mão com o bastão'), ('其', 'nos bronzes, as mãos que seguram a peneira'), ('僕', 'as mãos com o cesto')],
 [(C, 'verbete hand', 'no Egito, a mão é manifestação, ação, doação. A posição das mãos diz uma atitude: a mão erguida é a voz e o canto, as duas mãos juntas o casamento místico (a individuação de Jung). Para Jung, a mão tem um sentido gerador.'),
  (P, 'p. 465', 'a mão exprime a ação, o poder, o domínio. Nas línguas do Extremo Oriente, "pôr a mão" e "tirar a mão" querem dizer começar e terminar um trabalho.'),
  (T, 'PDF p.204', 'o homem inteiro em miniatura, o mapa da vida e da psique (a quiromancia).')],
 ['Chevalier & Gheerbrant: na China, a direita corresponde em geral à ação, e a esquerda à não-ação e à sabedoria (Laozi, cap. 31).'],
 ['Nos desenhos chineses, a mão quase sempre segura alguma coisa: é o que ela segura (a concha, a carne, o bastão, a peneira) que faz o sentido. É a mão como ação, que os dois dicionários descrevem.']),

('Shell', 'Concha', [('得', 'a concha 貝 na mão'), ('資', 'a concha 貝, os bens'), ('貞', 'o 貝 de hoje, que vem do caldeirão 鼎')],
 [(C, 'verbete shell', 'um dos oito emblemas de boa sorte do budismo chinês, sinal de viagem próspera; o favor vem da ligação da concha com a água, fonte da fertilidade. Ligada à lua e à mulher; Afrodite nasce de uma concha.'),
  (P, 'p. 871 e p. 239', 'as conchas lembram as águas onde se formam e o órgão sexual feminino: fertilidade, e daí prosperidade e sorte. O cauri, mais que qualquer outra, foi moeda por séculos, no Extremo Oriente e depois na África, e amuleto.')],
 ['Chevalier & Gheerbrant: os chineses quase sempre representavam os imperadores com uma concha.',
  'Fato do lado chinês: o cauri (貝) foi dinheiro e presente de prestígio nas dinastias Shang e Zhou; por isso 貝 aparece nos caracteres de riqueza (資, 財, 貨).'],
 []),

('Eye', 'Olho', [('德', 'o olho com a linha reta em cima (直)'), ('童', 'o olho atingido pela lâmina'), ('懷', 'o olho com lágrimas, envolvido pela roupa')],
 [(C, 'verbete eye', 'Plotino: o olho não veria o sol se não fosse, de certo modo, um sol. Ver é um ato espiritual, compreender. Muitos olhos são a desintegração da psique; Jung vê no olho o seio materno, e na pupila a "criança".'),
  (P, 'p. 361', 'o olho, órgão da visão, é quase em toda parte o símbolo da percepção intelectual: o olho do corpo, o "terceiro olho" de Shiva, e o "olho do coração".')],
 ['Chevalier & Gheerbrant: no taoísmo, o sol e a lua são os dois olhos de 盤古 (P\'an-ku, o gigante cujo corpo virou o mundo) ou de Laozi divinizado.'],
 ['德: o olho e a linha reta, "olhar reto", no caminho, e depois com o coração: o ver que se torna conduta. 童: o olho ferido (ou cego), o contrário do ver; o 瞳 "pupila", "a criança do olho", lembra a pupila-criança de Jung (interpretação nossa).']),

('Heart', 'Coração', [('恆', 'o coração 心 ao lado da lua'), ('懷', 'o coração ao lado do olho em lágrimas'), ('德', 'nos bronzes, o coração sob o "olhar reto"')],
 [(C, 'verbete heart', 'o centro do corpo, entre o cérebro e o sexo. Os egípcios só deixavam o coração na múmia, centro indispensável na eternidade. No pensamento tradicional, o coração é a sede da inteligência.'),
  (P, 'p. 479', 'o centro do ser. Todas as civilizações tradicionais põem nele o intelecto e a intuição, não só os sentimentos.')],
 ['Chevalier & Gheerbrant: no 黃帝內經, o coração é o órgão rei, a morada do espírito (神), ligado à terra e ao número cinco por estar no centro.',
  'Fato do lado chinês: nos textos antigos, 心 é ao mesmo tempo o coração e a mente, o lugar onde se pensa.'],
 ['O 心 entra em 德 e 恆 só nos bronzes, como se a palavra passasse do gesto visível (o olhar reto, a lua constante) para o interior (interpretação nossa).']),

('Crossroads', 'Caminho e encruzilhada', [('德', 'o 彳 (metade da encruzilhada 行)'), ('往', 'o 彳 dos bronzes'), ('復', 'o 彳, o caminho de ir e voltar'), ('得', 'o 彳, o caminho onde se obtém')],
 [(P, 'p. 257', 'a encruzilhada é símbolo universal: o cruzamento de dois caminhos é o centro do mundo para quem está ali. É lugar de revelações, de espíritos que precisam ser apaziguados; lá se erguiam altares e pedras. É a passagem de um mundo para outro, da vida para a morte. Para Jung, a encruzilhada é um símbolo materno e a união dos opostos; Hermes, guia das almas, é o deus das encruzilhadas.')],
 [],
 ['行 é a encruzilhada vista de cima; 彳 é a sua metade. Nos caracteres, ela quer dizer "caminho, andar". 德 tem o olhar reto no meio da encruzilhada: o lugar onde se escolhe o caminho (interpretação nossa).']),

('Foot', 'Pé', [('往', 'o pé 止 sobre 王'), ('咎', 'o pé que desce sobre a pessoa'), ('復', 'o pé 夂 sob a casa')],
 [(C, 'verbete foot', 'símbolo ambivalente: para Jung, o pé liga o homem diretamente à realidade da terra; para Diel, o pé é a alma, porque sustenta o homem de pé.'),
  (P, 'p. 397', 'as pegadas: o Buda que mede o universo com sete passos para cada lado, Vishnu com três passos (a terra, o espaço do meio e o céu). As pegadas de Deus e dos santos são veneradas na terra.')],
 ['Chevalier & Gheerbrant citam a pegada do 真人, o "homem verdadeiro" da tradição chinesa.',
  'Fato do lado chinês: o Shijing (大雅, 生民) conta que a mãe dos Zhou, 姜嫄, concebeu ao pisar na pegada do deus: "履帝武敏歆" (conferido no texto baixado).'],
 ['Nos desenhos, o pé diz a direção: virado para cima é ir (往), virado para baixo é vir ou chegar (各, 咎). Em 咎, o pé que vem sobre a pessoa é a desgraça que "chega".']),

('Abyss', 'Cova e abismo', [('凶', 'a cova 凵 com algo cruzado caído dentro')],
 [(C, 'verbete abyss', 'duplo sentido: a profundidade e a inferioridade, e a atração do abismo vem de os dois andarem juntos. Os povos antigos viram o abismo em fendas da terra, no fundo dos mares ou além do horizonte.'),
  (P, 'p. 3', 'o sem fundo: o caos antes do tempo e o inferno do fim. Na psique, a indeterminação da infância e a dissolução da personalidade. Jung o liga ao arquétipo da mãe, que inspira amor e medo.'),
  (T, 'PDF p.21', 'o abismo de água doce sob a terra é a fonte de todos os rios e da sabedoria (Ea, na Mesopotâmia): uma fonte de vida abaixo da superfície, acessível à intuição.')],
 [],
 ['凶: o desenho mostra o lado de baixo do abismo, a cova onde se cai; o 說文 explica 凶 como "o mau" por essa queda.']),

('Door', 'Porta', [('所', 'a porta de uma folha 戶, com o machado'), ('困', 'para 俞樾, a moldura da porta com a trave')],
 [(C, 'verbete door', 'símbolo feminino, que tem tudo do buraco, porque dá acesso a ele: o contrário do muro. A porta do templo e o altar são como a circunferência e o centro.')],
 [],
 ['所: o machado guardado à porta é o "lugar" (所) da casa, o que é próprio dela. 困: a porta trancada pela trave; a passagem fechada.']),

('Axe', 'Machado', [('所', 'o machado 斤 junto à porta'), ('吉', 'para alguns, o machado 士 sobre a boca')],
 [(C, 'verbete axe', 'o poder da luz; equivale à espada, ao martelo e à cruz. O machado de duas lâminas, do Mediterrâneo à Índia, liga-se ao sacrifício.'),
  (P, 'p. 59', 'o machado cai rápido como o raio e solta faíscas: por isso todas as culturas o ligam ao trovão, à chuva e à fertilidade. Para o psicólogo, é a intervenção que corta e cria o indivíduo.')],
 ['Chevalier & Gheerbrant: os chineses da dinastia Tang chamavam os machados de pedra de "pedras do trovão", caídas do céu; e um antigo costume chinês liga o machado ao casamento (o Shijing, 豳風, 伐柯: "伐柯如何？匪斧不克。取妻如何？匪媒不得", "como se corta um cabo de machado? sem machado, não se pode; como se toma uma esposa? sem casamenteiro, não se consegue"; conferido no texto baixado).'],
 ['吉: o machado de jade era o sinal do poder do chefe (o 王 também é, nos bronzes, uma lâmina de machado). Um machado sobre a boca ou o recipiente pode ser a palavra com autoridade, ou a oferta guardada (interpretação nossa).']),

('Mouth', 'Boca e língua', [('言', 'a língua que sai da boca (ou a flauta)'), ('如', 'a boca junto à mulher'), ('吉', 'a boca, ou o recipiente, 口'), ('咎', 'o 口 de 各')],
 [(C, 'verbete mouth', 'nos hieróglifos egípcios, a boca é a fala e, por isso, a palavra criadora: a primeira emanação do poder de criar. Jung liga a boca ao fogo: os dois vêm da energia psíquica (mana).'),
  (P, 'p. 685 e p. 1013', 'por onde passam o sopro, a palavra e o alimento: a força criadora, o sopro da alma. Mas a boca que constrói também destrói. A língua é uma chama, ágil e da mesma forma; pode criar ou aniquilar; é comparada ao fiel da balança: pesa e julga.')],
 [],
 ['言: a língua saindo da boca é a palavra que "sai" (鄭樵); para 郭沫若, a boca que sopra a flauta. Nas duas leituras, a boca é o sopro que se torna som, o que os dois dicionários descrevem.']),

('Skeleton', 'Ossos e esqueleto', [('死', 'a pessoa diante dos ossos descarnados 歺')],
 [(C, 'verbete skeleton', 'a personificação da morte; na alquimia, o negro, a putrefação, a separação dos elementos.'),
  (P, 'p. 887', 'não é a morte como fim, mas uma morte dinâmica, que anuncia e abre uma vida nova. O esqueleto sabe os segredos do além; nos sonhos, anuncia um acontecimento que vai transformar a vida.')],
 [],
 ['死: a pessoa ajoelhada diante dos ossos é quem fica (o enterro em dois tempos: primeiro a carne se desfaz, depois os ossos são recolhidos). A morte, no desenho, é vista por quem a cuida.']),

('Temple', 'Templo', [('亨', 'o templo dos ancestrais 亯, sobre a plataforma alta')],
 [(C, 'verbete temple', 'a palavra vem de uma raiz que quer dizer "dividir": os áugures etruscos dividiam o céu em quatro com duas linhas. O templo terrestre é imagem do templo celeste, feito pela ordem e pela orientação; é um arquétipo que os arquitetos imitaram.'),
  (P, 'p. 977', 'os templos são cópias terrestres dos arquétipos celestes e imagens do cosmo; o universo inteiro foi pensado como um templo, e os místicos fizeram da alma o templo do espírito.')],
 ['Chevalier & Gheerbrant: o Templo do Céu chinês tem o teto redondo, como o céu.'],
 ['亨 / 享: o templo é onde se oferece e onde os ancestrais "aceitam" a oferta (o 說文: 祭則鬼亯之). O símbolo do templo como lugar onde o céu e a terra se encontram dá um sentido a 亨 como comunicação (interpretação nossa, a discutir em [[元亨利貞]]).']),

('Bell', 'Sino', [('南', 'o instrumento oco, pendurado, de boca para baixo')],
 [(C, 'verbete bell', 'o som do sino é o poder criador; pendurado, participa de tudo o que fica entre o céu e a terra; pela forma, liga-se à abóbada celeste.'),
  (P, 'p. 81', 'na Índia, a audição e o som, eco da vibração primordial; no islã, o som da revelação. Ouvir o sino é dissolver os limites da existência no tempo.')],
 ['Chevalier & Gheerbrant: na China, o som do sino é posto na mesma categoria que o trovão, e junto com o do tambor.'],
 ['南: um instrumento oco e pendurado deu nome ao sul. Se o som do sino é o do trovão (Chevalier & Gheerbrant), o sul, lado do calor e do verão, teria um som (interpretação nossa).']),

('Mountain', 'Monte', [('師', 'o pequeno monte de terra 𠂤, onde as tropas acampam')],
 [(C, 'verbete mountain', 'altura, verticalidade, massa: a elevação do espírito; o eixo do mundo, que liga o céu e a terra.'),
  (P, 'p. 679 e p. 505', 'o monte é onde o céu e a terra se encontram, onde os deuses moram; o centro do mundo e o eixo. A colina é o primeiro lugar a sair do caos (no Egito), em escala humana.')],
 ['Chevalier & Gheerbrant: os imperadores chineses sacrificavam no alto dos montes (o 封禪 no 泰山), o 崑崙 é o monte-eixo da China, e os imortais taoístas subiam ao céu dos montes. [[Cirlot]]: o monte é o quarto dos doze emblemas imperiais chineses.'],
 ['師: o monte aqui é baixo, um morro de terra onde o exército acampa. É o monte como lugar de reunião e de defesa, não de ascensão.']),

('Head', 'Cabeça', [('元', 'a pessoa com a cabeça marcada'), ('寇', 'a pessoa de cabeça destacada (元), atacada')],
 [(C, 'verbete head', 'Platão: a cabeça humana é a imagem do mundo; o crânio, a meia esfera, é o céu. A cabeça é a unidade, a esfera.'),
  (P, 'p. 475', 'a força do princípio ativo: governar, legislar, iluminar. É a manifestação do espírito, contra o corpo; a cabeça é um microcosmo; tudo converge no símbolo do Um, da perfeição, do sol.')],
 [],
 ['元: a cabeça é o alto e o começo do corpo; o 說文 explica 元 como "o começo". O Um que Chevalier & Gheerbrant ligam à cabeça é também o sentido que os comentários dão a 元 (interpretação nossa).']),

('Clothes', 'Roupa', [('懷', 'a roupa 衣 que envolve o olho em lágrimas')],
 [(C, 'verbete clothes', 'o sentido da roupa depende do lugar onde é usada, do material e da cor.'),
  (T, 'PDF p.107', 'o corpo. Ou aquilo que separa o dentro do fora (sistemas, tabus, condicionamentos que afastam da experiência direta); ou a própria carne, as camadas de substância que fazem a experiência concreta.')],
 [],
 ['懷: a roupa que guarda o olho em lágrimas, o choro guardado junto ao peito: "trazer no seio", "sentir falta". A roupa é o que separa o dentro do fora (Chetwynd), e aqui guarda o que está dentro (interpretação nossa).']),

('Sun', 'Sol, aurora e crepúsculo', [('婚', 'em 昏, o sol que desce abaixo da pessoa: o entardecer'), ('邅', 'em 亶, 旦, o sol sobre o horizonte: a aurora'), ('西', 'o oeste, onde o sol se põe')],
 [(C, 'verbete sun, dawn e twilight', 'o sol vê tudo e sabe tudo: é o olho do deus do céu em muitos povos. A aurora é todo começo e despertar. O crepúsculo é a linha que une e separa os opostos; a tarde liga-se ao oeste, o lugar da morte.'),
  (P, 'p. 945, 275 e 1047', 'o sol dá a vida e queima. A aurora é a promessa e a esperança. O crepúsculo liga-se ao oeste, para onde o sol vai morrer: o fim de um ciclo e a preparação de outro; as grandes façanhas que mudam o mundo acontecem numa viagem para o oeste.'),
  (T, 'PDF p.405', 'o eu consciente, masculino: a força que traz luz, forma e ordem ao caos, que separa e distingue.')],
 ['Chevalier & Gheerbrant: os chineses acreditavam que o calor excessivo do sol devia ser destruído a flechadas (a lenda de 羿).'],
 ['婚: pelo rito, a noiva era recebida ao entardecer (昏), e a mulher é yin (o 說文). O crepúsculo como passagem de um estado a outro (Cirlot, Chevalier & Gheerbrant) cabe no casamento (interpretação nossa).']),

('Seed', 'Semente e broto', [('屯', 'para o 說文, o broto que fura a terra'), ('不', 'para alguns, as raízes sob o chão')],
 [(C, 'verbete seed', 'as forças latentes, ainda não manifestas, as possibilidades escondidas que justificam a esperança; o centro místico de onde sai cada ramo da árvore do mundo.'),
  (P, 'p. 841', 'a semente que morre e brota: a alternância da vida e da morte, do escondido e do manifesto; os mistérios de Elêusis.')],
 [],
 ['屯: o broto que faz força para sair da terra, "com dificuldade" (o 說文). É a semente no momento em que deixa de ser escondida (o [[Hex03]]: o começo difícil).']),

('Flower', 'Flor', [('不', 'para alguns, o cálice da flor 柎')],
 [(C, 'verbete flower', 'a flor é o passageiro, a primavera, a beleza; pela forma, o centro, e por isso uma imagem arquetípica da alma.'),
  (P, 'p. 393', 'princípio passivo; o cálice recebe a chuva e o orvalho do céu; a flor que sai da terra e da água é a manifestação. As flores são figuras arquetípicas da alma.')],
 ['[[Cirlot]] e Chevalier & Gheerbrant citam o 太乙金華宗旨 ("O segredo da flor de ouro", texto taoísta tardio, publicado por Richard Wilhelm e Jung em 1929).'],
 ['不: se o desenho é o cálice sem a flor (a base que a segura), a palavra "não" seria a flor que ainda não está (interpretação nossa).']),

('Chariot', 'Carro', [('旅', 'em alguns bronzes, o carro 車 sob a bandeira'), ('乘', 'nas tiras de Chu, subir ao carro')],
 [(C, 'verbete chariot', 'o carro e o ser humano: o cocheiro é o Self de Jung, o carro é o corpo, os cavalos a força da vida, as rédeas a inteligência e a vontade.'),
  (P, 'p. 183', 'na China, o carro era o mundo: o piso quadrado é a terra, o toldo redondo o céu, e o mastro entre eles o eixo do mundo.')],
 ['Chevalier & Gheerbrant: na China antiga, conduzir o carro era, com o tiro com arco, a prova da habilidade e da virtude dos príncipes (as "seis artes", 六藝).'],
 []),

('Water', 'Água', [('攸', 'para o 說文, a água que corre (para 劉釗, só enfeite)')],
 [(C, 'verbete water', 'a água é a origem da vida (os chineses fazem dela a morada do dragão). A psicologia moderna a lê como o inconsciente, o lado dinâmico e feminino da personalidade.'),
  (P, 'p. 1081', 'fonte de vida, meio de purificação e centro de regeneração. Mergulhar e sair sem se dissolver é morrer simbolicamente e renascer.'),
  (T, 'PDF p.440', 'sem água não há vida: a água é o símbolo da vida, o reino do possível; na psique, o inconsciente feminino que umedece e dá vida ao ego seco.')],
 [],
 []),

('Staff', 'Bastão', [('攸', 'a mão com o bastão 攴 junto à pessoa'), ('寇', 'a mão com o bastão'), ('丈', 'para 奚世榦, a mão que segura o bastão 杖')],
 [(C, 'verbete staff', 'duplo sentido: o apoio e o instrumento de punição.'),
  (P, 'p. 917', 'a arma (sobretudo mágica), o apoio do peregrino e do pastor, e o eixo do mundo.')],
 ['Chevalier & Gheerbrant: na China antiga, os bastões de pessegueiro afastavam as más influências no ano novo; os mestres taoístas são pintados com bastões vermelhos.'],
 ['攸, 寇: o bastão é o que bate (punição, violência); 丈: o bastão é o apoio e a medida do homem feito (丈夫). Os dois lados do símbolo que Cirlot descreve aparecem em caracteres diferentes.']),

('Dance', 'Dança', [('无', 'em 無, a pessoa que dança segurando algo')],
 [(C, 'verbete dance', 'a imagem do devir e da passagem do tempo (a dança de Shiva); toda dança é uma pantomima de metamorfose, que busca transformar o dançarino num deus; por isso é uma das formas mais antigas de magia.'),
  (P, 'p. 271', 'a dança é celebração e linguagem além das palavras.'),
  (T, 'PDF p.130', 'os fios de energia que põem ordem no caos; a dança em roda em volta do eixo do mundo.')],
 [],
 ['無: a mesma figura é "dançar" (舞) e "não haver" (無). A dança ritual (para a chuva, 雩) invocava o que falta; daí, talvez, a ligação (interpretação nossa, a discutir).']),

('Plough', 'Arado', [('利', 'para 屈萬里, a lâmina do arado 犁 e os torrões')],
 [(C, 'verbete plough', 'a fecundação: a terra é feminina, e arar é a união do princípio masculino e do feminino. O costume chinês do imperador que lavra o primeiro sulco liga-se a isso.'),
  (P, 'p. 761', 'arar era um ato sagrado, que tornava a terra fértil; a festa do primeiro sulco existia na China antiga e na Índia.')],
 ['Chevalier & Gheerbrant: antes do rito, o imperador da China pedia a chuva. Fato do lado chinês: o 籍, o campo que o rei lavra no rito da primavera, aparece já no 國語 (周語上): "宣王即位，不籍千畝", e 虢文公 censura o rei por isso (conferido no texto baixado).'],
 ['利: se o desenho é o arado (屈萬里), 利 é a terra aberta para dar fruto: o "benéfico" seria o que é fecundo (interpretação nossa).']),

('Vase', 'Vaso', [('即', 'a pessoa ajoelhada diante do vaso de grãos 皀')],
 [(C, 'verbete vase e vessel', 'o vaso cheio liga-se à planta da vida e à fertilidade; o recipiente em geral é o lugar onde as forças se misturam e dão origem ao mundo material, e daí a matriz feminina.'),
  (P, 'p. 1059', 'na Cabala, o vaso é o tesouro; o vaso alquímico é o lugar onde se dão os milagres, o ventre onde se forma o novo nascimento.')],
 [],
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

def english(fn, chars, dicts, china, ours, cn):
    """the English body of a symbol page, from en.py (the same items as the Portuguese, in the same order)"""
    e = EN[fn]
    for k, pt_items in (('chars', chars), ('dicts', dicts), ('china', china), ('ours', ours), ('cn', cn)):
        assert len(e[k]) == len(pt_items), f'en.py {fn}.{k}: {len(e[k])} items, the Portuguese has {len(pt_items)}'
    b = ['In the drawings: ' + '; '.join(f'{c} ({d})' for (c, _), d in zip(chars, e['chars'])) + '.', '',
         '## In the symbol dictionaries',
         "Readings from comparative mythology and Jung's psychology (the archetypes of the collective unconscious). They are interpretations, summarised by us.", '']
    b += [f'* {src} ({loc.replace("verbete", "entry").replace(" e ", " and ")}): {txt}' for (src, loc, _), txt in zip(dicts, e['dicts'])]
    if e['china']:
        b += ['', '## On China, in the dictionaries', 'What the dictionaries say about China was not checked in the Chinese sources, unless it is said.', '']
        b += [f'* {x}' for x in e['china']]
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
for fn, pt, chars, dicts, china, ours in S:
    b = ['Nos desenhos: ' + '; '.join(f'{c} ({d})' for c, d in chars) + '.', '',
         '## Nos dicionários de símbolos',
         'Leituras da mitologia comparada e da psicologia de Jung (os arquétipos do inconsciente coletivo). São interpretações, resumidas por nós.', '']
    b += [f'* {src} ({loc}): {txt}' for src, loc, txt in dicts]
    if china:
        b += ['', '## Sobre a China, nos dicionários', 'O que os dicionários dizem da China não foi conferido nas fontes chinesas, salvo quando está dito.', '']
        b += [f'* {x}' for x in china]
    if CN.get(fn):
        b += ['', '## Na China antiga', 'Dos livros sobre a China antiga (as citações do Shijing, do Shangshu e do Zuozhuan foram conferidas nos textos baixados).', '']
        b += [f'* {x}' for x in CN[fn]]
    if ours:
        b += ['', '## Com os desenhos', '']
        b += [f'* {x}' + ('' if 'interpretação nossa' in x else ' (interpretação nossa)') for x in ours]
    write(fn, EN[fn]['title'], pt, '\n'.join(b) + '\n', english(fn, chars, dicts, china, ours, CN.get(fn) or []))

idx = ['Os desenhos dos caracteres antigos mostram coisas (a árvore, o pé, a lua, a concha…) que também são símbolos em muitas culturas. Estas páginas reúnem o que dizem deles três dicionários de símbolos ([[Cirlot]], [[Chevalier Gheerbrant]] e [[Chetwynd]]), que leem os símbolos pela mitologia comparada e pela psicologia de Jung: os arquétipos do inconsciente coletivo.',
       '', 'Cada página tem também uma seção "Na China antiga", com o que dizem livros sobre a China antiga ([[Granet 1919]], [[Rutt]], [[Chang 1983]], [[Eberhard]], [[Wang Xiaodun]], [[Ye Shuxian]], [[Allan 1991]], [[Allan 1997]], [[Benebell Wen]], [[Wen Yiduo]]) e os poemas do Shijing onde a mesma imagem aparece.', '', 'São interpretações, não fatos sobre a China antiga: ajudam a pensar o que um desenho pode evocar, ao lado das leituras dos estudiosos chineses, que ficam na página de cada caractere.', '', '## Símbolos', '']
idx += [f'* [[{fn}]]: ' + ' '.join(c for c, _ in chars) for fn, pt, chars, *_ in sorted(S, key=lambda x: x[1])]
idx_en = ['The drawings of the old characters show things (the tree, the foot, the moon, the shell…) that are also symbols in many cultures. These pages gather what three dictionaries of symbols say about them ([[Cirlot]], [[Chevalier Gheerbrant]] and [[Chetwynd]]), which read symbols through comparative mythology and Jung\'s psychology: the archetypes of the collective unconscious.',
       '', 'Each page also has a section "In ancient China", with what books on ancient China say ([[Granet 1919]], [[Rutt]], [[Chang 1983]], [[Eberhard]], [[Wang Xiaodun]], [[Ye Shuxian]], [[Allan 1991]], [[Allan 1997]], [[Benebell Wen]], [[Wen Yiduo]]) and the poems of the Shijing where the same image appears.', '', 'They are interpretations, not facts about ancient China: they help to think about what a drawing may evoke, beside the readings of the Chinese scholars, which are on the page of each character.', '', '## Symbols', '']
idx_en += [f'* [[{fn}]]: ' + ' '.join(c for c, _ in chars) for fn, pt, chars, *_ in sorted(S, key=lambda x: EN[x[0]]['title'])]
write('index', 'Symbols', 'Símbolos', '\n'.join(idx) + '\n', '\n'.join(idx_en) + '\n')
print(len(S), 'symbols')
