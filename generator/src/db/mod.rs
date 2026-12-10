use crate::model::{BasePage, Language, MultiLang};
use std::{collections::HashMap, path::{Path, PathBuf}};

#[derive(Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum DBStage
{
  PopulatingPages,
  PopulatingReferences,
  Complete,
}

pub enum PageOrRef
{
  Page(BasePage),
  Index(Vec<String>), // different types
}

pub struct DB
{
  stage: DBStage,
  pages: HashMap<String, PageOrRef>,
}

impl DB
{
  pub fn new() -> Self
  {
    Self {
      stage: DBStage::PopulatingPages,
      pages: HashMap::new(),
    }
  }

  pub fn on_populated_pages(&mut self)
  {
    assert_eq!(self.stage, DBStage::PopulatingPages);
    self.stage = DBStage::PopulatingReferences;
  }

  pub fn query_path(&self, path: &Path, lang: Language) -> Option<&BasePage>
  {
    assert!(self.stage >= DBStage::PopulatingReferences);
    let mut buf = path.to_path_buf();
    if !buf.extension().map_or(false, |ext| ext == "md")
    {
      return None;
    }

    buf.set_extension("");
    if let Some(ext) = buf.extension()
    {
      let lang_path = Language::from_str(ext.to_str().unwrap());
      if let Some(lang_path) = lang_path
      {
        buf.set_extension("");
        if lang != lang_path
        {
          return None;
        }
      }
    }

    let path = buf.iter().map(|v| v.to_str().unwrap().to_owned()).collect::<Vec<_>>();
    let mut all_parts = String::new();
    for part in path.iter().rev()
    {
      if all_parts.is_empty()
      {
        all_parts = part.clone();
      } else {
        all_parts = format!("{}/{}", part, all_parts);
      }

      match self.pages.get(&all_parts)
      {
        None => return None,
        Some(PageOrRef::Index(_)) => continue,
        Some(PageOrRef::Page(page)) => return Some(page)
      }
    }

    None
  }

  /** every page whose path starts with `folder` (e.g. ["studies"]), once each */
  pub fn pages_in(&self, folder: &[&str]) -> Vec<&BasePage>
  {
    let mut out: Vec<&BasePage> = self.pages.values()
      .filter_map(|v| match v {
        PageOrRef::Page(p) if p.path.len() > folder.len() && p.path.iter().zip(folder.iter()).all(|(a, b)| a == b) => Some(p),
        _ => None,
      })
      .collect();
    // a page can be stored under several keys (its name, and longer paths when names collide)
    out.sort_by(|a, b| a.path.cmp(&b.path));
    out.dedup_by(|a, b| a.path == b.path);
    out
  }

  pub fn query_page(&self, name: &str) -> Option<&PageOrRef>
  {
    assert!(self.stage >= DBStage::PopulatingReferences);
    self.pages.get(name)
  }

  fn add_to_pages(&mut self, page: BasePage, lang: Option<Language>, is_empty: bool)
  {
    let mut all_parts = String::new();
    for part in page.path.iter().rev()
    {
      if all_parts.is_empty()
      {
        all_parts = part.clone();
      } else {
        all_parts = format!("{}/{}", part, all_parts);
      }

      match self.pages.entry(all_parts.clone())
      {
        std::collections::hash_map::Entry::Occupied(mut occupied_entry) => {
          match occupied_entry.get_mut() {
            PageOrRef::Page(old_page) => {
              if old_page.path == page.path
              {
                println!("integrating {:?} for lang {:?}", page.path, lang);
                old_page.integrate(page, lang);
                break;
              } else {
                let old_page = std::mem::take(old_page);
                *occupied_entry.get_mut() = PageOrRef::Index(vec![old_page.path.join("/"), page.path.join("/")]);
                self.add_to_pages(old_page, lang, is_empty);
              }
            }

            PageOrRef::Index(idx) => {
              idx.push(page.path.join("/"));
            }
          }
        }
        std::collections::hash_map::Entry::Vacant(vacant_entry) => {
          vacant_entry.insert(PageOrRef::Page(page));
          return;
        }
      }
    }
  }

  pub fn add_page(&mut self, path: &mut PathBuf, mut page: BasePage, is_empty: bool)
  {
    page.is_empty = is_empty;
    let mut lang = None;
    if let Some(ext) = path.extension()
    {
      let lang_path = Language::from_str(ext.to_str().unwrap());
      if let Some(lang_path) = lang_path
      {
        path.set_extension("");
        lang = Some(lang_path);
        if let MultiLang::Single(_) = &page.title
        {
          page.title.replace_lang(lang_path);
        }
      }
    }

    if let MultiLang::Single(_) = &page.title
    {
      page.title.replace_lang(Language::default());
    }
    page.path = path.iter().map(|v| v.to_str().unwrap().to_owned()).collect();
    self.add_to_pages(page, lang, is_empty);
  }
}