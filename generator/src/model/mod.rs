pub mod iching;

use serde::Deserialize;
use std::collections::HashMap;

#[derive(Default, Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "kebab-case")] // This maps "pt-br" in YAML to PtBr in Rust
pub enum Language
{
  #[default]
  En,
  PtBr,
}

impl Language
{
  pub const ALL: &[Language] = &[Language::En, Language::PtBr];

  // Helper to get a string representation if needed for URLs or folder names
  pub fn as_str(&self) -> &'static str {
    match self {
      Self::En => "en",
      Self::PtBr => "pt-br",
    }
  }

  pub fn from_str(str: &str) -> Option<Language> {
    match str {
      "en" => Some(Self::En),
      "pt-br" => Some(Self::PtBr),
      _ => None
    }
  }
}

impl std::fmt::Display for Language
{
  fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result
  {
    write!(f, "{}", self.as_str())
  }
}

#[derive(Deserialize, Debug, Clone)]
#[serde(untagged)]
pub enum MultiLang
{
  Single(String),
  Map(HashMap<Language, String>),
}

impl MultiLang
{
  pub fn add(&mut self, lang: Language, str: String)
  {
    match self
    {
      MultiLang::Single(s) => {
        let mut map = HashMap::new();
        assert_ne!(Language::default(), lang);
        map.insert(Language::default(), std::mem::take(s));
        map.insert(lang, str);
        *self = MultiLang::Map(map);
      }
      MultiLang::Map(map) => {
        map.insert(lang, str);
      }
    }
  }

  pub fn replace_lang(&mut self, lang: Language)
  {
    match self
    {
      MultiLang::Single(s) => {
        let mut map = HashMap::new();
        map.insert(lang, std::mem::take(s));
        *self = MultiLang::Map(map);
      }
      MultiLang::Map(map) => {
        assert!(map.contains_key(&lang));
      }
    }
  }

  pub fn integrate(&mut self, mut other: Self)
  {
    if self.is_single()
    {
      if other.is_single()
      {
        *self = other;
        return;
      } else {
        std::mem::swap(self, &mut other);
      }
    }

    match (self, other) {
      (MultiLang::Map(self_map), MultiLang::Single(other_single)) => {
        self_map.insert(Language::default(), other_single);
      }
      (MultiLang::Map(self_map), MultiLang::Map(other_map)) => {
        for (k, v) in other_map
        {
          self_map.insert(k, v);
        }
      }
      _ => unreachable!()
    }
  }

  pub fn is_single(&self) -> bool
  {
    match self
    {
      MultiLang::Single(_) => true,
      _ => false
    }
  }

  pub fn get(&self, lang: Language) -> Option<&str>
  {
    match self
    {
      MultiLang::Single(s) => Some(s),
      MultiLang::Map(map) => map.get(&lang).map(|s| s.as_str())
    }
  }
}

#[derive(Deserialize, Debug, Clone)]
pub struct BasePage
{
  #[serde(skip_deserializing)]
  pub path: Vec<String>,

  pub title: MultiLang,
  pub description: Option<MultiLang>,
  pub pinyin: Option<String>,

  pub inline_img: Option<String>,

  #[serde(default)]
  pub is_empty: bool,
}

impl BasePage
{
  pub fn integrate(&mut self, added: BasePage, lang: Option<Language>)
  {
    if let Some(v) = added.pinyin
    {
      if let Some(old) = &self.pinyin
      {
        assert_eq!(old, &v);
      }

      self.pinyin = Some(v);
    }

    if let Some(lang) = lang
    {
      self.title.add(lang, added.title.get(lang).unwrap().to_owned());
      if let Some(description) = &added.description
      {
        self.description.get_or_insert(MultiLang::Map(HashMap::new()))
          .add(lang, description.get(lang).unwrap().to_owned());
      }
    }

    if let Some(inline_img) = added.inline_img
    {
      assert!(self.inline_img.is_none());
      self.inline_img = Some(inline_img);
    }
  }
}

impl Default for BasePage
{
  fn default() -> Self
  {
    Self { path: Default::default(), inline_img: None, title: MultiLang::Single(String::new()), pinyin: Default::default(), description: Default::default(), is_empty: false }
  }
}

#[derive(Deserialize, Debug)]
pub struct ChinesePage
{
  #[serde(flatten)]
  pub base: BasePage,
}