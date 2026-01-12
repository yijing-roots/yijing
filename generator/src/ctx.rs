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
  pub title: &'static str,

  // sources
  pub received: &'static str,
  pub suggested: &'static str,
  pub received_desc: &'static str,
  pub mw_desc: &'static str,
  pub sh_desc: &'static str,
  pub tsi_desc: &'static str,
  pub wj_desc: &'static str,
  pub fu_desc: &'static str,
  pub ma_desc: &'static str,
  pub suggested_desc: &'static str,

  // translations
  pub transl_or: &'static str,
}

impl Translations
{
  pub fn ptbr() -> Self
  {
    Self {
      lang: Language::PtBr,

      title: "Título",

      received: "Clássico",
      suggested: "Sugestão",
      received_desc: "Versão clássica do texto",
      mw_desc: "Manuscritos de Mǎwángduī (马王堆帛书 - 168 AEC)",
      sh_desc: "Manuscrito do Museu de Shanghai Museum (上博楚簡 - c. 300 AEC)",
      tsi_desc: "Tsinghua Bie Gua (c. 300 AEC)",
      wj_desc: "Wangjiatai Gui Cang (c. 228 AEC)",
      fu_desc: "Manuscrito de Fuyang Zhou Yi (Dinastia Han 阜阳汉简 - c. 165 AEC)",
      ma_desc: "Ma Guohan Gui Cang (馬國翰 - 1794-1857)",
      suggested_desc: "Sugestão",

      transl_or: "ou",
    }
  }

  pub fn en() -> Self
  {
    Self {
      lang: Language::En,

      title: "Title",

      received: "Received",
      suggested: "Suggested",
      received_desc: "Clássico",
      mw_desc: "Mǎwángduī Manuscripts (马王堆帛书 - 168 BCE)",
      sh_desc: "Shanghai Museum Manuscript (上博楚簡 - c. 300 BCE)",
      tsi_desc: "Tsinghua Bie Gua (c. 300 BCE)",
      wj_desc: "Wangjiatai Gui Cang (c. 228 BCE)",
      fu_desc: "Fuyang Zhou Yi Manuscript (Han Dynasty 阜阳汉简 - c. 165 BCE)",
      ma_desc: "Ma Guohan Gui Cang (馬國翰 - 1794-1857)",
      suggested_desc: "Suggestion",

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