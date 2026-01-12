use maud::{html, Markup};
use crate::{ctx::Ctx, db::DB, input::markdown::Transformer, model::iching::{MultiSourceLang, hex::HexPage}};

fn add_or(first: &mut bool, ctx: &Ctx) -> &'static str
{
  if *first
  {
    *first = false;
    ""
  } else {
    ctx.t.transl_or
  }
}

fn mkdwn(ctx: &mut Ctx, db: &DB, s: &str, path: &str) -> Markup
{
  let transformer = Transformer::new(db, ctx.t.lang, s, path.to_owned(), 0);
  maud::PreEscaped(transformer.transform_markdown(&mut ctx.all_chars, s))
}

fn msl(ctx: &mut Ctx, db: &DB, msl: &MultiSourceLang, path: &str) -> Markup
{
  html!
  {
    section.sources aria-labelledby="sources"
    {
      dl {
        @for (source, text) in msl.sources.to_vec()
        {
          dt { cite title=(source.description(ctx)) { (mkdwn(ctx, db, source.alias(), &format!("{}.sources.source", path))) } }
          dd lang="zh-Hant" translate="no" { pre { (mkdwn(ctx, db, text, &format!("{}.sources.text", path))) } }
        }
      }
    }

    @if let Some(translation) = msl.translations.get(&ctx.t.lang)
    {
      @let mut first = true;
      @for meaning in translation
      {
        (add_or(&mut first, ctx))
        ol.translation {
          @for part in meaning
          {
            figure {
              blockquote lang="zh-Hant" translate="no" { (mkdwn(ctx, db, &part.original, &format!("{}.translations.{}.{}.original", path, ctx.t.lang.as_str(), &part.original))) }
              figcaption { (mkdwn(ctx, db, &format!("\n{}\n", part.translation), &format!("{}.translations.{}.{}.translation", path, ctx.t.lang.as_str(), &part.original))) }
            }
          }
        }
      }
    }
  }
}

pub fn body(ctx: &mut Ctx, db: &DB, page: &HexPage) -> Markup
{
  html!
  {
    @if let Some(seq) = &page.seq
    {
      h1.hexagram { (seq.utf) }
    }
    @if let Some(name) = &page.name
    {
      h1.chinese { (name.sources.get_main()) }
      h2 { (ctx.t.title) }

      (msl(ctx, db, name, "name"))
    }

    h2 { ("Zhou Yi") }
    (msl(ctx, db, &page.zhouyi, "zhouyi"))
  }
}