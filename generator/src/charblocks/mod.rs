//! The markers of the character pages, filled at build time. A line of content/chinese/C.{pt-br,en}.md that is
//! only a marker becomes a block of lines (an empty block takes its line with it):
//!   @FORMS@     the old forms of C (research/chardata/forms.json, written by research/tools/chardata.py)
//!   @FORMS:X@   the old forms of the component X, chosen for C's page (the same file)
//!   @ZHOUYI@    C in the received Zhouyi and in the variants of the hexagram pages (computed from them)
//!   @TEXTS@     how many times C is in research/texts, per period (computed from them)
//!   @COMPONENTS@ in which of our characters the component C appears (our pages' Composição bullets, and today's
//!               shape by research/ids/ids.txt); see `components`
//! And at the end of the context pages X+ of the hexagrams and lines, and of the chapter pages of the Daodejing, a
//! folded block of the parts their characters share with other passages (`shared`, appended by `with_shared`).
//! Until 2026-12-12 research/tools/charpage.py wrote these blocks into the pages; the phrases are in `phrases`.

pub mod components;
pub mod forms;
pub mod phrases;
pub mod shared;
pub mod srcnames;
pub mod texts;
pub mod zhouyi;

use std::path::Path;

use crate::model::Language;

/** what the blocks are made from, read once per build */
pub struct Data
{
  pub forms: forms::Forms,
  pub zhouyi: zhouyi::Zhouyi,
  pub components: components::Components,
  pub shared: shared::Shared,
  texts_dir: std::path::PathBuf,
}

impl Data
{
  /** reads research/chardata/forms.json and the hexagram pages; a problem is reported, and the blocks it
   * concerns are left empty */
  pub fn load(content: &Path, research: &Path) -> Data
  {
    let path = research.join("chardata/forms.json");
    let forms = match std::fs::read_to_string(&path) {
      Ok(t) => serde_json::from_str(&t).unwrap_or_else(|e| { crate::report::error(format!("{}: {}", path.display(), e)); Default::default() }),
      Err(e) => { crate::report::error(format!("{}: {}", path.display(), e)); Default::default() }
    };
    let zhouyi = zhouyi::Zhouyi::load(&content.join("yijing/hex")).unwrap_or_else(|e| {
      crate::report::error(format!("content/yijing/hex: {}", e)); Default::default()
    });
    let components = components::Components::load(content, research).unwrap_or_else(|e| {
      crate::report::error(format!("@COMPONENTS@: {}", e)); Default::default()
    });
    // the name of every page (a chapter of the Daodejing is linked only when its page exists)
    let pages: std::collections::HashSet<String> = walkdir::WalkDir::new(content).into_iter().filter_map(|e| e.ok())
      .filter_map(|e| e.file_name().to_str().filter(|f| f.ends_with(".md")).and_then(|f| f.split('.').next()).map(|s| s.to_owned()))
      .collect();
    let shared = shared::Shared::load(&zhouyi, content, research, &pages).unwrap_or_else(|e| {
      crate::report::error(format!("shared parts: {}", e)); Default::default()
    });
    Data { forms, zhouyi, components, shared, texts_dir: research.join("texts") }
  }

  /** the text of the page `name` with the block of the parts it shares with other passages at its end: a context
   * page X+ of a hexagram or line page X, or a chapter page of the Daodejing, when the text has a body (an English
   * stub without text is left as it is) */
  pub fn with_shared(&self, raw: &str, name: &str, lang: Language) -> String
  {
    let unit = name.strip_suffix('+').filter(|x| x.starts_with("Hex")).unwrap_or(name);
    if unit == name && !name.starts_with("Daodejing ") { return raw.to_owned(); }
    let body = raw.strip_prefix("---").and_then(|r| r.find("\n---").map(|i| &r[i + 4..])).unwrap_or(raw);
    if body.trim().is_empty() { return raw.to_owned(); }
    let block = self.shared.block(unit, lang);
    if block.is_empty() { return raw.to_owned(); }
    format!("{}\n\n{}\n", raw.trim_end(), block)
  }

  /** an empty set (for tests) */
  pub fn empty() -> Data { Data { forms: Default::default(), zhouyi: Default::default(), components: Default::default(), shared: Default::default(), texts_dir: Default::default() } }

  /** the lines of a marker (None: not a marker) */
  fn block(&self, line: &str, c: &str, lang: Language, file: &str) -> Option<Vec<String>>
  {
    let name = line.strip_prefix('@')?.strip_suffix('@')?;
    if line == components::MARKER
    {
      let text = components::block(&self.components, &self.zhouyi, c, lang);
      return Some(if text.is_empty() { Vec::new() } else { text.split('\n').map(|s| s.to_owned()).collect() });
    }
    let text = match name {
      "ZHOUYI" => zhouyi::block(&self.zhouyi, c, lang),
      "TEXTS" => texts::get(&self.texts_dir).and_then(|t| t.line(c, lang)).unwrap_or_default(),
      "FORMS" => forms::block(&self.forms, c, None, lang).unwrap_or_else(|| {
        crate::report::warning(format!("{}: @FORMS@: research/chardata/forms.json has no forms of {} (run research/tools/chardata.py {})", file, c, c));
        String::new()
      }),
      _ => {
        let x = name.strip_prefix("FORMS:")?;
        if x.chars().count() != 1 { return None; }
        forms::block(&self.forms, c, Some(x), lang).unwrap_or_else(|| {
          crate::report::warning(format!("{}: @FORMS:{}@: research/chardata/forms.json has no forms of {} for {} (run research/tools/chardata.py {})", file, x, x, c, c));
          String::new()
        })
      }
    };
    if text.is_empty() { return Some(Vec::new()); }
    Some(text.split('\n').map(srcnames::convert_line).collect())
  }

  /** the page text with its markers filled (the text itself when it has none); C is the page's character */
  pub fn expand(&self, raw: &str, c: &str, lang: Language, file: &str) -> String
  {
    if !raw.contains("\n@") { return raw.to_owned(); }
    let mut out: Vec<String> = Vec::new();
    for l in raw.split('\n')
    {
      match self.block(l, c, lang, file) {
        Some(lines) => out.extend(lines),
        None => out.push(l.to_owned()),
      }
    }
    out.join("\n")
  }
}

#[cfg(test)]
mod tests
{
  use super::*;

  #[test]
  fn expand_markers()
  {
    let mut d = Data::empty();
    d.zhouyi.rows = vec![("Hex13".into(), "同人于野，亨。".into())];
    let page = "---\ntitle: x\n---\n### No Zhouyi\n@ZHOUYI@\n\n### Formas antigas\n@FORMS@\n@NOT A MARKER@\nfim";
    let out = d.expand(page, "人", Language::PtBr, "test");
    assert_eq!(out, "---\ntitle: x\n---\n### No Zhouyi\n* 1 vez no texto recebido, em 1 trecho.\n    * [[Hex13]]: 同**人**于野，亨。\n\n### Formas antigas\n@NOT A MARKER@\nfim");
    // a page without markers is left as it is
    assert_eq!(d.expand("a\nb", "人", Language::PtBr, "test"), "a\nb");
  }
}
