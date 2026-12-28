//! Navigation between the hexagrams and their lines, and the index of the 64 hexagrams.

use std::path::Path;
use maud::{Markup, html};
use gray_matter::{Matter, engine::YAML};

use crate::{ctx::Ctx, db::{DB, PageOrRef}, model::{Language, yijing::hex::HexPage}};

pub struct HexInfo
{
  pub num: u8,
  pub utf: String,
  /** the name shown (the suggested name `sg` when there is one, else the received text's), as plain text:
   * a wikilink in it ([[⿰古夜-tsi]]) becomes its page's text (inline_text, or the name without -tsi/-mw/-sh),
   * for tooltips, aria labels and the cast data; filled by `resolve_names` */
  pub name: String,
  /** the same name as html: a wikilink to a page drawn as an image becomes that image (with its text hidden over it);
   * no link, since it is shown inside the links of the navigation and of the index */
  pub name_html: String,
  pub base: crate::model::BasePage,
  /** which of the lines L1-L6 have a page */
  pub lines: [bool; 6],
  /** whether there is a HexNN_ALL page (用九 / 用六) */
  pub all: bool,
  /** for each line from the bottom: yang (九) or yin (六), read from the label of its received text */
  pub yang: [Option<bool>; 6],
  /** the title of each line page */
  pub line_titles: [Option<crate::model::BasePage>; 6],
  /** the label of each line in the received text (初九, 六二…) */
  pub labels: [String; 6],
  /** our translation of the name, per language (the first phrase of the first translation), when there is one */
  pub name_t: std::collections::HashMap<Language, String>,
}

/** reads a line page and tells whether its label (初九, 六二…) says yang (九) or yin (六), and its title */
fn read_line(path: &Path) -> Option<(Option<bool>, String, crate::model::BasePage)>
{
  let raw = crate::build::files::read(path).ok()?;
  let data = Matter::<YAML>::new().parse(&raw).data?;
  let json: serde_json::Value = data.into();
  let label: String = json.pointer("/zhouyi/sources/re").and_then(|v| v.as_str()).unwrap_or("")
    .trim().chars().take(2).collect();
  let yang = if label.contains('九') { Some(true) } else if label.contains('六') { Some(false) } else { None };
  let page: HexPage = serde_path_to_error::deserialize(json).ok()?;
  Some((yang, label, page.base))
}

/** reads content/yijing/hex/HexNN.md for the 64 hexagrams (King Wen order) */
pub fn load_hexagrams(dir: &Path) -> anyhow::Result<Vec<HexInfo>>
{
  let matter = Matter::<YAML>::new();
  let mut out = Vec::new();
  for n in 1..=64u8
  {
    let path = dir.join(format!("Hex{:02}.md", n));
    if !crate::build::files::exists(&path) { continue; }
    let raw = crate::build::files::read(&path)?;
    let parsed = matter.parse(&raw);
    let Some(data) = parsed.data else { continue };
    let json: serde_json::Value = data.into();
    // a broken front matter is reported when the page itself is built
    let Ok(page) = serde_path_to_error::deserialize::<_, HexPage>(json) else { continue };
    let (utf, num) = page.seq.as_ref().map(|s| (s.utf.clone(), s.kingwen)).unwrap_or_default();
    // the raw value (it may hold wikilinks): resolve_names makes the text and the html
    let name = page.name.as_ref().map(|n| n.sources.get_main().trim().to_owned()).unwrap_or_default();
    let name_t = page.name.as_ref().map(|n| n.translations.iter()
      .filter_map(|(l, ts)| Some((*l, ts.first()?.phrases().first()?.translation.replace('`', "").trim().to_owned())))
      .filter(|(_, t)| !t.is_empty()).collect()).unwrap_or_default();
    let mut lines = [false; 6];
    for k in 0..6 { lines[k] = crate::build::files::exists(&dir.join(format!("Hex{:02}L{}.md", n, k + 1))); }
    let all = crate::build::files::exists(&dir.join(format!("Hex{:02}_ALL.md", n)));
    let mut yang = [None; 6];
    let mut line_titles: [Option<crate::model::BasePage>; 6] = Default::default();
    let mut labels: [String; 6] = Default::default();
    for k in 0..6
    {
      if let Some((y, label, base)) = read_line(&dir.join(format!("Hex{:02}L{}.md", n, k + 1))) { yang[k] = y; labels[k] = label; line_titles[k] = Some(base); }
    }
    out.push(HexInfo { num: if num == 0 { n } else { num }, utf, name_html: String::new(), name, base: page.base, lines, all, yang, line_titles, labels, name_t });
  }
  Ok(out)
}

/**
 * the name of each hexagram as text and as html: a value like `[[⿰古夜-tsi]]` (Hex18, 2026-12-21) was shown raw
 * in the navigation, the index, the tooltips of the lines and the cast data
 */
pub fn resolve_names(hexes: &mut [HexInfo], db: &DB)
{
  for h in hexes.iter_mut()
  {
    let (text, html) = name_parts(&h.name, db);
    h.name = text;
    h.name_html = html;
  }
}

/** a name with wikilinks → (plain text, html) */
fn name_parts(raw: &str, db: &DB) -> (String, String)
{
  let mut chars = std::collections::HashSet::new();
  let (mut text, mut html) = (String::new(), String::new());
  let mut rest = raw.trim();
  while let Some(i) = rest.find("[[")
  {
    let (before, after) = rest.split_at(i);
    text.push_str(before);
    html.push_str(&db.text_with_glyphs(before, &mut chars));
    let Some(j) = after.find("]]") else { rest = after; break };
    let inner = &after[2..j];
    rest = &after[j + 2..];
    let (target, label) = match inner.split_once('|') { Some((t, l)) => (t.trim(), Some(l.trim())), None => (inner.trim(), None) };
    let target = target.split('#').next().unwrap_or(target);
    let page = match db.query_page(target) { Some(PageOrRef::Page(p)) => Some(p), _ => None };
    // the text: the link's own text, else the page's inline_text, else its name without the manuscript suffix
    let t = label.map(str::to_owned)
      .or_else(|| page.and_then(|p| p.inline_text.clone()))
      .or_else(|| page.and_then(DB::copy_text))
      .unwrap_or_else(|| target.to_owned());
    match page.and_then(|p| p.inline_img.as_deref()).filter(|_| label.is_none())
    {
      Some(img) => html.push_str(&format!("<span class=\"zh-glyph\">{}</span>", DB::glyph_html(img, Some(&t)))),
      None => html.push_str(&db.text_with_glyphs(&t, &mut chars)),
    }
    text.push_str(&t);
  }
  text.push_str(rest);
  html.push_str(&db.text_with_glyphs(rest, &mut chars));
  (text, html)
}

/** "Hex04" → (4, None); "Hex04L3" → (4, Some(3)); "Hex01_ALL" → (1, Some(7)) */
pub fn parse_stem(stem: &str) -> Option<(u8, Option<u8>)>
{
  let rest = stem.strip_prefix("Hex")?;
  let num: u8 = rest.get(0..2)?.parse().ok()?;
  let tail = &rest[2..];
  if tail.is_empty() { return Some((num, None)); }
  if tail == "_ALL" { return Some((num, Some(7))); }
  let l: u8 = tail.strip_prefix('L')?.parse().ok()?;
  Some((num, Some(l)))
}

pub fn hex_url(lang: Language, n: u8) -> String { format!("/{}/yijing/hex/Hex{:02}.html", lang.as_str(), n) }
pub fn line_url(lang: Language, n: u8, l: u8) -> String
{
  if l == 7 { format!("/{}/yijing/hex/Hex{:02}_ALL.html", lang.as_str(), n) } else { format!("/{}/yijing/hex/Hex{:02}L{}.html", lang.as_str(), n, l) }
}

/** 用九 / 用六 */
fn all_label(n: u8) -> &'static str { if n == 2 { "用六" } else { "用九" } }

/** the navigation bar shown on a hexagram or line page */
pub fn hex_nav(ctx: &mut Ctx, hexes: &[HexInfo], stem: &str) -> Markup
{
  let lang = ctx.t.lang;
  let Some((num, line)) = parse_stem(stem) else { return html! {} };
  let Some(pos) = hexes.iter().position(|h| h.num == num) else { return html! {} };
  let cur = &hexes[pos];
  let prev = if pos > 0 { hexes.get(pos - 1) } else { None };
  let next = hexes.get(pos + 1);
  // "Hexagrama 9 - A Muda Velada (pequena entrega)" when we have a name for it; the blank-page mode shows only the number
  let label = |h: &HexInfo| {
    let plain = format!("{} {}", ctx.t.hexagram, h.num);
    match h.base.title.get(lang).and_then(|t| t.split_once(" - ")) { Some((_, m)) => (format!("{} - {}", plain, m), Some(plain)), None => (plain, None) }
  };
  let (cur_label, prev_label, next_label) = (label(cur), prev.map(&label).unwrap_or_default(), next.map(&label).unwrap_or_default());
  for c in cur.name.chars().chain(all_label(num).chars()) { ctx.all_chars.insert(c); }

  // the lines that exist, in order (7 = 用九/用六)
  let mut lines: Vec<u8> = (1..=6u8).filter(|k| cur.lines[(*k - 1) as usize]).collect();
  if cur.all { lines.push(7); }
  let (prev_line, next_line) = match line {
    Some(l) => {
      let i = lines.iter().position(|x| *x == l);
      (i.and_then(|i| if i > 0 { lines.get(i - 1) } else { None }).copied(), i.and_then(|i| lines.get(i + 1)).copied())
    }
    None => (None, None),
  };

  html!
  {
    nav.hexnav aria-label=(ctx.t.hexagram) {
      span.hexnav-hex {
        @if let Some(p) = prev { a.step href=(hex_url(lang, p.num)) title=(prev_label.0) data-drawing=[prev_label.1.as_deref()] { "‹" } } @else { span.step.off { "‹" } }
        a.hexnav-cur.cur[line.is_none()] href=(hex_url(lang, num)) title=(cur_label.0) data-drawing=[cur_label.1.as_deref()] {
          span.hexglyph { (cur.utf) } " " span.num { (num) } " " span.zh lang="zh-Hant" { (maud::PreEscaped(&cur.name_html)) }
        }
        @if let Some(p) = next { a.step href=(hex_url(lang, p.num)) title=(next_label.0) data-drawing=[next_label.1.as_deref()] { "›" } } @else { span.step.off { "›" } }
      }
      @if !lines.is_empty()
      {
        span.hexnav-lines {
          @if line.is_some() {
            @if let Some(l) = prev_line { a.step href=(line_url(lang, num, l)) title=(ctx.t.prev) { "‹" } } @else { span.step.off { "‹" } }
          }
          @for l in &lines
          {
            @let label = if *l == 7 { all_label(num).to_owned() } else { l.to_string() };
            @let title = if *l == 7 { all_label(num).to_owned() } else { format!("{} {}", ctx.t.line, l) };
            @if line == Some(*l) { span.cur title=(title) { (label) } }
            @else { a href=(line_url(lang, num, *l)) title=(title) { (label) } }
          }
          @if line.is_some() {
            @if let Some(l) = next_line { a.step href=(line_url(lang, num, l)) title=(ctx.t.next) { "›" } } @else { span.step.off { "›" } }
          }
        }
      }
    }
  }
}

/**
 * the hexagram a line leads to (之卦): the same figure with that line changed (7 = all six, 用九 / 用六).
 * The oldest sources name a line this way: 左傳 昭公二十九年 calls the first line of 乾 「乾之姤」.
 */
pub fn zhi<'a>(hexes: &'a [HexInfo], cur: &HexInfo, line: u8) -> Option<&'a HexInfo>
{
  if cur.yang.iter().any(|y| y.is_none()) { return None; }
  let mut want = cur.yang;
  for k in 0..6 { if line == 7 || k + 1 == line as usize { want[k] = want[k].map(|y| !y); } }
  hexes.iter().find(|h| h.yang == want)
}

/** the six lines of a figure, top (6) to bottom (1); `cls(l)` adds classes, `link(l)` makes a line a link (url, tooltip) */
fn bars(h: &HexInfo, cls: impl Fn(u8) -> &'static str, link: impl Fn(u8) -> Option<(String, String)>) -> Markup
{
  html!
  {
    @for l in (1..=6u8).rev()
    {
      @let k = (l - 1) as usize;
      @let c = format!("hexline {}{}", if h.yang[k] == Some(true) { "yang" } else { "yin" }, cls(l));
      @if let Some((href, tip)) = link(l) {
        a class=(c) href=(href) data-tooltip=(tip) aria-label=(tip) { span {} span {} }
      } @else {
        span class=(c) { span {} span {} }
      }
    }
  }
}

/** "乾之姤 · 44" */
fn zhi_label(cur: &HexInfo, to: &HexInfo) -> String { format!("{}之{} · {}", cur.name, to.name, to.num) }

/**
 * the hexagram drawn line by line, as big as the font glyph it replaces.
 * On the hexagram page every line is bright and links to its page (the tooltip says where the line leads).
 * On a line page the current line is bright, its correlate (the same place in the other trigram: 1↔4, 2↔5, 3↔6)
 * a little less faint than the others, every other line links to its page, and beside the figure, small,
 * the hexagram the line leads to, with the changed line(s) bright. On the 用九 / 用六 page all lines are bright.
 */
pub fn line_figure(ctx: &mut Ctx, hexes: &[HexInfo], stem: &str) -> Markup
{
  let lang = ctx.t.lang;
  let Some((num, line)) = parse_stem(stem) else { return html! {} };
  let Some(cur) = hexes.iter().find(|h| h.num == num) else { return html! {} };
  if cur.yang.iter().any(|y| y.is_none()) { return html! {} }
  for h in hexes { for c in h.name.chars() { ctx.all_chars.insert(c); } }
  for c in cur.labels.concat().chars().chain("之·".chars()) { ctx.all_chars.insert(c); }

  let Some(line) = line else {
    // the hexagram page
    return html!
    {
      div.hexfig.whole role="img" aria-label=(cur.utf) {
        (bars(cur, |_| "", |l| {
          let k = (l - 1) as usize;
          if !cur.lines[k] { return None; }
          let to = zhi(hexes, cur, l).map(|t| format!(" · {}", zhi_label(cur, t))).unwrap_or_default();
          Some((line_url(lang, num, l), format!("{}{}", cur.labels[k], to)))
        }))
      }
    };
  };

  let correlate = if line <= 3 { line + 3 } else if line <= 6 { line - 3 } else { 0 };
  let to = zhi(hexes, cur, line);
  html!
  {
    div.hexfig-wrap {
      div.hexfig role="img" aria-label=(format!("{} {}", ctx.t.hexagram, num)) {
        (bars(cur, |l| if line == 7 || l == line { " cur" } else if l == correlate { " corr" } else { "" }, |l| {
          let k = (l - 1) as usize;
          if l == line || !cur.lines[k] { return None; }
          let title = cur.line_titles[k].as_ref().and_then(|b| b.title.get(lang)).map(|t| t.to_owned()).unwrap_or_else(|| format!("{} {}", ctx.t.line, l));
          Some((line_url(lang, num, l), title))
        }))
      }
      @if let Some(to) = to {
        @let label = zhi_label(cur, to);
        a.zhi href=(hex_url(lang, to.num)) data-tooltip=(label) aria-label=(label) {
          span.zhi-arrow { "→" }
          span.hexfig.small { (bars(to, |l| if line == 7 || l == line { " cur" } else { "" }, |_| None)) }
        }
      }
    }
  }
}

/**
 * a name and its trailing parenthetical, "O Mestre (o centro da multidão)" → ("O Mestre", "(o centro da multidão)"),
 * so the parenthetical can be shown as a quieter line under the name; a name without one is returned whole
 */
pub fn split_subtitle(t: &str) -> (&str, Option<&str>)
{
  let t = t.trim();
  if !t.ends_with(')') { return (t, None); }
  // the "(" that opens the last group
  let mut depth = 0;
  for (i, c) in t.char_indices().rev()
  {
    match c
    {
      ')' => depth += 1,
      '(' => { depth -= 1; if depth == 0 { let main = t[..i].trim_end(); return if main.is_empty() { (t, None) } else { (main, Some(&t[i..])) }; } }
      _ => {}
    }
  }
  (t, None)
}

#[cfg(test)]
mod tests
{
  #[test]
  fn subtitle()
  {
    use super::split_subtitle as s;
    assert_eq!(s("O Mestre (o centro da multidão)"), ("O Mestre", Some("(o centro da multidão)")));
    assert_eq!(s("Encobrimento"), ("Encobrimento", None));
    assert_eq!(s("(só parênteses)"), ("(só parênteses)", None));
    assert_eq!(s("A (b) c (d (e))"), ("A (b) c", Some("(d (e))")));
  }
}

/** the index of the 64 hexagrams */
pub fn hex_index(ctx: &mut Ctx, hexes: &[HexInfo]) -> Markup
{
  let lang = ctx.t.lang;
  for h in hexes { for c in h.name.chars() { ctx.all_chars.insert(c); } }
  html!
  {
    h1.page-title { (ctx.t.hex_index_title) }
    ol.hexgrid {
      @for h in hexes
      {
        @let title = h.base.title.get(lang).unwrap_or("");
        @let meaning = title.split_once(" - ").map(|(_, m)| m).unwrap_or("");
        // in the blank-page mode, without our translation of the name (view::blank)
        li { a href=(hex_url(lang, h.num)) title=(title) data-drawing=[title.split_once(" - ").map(|(n, _)| n)] {
          span.hexglyph { (h.utf) }
          span.num { (h.num) }
          span.zh lang="zh-Hant" { (maud::PreEscaped(&h.name_html)) }
          @if !meaning.is_empty() {
            @let (main, sub) = split_subtitle(meaning);
            span.meaning.ours { (main) }
            @if let Some(sub) = sub { span.meaning-sub.ours { (sub) } }
          }
        } }
      }
    }
  }
}
