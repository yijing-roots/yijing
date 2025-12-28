
use serde::Deserialize;
use std::collections::HashMap;


#[derive(Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "lowercase")] // Makes "Received" become "received"
pub enum HexSource {
  /** The commonly received text */
  #[serde(alias = "re")]
  Received,
  /** Mawangdui Manuscripts (~168 BCE) */
  #[serde(alias = "mw")]
  Mawangdui, 
  /** Shanghai Museum Manuscript (late fourth century BCE) */
  #[serde(alias = "sh")]
  Shanghai, 
  // /** Wangjiatai Gui Cang (third century BCE, ~228 BCE) */
  // #[serde(alias = "wj")]
  // Wangjiatai, 
  /** Fuyang Zhou Yi Manuscript (Han Dynasty) */
  #[serde(alias = "fy")]
  Fuyang, 
}

impl HexSource {
  pub const ALL: &[HexSource] = &[HexSource::Received, HexSource::Shanghai, HexSource::Fuyang, HexSource::Mawangdui ];
}

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum MultiSource {
    Single(String),
    // Serde will now validate that keys are valid Language variants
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