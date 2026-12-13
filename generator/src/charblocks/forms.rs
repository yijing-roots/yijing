//! @FORMS@ and @FORMS:X@: the old forms of a character, from research/chardata/forms.json (written by
//! research/tools/chardata.py from the 小學堂, zi.tools and CUHK data cached on our machine).

use std::collections::HashMap;

use serde::Deserialize;

use super::phrases::{lookup, Phrases};
use crate::model::Language;

#[derive(Deserialize, Debug)]
pub struct Bullet
{
  /** the zi.tools script: jiaguwen, jinwen, chujian, qinjian, hanjian, chuanchao */
  pub k: String,
  /** the forms are those of another character */
  #[serde(default)]
  pub of: Option<String>,
  /** a 小學堂 bullet: forms shown, forms it has */
  #[serde(default)]
  pub x: Option<(usize, usize)>,
  /** the forms: [type, image file, label parts…] (see chardata.py) */
  pub i: Vec<Vec<String>>,
}

#[derive(Deserialize, Debug, Default)]
pub struct Cuhk
{
  #[serde(default)]
  pub jg: Option<String>,
  #[serde(default)]
  pub jw: Option<(String, String, String)>,
  #[serde(default)]
  pub ch: Option<String>,
}

#[derive(Deserialize, Debug, Default)]
pub struct Entry
{
  #[serde(default)]
  pub f: Option<Vec<Bullet>>,
  #[serde(default)]
  pub cuhk: Option<Cuhk>,
  #[serde(default)]
  pub comp: HashMap<String, Vec<Bullet>>,
}

pub type Forms = HashMap<String, Entry>;

/** the label of one form (the text after its image) */
fn label(p: &Phrases, it: &[String], lang: Language) -> String
{
  let g = |k: usize| it.get(k).map(|s| s.as_str()).unwrap_or("");
  match g(0) {
    "jg" => if g(3).is_empty() { g(2).to_owned() } else { format!("{} ({})", g(2), lookup(p.groups, g(3)).unwrap_or(g(3))) },
    "jw" if it.len() <= 3 => g(2).to_owned(),
    "jw" => {
      let per = g(4);
      let when = lookup(p.periods_short, per).unwrap_or(if per.starts_with('商') { p.shang } else { per });
      format!("{} ({}; {})", g(2), g(3), when)
    }
    "ch" => format!("{} ({})", g(2), lookup(p.chu, g(3)).unwrap_or(p.chu_default)),
    "qi" => format!("{} ({})", g(2), lookup(p.qin, g(3)).unwrap_or(p.qin_default)),
    "zt" => format!("{} ([[Zi Tools]] {})", if lang == Language::En { g(4) } else { g(3) }, g(2)),
    _ => g(2).to_owned(),
  }
}

/** the lines of a list of bullets */
pub fn bullets(bs: &[Bullet], lang: Language) -> Vec<String>
{
  let p = Phrases::get(lang);
  let mut out = Vec::new();
  for b in bs
  {
    let (head, dates, alt) = p.kind(&b.k);
    let of = b.of.as_ref().map(|x| format!(" ({} {})", p.form_of, x)).unwrap_or_default();
    let nzt = b.i.iter().filter(|it| it.first().map(|s| s.as_str()) == Some("zt")).count();
    let count = match b.x {
      Some((s, n)) => {
        let mut c = format!("{}{}[[Xiaoxuetang]]", (p.n_of_m)(s, n), p.from);
        if nzt > 0 { c.push_str(&format!("; {}{}[[Zi Tools]]", nzt, p.from)); }
        c
      }
      None => format!("{}{}[[Zi Tools]]", (p.n_forms)(nzt), p.from),
    };
    out.push(format!("* **{}**{} ({}; {}):", head, of, dates, count));
    let items: Vec<String> = b.i.iter()
      .map(|it| format!("![{}](/chinese/pict/hist/{}) {}", alt, it.get(1).map(|s| s.as_str()).unwrap_or(""), label(p, it, lang)))
      .collect();
    out.push(format!("    * {}", items.join(" · ")));
  }
  out
}

/** the line of the CUHK references (empty when there are none) */
pub fn cuhk_line(c: &Cuhk, lang: Language) -> Option<String>
{
  let p = Phrases::get(lang);
  let mut parts = Vec::new();
  if let Some(r) = &c.jg { parts.push(format!("{} {}", p.cuhk_oracle, r)); }
  if let Some((nm, per, n)) = &c.jw
  {
    let nm = if nm.is_empty() { String::new() } else { format!("{}, ", nm) };
    parts.push(format!("bronze {}{} (CHANT {})", nm, lookup(p.periods_long, per).unwrap_or(per), n));
  }
  if let Some(r) = &c.ch { parts.push(format!("{} {}", p.cuhk_chu, r)); }
  if parts.is_empty() { return None; }
  Some(format!("{}{}.", p.cuhk_head, parts.join("; ")))
}

/** @FORMS@ (comp None) or @FORMS:X@ of the page of C; None when forms.json has no entry for it */
pub fn block(forms: &Forms, c: &str, comp: Option<&str>, lang: Language) -> Option<String>
{
  let e = forms.get(c)?;
  let mut out = match comp {
    Some(x) => bullets(e.comp.get(x)?, lang),
    None => bullets(e.f.as_deref()?, lang),
  };
  if comp.is_none() { if let Some(l) = e.cuhk.as_ref().and_then(|k| cuhk_line(k, lang)) { out.push(l); } }
  Some(out.join("\n"))
}

#[cfg(test)]
mod tests
{
  use super::*;

  fn entry() -> Forms
  {
    serde_json::from_str(r#"{"人": {"f": [
      {"k":"jiaguwen","x":[2,19],"i":[["jg","人-xxt-jg4-wbg.png","合集 14207反","賓組"],["jg","人-xxt-jg5-wbg.png","合集 10869",""]]},
      {"k":"jinwen","x":[1,1],"i":[["jw","人-xxt-jw3.png","小臣艅犀尊","集成 5990","商"],["zt","人-457_2_0-wbg.png","457_2_0","Zhou do Oeste inicial, c. 1046-950 AEC","early Western Zhou, c. 1046-950 BCE"]]},
      {"k":"chuanchao","of":"冓","i":[["zt","冓-1-wbg.png","1","汗簡, dinastia Song","汗簡, Song dynasty"]]},
      {"k":"qinjian","x":[1,4],"i":[["qi","人-xxt-qi0-wbg.png","睡.法5","睡"]]}],
      "cuhk": {"jg":"合集 0001","jw":["","商代","944"],"ch":"上博竹書一 緇衣．24"}}}"#).unwrap()
  }

  #[test]
  fn forms_pt()
  {
    let b = block(&entry(), "人", None, Language::PtBr).unwrap();
    let l: Vec<&str> = b.split('\n').collect();
    assert_eq!(l[0], "* **Ossos oraculares** (Shang, c. 1250-1046 AEC; 2 de 19 formas do [[Xiaoxuetang]]):");
    assert_eq!(l[1], "    * ![ossos oraculares](/chinese/pict/hist/人-xxt-jg4-wbg.png) 合集 14207反 (grupo 賓) · ![ossos oraculares](/chinese/pict/hist/人-xxt-jg5-wbg.png) 合集 10869");
    assert_eq!(l[2], "* **Bronzes** (Shang e Zhou, c. 1200-221 AEC; 1 forma do [[Xiaoxuetang]]; 1 do [[Zi Tools]]):");
    assert_eq!(l[3], "    * ![bronze](/chinese/pict/hist/人-xxt-jw3.png) 小臣艅犀尊 (集成 5990; Shang, antes de 1046 AEC) · ![bronze](/chinese/pict/hist/人-457_2_0-wbg.png) Zhou do Oeste inicial, c. 1046-950 AEC ([[Zi Tools]] 457_2_0)");
    assert_eq!(l[4], "* **Formas transmitidas** (forma de 冓) (dicionários e inscrições posteriores; 1 forma do [[Zi Tools]]):");
    assert_eq!(l[6], "* **Tiras de bambu de Qin** (séc. III AEC; 1 de 4 formas do [[Xiaoxuetang]]):");
    assert_eq!(l[7], "    * ![tiras de Qin](/chinese/pict/hist/人-xxt-qi0-wbg.png) 睡.法5 (睡虎地, túmulo de c. 217 AEC)");
    assert_eq!(l[8], "* Formas com referência no [[CUHK Lexis]]: ossos oraculares 合集 0001; bronze 商代 (CHANT 944); tiras de Chu 上博竹書一 緇衣．24.");
  }

  #[test]
  fn forms_en()
  {
    let b = block(&entry(), "人", None, Language::En).unwrap();
    let l: Vec<&str> = b.split('\n').collect();
    assert_eq!(l[0], "* **Oracle bones** (Shang, c. 1250-1046 BCE; 2 of 19 forms from the [[Xiaoxuetang]]):");
    assert!(l[1].ends_with("合集 14207反 (賓 group) · ![oracle bones](/chinese/pict/hist/人-xxt-jg5-wbg.png) 合集 10869"));
    assert_eq!(l[2], "* **Bronzes** (Shang and Zhou, c. 1200-221 BCE; 1 form from the [[Xiaoxuetang]]; 1 from the [[Zi Tools]]):");
    assert!(l[3].ends_with("early Western Zhou, c. 1046-950 BCE ([[Zi Tools]] 457_2_0)"));
    assert_eq!(l[4], "* **Transmitted forms** (form of 冓) (later dictionaries and inscriptions; 1 form from the [[Zi Tools]]):");
    assert_eq!(l[8], "* Forms with a reference in the [[CUHK Lexis]]: oracle bones 合集 0001; bronze 商代 (CHANT 944); Chu slips 上博竹書一 緇衣．24.");
    // a component the entry does not have, a character without an entry
    assert!(block(&entry(), "人", Some("大"), Language::En).is_none());
    assert!(block(&entry(), "大", None, Language::En).is_none());
  }
}
