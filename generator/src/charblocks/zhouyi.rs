//! @ZHOUYI@: where a character is in the received Zhouyi (the `re` texts of the hexagram and line pages) and in
//! the variants recorded in those pages (`variants:`, and the other sources of `name:`), computed at each build.

use std::collections::HashMap;
use std::path::Path;

use yaml_rust2::{Yaml, YamlLoader};

use super::phrases::Phrases;
use crate::model::Language;

/** the sources of a hexagram name that are transcribed in full (the others are variants) */
const MAIN: &[&str] = &["re", "si", "sg", "mw", "sh", "tsi", "wj", "fu", "hh", "xp", "dh", "ma"];
/** the source pages of the variants, by key (a key not listed is its own page name) */
const VPAGE: &[(&str, &str)] = &[("tsi-sf", "Tsinghua Shifa"), ("sw", "Shuowen Jiezi"), ("jd", "Jingdian Shiwen"), ("jj", "Zhouyi Jijie"),
  ("ts", "Tang Stone Classics"), ("sn", "Nan Song Chukeben"), ("jk", "Ruan Yuan Jiaokanji")];
/** the Mawangdui commentaries */
const VMW: &[(&str, &str)] = &[("mw-ezw", "Ersanzi wen"), ("mw-xc", "Mawangdui Xici"), ("mw-zh", "Yi zhi yi"), ("mw-yao", "Yao"),
  ("mw-mh", "Miao He"), ("mw-zl", "Zhao Li")];

/** one variant: the page, the received text, the variant, the source (key, edition) or a label, the reference */
#[derive(Debug, Clone)]
pub struct Variant
{
  pub page: String,
  pub r: String,
  pub v: String,
  /** the source key and its edition (None: no label, the reference names the book) */
  pub src: Option<(String, Option<String>)>,
  pub p: String,
  /** the note in English (`p_en`), empty when there is none (then `p` is used on English pages) */
  pub p_en: String,
}

#[derive(Default)]
pub struct Zhouyi
{
  /** (page, received text without spaces) of every hexagram and line page, in file-name order */
  pub rows: Vec<(String, String)>,
  pub variants: Vec<Variant>,
  /** (page, [(source key, text)]): every text of `zhouyi.sources` (re, mw, sh, fu, xp, dh…), in the page's order */
  pub texts: Vec<(String, Vec<(String, String)>)>,
}

/** a YAML value as text (as Python's str() writes it) */
fn text(y: &Yaml) -> Option<String>
{
  match y {
    Yaml::String(s) | Yaml::Real(s) => Some(s.clone()),
    Yaml::Integer(i) => Some(i.to_string()),
    Yaml::Boolean(b) => Some(if *b { "True" } else { "False" }.to_owned()),
    _ => None,
  }
}

fn no_space(s: &str) -> String { s.chars().filter(|c| !c.is_whitespace()).collect() }

impl Zhouyi
{
  /** reads every content/yijing/hex/Hex*.md */
  pub fn load(hex_dir: &Path) -> anyhow::Result<Zhouyi>
  {
    let mut names: Vec<String> = std::fs::read_dir(hex_dir)?
      .filter_map(|e| e.ok())
      .filter_map(|e| e.file_name().to_str().map(|s| s.to_owned()))
      .filter(|n| n.starts_with("Hex") && n.ends_with(".md"))
      .collect();
    names.sort();
    let mut z = Zhouyi::default();
    for n in names
    {
      let raw = crate::build::files::read(&hex_dir.join(&n))?;
      let fm = raw.split("---").nth(1).unwrap_or("");
      let docs = YamlLoader::load_from_str(fm).map_err(|e| anyhow::anyhow!("{}: {}", n, e))?;
      let Some(y) = docs.first() else { continue };
      let page = n[..n.len() - 3].to_owned();
      let re = text(&y["zhouyi"]["sources"]["re"]).unwrap_or_default();
      z.rows.push((page.clone(), no_space(&re)));
      if let Yaml::Hash(ss) = &y["zhouyi"]["sources"]
      {
        let t = ss.iter().filter_map(|(k, v)| Some((k.as_str()?.to_owned(), text(v)?))).collect();
        z.texts.push((page.clone(), t));
      }
      // the other sources of the name are variants ("X（edition）; Y")
      if let Yaml::Hash(ns) = &y["name"]["sources"]
      {
        if let Some(r) = ns.get(&Yaml::String("re".into())).and_then(text).filter(|s| !s.is_empty())
        {
          for (k, val) in ns
          {
            let Some(k) = k.as_str() else { continue };
            if MAIN.contains(&k) { continue; }
            for part in text(val).unwrap_or_default().split("; ")
            {
              let part = part.trim();
              let (v, e) = match (part.find('（'), part.ends_with('）')) {
                (Some(i), true) => (&part[..i], Some(part[i + '（'.len_utf8()..part.len() - '）'.len_utf8()].to_owned())),
                _ => (part, None),
              };
              z.variants.push(Variant { page: page.clone(), r: r.trim().to_owned(), v: v.to_owned(), src: Some((k.to_owned(), e.filter(|e| !e.is_empty()))), p: String::new(), p_en: String::new() });
            }
          }
        }
      }
      if let Yaml::Array(vs) = &y["variants"]
      {
        for v in vs
        {
          let s = v["s"].as_str().unwrap_or("").to_owned();
          let p = text(&v["p"]).unwrap_or_default().replace("[[Wang Huaping 2020]] ", "");
          let p_en = text(&v["p_en"]).unwrap_or_default().replace("[[Wang Huaping 2020]] ", "");
          // a quotation whose reference already links the book: the reference alone
          let src = if s == "yin" && p.starts_with("[[") { None } else { Some((s, text(&v["e"]).filter(|e| !e.is_empty()))) };
          z.variants.push(Variant { page: page.clone(), r: text(&v["r"]).unwrap_or_default(), v: text(&v["v"]).unwrap_or_default(), src, p, p_en });
        }
      }
    }
    Ok(z)
  }
}

/** the source of a variant as it is written in the list */
fn source(p: &Phrases, src: &Option<(String, Option<String>)>) -> String
{
  let Some((s, e)) = src else { return String::new() };
  let ed = e.as_ref().map(|e| format!(" ({})", e)).unwrap_or_default();
  if let Some((_, page)) = VMW.iter().find(|(k, _)| k == s) { return format!("[[{}]]{}", page, ed); }
  if s == "yin" { return e.clone().unwrap_or_else(|| p.quotation.to_owned()); }
  let page = VPAGE.iter().find(|(k, _)| k == s).map(|(_, v)| *v).unwrap_or(s);
  format!("[[{}]]{}", page, ed)
}

/** the variants grouped by (page, received, variant), in the order first seen */
fn group(p: &Phrases, rows: &[&Variant], lang: Language) -> Vec<String>
{
  let mut order: Vec<(&str, &str, &str)> = Vec::new();
  let mut by: HashMap<(&str, &str, &str), Vec<String>> = HashMap::new();
  for v in rows
  {
    let key = (v.page.as_str(), v.r.as_str(), v.v.as_str());
    let s = source(p, &v.src);
    let note = if lang == Language::En && !v.p_en.is_empty() { &v.p_en } else { &v.p };
    let one = if !note.is_empty() && !s.is_empty() { format!("{}, {}", s, note) } else { format!("{}{}", s, note) };
    by.entry(key).or_insert_with(|| { order.push(key); Vec::new() }).push(one);
  }
  order.iter().map(|k| format!("    * [[{}]]: {} → {} — {}", k.0, k.1, k.2, by[k].join("; "))).collect()
}

fn variants(z: &Zhouyi, c: &str, p: &Phrases, lang: Language) -> Vec<String>
{
  let mut out = Vec::new();
  let rows: Vec<&Variant> = z.variants.iter().filter(|v| v.r.contains(c)).collect();
  if !rows.is_empty()
  {
    out.push(p.variants_head.to_owned());
    out.extend(group(p, &rows, lang));
  }
  let rows: Vec<&Variant> = z.variants.iter().filter(|v| v.v.contains(c) && !v.r.contains(c)).collect();
  if !rows.is_empty()
  {
    out.push(format!("* {} {}", c, p.as_variant));
    out.extend(group(p, &rows, lang));
  }
  out
}

const PUNCT: &[char] = &['，', '。', '：', '；', '、', '！', '？'];

/** the expressions of two or three characters with C that are most frequent in these texts (at least 3 times) */
fn frequent(hits: &[&(String, String)], c: &str) -> Vec<(String, usize)>
{
  let cc: Vec<char> = c.chars().collect();
  let mut count: HashMap<String, usize> = HashMap::new();
  let mut order: Vec<String> = Vec::new();
  for (_, r) in hits
  {
    for seg in r.split(PUNCT)
    {
      let s: Vec<char> = seg.chars().collect();
      let mut i = 0;
      while i + cc.len() <= s.len()
      {
        if s[i..i + cc.len()] != cc[..] { i += 1; continue; }
        let (st, en) = (i as isize, (i + cc.len()) as isize);
        for (a, b) in [(st - 1, en), (st, en + 1), (st - 1, en + 1)]
        {
          if a >= 0 && b as usize <= s.len()
          {
            let w: String = s[a as usize..b as usize].iter().collect();
            let n = count.entry(w.clone()).or_insert_with(|| { order.push(w); 0 });
            *n += 1;
          }
        }
        i += cc.len();
      }
    }
  }
  // Counter.most_common: by count, the first seen first among equals
  let mut all: Vec<(String, usize)> = order.into_iter().map(|w| { let n = count[&w]; (w, n) }).collect();
  all.sort_by(|a, b| b.1.cmp(&a.1));
  all.into_iter().take(40).filter(|(_, n)| *n >= 3).take(8).collect()
}

pub fn block(z: &Zhouyi, c: &str, lang: Language) -> String
{
  let p = Phrases::get(lang);
  let hits: Vec<&(String, String)> = z.rows.iter().filter(|(_, r)| r.contains(c)).collect();
  let mut out = Vec::new();
  if hits.is_empty()
  {
    // a character of the manuscripts or of the variants only: still list the variants
    out.push(p.not_in_received.to_owned());
  } else {
    let tot: usize = hits.iter().map(|(_, r)| r.matches(c).count()).sum();
    out.push((p.times)(tot, hits.len()));
    if hits.len() <= 20
    {
      let bold = format!("**{}**", c);
      for (n, r) in &hits { out.push(format!("    * [[{}]]: {}", n, r.replace(c, &bold).replace("****", ""))); }
    } else {
      let common = frequent(&hits, c);
      if !common.is_empty()
      {
        let l: Vec<String> = common.iter().map(|(w, k)| format!("{} ({})", w, k)).collect();
        out.push(format!("{}{}.", p.frequent, l.join(", ")));
      }
    }
  }
  out.extend(variants(z, c, p, lang));
  out.join("\n")
}

#[cfg(test)]
mod tests
{
  use super::*;

  fn z() -> Zhouyi
  {
    let mut z = Zhouyi::default();
    z.rows = vec![("Hex07".into(), "師：貞，丈人吉，无咎。".into()), ("Hex13".into(), "同人于野，亨。".into())];
    z.variants = vec![
      Variant { page: "Hex07".into(), r: "丈人".into(), v: "大人".into(), src: Some(("jj".into(), Some("崔憬引《子夏傳》".into()))), p: "p.56".into(), p_en: String::new() },
      Variant { page: "Hex08L3".into(), r: "匪人".into(), v: "匪人凶".into(), src: Some(("jd".into(), Some("王肅".into()))), p: "p.69".into(), p_en: String::new() },
      Variant { page: "Hex08L3".into(), r: "匪人".into(), v: "匪人凶".into(), src: Some(("yin".into(), None)), p: "citado em X".into(), p_en: "quoted in X".into() },
      Variant { page: "Hex01".into(), r: "乾".into(), v: "鍵".into(), src: Some(("mw-ezw".into(), None)), p: String::new(), p_en: String::new() },
    ];
    z
  }

  #[test]
  fn zhouyi_pt()
  {
    let b = block(&z(), "人", Language::PtBr);
    assert_eq!(b, "* 2 vezes no texto recebido, em 2 trechos.\n    * [[Hex07]]: 師：貞，丈**人**吉，无咎。\n    * [[Hex13]]: 同**人**于野，亨。\n\
      * Variantes registradas pelo [[Wang Huaping 2020]] em textos que não transcrevemos por inteiro (edições antigas, comentários e citações; veja a seção \"Variantes\" de cada linha):\n\
      \x20   * [[Hex07]]: 丈人 → 大人 — [[Zhouyi Jijie]] (崔憬引《子夏傳》), p.56\n\
      \x20   * [[Hex08L3]]: 匪人 → 匪人凶 — [[Jingdian Shiwen]] (王肅), p.69; citação, citado em X");
    assert_eq!(block(&z(), "鍵", Language::PtBr), "* Não aparece no texto recebido.\n* 鍵 aparece como variante (em vez do texto recebido), segundo o [[Wang Huaping 2020]]:\n    * [[Hex01]]: 乾 → 鍵 — [[Ersanzi wen]]");
  }

  #[test]
  fn zhouyi_en()
  {
    let b = block(&z(), "丈", Language::En);
    assert!(b.starts_with("* 1 time in the received text, in 1 passage.\n    * [[Hex07]]: 師：貞，**丈**人吉，无咎。\n* Variants recorded by"));
    // the English note (p_en) on English pages, p when there is none
    assert!(block(&z(), "匪", Language::En).ends_with("[[Jingdian Shiwen]] (王肅), p.69; quotation, quoted in X"));
  }

  #[test]
  fn expressions()
  {
    let rows: Vec<(String, String)> = (0..4).map(|i| (format!("H{}", i), "大人吉，小人否，大人".to_owned())).collect();
    let hits: Vec<&(String, String)> = rows.iter().collect();
    let f = frequent(&hits, "人");
    assert_eq!(f[0], ("大人".to_owned(), 8));
    assert_eq!(f[1], ("人吉".to_owned(), 4));
    assert_eq!(f[2], ("大人吉".to_owned(), 4));
  }
}
