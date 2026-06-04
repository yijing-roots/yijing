use serde::Deserialize;
use std::collections::HashMap;
use crate::{ctx::Ctx, model::Language};

#[derive(Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "lowercase")] // Makes "Received" become "received"
pub enum HexSource
{
  /** The commonly received text */
  #[serde(alias = "si")]
  Simplified,
  /** The commonly received text */
  #[serde(alias = "re")]
  Received,
  /** Mǎwángduī Manuscripts (马王堆帛书 - 168 BCE) */
  #[serde(alias = "mw")]
  Mawangdui,
  /** Shanghai Museum Manuscript (上博楚簡 - c. 300 BCE) */
  #[serde(alias = "sh")]
  Shanghai,
  /** Shanghai Museum Manuscript, (transcribed by 《马王堆帛书周易经传释文》，见《易学集成》，四川大学出版社1998) */
  #[serde(alias = "sh2")]
  Shanghai2,
  /** Tsinghua Bie Gua (c. 300 BCE)*/
  #[serde(alias = "tsi")]
  Tsinghua,
  /** Wangjiatai Gui Cang (c. 228 BCE) */
  #[serde(alias = "wj")]
  Wangjiatai,
  /** Fuyang Zhou Yi Manuscript (Han Dynasty 阜阳汉简 - c. 165 BCE) */
  #[serde(alias = "fu")]
  Fuyang,
  /** Ma Guohan Gui Cang (馬國翰 - 1794-1857) - see page 310 The Origin and Early Development of the Zhou Changes */
  #[serde(alias = "ma")]
  MaGuohan,
  /** The suggested version, from the sources */
  #[serde(alias = "sg")]
  Suggested
}

impl HexSource
{
  pub const ALL: &[HexSource] = &[
    HexSource::Suggested,
    HexSource::Received,
    HexSource::Simplified,
    HexSource::Shanghai,
    HexSource::Shanghai2,
    HexSource::Tsinghua,
    HexSource::Wangjiatai,
    HexSource::Fuyang,
    HexSource::Mawangdui,
    HexSource::MaGuohan
  ];

  pub fn alias(&self) -> &'static str
  {
    match self {
      Self::Received => "re",
      Self::Simplified => "si",
      Self::Mawangdui => "mw",
      Self::Shanghai => "sh",
      Self::Shanghai2 => "sh2",
      Self::Tsinghua => "tsi",
      Self::Wangjiatai => "wj",
      Self::Fuyang => "fu",
      Self::MaGuohan => "ma",
      Self::Suggested => "sg",
    }
  }

  pub fn to_string(&self, ctx: &Ctx) -> &'static str
  {
    match self {
      Self::Received => ctx.t.received,
      Self::Simplified => ctx.t.simplified,
      Self::Mawangdui => "Mawangdui",
      Self::Shanghai => "Shanghai",
      Self::Shanghai2 => "Shanghai (2)",
      Self::Tsinghua => "Tsinghua",
      Self::Wangjiatai => "Wangjiatai",
      Self::Fuyang => "Fuyang",
      Self::MaGuohan => "Ma Guohan",
      Self::Suggested => ctx.t.suggested,
    }
  }

  pub fn description(&self, ctx: &Ctx) -> &'static str
  {
    match self {
      Self::Received => ctx.t.received_desc,
      Self::Simplified => ctx.t.simplified_desc,
      Self::Mawangdui => ctx.t.mw_desc,
      Self::Shanghai => ctx.t.sh_desc,
      Self::Shanghai2 => ctx.t.sh2_desc,
      Self::Tsinghua => ctx.t.tsi_desc,
      Self::Wangjiatai => ctx.t.wj_desc,
      Self::Fuyang => ctx.t.fu_desc,
      Self::MaGuohan => ctx.t.ma_desc,
      Self::Suggested => ctx.t.suggested_desc,
    }
  }
}

#[derive(Deserialize, Debug)]
pub struct Translation
{
  #[serde(alias = "o")]
  pub original: String,
  #[serde(alias = "t")]
  pub translation: String,
}

#[derive(Deserialize, Debug)]
pub struct MultiSourceLang
{
  pub sources: MultiSource,
  #[serde(default)]
  pub translations: HashMap<Language, Vec<Vec<Translation>>>,
}

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum MultiSource
{
  Single(String),
  // Serde will now validate that keys are valid HexSource variants
  Map(HashMap<HexSource, String>),
}

impl MultiSource
{
  pub fn get(&self, source: HexSource) -> Option<&str>
  {
    match self {
      MultiSource::Single(s) => if source == HexSource::Received { Some(s) } else { None },
      MultiSource::Map(map) => {
        map.get(&source)
          .map(|s| s.as_str())
      }
    }
  }

  pub fn to_vec(&self) -> Vec<(HexSource, &str)>
  {
    let mut ret = Vec::new();
    for &source in HexSource::ALL
    {
      if let Some(v) = self.get(source)
      {
        ret.push((source, v));
      }
    }

    ret
  }

  pub fn get_main(&self) -> &str
  {
    for v in HexSource::ALL
    {
      if let Some(v) = self.get(*v)
      {
        return v
      }
    }

    unreachable!() // shouldn't be empty
  }
}