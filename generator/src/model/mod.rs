pub mod iching;

use serde::Deserialize;
use std::collections::HashMap;

#[derive(Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "kebab-case")] // This maps "pt-br" in YAML to PtBr in Rust
pub enum Language {
    En,
    PtBr,
}

impl Language {
    // Helper to get a string representation if needed for URLs or folder names
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::En => "en",
            Self::PtBr => "pt-br",
        }
    }
}

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum MultiLang {
    Single(String),
    Map(HashMap<Language, String>),
}

impl MultiLang {
    pub fn get(&self, lang: Language) -> &str {
        match self {
            MultiLang::Single(s) => s,
            MultiLang::Map(map) => map.get(&lang).map(|s| s.as_str()).unwrap_or("Untitled"),
        }
    }
}

#[derive(Deserialize, Debug)]
pub struct BasePage {
  pub title: MultiLang,
}
