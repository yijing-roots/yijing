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

/** the source's alias, linked to the page that explains it */
fn source_cite(ctx: &Ctx, source: HexSource) -> Markup
{
  html!
  {
    @if let Some(page) = source.page()
    {
      cite data-tooltip=(source.description(ctx)) { a href=(format!("/{}/sources/{}.html", ctx.t.lang.as_str(), page.replace(' ', "%20"))) { (source.alias()) } }
    } @else {
      cite data-tooltip=(source.description(ctx)) { (source.alias()) }
    }
  }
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
            dt { (source_cite(ctx, source)) }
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
        // phrase by phrase: the Chinese on the left, the translation on the right (stacked on phones)
        div.translation {
          @for part in meaning
          {
            div.tr-row {
              div.tr-zh lang="zh-Hant" translate="no" { (mkdwn_inline(ctx, db, docs, &part.original, &format!("{}.translations.{}.{}.original", path, ctx.t.lang.as_str(), &part.original))) }
              div.tr-t { (mkdwn_inline(ctx, db, docs, &part.translation, &format!("{}.translations.{}.{}.translation", path, ctx.t.lang.as_str(), &part.original))) }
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
      h2 {
        (ctx.t.variants)
        // the explanation only on demand (hover / tap)
        " " span.help.has-tip tabindex="0" aria-label=(ctx.t.variants_intro) { "?" span.tip-body { (ctx.t.variants_intro) } }
      }
      section.sources.variants
      {
        dl {
          @for (gi, (r, v, items)) in group_variants(&page.variants).iter().enumerate()
          {
            div.vrow {
            dt {
              @for (k, (i, x)) in items.iter().enumerate()
              {
                @if k > 0 { ", " }
                (source_cite(ctx, x.s))
                @if let Some(e) = &x.e { " " span lang="zh-Hant" translate="no" data-tooltip=[x.et.as_deref()] { (mkdwn_inline(ctx, db, &mut docs, e, &format!("variants.{}.e", i))) } }
                // when: the quotation's own date, or the source's
                @if let Some(d) = &x.d { " " span.vdate { (d) } }
                @else if let Some(d) = x.s.date(ctx.t.lang) { " " span.vdate.short { (d) } }
              }
            }
            dd {
              span lang="zh-Hant" translate="no" { (mkdwn_inline(ctx, db, &mut docs, &format!("{} → {}", r, v), &format!("variants.{}.v", gi))) }
              @let refs: Vec<&String> = { let mut rs: Vec<&String> = Vec::new(); for (_, x) in items.iter() { if let Some(p) = &x.p { if !rs.contains(&p) { rs.push(p); } } } rs };
              @if !refs.is_empty()
              {
                // the references are shown on hover / tap only, to keep the list minimal
                " "
                span.ref-mark.has-tip tabindex="0" aria-label=(ctx.t.variants_ref) {
                  "※"
                  span.tip-body {
                    @for (k, p) in refs.iter().enumerate() { @if k > 0 { br; } (mkdwn_inline(ctx, db, &mut docs, p, &format!("variants.{}.p{}", gi, k))) }
                  }
                }
              }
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
  // historical order: each group by its oldest source, the sources inside a group too
  let rank = |s: HexSource| HexSource::ALL.iter().position(|x| *x == s).unwrap_or(usize::MAX);
  for g in out.iter_mut() { g.2.sort_by_key(|(_, x)| rank(x.s)); }
  out.sort_by_key(|g| rank(g.2[0].1.s));
  out
}
