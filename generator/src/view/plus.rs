//! The companion pages of a page `X`:
//! * `X+`, the extended page: the full research of X, which stays short (any page; for the hexagrams and lines, the context);
//! * `X~`, the interpretation page (our readings, comments): only for the hexagrams and lines (`HexNN~`, `HexNNLk~`, `HexNN_ALL~`).
//!   `~` means "approximately": an interpretation is always an approximation.
//!
//! X links to its extended page X+ (when it has text in the reader's language), and X+ links back to X. The text of
//! X~ is shown inside X (`interpretation`), and X~.html sends the reader there.

use maud::{Markup, html};

use crate::{config, ctx::Ctx, db::{DB, PageOrRef}, model::{BasePage, Language}, utils::absolute_adress_of_page};

/** the suffixes of the companion pages: `+` extended, `~` interpretation */
const SUFFIXES: [char; 2] = ['+', '~'];

/** whether a page name is a companion page (`X+` or `X~`) */
pub fn is_companion(name: &str) -> bool { name.ends_with(SUFFIXES) }

/** the name of X for a companion page `X+` / `X~` */
fn base_name(name: &str) -> Option<&str> { name.strip_suffix(SUFFIXES) }

/** whether the name is the name of a hexagram or line page: `HexNN`, `HexNNLk`, `HexNN_ALL` */
pub fn is_hex_name(name: &str) -> bool
{
  let Some(rest) = name.strip_prefix("Hex") else { return false };
  let (num, rest) = rest.split_at(rest.len().min(2));
  num.len() == 2 && num.chars().all(|c| c.is_ascii_digit())
    && (rest.is_empty() || rest == "_ALL" || (rest.len() == 2 && rest.starts_with('L') && ('1'..='6').contains(&rest.chars().nth(1).unwrap())))
}

/** the page named `name`; when the name is shared by pages of several folders, the one in `folder` */
fn find<'a>(db: &'a DB, name: &str, folder: &[String]) -> Option<&'a BasePage>
{
  match db.query_page(name)?
  {
    PageOrRef::Page(p) => Some(p),
    PageOrRef::Index(_) => match db.query_page(&format!("{}/{}", folder.join("/"), name))? {
      PageOrRef::Page(p) => Some(p),
      _ => None,
    },
  }
}

/** whether the page has text (not only a front matter) in this language: `X.<lang>.md`, else the body of `X.md` */
pub fn has_text(page: &BasePage, lang: Language) -> bool
{
  // asked for every page in every language (the note "not translated", the links to X+ / X~): the answer is kept
  // for the build (read once per file; `clear_text_cache` at the start of each build, see build::build_db)
  let key = (page.path.join("/"), lang);
  if let Some(&v) = TEXT_CACHE.lock().unwrap().get(&key) { return v; }
  let v = read_has_text(page, lang);
  TEXT_CACHE.lock().unwrap().insert(key, v);
  v
}

static TEXT_CACHE: std::sync::LazyLock<std::sync::Mutex<std::collections::HashMap<(String, Language), bool>>> =
  std::sync::LazyLock::new(Default::default);

/** forgets what `has_text` knew: the files may have changed since the last build */
pub fn clear_text_cache() { TEXT_CACHE.lock().unwrap().clear(); }

fn read_has_text(page: &BasePage, lang: Language) -> bool
{
  let base = config::content().join(page.path.join("/"));
  let file = |ext: &str| { let mut f = base.clone().into_os_string(); f.push(ext); std::path::PathBuf::from(f) };
  let path = [file(&format!(".{}.md", lang.as_str())), file(".md")].into_iter().find(|p| crate::build::files::exists(p));
  let Some(raw) = path.and_then(|p| crate::build::files::read(&p).ok()) else { return false };
  !gray_matter::Matter::<gray_matter::engine::YAML>::new().parse(&raw).content.trim().is_empty()
}

/** the url of the companion `X+` / `X~` (by `suffix`) of the page X, if it exists and has text in the reader's language */
fn companion_url(ctx: &Ctx, db: &DB, page: &BasePage, suffix: char) -> Option<String>
{
  let (name, folder) = page.path.split_last()?;
  if is_companion(name) { return None; }
  let ext = find(db, &format!("{}{}", name, suffix), folder)?;
  if ext.title.get(ctx.t.lang).is_none() || !has_text(ext, ctx.t.lang) { return None; }
  Some(absolute_adress_of_page(ext, ctx.t.lang).replace(' ', "%20"))
}

/** the url of the extended page `X+` of the page X, if it exists and has text in the reader's language */
pub fn extended_url(ctx: &Ctx, db: &DB, page: &BasePage) -> Option<String> { companion_url(ctx, db, page, '+') }

/** the quiet link from X to X+, with the given label (empty when there is no X+) */
pub fn link(ctx: &Ctx, db: &DB, page: &BasePage, label: &str) -> Markup
{
  html!
  {
    @if let Some(href) = extended_url(ctx, db, page)
    {
      p.context-link { a href=(href) { (label) } }
    }
  }
}

/** on a hexagram or line page, the quiet link to its context page X+ (when there is one; the interpretation X~ is
 * shown in the page itself, see `interpretation`) */
pub fn hex_links(ctx: &Ctx, db: &DB, page: &BasePage) -> Markup { link(ctx, db, page, ctx.t.context_link) }

/** the interpretation page `X~` of a hexagram or line page X, if there is one */
fn interpretation_page<'a>(db: &'a DB, page: &BasePage) -> Option<&'a BasePage>
{
  let (name, folder) = page.path.split_last()?;
  if is_companion(name) || !is_hex_name(name) { return None; }
  find(db, &format!("{}~", name), folder)
}

/** the hexagram or line page X of an interpretation page `X~` (None for any other page): the page X~ is not
 * written on its own, its text is shown in X, and X~.html sends the reader there (at #Interpretação) */
pub fn interpretation_of<'a>(db: &'a DB, page: &BasePage) -> Option<&'a BasePage>
{
  let (name, folder) = page.path.split_last()?;
  let base = name.strip_suffix('~')?;
  if !is_hex_name(base) { return None; }
  find(db, base, folder).filter(|p| p.path.iter().any(|f| f == "hex"))
}

/** the file with the text of a page in a language: `X.<lang>.md`, else `X.md` */
fn text_file(page: &BasePage, lang: Language) -> Option<std::path::PathBuf>
{
  let base = config::content().join(page.path.join("/"));
  let file = |ext: &str| { let mut f = base.clone().into_os_string(); f.push(ext); std::path::PathBuf::from(f) };
  [file(&format!(".{}.md", lang.as_str())), file(".md")].into_iter().find(|p| crate::build::files::exists(p))
}

/** the anchor of the interpretation in a hexagram or line page, in a language (the heading's text, as the ids of
 * the headings written in markdown) */
pub fn interpretation_anchor(lang: Language) -> &'static str
{
  match lang { Language::PtBr => "Interpretação", Language::En => "Interpretation" }
}

/** the interpretation of a hexagram or line page, in two places: `open`, under the text (the heading and the
 * summary), and `voices`, the rest of X~ folded behind "A interpretação inteira", which the page puts after the
 * manuscripts (Cauê, 2026-12-14) */
#[derive(Default)]
pub struct Interpretation { pub open: Markup, pub voices: Option<Markup> }

/**
 * on a hexagram or line page X, the text of its interpretation page X~ in the reader's language: our reading,
 * kept apart from the facts (its headings one level down). With a summary (`## Em resumo`), the heading
 * "Interpretação" / "Interpretation", its line and the summary are `open`; the rest is `voices`. Without one, there is
 * nothing open: `voices` alone, carrying the anchor #Interpretação (where X~.html sends the reader). When X~ has
 * text only in the other language, the heading and a note with the link to it.
 */
pub fn interpretation(ctx: &mut Ctx, db: &DB, page: &BasePage) -> Interpretation
{
  let Some(interp) = interpretation_page(db, page) else { return Interpretation::default() };
  let anchor = interpretation_anchor(ctx.t.lang);
  if interp.title.get(ctx.t.lang).is_some() && has_text(interp, ctx.t.lang)
  {
    let Some(path) = text_file(interp, ctx.t.lang) else { return Interpretation::default() };
    let Ok(raw) = crate::build::files::read(&path) else { return Interpretation::default() };
    let parsed = gray_matter::Matter::<gray_matter::engine::YAML>::new().parse(&raw);
    let offset = raw.len() - parsed.content.len();
    let mut transformer = crate::input::markdown::Transformer::new(db, ctx.t.lang, &raw, crate::build::shown(&path), offset);
    let body = transformer.transform_markdown(&mut crate::input::markdown::Document::new(), &mut ctx.all_chars, &parsed.content);
    let (summary, rest) = split_summary(&headings_down(&body));
    let has_summary = summary.is_some();
    let open = html!
    {
      @if let Some(s) = summary
      {
        section.interpretation.ours
        {
          h2 id=(anchor) { (ctx.t.interpretation_title) }
          p.interp-intro { (ctx.t.interpretation_intro) }
          div.interp-summary { (maud::PreEscaped(s)) }
        }
      }
    };
    let voices = (!rest.trim().is_empty()).then(|| html!
    {
      // without a summary the fold is the interpretation: it carries the anchor, and the line "sempre uma aproximação"
      details.fold.interp-rest.ours data-fold="interpretation" id=[(!has_summary).then_some(anchor)] {
        summary { (ctx.t.interpretation_more) }
        div.fold-body {
          @if !has_summary { p.interp-intro { (ctx.t.interpretation_intro) } }
          (maud::PreEscaped(rest))
        }
      }
    });
    return Interpretation { open, voices };
  }
  let other = Language::ALL.iter().copied().find(|&l| l != ctx.t.lang && interp.title.get(l).is_some() && has_text(interp, l));
  let open = html!
  {
    @if let Some(l) = other
    {
      section.interpretation.ours
      {
        h2 id=(anchor) { (ctx.t.interpretation_title) }
        p.untranslated { (ctx.t.interpretation_untranslated) " " a href=(format!("{}#{}", absolute_adress_of_page(page, l).replace(' ', "%20"), interpretation_anchor(l))) hreflang=(l.as_str()) { (ctx.t.untranslated_link) } }
      }
    }
  };
  Interpretation { open, voices: None }
}

/** the headings that open the short summary of an interpretation page X~ (`## Em resumo` / `## In short`) */
const SUMMARY_HEADINGS: [&str; 2] = ["Em resumo", "In short"];

/**
 * an interpretation (its html, headings already one level down) split into its summary, the section under
 * `## Em resumo` / `## In short` without that heading, shown open in X, and the rest (the article, the readings that
 * accompany us), folded; without a summary, everything is the rest
 */
fn split_summary(html: &str) -> (Option<String>, String)
{
  for h in SUMMARY_HEADINGS
  {
    let open = format!("<h3 id=\"{}\">", h);
    let Some(start) = html.find(&open) else { continue };
    let Some(close) = html[start..].find("</h3>").map(|i| start + i + "</h3>".len()) else { continue };
    let end = html[close..].find("<h3").map_or(html.len(), |i| close + i);
    let rest = format!("{}{}", &html[..start], &html[end..]);
    return (Some(html[close..end].trim().to_owned()), rest.trim().to_owned());
  }
  (None, html.trim().to_owned())
}

/** the headings of an html text one level down (h1 → h2 … h5 → h6), to sit under a heading of the page */
fn headings_down(html: &str) -> String
{
  let mut out = html.to_owned();
  for n in (1..=5).rev()
  {
    out = out.replace(&format!("<h{}", n), &format!("<h{}", n + 1)).replace(&format!("</h{}>", n), &format!("</h{}>", n + 1));
  }
  out
}

/** on a companion page X+ / X~, the link back to X ("← X"), at the top */
pub fn back(ctx: &mut Ctx, db: &DB, page: &BasePage) -> Markup
{
  let target = page.path.split_last()
    .and_then(|(name, folder)| Some((base_name(name)?, folder)))
    .and_then(|(name, folder)| find(db, name, folder))
    .and_then(|p| Some((p, p.title.get(ctx.t.lang)?)));
  html!
  {
    @if let Some((p, title)) = target
    {
      @let drawing = p.drawing(ctx.t.lang).map(|d| db.text_with_glyphs(d, &mut ctx.all_chars));
      p.plus-back { a href=(absolute_adress_of_page(p, ctx.t.lang).replace(' ', "%20")) { "← " (maud::PreEscaped(crate::view::blank::titles(&db.text_with_glyphs(title, &mut ctx.all_chars), drawing.as_deref()))) } }
    }
  }
}

/** an interpretation page `X~` whose X is not a hexagram or line page (nothing links to it): the problem, if any */
pub fn check_interpretation(db: &DB, page: &BasePage) -> Option<String>
{
  let (name, folder) = page.path.split_last()?;
  let base = name.strip_suffix('~')?;
  let is_hex_page = find(db, base, folder).map_or(false, |p| p.path.iter().any(|f| f == "hex"));
  if is_hex_name(base) && is_hex_page { return None; }
  Some(format!("an interpretation page X~ is only for a hexagram or line page (HexNN~, HexNNLk~, HexNN_ALL~), and {} is not one", base))
}

#[cfg(test)]
mod tests
{
  use super::*;

  #[test]
  fn summary()
  {
    let (s, r) = split_summary("<h3 id=\"Em resumo\">Em resumo</h3>\n<p>curto</p>\n<h3 id=\"As nossas vozes\">As nossas vozes</h3><h4>元</h4><p>longo</p>");
    assert_eq!(s.as_deref(), Some("<p>curto</p>"));
    assert_eq!(r, "<h3 id=\"As nossas vozes\">As nossas vozes</h3><h4>元</h4><p>longo</p>");
    let (s, r) = split_summary("<h3 id=\"As nossas vozes\">x</h3><p>a</p>");
    assert!(s.is_none());
    assert_eq!(r, "<h3 id=\"As nossas vozes\">x</h3><p>a</p>");
    // the summary last, in English
    let (s, r) = split_summary("<h3 id=\"Our voices\">x</h3><p>a</p><h3 id=\"In short\">In short</h3><p>b</p>");
    assert_eq!(s.as_deref(), Some("<p>b</p>"));
    assert_eq!(r, "<h3 id=\"Our voices\">x</h3><p>a</p>");
  }

  #[test]
  fn headings()
  {
    assert_eq!(headings_down("<h2 id=\"a\">A</h2><h3>B</h3><p>h2</p>"), "<h3 id=\"a\">A</h3><h4>B</h4><p>h2</p>");
  }

  #[test]
  fn names()
  {
    for n in ["Hex07", "Hex07L1", "Hex64L6", "Hex01_ALL"] { assert!(is_hex_name(n), "{}", n); }
    for n in ["Hex7", "Hex07L7", "Hex07L", "Hex07L12", "Hexagram", "Hex07+", "元亨利貞", "Hex07_all"] { assert!(!is_hex_name(n), "{}", n); }
    assert!(is_companion("Hex07~") && is_companion("元亨利貞+") && !is_companion("Hex07"));
    assert_eq!(base_name("Hex07L1~"), Some("Hex07L1"));
    assert_eq!(base_name("元亨利貞+"), Some("元亨利貞"));
  }
}

/**
 * on a page with no text in the reader's language that has text in another one, a quiet note with a link to it
 * (the /en/ pages of the pages still only in Portuguese, and the other way round)
 */
pub fn untranslated(ctx: &Ctx, page: &BasePage) -> Markup
{
  let other = Language::ALL.iter().copied()
    .find(|&l| l != ctx.t.lang && page.title.get(l).is_some() && has_text(page, l));
  html!
  {
    @if let Some(l) = other.filter(|_| !has_text(page, ctx.t.lang))
    {
      p.untranslated { (ctx.t.untranslated) " " a href=(absolute_adress_of_page(page, l).replace(' ', "%20")) hreflang=(l.as_str()) { (ctx.t.untranslated_link) } }
    }
  }
}
