//! The extended pages: `X+` is the full research of the page `X`, which stays short.
//! X links to X+ (when X+ has text in the reader's language), and X+ links back to X.

use maud::{Markup, html};

use crate::{config, ctx::Ctx, db::{DB, PageOrRef}, model::{BasePage, Language}, utils::absolute_adress_of_page};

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

/** whether the page has text (not only a front matter) in this language */
fn has_text(page: &BasePage, lang: Language) -> bool
{
  let base = config::content().join(page.path.join("/"));
  let file = |ext: &str| { let mut f = base.clone().into_os_string(); f.push(ext); std::path::PathBuf::from(f) };
  let path = [file(&format!(".{}.md", lang.as_str())), file(".md")].into_iter().find(|p| p.exists());
  let Some(raw) = path.and_then(|p| std::fs::read_to_string(p).ok()) else { return false };
  !gray_matter::Matter::<gray_matter::engine::YAML>::new().parse(&raw).content.trim().is_empty()
}

/** the url of the extended page `X+` of the page X, if it exists and has text in the reader's language */
pub fn extended_url(ctx: &Ctx, db: &DB, page: &BasePage) -> Option<String>
{
  let (name, folder) = page.path.split_last()?;
  if name.ends_with('+') { return None; }
  let ext = find(db, &format!("{}+", name), folder)?;
  if ext.title.get(ctx.t.lang).is_none() || !has_text(ext, ctx.t.lang) { return None; }
  Some(absolute_adress_of_page(ext, ctx.t.lang).replace(' ', "%20"))
}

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

/** on an extended page X+, the link back to X ("← X"), at the top */
pub fn back(ctx: &mut Ctx, db: &DB, page: &BasePage) -> Markup
{
  let target = page.path.split_last()
    .and_then(|(name, folder)| Some((name.strip_suffix('+')?, folder)))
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
