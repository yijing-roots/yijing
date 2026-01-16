use maud::{Markup, PreEscaped, html};

use crate::{ctx::Ctx, db::DB, model::ChinesePage};


pub fn body(ctx: &Ctx, _db: &DB, page: &ChinesePage, name: &str, html_body: String) -> Markup
{
  html!
  {
    h1.dict { (name) " - " (page.base.title.get(ctx.t.lang).unwrap()) }
    (PreEscaped(html_body))
  }
}
