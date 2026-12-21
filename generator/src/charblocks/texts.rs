//! @TEXTS@: how many times a character is in the early texts of research/texts (the Wikisource editions), per
//! period of research/texts/periods.yaml. The texts are read and cleaned as research/tools/ancientuses.py does
//! (`load`, `clean_lines`): the same units, so the counts are the same as the ones its tools print.

use std::collections::HashMap;
use std::path::Path;
use std::sync::OnceLock;

use regex::Regex;
use yaml_rust2::{Yaml, YamlLoader};

use super::phrases::Phrases;
use crate::model::Language;

/** the periods shown, oldest first (x, after the Han, is counted but not shown) */
const SHOWN: [&str; 4] = ["a", "b", "c", "d"];

pub struct Texts
{
  /** period key, name pt-br, name en */
  pub periods: Vec<(String, String, String)>,
  /** the count of every character, per period (index in `periods`) */
  counts: HashMap<char, Vec<usize>>,
  /** the texts of each period, for a name longer than one character */
  texts: Vec<String>,
}

struct Res { lang_conv: Regex, header: Regex, tags: Regex, paren: Regex, skip: Regex, skip_word: Regex, shijing_skip: Regex, shijing_verse: Regex, zuo_year: Regex, section: Regex }

fn res() -> &'static Res
{
  static R: OnceLock<Res> = OnceLock::new();
  R.get_or_init(|| Res {
    lang_conv: Regex::new(r"-\{(?:[^{}|]*\|)?(.*?)\}-").unwrap(),
    header: Regex::new(r"(?s)\{\{header.*?\}\}").unwrap(),
    tags: Regex::new(r"<[^>]+>").unwrap(),
    paren: Regex::new(r"（[^（）]*）").unwrap(),
    skip: Regex::new(r"^\s*(毛詩序|缩略图|分類|Category|\||\{|\}|__|案|\[\[)").unwrap(),
    skip_word: Regex::new(r"的|原作|整理|版本").unwrap(),
    shijing_skip: Regex::new(r"^\s*(毛詩序|分類|Category)").unwrap(),
    shijing_verse: Regex::new(r"[，。？！]").unwrap(),
    zuo_year: Regex::new(r"^(隱|桓|莊|閔|僖|文|宣|成|襄|昭|定|哀)公\S+年$").unwrap(),
    section: Regex::new(r"(?m)^:").unwrap(),
  })
}

/** Python's str.strip() (the Unicode spaces) */
fn strip(s: &str) -> &str { s.trim_matches(|c: char| c.is_whitespace() || ('\x1c'..='\x1f').contains(&c)) }

/** the lines of a text that are the text itself (ancientuses.clean_lines) */
pub fn clean_lines(raw: &str, book: &str) -> Vec<String>
{
  let r = res();
  let raw = raw.split("註解").next().unwrap_or("");
  let raw = r.lang_conv.replace_all(raw, "$1");
  let raw = r.header.replace_all(&raw, "");
  let raw = r.tags.replace_all(&raw, "");
  let raw = r.paren.replace_all(&raw, "");
  let shijing = book == "詩經";
  // a few 詩經 pages (柏舟 (邶風)) write the poem without the ':' indent: keep their verse lines
  let plain = shijing && !r.section.is_match(&raw);
  let mut out = Vec::new();
  for l in raw.split('\n')
  {
    if shijing
    {
      if let Some(rest) = l.strip_prefix(':') { if !l.contains('《') { out.push(rest.to_owned()); } }
      else if plain && r.shijing_verse.is_match(l) && !r.shijing_skip.is_match(l) && !l.contains('《') && !l.contains('‧') { out.push(strip(l).to_owned()); }
      continue;
    }
    if r.skip.is_match(l) || r.skip_word.is_match(l) { continue; }
    out.push(strip(l.trim_start_matches(':')).to_owned());
  }
  out
}

fn list(y: &Yaml) -> Vec<String> { y.as_vec().map(|v| v.iter().filter_map(|x| x.as_str().map(|s| s.to_owned())).collect()).unwrap_or_default() }

impl Texts
{
  /** reads research/texts (every book of periods.yaml) */
  pub fn load(dir: &Path) -> anyhow::Result<Texts>
  {
    let cfg_raw = std::fs::read_to_string(dir.join("periods.yaml"))?;
    let docs = YamlLoader::load_from_str(&cfg_raw).map_err(|e| anyhow::anyhow!("periods.yaml: {}", e))?;
    let cfg = &docs[0];
    let mut periods = Vec::new();
    if let Some(h) = cfg["periods"].as_hash()
    {
      for (k, v) in h
      {
        let name = v["name"].as_str().unwrap_or("").to_owned();
        let en = v["name_en"].as_str().map(|s| s.to_owned()).unwrap_or_else(|| name.clone());
        periods.push((k.as_str().unwrap_or("").to_owned(), name, en));
      }
    }
    let index = |p: &str| periods.iter().position(|(k, _, _)| k == p);
    let mut texts: Vec<String> = vec![String::new(); periods.len()];
    let r = res();
    let Some(books) = cfg["books"].as_hash() else { anyhow::bail!("periods.yaml: no books") };
    for (b, bc) in books
    {
      let b = b.as_str().unwrap_or("");
      let period = bc["period"].as_str().unwrap_or("");
      if period == "skip" { continue; }
      let Ok(rd) = std::fs::read_dir(dir.join(b)) else { continue };
      let mut stems: Vec<String> = rd.filter_map(|e| e.ok())
        .filter_map(|e| e.file_name().to_str().map(|s| s.to_owned()))
        .filter(|n| n.ends_with(".txt") && !n.starts_with('.'))
        .map(|n| n[..n.len() - 4].to_owned())
        .collect();
      stems.sort();
      let exclude = list(&bc["exclude"]);
      for st in &stems
      {
        if st == "全覽" || st == "序" || exclude.contains(st) || (st.contains('序') && b != "詩經")
          || st.starts_with('題') || st.starts_with('書') || st.starts_with("劉向書錄") { continue; }
        // the parent of chapters split in files of their own
        let child = format!("{}_", st);
        if stems.iter().any(|s| s.starts_with(&child)) { continue; }
        // as Python reads a text file: every line end is \n
        let raw = std::fs::read_to_string(dir.join(b).join(format!("{}.txt", st)))?.replace("\r\n", "\n").replace('\r', "\n");
        let mut per = period.to_owned();
        if b == "詩經"
        {
          let head = raw.split('\n').find(|l| l.contains('‧')).unwrap_or("");
          let mut sec = strip(head.split('‧').next().unwrap_or(""));
          let sections = bc["sections"].as_hash();
          let has = |s: &str| sections.map_or(false, |h| h.contains_key(&Yaml::String(s.to_owned())));
          if !has(sec) { sec = "國風"; }
          per = bc["sections"][sec].as_str().unwrap_or("b").to_owned();
        } else {
          // any book may split by file (尚書, 金文)
          if let Some(ch) = bc["chapters"].as_hash()
          {
            for (p, lst) in ch { if list(lst).contains(st) { per = p.as_str().unwrap_or("").to_owned(); } }
          }
          if list(&bc["tsinghua"]).contains(st) { per = "c".to_owned(); }
        }
        let Some(i) = index(&per) else { continue };
        let lines = clean_lines(&raw, b);
        let t = &mut texts[i];
        for l in lines
        {
          // the 左傳 is split by year: the year lines are headings, not text
          if b == "春秋左氏傳" && r.zuo_year.is_match(&l) { continue; }
          t.push_str(&l);
          t.push('\n');
        }
        t.push('\n');
      }
    }
    let mut counts: HashMap<char, Vec<usize>> = HashMap::new();
    for (i, t) in texts.iter().enumerate()
    {
      for c in t.chars() { counts.entry(c).or_insert_with(|| vec![0; periods.len()])[i] += 1; }
    }
    Ok(Texts { periods, counts, texts })
  }

  /** the count of C (a character, or a longer name) in each period */
  pub fn count(&self, c: &str) -> Vec<usize>
  {
    let mut it = c.chars();
    match (it.next(), it.next()) {
      (Some(ch), None) => self.counts.get(&ch).cloned().unwrap_or_else(|| vec![0; self.periods.len()]),
      _ => self.texts.iter().map(|t| if c.is_empty() { 0 } else { t.matches(c).count() }).collect(),
    }
  }

  /** the line of the block (None when C is in none of the periods shown) */
  pub fn line(&self, c: &str, lang: Language) -> Option<String>
  {
    let n = self.count(c);
    let shown: Vec<(usize, &(String, String, String))> = SHOWN.iter()
      .filter_map(|k| self.periods.iter().position(|(p, _, _)| p == k).map(|i| (n[i], &self.periods[i])))
      .collect();
    if shown.iter().all(|(k, _)| *k == 0) { return None; }
    let parts: Vec<String> = shown.iter().map(|(k, (_, pt, en))| format!("{} {}", if lang == Language::En { en } else { pt }, k)).collect();
    Some(format!("{}{}.", Phrases::get(lang).texts_head, parts.join("; ")))
  }
}

/** the texts, read once per run (research/texts is not watched) */
pub fn get(dir: &Path) -> Option<&'static Texts>
{
  static T: OnceLock<Option<Texts>> = OnceLock::new();
  T.get_or_init(|| match Texts::load(dir) {
    Ok(t) => Some(t),
    Err(e) => { crate::report::error(format!("{}: {}", dir.display(), e)); None }
  }).as_ref()
}

#[cfg(test)]
mod tests
{
  use super::clean_lines;

  #[test]
  fn clean()
  {
    let raw = "{{header\n|title=x\n}}\n:關關雎鳩（注）\n:《毛詩序》\n註解\n:x";
    assert_eq!(clean_lines(raw, "詩經"), vec!["關關雎鳩".to_owned()]);
    let raw = "分類:x\n子曰：-{zh-hans:学;zh-hant|學}-而時習之\n此本的版本\n:  有朋";
    assert_eq!(clean_lines(raw, "論語"), vec!["子曰：學而時習之".to_owned(), "有朋".to_owned()]);
  }
}
