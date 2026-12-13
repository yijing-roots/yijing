//! The companion pages of a page `X`:
//! * `X+`, the extended page: the full research of X, which stays short (any page; for the hexagrams and lines, the context);
//! * `X~`, the interpretation page (our readings, comments): only for the hexagrams and lines (`HexNN~`, `HexNNLk~`, `HexNN_ALL~`).
//!   `~` means "approximately": an interpretation is always an approximation.
//!
//! X links to its companions (when they have text in the reader's language), and each companion links back to X.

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
  let base = config::content().join(page.path.join("/"));
  let file = |ext: &str| { let mut f = base.clone().into_os_string(); f.push(ext); std::path::PathBuf::from(f) };
  let path = [file(&format!(".{}.md", lang.as_str())), file(".md")].into_iter().find(|p| p.exists());
  let Some(raw) = path.and_then(|p| std::fs::read_to_string(p).ok()) else { return false };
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

/** on a hexagram or line page, the quiet links to its context page X+ and its interpretation page X~ (those that exist) */
pub fn hex_links(ctx: &Ctx, db: &DB, page: &BasePage) -> Markup
{
  let links: Vec<(String, &str)> = [('+', ctx.t.context_link), ('~', ctx.t.interpretation_link)].into_iter()
    .filter_map(|(s, label)| Some((companion_url(ctx, db, page, s)?, label)))
    .collect();
  html!
  {
    @if !links.is_empty()
    {
      p.context-link
      {
        @for (i, (href, label)) in links.iter().enumerate()
        {
          @if i > 0 { " · " }
          a href=(href) { (label) }
        }
      }
    }
  }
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
      p.plus-back { a href=(absolute_adress_of_page(p, ctx.t.lang).replace(' ', "%20")) { "← " (maud::PreEscaped(db.text_with_glyphs(title, &mut ctx.all_chars))) } }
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
