use serde::Deserialize;
use std::collections::HashMap;
use crate::model::Language;

#[derive(Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "lowercase")] // Makes "Received" become "received"
pub enum HexSource {
  /** The commonly received text */
  #[serde(alias = "re")]
  Received,
  /** Mǎwángduī Manuscripts (马王堆帛书 - 168 BCE) */
  #[serde(alias = "mw")]
  Mawangdui,
  /** Shanghai Museum Manuscript (上博楚簡 - c. 300 BCE) */
  #[serde(alias = "sh")]
  Shanghai,
  /** Tsinghua Bie Gua (c. 300 BCE)*/
  #[serde(alias = "tsi")]
  Tsinghua,
  /** Wangjiatai Gui Cang (third century BCE, ~228 BCE) */
  #[serde(alias = "wj")]
  Wangjiatai,
  /** Fuyang Zhou Yi Manuscript (Han Dynasty 阜阳汉简 - c. 165 BCE) */
  #[serde(alias = "fu")]
  Fuyang,
  /** Ma Guohan Gui Cang (馬國翰 - 1794-1857) - see page 310 The Origin and Early Development of the Zhou Changes */
  #[serde(alias = "ma")]
  MaGuohan,
  /** The suggested version, from the sources */
  Suggested
}

impl HexSource {
  pub const ALL: &[HexSource] = &[HexSource::Suggested, HexSource::Received, HexSource::Shanghai, HexSource::Fuyang, HexSource::Mawangdui ];
}

#[derive(Deserialize, Debug)]
pub struct MultiSourceLang
{
    pub sources: MultiSource,
    #[serde(default)] // allow it not to exist
    pub by_word: HashMap<Language, Vec<String>>,
    #[serde(default)]
    pub translations: HashMap<Language, Vec<String>>,
}

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum MultiSource {
    Single(String),
    // Serde will now validate that keys are valid HexSource variants
    Map(HashMap<HexSource, String>),
}

impl MultiSource {
    pub fn get(&self, source: HexSource) -> Option<&str> {
        match self {
            MultiSource::Single(s) => if source == HexSource::Received { Some(s) } else { None },
            MultiSource::Map(map) => {
                map.get(&source)
                    .map(|s| s.as_str())
            }
        }
    }
}