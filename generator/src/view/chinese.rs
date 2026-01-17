use maud::{Markup, PreEscaped, html};

use crate::{ctx::Ctx, db::DB, model::ChinesePage};


pub fn body(ctx: &Ctx, _db: &DB, page: &ChinesePage, name: &str, html_body: String) -> Markup
{
  let pinyin = page.base.pinyin.as_ref().map(|v| format!(" ({})", v)).unwrap_or_default();
  html!
  {
    h1.dict { (name) (pinyin) " - " (page.base.title.get(ctx.t.lang).unwrap()) }
    (PreEscaped(html_body))
  }
}
