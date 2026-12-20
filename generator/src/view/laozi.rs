//! A chapter of the Laozi: its title, the text of each source side by side (as on the hexagram pages), the
//! translations, then the page's own body (the way to the chapters before and after).

use maud::{Markup, PreEscaped, html};

use crate::{ctx::Ctx, db::DB, input::markdown::Document, model::{laozi::LaoziPage, yijing::Work}, view::yijing::hex};

pub fn body(ctx: &mut Ctx, db: &DB, page: &LaoziPage, title: &str, body: String) -> Markup
{
  let mut docs = Document::new();
  html!
  {
    h1.page-title { (PreEscaped(db.text_with_glyphs(title, &mut ctx.all_chars))) }
    (hex::sources_and_translations(ctx, db, &mut docs, &page.text, "text", Work::Laozi))
    (PreEscaped(body))
  }
}
