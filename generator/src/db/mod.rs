use crate::model::{BasePage, Language, MultiLang};
use std::{collections::{HashMap, HashSet}, path::{Path, PathBuf}};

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
  /** the characters our Chinese font draws (None: assume all) */
  font_chars: Option<HashSet<char>>,
  /** the words of more than one character that have a page (content/chinese/幽人.md): by their first character,
   * the words as characters with the key of their page, longest first (see `word_at`) */
  words: HashMap<char, Vec<(Vec<char>, String)>>,
}

/** the usage-page suffixes, in the order we look for an image of a character */
const USAGE_SUFFIXES: &[&str] = &["mw", "sh", "fu", "tsi", "xp", "dh", "wj", "ma", "hh"];

/** escapes text for html */
fn esc(s: &str) -> String
{
  s.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;").replace('"', "&quot;")
}

impl DB
{
  pub fn new() -> Self
  {
    Self {
      stage: DBStage::PopulatingPages,
      pages: HashMap::new(),
      font_chars: None,
      words: HashMap::new(),
    }
  }

  /** reads the characters a font (ttf/otf) covers; characters outside it are drawn with images */
  pub fn load_font_chars(&mut self, path: &Path) -> anyhow::Result<()>
  {
    use fontcull_skrifa::{FontRef, MetadataProvider};
    let data = std::fs::read(path)?;
    let font = FontRef::new(&data).map_err(|e| anyhow::anyhow!("{:?}", e))?;
    let set: HashSet<char> = font.charmap().mappings().filter_map(|(cp, _)| char::from_u32(cp)).collect();
    self.font_chars = Some(set);
    Ok(())
  }

  /** whether the Chinese font draws this character */
  pub fn covers(&self, c: char) -> bool
  {
    self.font_chars.as_ref().map_or(true, |s| s.contains(&c))
  }

  /** an image for a character: its own page's inline_img, else the one of a usage page (X-mw, X-sh…) */
  pub fn glyph_image(&self, c: char) -> Option<(&str, &BasePage)>
  {
    let name = c.to_string();
    if let Some(PageOrRef::Page(p)) = self.pages.get(&name)
    {
      if let Some(img) = &p.inline_img { return Some((img.as_str(), p)); }
    }
    for suf in USAGE_SUFFIXES
    {
      if let Some(PageOrRef::Page(p)) = self.pages.get(&format!("{}-{}", name, suf))
      {
        if let Some(img) = &p.inline_img { return Some((img.as_str(), p)); }
      }
    }
    None
  }

  /**
   * the text to copy for a page drawn as an image: its name without the manuscript suffix
   * (𢷺-mw → 𢷺, ⿰扌賣-mw → ⿰扌賣), when that name is only Chinese characters or IDS
   */
  pub fn copy_text(page: &BasePage) -> Option<String>
  {
    let stem = page.path.last()?.trim_end_matches(".md");
    let stem = stem.split('.').next().unwrap_or(stem);
    let name = match stem.rsplit_once('-') {
      Some((n, suf)) if USAGE_SUFFIXES.contains(&suf) => n,
      _ => stem,
    };
    if name.is_empty() || name.chars().any(|c| c.is_ascii()) { return None; }
    Some(name.to_owned())
  }

  /** an image standing for a character, with its text hidden over it (for copy and paste) */
  pub fn glyph_html(img: &str, copy: Option<&str>) -> String
  {
    match copy {
      Some(t) => format!("<img class=\"inline-img\" src=\"{}\" alt=\"\" /><span class=\"hidden-text\">{}</span>", esc(img), esc(t)),
      None => format!("<img class=\"inline-img\" src=\"{}\" alt=\"\" />", esc(img)),
    }
  }

  /** text as html, with the characters the font lacks drawn as their image (when we have one) */
  pub fn text_with_glyphs(&self, text: &str, chars: &mut HashSet<char>) -> String
  {
    let mut out = String::new();
    for c in text.chars()
    {
      if !self.covers(c)
      {
        if let Some((img, _)) = self.glyph_image(c)
        {
          // the hidden text lies over the image, so selecting and copying the line gives the character
          out.push_str(&format!("<span class=\"zh-glyph\"><img class=\"inline-img\" src=\"{}\" alt=\"\" /><span class=\"hidden-text\">{}</span></span>", esc(img), c));
          continue;
        }
      }
      chars.insert(c);
      out.push_str(&esc(&c.to_string()));
    }
    out
  }

  pub fn on_populated_pages(&mut self)
  {
    assert_eq!(self.stage, DBStage::PopulatingPages);
    self.stage = DBStage::PopulatingReferences;
    self.collect_words();
  }

  /** the word pages: content/chinese/W.md where W is two or more Chinese characters (not the usage pages, not the
   * redirects; a page of another folder with a Chinese name, such as studies/元亨利貞, is a study, not a word) */
  fn collect_words(&mut self)
  {
    self.words.clear();
    for (key, v) in &self.pages
    {
      let PageOrRef::Page(p) = v else { continue };
      if p.redirect.is_some() || p.path.len() != 2 || p.path[0] != "chinese" || *key != p.path[1] { continue; }
      let cs: Vec<char> = key.chars().collect();
      if cs.len() < 2 || !cs.iter().all(|c| crate::input::markdown::is_chinese(*c)) { continue; }
      self.words.entry(cs[0]).or_default().push((cs, key.clone()));
    }
    for ws in self.words.values_mut() { ws.sort_by(|a, b| b.0.len().cmp(&a.0.len()).then(a.0.cmp(&b.0))); }
  }

  /** the longest word with a page that starts the characters `cs`: (its length, its page) */
  pub fn word_at(&self, cs: &[char]) -> Option<(usize, &BasePage)>
  {
    let ws = self.words.get(cs.first()?)?;
    let (w, key) = ws.iter().find(|(w, _)| cs.starts_with(w))?;
    match self.pages.get(key) { Some(PageOrRef::Page(p)) => Some((w.len(), p)), _ => None }
  }

  /** the length of the longest word with a page (0 when there is none) */
  pub fn longest_word(&self) -> usize
  {
    self.words.values().filter_map(|ws| ws.first()).map(|(w, _)| w.len()).max().unwrap_or(0)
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

  /** every page whose path starts with `folder` (e.g. ["studies"]), once each; not the redirects (old names) */
  pub fn pages_in(&self, folder: &[&str]) -> Vec<&BasePage>
  {
    let mut out: Vec<&BasePage> = self.pages.values()
      .filter_map(|v| match v {
        PageOrRef::Page(p) if p.redirect.is_none() && p.path.len() > folder.len() && p.path.iter().zip(folder.iter()).all(|(a, b)| a == b) => Some(p),
        _ => None,
      })
      .collect();
    // a page can be stored under several keys (its name, and longer paths when names collide)
    out.sort_by(|a, b| a.path.cmp(&b.path));
    out.dedup_by(|a, b| a.path == b.path);
    out
  }

  /** the page a redirect (`redirect: NAME`, an old name) sends to: Err with the problem when NAME is not one page
   * (missing, ambiguous) or is itself a redirect (a chain or a loop); None when the page is not a redirect */
  pub fn redirect_target(&self, page: &BasePage) -> Option<Result<&BasePage, String>>
  {
    let first = page.redirect.as_deref()?;
    let mut seen = vec![page.path.join("/")];
    let mut chain = vec![first.to_owned()];
    let mut name = first;
    loop
    {
      let target = match self.pages.get(name) {
        None => return Some(Err(format!("redirect to [[{}]]: there is no such page", name))),
        Some(PageOrRef::Index(idx)) => return Some(Err(format!("redirect to [[{}]]: ambiguous, it can be any of these pages: {}", name, idx.join(", ")))),
        Some(PageOrRef::Page(p)) => p,
      };
      let Some(next) = target.redirect.as_deref() else {
        if chain.len() == 1 { return Some(Ok(target)); }
        return Some(Err(format!("redirect to [[{}]], which is itself a redirect ({}): point it to [[{}]]", first, chain.join(" → "), name)));
      };
      let key = target.path.join("/");
      if seen.contains(&key) { return Some(Err(format!("redirect loop: {} → {}", page.path.last().map_or("", |s| s.as_str()), chain.join(" → ")))); }
      seen.push(key);
      chain.push(next.to_owned());
      name = next;
    }
  }

  /** the page itself, or the one it redirects to (when that is a page) */
  pub fn follow<'a>(&'a self, page: &'a BasePage) -> &'a BasePage
  {
    match self.redirect_target(page) { Some(Ok(t)) => t, _ => page }
  }

  /** the problems of the redirects: (the page's path, the problem), once per page */
  pub fn check_redirects(&self) -> Vec<(String, String)>
  {
    let mut out: Vec<(String, String)> = self.pages.values()
      .filter_map(|v| match v { PageOrRef::Page(p) => Some(p), _ => None })
      .filter_map(|p| match self.redirect_target(p)? { Err(e) => Some((p.path.join("/"), e)), Ok(_) => None })
      .collect();
    out.sort();
    out.dedup();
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
                crate::info!("integrating {:?} for lang {:?}", page.path, lang);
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

#[cfg(test)]
mod tests
{
  use super::*;

  /** a DB with the pages (path, redirect) */
  pub fn db_with(pages: &[(&str, Option<&str>)]) -> DB
  {
    let mut db = DB::new();
    for (path, redirect) in pages
    {
      let mut page = BasePage::default();
      page.title = MultiLang::Single(format!("title of {}", path));
      page.redirect = redirect.map(|r| r.to_owned());
      db.add_page(&mut PathBuf::from(path), page, redirect.is_some());
    }
    db.on_populated_pages();
    db
  }

  #[test]
  fn redirects()
  {
    let db = db_with(&[("sources/Jiyun", None), ("sources/集韻", Some("Jiyun")), ("sources/Other", None),
      ("a/Gone", Some("Nowhere")), ("a/One", Some("Two")), ("a/Two", Some("Jiyun")), ("a/X", Some("Y")), ("a/Y", Some("X")),
      ("a/Self", Some("Self"))]);
    let Some(PageOrRef::Page(old)) = db.query_page("集韻") else { panic!() };
    assert_eq!(db.follow(old).path, vec!["sources", "Jiyun"]);
    // the old names are left out of the folder lists
    let listed: Vec<String> = db.pages_in(&["sources"]).iter().map(|p| p.path.join("/")).collect();
    assert_eq!(listed, vec!["sources/Jiyun", "sources/Other"]);
    let problems = db.check_redirects();
    let msg = |p: &str| problems.iter().find(|(k, _)| k == p).map(|(_, m)| m.clone()).unwrap_or_default();
    assert!(msg("a/Gone").contains("there is no such page"), "{:?}", problems);
    assert!(msg("a/One").contains("itself a redirect (Two → Jiyun): point it to [[Jiyun]]"), "{:?}", problems);
    assert!(msg("a/X").contains("loop"), "{:?}", problems);
    assert!(msg("a/Self").contains("loop"), "{:?}", problems);
    assert_eq!(msg("sources/集韻"), "");
    assert_eq!(msg("a/Two"), "");
    assert_eq!(problems.len(), 5, "{:?}", problems);
  }
}
