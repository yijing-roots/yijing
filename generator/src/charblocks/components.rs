//! @COMPONENTS@: in which of our characters a component appears, computed at each build (until 2026-12-12
//! research/tools/compuse.py wrote these lines into the component pages; it is in research/tools/old/).
//!
//! Line 1, "Nos nossos caracteres, X aparece em: …; nos manuscritos: …", is what our pages say: a page counts when
//! X is in its **Composição** bullet (with the sub-bullets, prose included), or in an IDS in the title or the name of
//! a usage page (⿱艹貨-sh). IDS elsewhere on a page are other characters (variants in the Zhouyi block, the lists
//! of the component pages); only when X is in no Composição does its line name the IDS quoted on other pages
//! ("aparece só em formas citadas: ⿱仕肉 (em 胏)").
//! Line 2, "Pela forma de hoje …", is our other single-character pages whose character contains X in today's shape,
//! by the CJKVI/CHISE IDS (research/ids/ids.txt, GPL: see research/ids/README.md), every variant, recursively.
//! The Portuguese pages (content/chinese/*.pt-br.md and usage/*.pt-br.md) are read for both languages.

use std::collections::{HashMap, HashSet};
use std::path::Path;

use super::zhouyi::{self, Zhouyi};
use crate::model::Language;

/** the cuts: our characters, usage pages, today's shape */
const MAXC: usize = 60;
const MAXU: usize = 12;
const MAXT: usize = 40;
pub const MARKER: &str = "@COMPONENTS@";

/** a character of the CJK blocks (compuse.py's HAN) */
pub(super) fn han(c: char) -> bool
{
  matches!(c, '\u{2E80}'..='\u{2FDF}' | '\u{3400}'..='\u{9FFF}' | '\u{F900}'..='\u{FAFF}' | '\u{20000}'..='\u{3FFFF}')
}
pub(super) fn idc(c: char) -> bool { ('\u{2FF0}'..='\u{2FFB}').contains(&c) }

/** the end of the IDS that starts at t[i] (an IDC and exactly its operands), None when it is not complete */
fn ids_end(t: &[char], i: usize) -> Option<usize>
{
  let c = *t.get(i)?;
  if idc(c)
  {
    let mut k = i + 1;
    for _ in 0..(if c == '⿲' || c == '⿳' { 3 } else { 2 }) { k = ids_end(t, k)?; }
    return Some(k);
  }
  if han(c) { Some(i + 1) } else { None }
}

/** the IDS strings in a text (an IDC with exactly its operands, so a following character is not taken in) */
pub fn ids_in(text: &str) -> Vec<String>
{
  let t: Vec<char> = text.chars().collect();
  let (mut out, mut i) = (Vec::new(), 0);
  while i < t.len()
  {
    if idc(t[i])
    {
      if let Some(e) = ids_end(&t, i) { out.push(t[i..e].iter().collect()); i = e; continue; }
    }
    i += 1;
  }
  out
}

fn is_comp_page(t: &str) -> bool { t.lines().any(|l| l.trim() == MARKER) }

fn indent(l: &str) -> usize { l.chars().count() - l.trim_start().chars().count() }

/** the text of a page that names its parts: its Composição bullet, an IDS in its title, an IDS as its name */
fn comp_text(t: &str, name: &str) -> String
{
  let ls: Vec<&str> = t.split('\n').collect();
  let mut out: Vec<String> = Vec::new();
  for (k, l) in ls.iter().enumerate()
  {
    if !l.contains("**Composição") { continue; }
    let ind = indent(l);
    out.push(l.to_string());
    for l2 in &ls[k + 1..]
    {
      if !l2.trim().is_empty() && indent(l2) > ind { out.push(l2.to_string()); } else { break; }
    }
  }
  // an IDS in the title (a usage page: "⿱艹采 por 菜")
  if !is_comp_page(t)
  {
    if let Some(title) = t.split('\n').position(|l| l.starts_with("title:")).map(|k| {
      // "title:" then any whitespace (even a line break) and the rest of that line
      let rest: String = ls[k..].join("\n")["title:".len()..].trim_start().to_owned();
      rest.split('\n').next().unwrap_or("").to_owned()
    })
    {
      out.extend(ids_in(&title));
    }
  }
  let base = name.split('-').next().unwrap_or("");
  if base.chars().count() > 1 { out.push(base.to_owned()); }   // a usage page named by its IDS (⿱艹貨-sh)
  out.join("\n")
}

struct Page
{
  name: String,
  usage: bool,
  /** the parts named on the page (comp_text) */
  comp: String,
  /** the whole text */
  raw: String,
}

#[derive(Default)]
pub struct Components
{
  /** every page of content/chinese and content/chinese/usage with a pt-br text, by file path */
  pages: Vec<Page>,
  /** the single-character pages and every part of their character in today's shape */
  today: Vec<(String, HashSet<char>)>,
  /** for each page of `pages`, the IDS written on it outside [[links]] (its Zhouyi block filled), each once, in the
   * order first seen; None for the component pages. Made at the first `quoted` (the same for every X) */
  ids: std::sync::OnceLock<Vec<Option<Vec<String>>>>,
}

impl Components
{
  pub fn load(content: &Path, research: &Path) -> anyhow::Result<Components>
  {
    let dir = content.join("chinese");
    let mut files: Vec<(String, std::path::PathBuf, bool)> = Vec::new();
    for (sub, usage) in [("", false), ("usage/", true)]
    {
      for e in std::fs::read_dir(dir.join(sub))?
      {
        let p = e?.path();
        let Some(f) = p.file_name().and_then(|f| f.to_str()).map(|s| s.to_owned()) else { continue };
        if f.ends_with(".pt-br.md") { files.push((format!("{}{}", sub, f), p, usage)); }
      }
    }
    files.sort();
    let mut pages = Vec::new();
    for (key, p, usage) in files
    {
      let raw = crate::build::files::read(&p)?;
      let f = key.rsplit('/').next().unwrap_or("");
      let name = f[..f.len() - ".pt-br.md".len()].to_owned();
      pages.push(Page { comp: comp_text(&raw, &name), name, usage, raw });
    }
    let ids = read_ids(&research.join("ids/ids.txt"))?;
    let today = pages.iter().filter(|p| !p.usage && p.name.chars().count() == 1)
      .map(|p| { let c = p.name.chars().next().unwrap(); (p.name.clone(), parts(&ids, c)) }).collect();
    Ok(Components { pages, today, ids: Default::default() })
  }

  /** (our characters, our usage pages, other characters with x in today's shape only) */
  fn users(&self, x: &str) -> (Vec<&str>, Vec<&str>, Vec<&str>)
  {
    let (mut top, mut used) = (Vec::new(), Vec::new());
    for p in &self.pages
    {
      if p.name == x || !p.comp.contains(x) { continue; }
      if p.usage && p.name.split('-').next() == Some(x) { continue; }   // x's own usage pages
      if p.usage { used.push(p.name.as_str()) } else { top.push(p.name.as_str()) }
    }
    let xc: Vec<char> = x.chars().collect();
    let today = if xc.len() != 1 { Vec::new() } else {
      self.today.iter().filter(|(n, s)| n != x && !top.contains(&n.as_str()) && s.contains(&xc[0])).map(|(n, _)| n.as_str()).collect()
    };
    (top, used, today)
  }

  /** [(IDS, page)]: the IDS with x written on a page (its Zhouyi block filled) outside [[links]], on the pages other
   * than the component pages */
  fn quoted(&self, x: &str, z: &Zhouyi) -> Vec<(String, &str)>
  {
    let ids = self.ids.get_or_init(|| self.pages.iter().map(|p| {
      if is_comp_page(&p.raw) { return None; }
      let text = if p.usage { p.raw.clone() } else {
        p.raw.split('\n').map(|l| if l == "@ZHOUYI@" { zhouyi::block(z, &p.name, Language::PtBr) } else { l.to_owned() })
          .collect::<Vec<_>>().join("\n")
      };
      let mut seen = HashSet::new();
      Some(ids_in(&no_links(&text)).into_iter().filter(|s| seen.insert(s.clone())).collect())
    }).collect());
    let mut out = Vec::new();
    for (p, ids) in self.pages.iter().zip(ids)
    {
      let Some(ids) = ids else { continue };
      if p.name == x { continue; }
      for s in ids { if s.contains(x) { out.push((s.clone(), p.name.as_str())); } }
    }
    out
  }
}

fn no_links(t: &str) -> String
{
  let mut out = String::new();
  let mut rest = t;
  while let Some(i) = rest.find("[[")
  {
    match rest[i + 2..].find(']') {
      // compuse.py's \[\[[^\]]*\]\]: the first ']' must start ']]'
      Some(j) if rest[i + 2 + j..].starts_with("]]") => { out.push_str(&rest[..i]); rest = &rest[i + 2 + j + 2..]; }
      _ => { out.push_str(&rest[..i + 2]); rest = &rest[i + 2..]; }
    }
  }
  out.push_str(rest);
  out
}

/** char -> the parts in its IDS (every variant of the line, [entity] tags left out) */
fn read_ids(path: &Path) -> anyhow::Result<HashMap<char, Vec<char>>>
{
  let t = std::fs::read_to_string(path).map_err(|e| anyhow::anyhow!("{}: {}", path.display(), e))?;
  let mut raw = HashMap::new();
  for l in t.lines()
  {
    if l.starts_with('#') { continue; }
    let f: Vec<&str> = l.split('\t').collect();
    if f.len() < 3 { continue; }
    let Some(c) = f[1].chars().next().filter(|_| f[1].chars().count() == 1) else { continue };
    let mut v: Vec<char> = Vec::new();
    for x in &f[2..]
    {
      let mut depth = false;
      for ch in x.chars()
      {
        match ch { '[' => depth = true, ']' if depth => depth = false, _ if !depth && han(ch) && ch != c && !v.contains(&ch) => v.push(ch), _ => {} }
      }
    }
    raw.insert(c, v);
  }
  Ok(raw)
}

/** every part of c, recursively (c itself left out) */
fn parts(ids: &HashMap<char, Vec<char>>, c: char) -> HashSet<char>
{
  let mut seen = HashSet::new();
  let mut todo = vec![c];
  while let Some(x) = todo.pop()
  {
    for &p in ids.get(&x).map(|v| v.as_slice()).unwrap_or(&[])
    {
      if p != c && seen.insert(p) { todo.push(p); }
    }
  }
  seen
}

struct Words
{
  in_ours: &'static str,
  in_ms: &'static str,
  ms_only: &'static str,
  today: &'static str,
  quoted: &'static str,
  quoted_in: &'static str,
  nowhere: &'static str,
  in_all: &'static str,
}

const PT: Words = Words {
  in_ours: "* Nos nossos caracteres, {} aparece em: ", in_ms: "nos manuscritos: ", ms_only: "* Nos nossos caracteres, {} aparece ",
  today: "* Pela forma de hoje (sem olhar as formas antigas), {} está também em: ",
  quoted: "* Nos nossos caracteres, {} aparece só em formas citadas: ", quoted_in: "em",
  nowhere: "* Nos nossos caracteres, {} ainda não aparece fora das páginas de outras partes.", in_all: "ao todo",
};
const EN: Words = Words {
  in_ours: "* In our characters, {} appears in: ", in_ms: "in the manuscripts: ", ms_only: "* In our characters, {} appears ",
  today: "* By today's form (without looking at the old forms), {} is also in: ",
  quoted: "* In our characters, {} appears only in quoted forms: ", quoted_in: "on",
  nowhere: "* In our characters, {} does not yet appear outside the pages of other parts.", in_all: "in all",
};

fn cut(items: &[String], n: usize, sep: &str, w: &Words) -> String
{
  if items.len() <= n { return items.join(sep); }
  format!("{} … ({} {})", items[..n].join(sep), items.len(), w.in_all)
}

/** the lines of the component X's page */
pub fn block(d: &Components, z: &Zhouyi, x: &str, lang: Language) -> String
{
  let w = match lang { Language::PtBr => &PT, Language::En => &EN };
  let (top, used, today) = d.users(x);
  let own = |v: &[&str]| v.iter().map(|s| s.to_string()).collect::<Vec<_>>();
  let mut out = Vec::new();
  if !top.is_empty() || !used.is_empty()
  {
    let mut s = (if top.is_empty() { w.ms_only } else { w.in_ours }).replace("{}", x);
    if !top.is_empty() { s += &cut(&own(&top), MAXC, " ", w); }
    if !used.is_empty()
    {
      if !top.is_empty() { s += "; "; }
      s += w.in_ms;
      s += &cut(&used.iter().map(|u| format!("[[{}]]", u)).collect::<Vec<_>>(), MAXU, ", ", w);
    }
    out.push(s + ".");
  }
  if !today.is_empty() { out.push(format!("{}{}.", w.today.replace("{}", x), cut(&own(&today), MAXT, " ", w))); }
  if out.is_empty()
  {
    let q = d.quoted(x, z);
    if q.is_empty() { out.push(w.nowhere.replace("{}", x)); } else {
      let l: Vec<String> = q.iter().take(MAXU).map(|(s, n)| if n.chars().count() == 1 { format!("{} ({} {})", s, w.quoted_in, n) }
        else { format!("{} ({} [[{}]])", s, w.quoted_in, n) }).collect();
      out.push(format!("{}{}.", w.quoted.replace("{}", x), l.join(", ")));
    }
  }
  out.join("\n")
}

#[cfg(test)]
mod tests
{
  use super::*;

  #[test]
  fn ids_strings()
  {
    assert_eq!(ids_in("a ⿱艹貨 b ⿰木"), vec!["⿱艹貨".to_owned()]);
    assert_eq!(ids_in("⿳⺊冖⿱八心-tsi"), vec!["⿳⺊冖⿱八心".to_owned()]);
    assert_eq!(no_links("x [[a]] y [[b] z"), "x  y [[b] z");
  }

  #[test]
  fn lines()
  {
    let page = |name: &str, usage: bool, raw: &str| Page { name: name.into(), usage, comp: comp_text(raw, name), raw: raw.into() };
    let d = Components {
      pages: vec![
        page("卜", false, "---\ntitle: x\n---\n@COMPONENTS@\n"),
        page("占", false, "---\ntitle: x\n---\n* **Composição:** ⺊ + 口\n    * 口 a boca\n\nfim 卜"),
        page("⿳⺊冖⿱八心-tsi", true, "---\ntitle: y\n---\n"),
      ],
      today: vec![("占".into(), ['卜', '口'].into_iter().collect()), ("卜".into(), HashSet::new())],
      ids: Default::default(),
    };
    let z = Zhouyi::default();
    assert_eq!(block(&d, &z, "⺊", Language::PtBr), "* Nos nossos caracteres, ⺊ aparece em: 占; nos manuscritos: [[⿳⺊冖⿱八心-tsi]].");
    assert_eq!(block(&d, &z, "口", Language::En), "* In our characters, 口 appears in: 占.");
    assert_eq!(block(&d, &z, "卜", Language::PtBr), "* Pela forma de hoje (sem olhar as formas antigas), 卜 está também em: 占.");
  }
}
