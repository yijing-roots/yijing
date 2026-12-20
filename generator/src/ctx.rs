use std::collections::HashSet;

use crate::model::Language;


pub struct Ctx
{
  pub t: Translations,
  pub all_chars: HashSet<char>,
  /** the content file being built, for the error messages */
  pub file: String,
}

pub struct Translations
{
  pub lang: Language,
  pub name: &'static str,
  pub variants: &'static str,
  pub variants_ref: &'static str,
  pub nav_hexagrams: &'static str,
  pub nav_symbols: &'static str,
  pub nav_home: &'static str,
  pub tr_details: &'static str,
  pub tr_or: &'static str,
  pub line: &'static str,
  pub hexagram: &'static str,
  pub prev: &'static str,
  pub next: &'static str,
  pub hex_index_title: &'static str,
  pub home_title: &'static str,
  /** paragraphs of the home page's introduction */
  pub home_intro: &'static [&'static str],
  /** the home page entry that leads to the repository */
  pub contribute_title: &'static str,
  pub contribute_desc: &'static str,
  pub home_explore: &'static str,
  pub sec_studies: &'static str,
  pub sec_tradition: &'static str,
  pub sec_sources: &'static str,
  pub sec_history: &'static str,
  pub sec_studies_desc: &'static str,
  pub sec_tradition_desc: &'static str,
  pub sec_sources_desc: &'static str,
  pub sec_history_desc: &'static str,
  pub hex_index_desc: &'static str,
  /** the Daodejing section on the home page, and the received Laozi in the source rows of its chapters */
  pub sec_daodejing: &'static str,
  pub sec_daodejing_desc: &'static str,
  pub laozi_received_desc: &'static str,
  pub symbols_desc: &'static str,

  // sources
  pub simplified: &'static str,
  pub received: &'static str,
  pub suggested: &'static str,
  pub simplified_desc: &'static str,
  pub received_desc: &'static str,
  pub mw_desc: &'static str,
  pub sh_desc: &'static str,
  pub tsi_desc: &'static str,
  pub wj_desc: &'static str,
  pub fu_desc: &'static str,
  pub hh_desc: &'static str,
  pub xp_desc: &'static str,
  pub dh_desc: &'static str,
  pub ma_desc: &'static str,
  pub suggested_desc: &'static str,

  // sequences
  pub seq_title: &'static str,
  pub seq_fuxi: &'static str,
  pub seq_mw: &'static str,
  pub seq_gc: &'static str,

  // translations
  pub transl_or: &'static str,
  /** the link from a hexagram or line page to its context page (HexNNLk+) */
  pub context_link: &'static str,
  /** the link from any other page X to its extended page X+ */
  pub extended_link: &'static str,
  /** on a hexagram or line page: the heading of the interpretation (the text of X~, shown in X; also its anchor),
   * the line under it, and the note when X~ has text only in the other language */
  pub interpretation_title: &'static str,
  pub interpretation_intro: &'static str,
  pub interpretation_untranslated: &'static str,
  /** the folded part of the interpretation (all but the `## Em resumo` section) */
  pub interpretation_more: &'static str,
  /** on a hexagram or line page and a chapter of the Daodejing: the folded groups (opened with a click) */
  pub fold_manuscripts: &'static str,
  /** on a page that has text only in the other language: the note, and the link to the other language */
  pub untranslated: &'static str,
  pub untranslated_link: &'static str,
}

impl Translations
{
  pub fn ptbr() -> Self
  {
    Self {
      lang: Language::PtBr,

      name: "Nome",
      variants: "Variantes",
      variants_ref: "referência",
      nav_hexagrams: "Hexagramas",
      nav_symbols: "Símbolos",
      nav_home: "Início",
      tr_details: "detalhes",
      tr_or: "ou:",
      line: "Linha",
      hexagram: "Hexagrama",
      prev: "anterior",
      next: "seguinte",
      hex_index_title: "Os 64 hexagramas",
      home_title: "Estudos do Yi Jing",
      home_intro: &[
        "As palavras mudam de sentido ao longo dos séculos; os desenhos que as escrevem guardam a memória do que elas foram. Aqui lemos o Zhouyi, o texto antigo do Yi Jing, caractere por caractere: cada manuscrito tal como está escrito, e cada caractere com a sua página, até o seu desenho mais antigo.",
        "Separamos os fatos (onde a palavra aparece, o que dizem os dicionários antigos, os bronzes e os poemas) das interpretações, as antigas e as nossas, marcadas como tais. Acolhemos todas as visões; a pedra de toque é a verdade.",
        "O projeto está em desenvolvimento. Os textos dos hexagramas e das linhas já estão aqui, em todos os manuscritos que temos, e quase todos os caracteres têm a sua página. As traduções e as interpretações estão começando agora, uma palavra de cada vez, a partir de 元亨利貞.",
      ],
      home_explore: "Explorar",
      contribute_title: "Contribuir",
      contribute_desc: "O projeto é aberto: o texto e o código estão no GitHub, e toda visão é bem-vinda",
      sec_studies: "Estudos",
      sec_tradition: "Tradição",
      sec_sources: "Fontes",
      sec_history: "História",
      sec_studies_desc: "Estudos de palavras e passagens",
      sec_tradition_desc: "Como os antigos citavam e usavam o Yi",
      sec_sources_desc: "Manuscritos, livros e artigos citados",
      sec_history_desc: "O contexto histórico",
      hex_index_desc: "O texto de cada hexagrama e de cada linha, em todos os manuscritos",
      sec_daodejing: "Daodejing",
      sec_daodejing_desc: "O Laozi (老子), capítulo por capítulo: o texto recebido e as cópias em seda de Mawangdui",
      laozi_received_desc: "Texto recebido do Laozi, edição de 王弼 (séc. III EC), sem as notas dele, na edição do Wikisource",
      symbols_desc: "O que os desenhos dos caracteres mostram",

      simplified: "Simplificada",
      received: "Recebida (Clássica)",
      suggested: "Sugestão",
      simplified_desc: "Versão simplificada do texto recebido (《十三经注疏（标点本）·周易正义》，北京大学出版社1999年出版)",
      received_desc: "Versão clássica do texto (《十三经注疏》，上海古籍出版社1997年出版)",
      mw_desc: "Manuscritos de Mǎwángduī (168 AEC - 马王堆帛书) - nossa transcrição, a partir da foto e da edição 《長沙馬王堆漢墓簡帛集成》 (2014)",
      sh_desc: "Manuscrito do Museu de Xangai (c. 300 AEC - 上博楚簡) - nossa transcrição, a partir da foto e da edição 《上海博物館藏戰國楚竹書（三）》 (2003); a transcrição de Shaughnessy está na página Unearthing the Changes - Xangai",
      tsi_desc: "Tsinghua Bie Gua (c. 300 AEC)",
      wj_desc: "Wangjiatai Gui Cang (c. 228 AEC)",
      fu_desc: "Manuscrito de Fuyang Zhou Yi (c. 165 AEC - Dinastia Han 阜阳汉简)",
      hh_desc: "Tiras de bambu de Haihun, 易占 (antes de 59 AEC, dinastia Han): só os nomes dos hexagramas, com uma glosa curta; a partir da transcrição de 李零 (2021)",
      xp_desc: "Estelas de pedra Xiping (熹平石經, gravadas em 175-183 EC; texto da escola 梁丘) - os fragmentos conhecidos, a partir da transcrição e dos decalques do 漢石經集存 de 馬衡 (1957); o que não sobreviveu é escrito …",
      dh_desc: "Manuscritos de Dunhuang (敦煌寫本, dinastia Tang e depois, séculos VII-X) - nossa transcrição, a partir das fotos; só o texto do Zhouyi, sem o comentário de 王弼; qual manuscrito cobre cada linha está na página Dunhuang",
      ma_desc: "Ma Guohan Gui Cang (1794-1857 - 馬國翰)",
      suggested_desc: "A nossa sugestão: o texto que lemos, escolhido entre as fontes (a nota diz o porquê)",

      seq_title: "Sequência",
      seq_fuxi: "Sequência do Fu Xi (binária)",
      seq_mw: "Sequência de Mǎwángduī",
      seq_gc: "Ordem do Guicang (a lista de 李過, dinastia Song, como 馬國翰 a numera)",

      transl_or: "ou",
      context_link: "contexto",
      extended_link: "aprofundar",
      interpretation_title: "Interpretação",
      interpretation_intro: "A nossa leitura: sempre uma aproximação.",
      interpretation_untranslated: "A interpretação ainda não foi traduzida para o português.",
      interpretation_more: "A interpretação inteira",
      fold_manuscripts: "Manuscritos",
      untranslated: "Esta página ainda não foi traduzida para o português.",
      untranslated_link: "Ler em inglês",
    }
  }

  pub fn en() -> Self
  {
    Self {
      lang: Language::En,

      name: "Name",
      variants: "Variants",
      variants_ref: "reference",
      nav_hexagrams: "Hexagrams",
      nav_symbols: "Symbols",
      nav_home: "Home",
      tr_details: "details",
      tr_or: "or:",
      line: "Line",
      hexagram: "Hexagram",
      prev: "previous",
      next: "next",
      hex_index_title: "The 64 hexagrams",
      home_title: "Yi Jing Studies",
      home_intro: &[
        "Words change their meaning over the centuries; the drawings that write them keep the memory of what they were. Here we read the Zhouyi, the ancient text of the Yi Jing, character by character: every manuscript as it is written, and every character with its own page, back to its oldest drawing.",
        "We keep the facts (where a word appears, what the old dictionaries, the bronzes and the poems say) apart from the interpretations, old and ours, marked as such. Every view is welcome; truth is the touchstone.",
        "The project is in progress, and written first in Portuguese. The texts of the hexagrams and lines are here, in every manuscript we have, and almost every character has its page. The translations and interpretations are just beginning, one word at a time, from 元亨利貞.",
      ],
      home_explore: "Explore",
      contribute_title: "Contribute",
      contribute_desc: "The project is open: the text and the code are on GitHub, and every view is welcome",
      sec_studies: "Studies",
      sec_tradition: "Tradition",
      sec_sources: "Sources",
      sec_history: "History",
      sec_studies_desc: "Studies of words and passages",
      sec_tradition_desc: "How the ancients quoted and used the Yi",
      sec_sources_desc: "Manuscripts, books and articles cited",
      sec_history_desc: "The historical context",
      hex_index_desc: "The text of every hexagram and line, in every manuscript",
      sec_daodejing: "Daodejing",
      sec_daodejing_desc: "The Laozi (老子), chapter by chapter: the received text and the Mawangdui silk copies",
      laozi_received_desc: "The received text of the Laozi, 王弼's edition (3rd c. CE), without his notes, in the Wikisource edition",
      symbols_desc: "What the drawings of the characters show",

      simplified: "Received Simplified",
      received: "Received (traditional)",
      suggested: "Suggested",
      received_desc: "Classic version of the text (《十三经注疏》，上海古籍出版社1997年出版)",
      simplified_desc: "Simplified version of the received text (《十三经注疏（标点本）·周易正义》，北京大学出版社1999年出版)",
      mw_desc: "Mǎwángduī Manuscripts (168 BCE - 马王堆帛书) - our own transcription, from the photo and the edition 《長沙馬王堆漢墓簡帛集成》 (2014)",
      sh_desc: "Shanghai Museum Manuscript (c. 300 BCE - 上博楚簡) - our own transcription, from the photo and the edition 《上海博物館藏戰國楚竹書（三）》 (2003); Shaughnessy's transcription is on the page Unearthing the Changes - Xangai",
      tsi_desc: "Tsinghua Bie Gua (c. 300 BCE)",
      wj_desc: "Wangjiatai Gui Cang (c. 228 BCE)",
      fu_desc: "Fuyang Zhou Yi Manuscript (c. 165 BCE - Han Dynasty 阜阳汉简)",
      hh_desc: "Haihun bamboo slips, 易占 (before 59 BCE, Han dynasty): only the hexagram names, with a short gloss; from 李零's transcription (2021)",
      xp_desc: "Xiping stone classics (熹平石經, carved 175-183 CE; the 梁丘 text) - the known fragments, from the transcription and the rubbings in 馬衡's 漢石經集存 (1957); what did not survive is written …",
      dh_desc: "Dunhuang manuscripts (敦煌寫本, Tang dynasty and later, 7th-10th centuries) - our own transcription, from the photos; only the Zhouyi text, without 王弼's commentary; the Dunhuang page says which manuscript covers each line",
      ma_desc: "Ma Guohan Gui Cang (1794-1857 - 馬國翰)",
      suggested_desc: "Our suggestion: the text we read, chosen from the sources (the note says why)",

      seq_title: "Sequence",
      seq_fuxi: "Fu Xi Sequence (binary)",
      seq_mw: "Mǎwángduī Sequence",
      seq_gc: "Guicang order (the list of 李過, Song dynasty, as 馬國翰 numbers it)",

      transl_or: "or",
      context_link: "context",
      extended_link: "in depth",
      interpretation_title: "Interpretation",
      interpretation_intro: "Our reading: always an approximation.",
      interpretation_untranslated: "The interpretation is not translated into English yet.",
      interpretation_more: "The whole interpretation",
      fold_manuscripts: "Manuscripts",
      untranslated: "This page is not translated into English yet.",
      untranslated_link: "Read it in Portuguese",
    }
  }
}

impl Ctx
{
  pub fn new(lang: Language) -> Self
  {
    match lang {
      Language::PtBr => Self::from_translation(Translations::ptbr()),
      Language::En => Self::from_translation(Translations::en()),
    }
  }

  pub fn from_translation(t: Translations) -> Self
  {
    Self { t, all_chars: HashSet::new(), file: String::new() }
  }

  pub fn with_lang(mut self, lang: Language) -> Self
  {
    self.t = match lang {
      Language::PtBr => Translations::ptbr(),
      Language::En => Translations::en(),
    };

    self
  }
}