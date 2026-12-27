pub mod yijing;
pub mod laozi;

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

  pub inline_text: Option<String>,

  /** a short label for the page, used where the title would be too long (e.g. a source named under a photo) */
  #[serde(default)]
  pub short: Option<MultiLang>,

  /** the title by the drawing alone (e.g. "a curved stroke with a knot or bud (屯)"), for a character or word page
   * whose `title` is a sense we have decided: shown instead of the title in the blank-page mode, where the reader
   * makes their own reading (view::blank); per language, like `title` */
  #[serde(default)]
  pub drawing_title: Option<MultiLang>,

  #[serde(default)]
  pub is_empty: bool,

  /** `redirect: <page name>`: the page was renamed, and its old name sends the reader to the new one (a wikilink
   * target, as in [[…]]); usually in the stub `X.md`, for every language (see build::redirect) */
  #[serde(default)]
  pub redirect: Option<String>,
}

impl BasePage
{
  pub fn integrate(&mut self, added: BasePage, mut lang: Option<Language>)
  {
    if self.is_empty && !added.is_empty
    {
      self.is_empty = false;
    }

    if let Some(v) = added.pinyin
    {
      if let Some(old) = &self.pinyin
      {
        assert_eq!(old, &v);
      }

      self.pinyin = Some(v);
    }

    if lang.is_none() && self.title.get(Language::default()).is_none()
    {
      lang = Some(Language::default());
    }

    if let Some(lang) = lang
    {
      // a file may lack the title in this language (e.g. a base .md with only `pt-br:`): keep what we have
      if let Some(t) = added.title.get(lang) { self.title.add(lang, t.to_owned()); }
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

    if let Some(short) = added.short
    {
      // a language file adds its own label; the base file gives them all
      match (&mut self.short, lang.and_then(|l| short.get(l).map(|t| (l, t.to_owned()))))
      {
        (Some(old), Some((l, t))) => old.add(l, t),
        _ => self.short = Some(short),
      }
    }

    if let Some(mut d) = added.drawing_title
    {
      // a language file adds its own (a plain string there is for its language only); the base file gives them all
      if let (Some(l), true) = (lang, d.is_single()) { d.replace_lang(l); }
      match (&mut self.drawing_title, lang.and_then(|l| d.get(l).map(|t| (l, t.to_owned()))))
      {
        (Some(old), Some((l, t))) => old.add(l, t),
        _ => self.drawing_title = Some(d),
      }
    }

    if added.redirect.is_some() && self.redirect.is_none() { self.redirect = added.redirect; }

    if let Some(inline_text) = added.inline_text
    {
      assert!(self.inline_text.is_none());
      self.inline_text = Some(inline_text);
    }
  }
}

impl BasePage
{
  /** the drawing title in this language, when it differs from the title (see `drawing_title`) */
  pub fn drawing(&self, lang: Language) -> Option<&str>
  {
    self.drawing_title.as_ref()?.get(lang).filter(|d| Some(*d) != self.title.get(lang))
  }
}

impl Default for BasePage
{
  fn default() -> Self
  {
    Self { path: Default::default(), inline_img: None, inline_text: None, title: MultiLang::Single(String::new()), pinyin: Default::default(), description: Default::default(), short: None, drawing_title: None, is_empty: false, redirect: None }
  }
}

#[derive(Deserialize, Debug)]
pub struct ChinesePage
{
  #[serde(flatten)]
  pub base: BasePage,
}