//! The shared parts (Cauê asked, 2026-12-14): at the end of each context page `X+` of a hexagram or line, and of
//! each chapter page of the Daodejing, a folded block (`<details>`) with the other passages where a *different*
//! character has a part in common with a character of this passage, in the received text or in a manuscript.
//! The same character is left out: the character pages already list where it is.
//!
//! Units: every hexagram and line page (all the texts of `zhouyi.sources`: re, mw, sh, fu, xp, dh) and the 81
//! chapters of research/texts/道德經 (received text). The parts of a character are the immediate parts of its first
//! IDS in research/ids/ids.txt (CJKVI/CHISE, GPL: see research/ids/README.md), going down only through the
//! subtrees that have no character of their own, plus the character itself; a usage page named by its IDS
//! ([[⿱今凶-sh]]) is read the same way. Only the rare parts are shown: those in at most `MAX_UNITS` passages, and
//! not in `EXCLUDE`. Today's shape only: two characters may share a part that comes from different old drawings.
//! A chapter of the Daodejing is shown only when its page (`ddj_page`) exists.

use std::collections::{BTreeMap, HashMap, HashSet};
use std::path::Path;

use super::components::{han, idc};
use super::phrases::Phrases;
use super::zhouyi::Zhouyi;
use crate::model::Language;

/** a part in more passages than this is too common to say anything (tuned on the pages, 2026-12-14: with 12, a
 * line or judgement has 2 items in the median and 12 at most, a chapter of the Daodejing 7 and 21) */
pub const MAX_UNITS: usize = 12;

/** parts that are left out whatever their count: the everyday radicals (water, heart, mouth, person, hand), and
 * pieces of today's shape that are only strokes or that join different old drawings (亽 in 今 令 倉, 𡗗 in 奉 春 泰,
 * 龷 in 共 散 昔…); 乚 is the silk's punctuation mark */
const EXCLUDE: &str = "氵水氺心忄㣺口人亻手扌亽丆乛龴亅乂𠃌⺀乀𠄌丶丿乙乚𠂉⺈冂冖亠丷龷龶𡗗𣥂𧘇";

/** the page of a chapter of the Daodejing (the one place this name is made) */
pub fn ddj_page(n: usize) -> String { format!("Daodejing {:02}", n) }

/** one character of a passage: its form (a character, or the IDS of a usage page), how it is written in the block
 * (the character, or the [[link]] of its usage page), and the sources it is in */
struct Tok
{
  form: String,
  shown: String,
  sources: Vec<String>,
}

struct Unit
{
  /** the page of the passage (Hex09L3, Daodejing 06) */
  name: String,
  /** the page exists (the hexagram pages always do; a chapter of the Daodejing maybe not yet) */
  linked: bool,
  /** its characters, in the order they first appear */
  toks: Vec<Tok>,
}

#[derive(Default)]
pub struct Shared
{
  units: Vec<Unit>,
  by_name: HashMap<String, usize>,
  /** part -> unit -> the characters of that unit that carry it (indexes into its toks) */
  index: HashMap<String, BTreeMap<usize, Vec<usize>>>,
}

/** the characters of a text: (form, how it is written) for every Han character and every [[X-sh]] link to a usage
 * page of a character or of an IDS; other links (marks, unk-…) and 乚 are left out */
fn tokens(text: &str) -> Vec<(String, String)>
{
  let mut out = Vec::new();
  let mut rest = text;
  while let Some(c) = rest.chars().next()
  {
    if rest.starts_with("[[")
    {
      if let Some(end) = rest.find("]]")
      {
        let name = rest[2..end].split('|').next().unwrap_or("");
        if let Some((base, _)) = name.rsplit_once('-')
        {
          let bc: Vec<char> = base.chars().collect();
          let ok = match bc.as_slice() { [x] => han(*x), [x, ..] => idc(*x) && bc.iter().all(|&y| idc(y) || han(y)), [] => false };
          if ok { out.push((base.to_owned(), format!("[[{}]]", name))); }
        }
        rest = &rest[end + 2..];
        continue;
      }
    }
    if han(c) && c != '乚' { out.push((c.to_string(), c.to_string())); }
    rest = &rest[c.len_utf8()..];
  }
  out
}

/** an IDS tree: a leaf or an operator with its operands */
enum Node { Leaf(char), Op(Vec<Node>) }

fn parse(t: &[char], i: usize) -> Option<(Node, usize)>
{
  let c = *t.get(i)?;
  if !idc(c) { return Some((Node::Leaf(c), i + 1)); }
  let mut kids = Vec::new();
  let mut k = i + 1;
  for _ in 0..(if c == '⿲' || c == '⿳' { 3 } else { 2 })
  {
    let (n, e) = parse(t, k)?;
    kids.push(n);
    k = e;
  }
  Some((Node::Op(kids), k))
}

fn leaves(n: &Node, out: &mut Vec<String>)
{
  match n {
    Node::Leaf(c) => if han(*c) && !out.contains(&c.to_string()) { out.push(c.to_string()) },
    Node::Op(kids) => for k in kids { leaves(k, out) },
  }
}

/** the parts of an IDS: its immediate operands, going down through the operands that are themselves IDS */
fn ids_parts(ids: &str) -> Vec<String>
{
  let t: Vec<char> = ids.chars().collect();
  let mut out = Vec::new();
  if let Some((Node::Op(kids), _)) = parse(&t, 0) { for k in &kids { leaves(k, &mut out); } }
  out
}

/** the parts of a form (the form itself first), the excluded ones left out */
fn parts(ids: &HashMap<char, String>, form: &str) -> Vec<String>
{
  let mut out = vec![form.to_owned()];
  let fc: Vec<char> = form.chars().collect();
  let more = if fc.len() > 1 { ids_parts(form) } else { ids.get(&fc[0]).map(|d| ids_parts(d)).unwrap_or_default() };
  for p in more { if !out.contains(&p) { out.push(p); } }
  out.retain(|p| !(p.chars().count() == 1 && EXCLUDE.contains(p.as_str())));
  out
}

/** char -> its first IDS ([entity] tags left out) */
fn read_ids(path: &Path) -> anyhow::Result<HashMap<char, String>>
{
  let t = std::fs::read_to_string(path).map_err(|e| anyhow::anyhow!("{}: {}", path.display(), e))?;
  let mut out = HashMap::new();
  for l in t.lines()
  {
    if l.starts_with('#') { continue; }
    let f: Vec<&str> = l.split('\t').collect();
    if f.len() < 3 || f[1].chars().count() != 1 { continue; }
    let mut d = String::new();
    let mut tag = false;
    for ch in f[2].chars() { match ch { '[' => tag = true, ']' => tag = false, _ if !tag => d.push(ch), _ => {} } }
    out.insert(f[1].chars().next().unwrap(), d);
  }
  Ok(out)
}

impl Shared
{
  /** the passages: the hexagram and line pages (from `z`) and the chapters of research/texts/道德經; `pages` is
   * the name of every page of the site (to know which chapters have a page) */
  pub fn load(z: &Zhouyi, research: &Path, pages: &HashSet<String>) -> anyhow::Result<Shared>
  {
    let mut texts: Vec<(String, bool, Vec<(String, String)>)> = z.texts.iter().map(|(p, t)| (p.clone(), true, t.clone())).collect();
    let dir = research.join("texts/道德經");
    for n in 1..=81
    {
      let f = dir.join(format!("{:02}.txt", n));
      let t = std::fs::read_to_string(&f).map_err(|e| anyhow::anyhow!("{}: {}", f.display(), e))?;
      let name = ddj_page(n);
      texts.push((name.clone(), pages.contains(&name), vec![("re".into(), t)]));
    }
    let ids = read_ids(&research.join("ids/ids.txt"))?;
    Ok(Shared::build(texts, &ids))
  }

  fn build(texts: Vec<(String, bool, Vec<(String, String)>)>, ids: &HashMap<char, String>) -> Shared
  {
    let mut s = Shared::default();
    for (ui, (name, linked, srcs)) in texts.into_iter().enumerate()
    {
      let mut toks: Vec<Tok> = Vec::new();
      for (key, text) in &srcs
      {
        for (form, shown) in tokens(text)
        {
          match toks.iter_mut().find(|t| t.form == form) {
            Some(t) => if !t.sources.contains(key) { t.sources.push(key.clone()) },
            None => toks.push(Tok { form, shown, sources: vec![key.clone()] }),
          }
        }
      }
      for (ti, t) in toks.iter().enumerate()
      {
        for p in parts(ids, &t.form) { s.index.entry(p).or_default().entry(ui).or_default().push(ti); }
      }
      s.by_name.insert(name.clone(), ui);
      s.units.push(Unit { name, linked, toks });
    }
    s
  }

  /** the block of the passage `name` (empty when it has no shared part, or is not a passage) */
  pub fn block(&self, name: &str, lang: Language) -> String
  {
    let Some(&u) = self.by_name.get(name) else { return String::new() };
    let p = Phrases::get(lang);
    let unit = &self.units[u];
    // (count, first character of this passage that carries it, part, line)
    let mut items: Vec<(usize, usize, &str, String)> = Vec::new();
    for (part, us) in &self.index
    {
      let Some(mine) = us.get(&u) else { continue };
      if us.len() > MAX_UNITS { continue; }
      let my_forms: Vec<&str> = mine.iter().map(|&t| unit.toks[t].form.as_str()).collect();
      // the other characters, in the order of their first passage, each with its passages in the text's order
      let mut others: Vec<(&str, &str, Vec<String>)> = Vec::new();
      for (&o, ts) in us
      {
        let other = &self.units[o];
        if o == u || !other.linked { continue; }
        for &t in ts
        {
          let tok = &other.toks[t];
          if my_forms.contains(&tok.form.as_str()) { continue; }
          let at = format!("[[{}|{}]]{}", other.name, other.name, sources(p, &tok.sources));
          match others.iter_mut().find(|(f, _, _)| *f == tok.form) {
            Some((_, _, v)) => v.push(at),
            None => others.push((&tok.form, &tok.shown, vec![at])),
          }
        }
      }
      if others.is_empty() { continue; }
      let here: Vec<String> = mine.iter().map(|&t| format!("{}{}", unit.toks[t].shown, sources(p, &unit.toks[t].sources))).collect();
      let shown_part = if part.chars().count() > 1 { mine.iter().map(|&t| &unit.toks[t]).find(|t| &t.form == part).map(|t| t.shown.clone()).unwrap_or(part.clone()) } else { part.clone() };
      let mut line = format!("* **{}**: {} {}", shown_part, p.shared_here, here.join(", "));
      for (_, shown, at) in &others { line += &format!("; {} {} {}", shown, p.shared_in, at.join(", ")); }
      items.push((us.len(), mine[0], part, line));
    }
    if items.is_empty() { return String::new(); }
    items.sort();
    let mut out = vec![format!("<details class=\"shared-parts\">\n<summary>{}</summary>\n", p.shared_summary), (p.shared_intro)(MAX_UNITS), String::new()];
    out.extend(items.into_iter().map(|i| i.3));
    out.push(String::new());
    out.push("</details>".into());
    out.join("\n")
  }
}

/** " (Xangai, Fuyang)": the manuscripts that have the character, when the received text does not */
fn sources(p: &Phrases, keys: &[String]) -> String
{
  if keys.iter().any(|k| k == "re") { return String::new(); }
  let names: Vec<&str> = keys.iter().map(|k| super::phrases::lookup(p.shared_sources, k).unwrap_or(k.as_str())).collect();
  format!(" ({})", names.join(", "))
}

#[cfg(test)]
mod tests
{
  use super::*;

  fn ids() -> HashMap<char, String>
  {
    [('妻', "⿱⿻十⿻コ一女"), ('淒', "⿰氵妻"), ('欲', "⿰谷欠"), ('浴', "⿰氵谷"), ('谷', "谷"), ('今', "⿱亽㇇")]
      .into_iter().map(|(c, d)| (c, d.to_owned())).collect()
  }

  #[test]
  fn parts_and_tokens()
  {
    let ids = ids();
    // the immediate parts, through the subtree without a name; コ is not Han, 氵 is excluded
    assert_eq!(parts(&ids, "妻"), vec!["妻", "十", "一", "女"]);
    assert_eq!(parts(&ids, "淒"), vec!["淒", "妻"]);
    assert_eq!(parts(&ids, "⿱今凶"), vec!["⿱今凶", "今", "凶"]);
    assert_eq!(tokens("六晶未淒[[𥝢-sh]]涉乚[[sh-solid-red]][[⿱今凶-sh]][[unk-衢-sh]]"),
      vec![("六".into(), "六".into()), ("晶".into(), "晶".into()), ("未".into(), "未".into()), ("淒".into(), "淒".into()),
        ("𥝢".into(), "[[𥝢-sh]]".into()), ("涉".into(), "涉".into()), ("⿱今凶".into(), "[[⿱今凶-sh]]".into())]);
  }

  #[test]
  fn block()
  {
    let t = |name: &str, linked: bool, s: &[(&str, &str)]| (name.to_owned(), linked, s.iter().map(|(k, v)| (k.to_string(), v.to_string())).collect());
    let s = Shared::build(vec![
      t("Hex09L3", true, &[("re", "夫妻反目"), ("mw", "夫妻")]),
      t("Hex28L2", true, &[("re", "老夫得其女妻")]),
      t("Hex64L3", true, &[("re", "未濟"), ("sh", "未淒")]),
      t("Daodejing 06", false, &[("re", "谷神")]),
      t("Daodejing 01", true, &[("re", "無欲")]),
    ], &ids());
    // 淒 (only in Shanghai) shares 妻 with 妻; Hex28L2 has the same 妻 as Hex09L3, so only Hex64L3 is listed there;
    // 女 is a part of 妻 and is in Hex28L2 by itself; the rarer part comes first
    assert_eq!(s.block("Hex09L3", Language::PtBr).lines().filter(|l| l.starts_with('*')).collect::<Vec<_>>(),
      vec!["* **女**: aqui 妻; 女 em [[Hex28L2|Hex28L2]]", "* **妻**: aqui 妻; 淒 em [[Hex64L3|Hex64L3]] (Xangai)"]);
    assert_eq!(s.block("Hex64L3", Language::En).lines().filter(|l| l.starts_with('*')).collect::<Vec<_>>(),
      vec!["* **妻**: here 淒 (Shanghai); 妻 in [[Hex09L3|Hex09L3]], [[Hex28L2|Hex28L2]]"]);
    // a chapter without a page is not linked: 01 has nothing to show; 06 shows 01, in a folded block
    assert_eq!(s.block("Daodejing 01", Language::PtBr), "");
    let b = s.block("Daodejing 06", Language::PtBr);
    assert!(b.starts_with("<details class=\"shared-parts\">\n<summary>") && b.ends_with("\n\n</details>"));
    assert_eq!(b.lines().filter(|l| l.starts_with('*')).collect::<Vec<_>>(), vec!["* **谷**: aqui 谷; 欲 em [[Daodejing 01|Daodejing 01]]"]);
    assert_eq!(s.block("Hex99", Language::PtBr), "");
  }
}
