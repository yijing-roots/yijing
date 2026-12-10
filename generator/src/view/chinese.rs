use maud::{Markup, PreEscaped, html};

use crate::{ctx::Ctx, db::DB, model::ChinesePage};


pub fn body(ctx: &Ctx, _db: &DB, page: &ChinesePage, name: &str, html_body: String) -> Markup
{
  html!
  {
    header.dict-head {
      h1.dict lang="zh-Hant" { (name) }
      p.dict-meta {
        @if let Some(pinyin) = &page.base.pinyin { span.pinyin { (pinyin) } }
        span.dict-title { (page.base.title.get(ctx.t.lang).unwrap()) }
      }
    }
    (PreEscaped(html_body))
  }
}
