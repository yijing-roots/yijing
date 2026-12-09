use maud::{html, Markup};
use crate::{ctx::Ctx, db::DB, input::markdown::{Document, Transformer}, model::iching::{HexSource, MultiSourceLang, hex::HexPage}};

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

fn mkdwn(ctx: &mut Ctx, db: &DB, docs: &mut Document, s: &str, path: &str) -> Markup
{
  let mut transformer = Transformer::new(db, ctx.t.lang, s, path.to_owned(), 0);
  maud::PreEscaped(transformer.transform_markdown(docs, &mut ctx.all_chars, s))
}

/** markdown without the enclosing paragraph, for short inline values */
fn mkdwn_inline(ctx: &mut Ctx, db: &DB, docs: &mut Document, s: &str, path: &str) -> Markup
{
  let mut transformer = Transformer::new(db, ctx.t.lang, s, path.to_owned(), 0);
  let out = transformer.transform_markdown(docs, &mut ctx.all_chars, s);
  let out = out.trim();
  let out = out.strip_prefix("<p>").and_then(|o| o.strip_suffix("</p>")).unwrap_or(out);
  maud::PreEscaped(out.to_owned())
}

fn msl(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str) -> Markup
{
  html!
  {
    section.sources aria-labelledby="sources"
    {
      dl {
        @for (source, text) in msl.sources.to_vec()
        {
          @if source != HexSource::Simplified // simplified is not very useful for our work here
          {
            dt { cite data-tooltip=(source.description(ctx)) { (source.alias()) } }
            dd lang="zh-Hant" translate="no" { (mkdwn(ctx, db, docs, &text.replace("\n", "\n\n"), &format!("{}.sources.text", path))) }
          }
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
              blockquote lang="zh-Hant" translate="no" { (mkdwn(ctx, db, docs, &part.original, &format!("{}.translations.{}.{}.original", path, ctx.t.lang.as_str(), &part.original))) }
              figcaption { (mkdwn(ctx, db, docs, &format!("\n{}\n", part.translation), &format!("{}.translations.{}.{}.translation", path, ctx.t.lang.as_str(), &part.original))) }
            }
          }
        }
      }
    }
  }
}

pub fn body(ctx: &mut Ctx, db: &DB, page: &HexPage) -> Markup
{
  let mut docs = Document::new();
  html!
  {
    @if let Some(seq) = &page.seq
    {
      h1.hexagram { (seq.utf) }
      dl.seq {
        dt { cite data-tooltip=(ctx.t.seq_kingwen) { "wen" } }
        dd { (format!("#{}",seq.kingwen)) }
        dt { cite data-tooltip=(ctx.t.seq_fuxi) { "fu xi" } }
        dd { (format!("#{}",seq.fuxi)) }
        dt { cite data-tooltip=(ctx.t.seq_mw) { "mw" } }
        dd { (format!("#{}",seq.mawangdui)) }
      }
    } @else {
      h1.line { (page.base.title.get(ctx.t.lang).unwrap()) }
    }
    @if let Some(name) = &page.name
    {
      h1.chinese { (name.sources.get_main()) }
      h2 { (ctx.t.name) }

      (msl(ctx, db, &mut docs, name, "name"))
    }

    h2 { ("Zhou Yi") }
    (msl(ctx, db, &mut docs, &page.zhouyi, "zhouyi"))

    @if !page.variants.is_empty()
    {
      h2 { (ctx.t.variants) }
      p.variants-intro { small { (ctx.t.variants_intro) } }
      section.sources.variants
      {
        dl {
          @for (gi, (r, v, items)) in group_variants(&page.variants).iter().enumerate()
          {
            dt { span lang="zh-Hant" translate="no" { (mkdwn_inline(ctx, db, &mut docs, &format!("{} → {}", r, v), &format!("variants.{}.v", gi))) } }
            dd {
              @for (k, (i, x)) in items.iter().enumerate()
              {
                @if k > 0 { " · " }
                @let (zh, lat) = x.s.name();
                @if !zh.is_empty() { cite data-tooltip=(x.s.description(ctx.t.lang)) { span lang="zh-Hant" translate="no" { (zh) } " " (lat) } }
                @let g = x.s.group(ctx.t.lang);
                @if !g.is_empty() { " (" (g) ")" }
                @if let Some(e) = &x.e {
                  @if !zh.is_empty() { ", " }
                  span lang="zh-Hant" translate="no" { (mkdwn_inline(ctx, db, &mut docs, e, &format!("variants.{}.e", i))) }
                }
                @if let Some(p) = &x.p { " " small.ref { "(" (mkdwn_inline(ctx, db, &mut docs, p, &format!("variants.{}.p", i))) ")" } }
              }
            }
          }
        }
      }
    }
  }
}
/** the variants with the same received text and variant, in order of first appearance */
fn group_variants(vs: &[crate::model::iching::variants::Variant]) -> Vec<(String, String, Vec<(usize, &crate::model::iching::variants::Variant)>)>
{
  let mut out: Vec<(String, String, Vec<(usize, &crate::model::iching::variants::Variant)>)> = Vec::new();
  for (i, v) in vs.iter().enumerate()
  {
    match out.iter_mut().find(|(r, x, _)| *r == v.r && *x == v.v)
    {
      Some(g) => g.2.push((i, v)),
      None => out.push((v.r.clone(), v.v.clone(), vec![(i, v)])),
    }
  }
  out
}
