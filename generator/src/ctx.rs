use std::collections::HashSet;

use crate::model::Language;


pub struct Ctx
{
  pub t: Translations,
  pub all_chars: HashSet<char>,
}

pub struct Translations
{
  pub lang: Language,
  pub name: &'static str,
  pub variants: &'static str,
  pub variants_intro: &'static str,
  pub variants_ref: &'static str,
  pub nav_hexagrams: &'static str,
  pub nav_symbols: &'static str,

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
  pub xp_desc: &'static str,
  pub dh_desc: &'static str,
  pub ma_desc: &'static str,
  pub suggested_desc: &'static str,

  // sequences
  pub seq_title: &'static str,
  pub seq_kingwen: &'static str,
  pub seq_fuxi: &'static str,
  pub seq_mw: &'static str,

  // translations
  pub transl_or: &'static str,
}

impl Translations
{
  pub fn ptbr() -> Self
  {
    Self {
      lang: Language::PtBr,

      name: "Nome",
      variants: "Variantes",
      variants_intro: "Outros textos antigos, que não transcrevemos por inteiro, que escrevem esta passagem de outro jeito. À esquerda, o texto recebido → o que a fonte tem (passe o mouse sobre ※ para ver a referência); à direita, a fonte (clique para ver o que é; o que segue o nome diz qual edição ou texto dentro dela).",
      variants_ref: "referência",
      nav_hexagrams: "Hexagramas",
      nav_symbols: "Símbolos",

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
      xp_desc: "Estelas de pedra Xiping (熹平石經, gravadas em 175-183 EC; texto da escola 梁丘) - os fragmentos conhecidos, a partir da transcrição e dos decalques do 漢石經集存 de 馬衡 (1957); o que não sobreviveu é escrito …",
      dh_desc: "Manuscritos de Dunhuang (敦煌寫本, dinastia Tang, c. séculos VII-VIII) - nossa transcrição, a partir das fotos; só o texto do Zhouyi, sem o comentário de 王弼",
      ma_desc: "Ma Guohan Gui Cang (1794-1857 - 馬國翰)",
      suggested_desc: "Sugestão",

      seq_title: "Sequência",
      seq_kingwen: "Sequência do Rei Wen (clássica)",
      seq_fuxi: "Sequência do Fu Xi (binária)",
      seq_mw: "Sequência de Mǎwángduī",

      transl_or: "ou",
    }
  }

  pub fn en() -> Self
  {
    Self {
      lang: Language::En,

      name: "Name",
      variants: "Variants",
      variants_intro: "Other early texts, which we do not transcribe in full, that write this passage differently. On the left, the received text → what the source has (hover over ※ to see the reference); on the right, the source (click to see what it is; what follows the name says which edition or text inside it).",
      variants_ref: "reference",
      nav_hexagrams: "Hexagrams",
      nav_symbols: "Symbols",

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
      xp_desc: "Xiping stone classics (熹平石經, carved 175-183 CE; the 梁丘 text) - the known fragments, from the transcription and the rubbings in 馬衡's 漢石經集存 (1957); what did not survive is written …",
      dh_desc: "Dunhuang manuscripts (敦煌寫本, Tang dynasty, c. 7th-8th centuries) - our own transcription, from the photos; only the Zhouyi text, without 王弼's commentary",
      ma_desc: "Ma Guohan Gui Cang (1794-1857 - 馬國翰)",
      suggested_desc: "Suggestion",

      seq_title: "Sequence",
      seq_kingwen: "King Wen Sequence (classic)",
      seq_fuxi: "Fu Xi Sequence (binary)",
      seq_mw: "Mǎwángduī Sequence",

      transl_or: "or",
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
    Self { t, all_chars: HashSet::new() }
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