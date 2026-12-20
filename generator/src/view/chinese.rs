use maud::{Markup, PreEscaped, html};

use crate::{ctx::Ctx, db::DB, model::ChinesePage};


/** `note`: shown under the heading (e.g. that the page is not translated yet) */
pub fn body(ctx: &mut Ctx, db: &DB, page: &ChinesePage, name: &str, html_body: String, note: Markup) -> Markup
{
  html!
  {
    header.dict-head {
      h1.dict lang="zh-Hant" {
        // a character the font lacks: its image, as large as the heading
        @let missing = name.chars().next().filter(|c| name.chars().count() == 1 && !db.covers(*c));
        @let img = missing.and_then(|c| page.base.inline_img.as_deref().or_else(|| db.glyph_image(c).map(|(i, _)| i)));
        @if let Some(img) = img { img.dict-glyph src=(img) alt=""; } @else { (name) }
      }
      p.dict-meta {
        @if let Some(pinyin) = &page.base.pinyin { span.pinyin { (pinyin) } }
        @let drawing = page.base.drawing(ctx.t.lang).map(|d| db.text_with_glyphs(d, &mut ctx.all_chars));
        span.dict-title { (PreEscaped(crate::view::blank::titles(&db.text_with_glyphs(page.base.title.get(ctx.t.lang).unwrap(), &mut ctx.all_chars), drawing.as_deref()))) }
      }
    }
    (note)
    (PreEscaped(html_body))
  }
}
