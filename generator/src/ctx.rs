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