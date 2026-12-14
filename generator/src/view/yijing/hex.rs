use maud::{html, Markup};
use crate::model::Language;
use crate::{ctx::Ctx, db::DB, input::markdown::{Document, Transformer}, model::yijing::{HexSource, MultiSourceLang, Work, hex::HexPage}};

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
  let mut transformer = Transformer::new(db, ctx.t.lang, s, format!("{}, field {}", ctx.file, path), 0);
  maud::PreEscaped(transformer.transform_markdown(docs, &mut ctx.all_chars, s))
}

/** markdown without the enclosing paragraph, for short inline values */
fn mkdwn_inline(ctx: &mut Ctx, db: &DB, docs: &mut Document, s: &str, path: &str) -> Markup
{
  let mut transformer = Transformer::new(db, ctx.t.lang, s, format!("{}, field {}", ctx.file, path), 0);
  let out = transformer.transform_markdown(docs, &mut ctx.all_chars, s);
  let out = out.trim();
  let out = out.strip_prefix("<p>").and_then(|o| o.strip_suffix("</p>")).unwrap_or(out);
  maud::PreEscaped(out.to_owned())
}

/** marks the structuring words (元亨利貞, 吉 凶 悔 吝 厲 无咎) of a Chinese text, see formula.rs */
fn fw(m: Markup) -> Markup
{
  maud::PreEscaped(super::formula::mark(&m.into_string()))
}

/** the source's alias, linked to the page that explains it */
fn source_cite(ctx: &Ctx, source: HexSource) -> Markup { source_cite_in(ctx, source, Work::Zhouyi) }

/** the source's alias, linked to the page that explains it, in the text it is used for (Zhou Yi or Laozi) */
fn source_cite_in(ctx: &Ctx, source: HexSource, work: Work) -> Markup
{
  let desc = source.description_in(ctx, work);
  html!
  {
    @if let Some(page) = source.page_in(work)
    {
      cite data-tooltip=(desc) { a href=(format!("/{}/sources/{}.html", ctx.t.lang.as_str(), page.replace(' ', "%20"))) { (source.alias()) } }
    } @else {
      cite data-tooltip=(desc) { (source.alias()) }
    }
  }
}

/**
 * the note after a source's alias (e.g. the Dunhuang manuscript), linked to the section of the source's page
 * whose heading contains it, when there is one
 */
fn source_note(ctx: &Ctx, source: HexSource, note: &str, work: Work) -> Markup
{
  let anchor = source.page_in(work).and_then(|page| {
    let dir = crate::config::content().join("sources");
    let text = std::fs::read_to_string(dir.join(format!("{}.{}.md", page, ctx.t.lang.as_str())))
      .or_else(|_| std::fs::read_to_string(dir.join(format!("{}.md", page)))).ok()?;
    let heading = text.lines().filter(|l| l.starts_with('#')).map(|l| l.trim_start_matches('#').trim()).find(|h| h.contains(note))?;
    Some(format!("/{}/sources/{}.html#{}", ctx.t.lang.as_str(), page.replace(' ', "%20"), heading.replace(' ', "%20")))
  });
  html!
  {
    span.src-note {
      span.sep { " · " }
      @if let Some(href) = anchor { a href=(href) { (note) } } @else { (note) }
    }
  }
}

fn msl(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str) -> Markup
{
  sources_and_translations(ctx, db, docs, msl, path, Work::Zhouyi)
}

/** the text of each source, side by side, then the translations: for the hexagram and line pages (`Work::Zhouyi`:
 * the oracle words are marked) and for the chapters of the Laozi (`Work::Laozi`) */
pub fn sources_and_translations(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work) -> Markup
{
  let marks = |m: Markup| if work == Work::Zhouyi { fw(m) } else { m };
  html!
  {
    section.sources aria-labelledby="sources"
    {
      dl {
        @for (source, text) in msl.sources.to_vec()
        {
          @if source != HexSource::Simplified // simplified is not very useful for our work here
          {
            dt {
              (source_cite_in(ctx, source, work))
              // a note in the reader's language, or the one there is
              @if let Some(note) = msl.source_notes.get(&source).and_then(|n| n.get(ctx.t.lang).or_else(|| Language::ALL.iter().find_map(|l| n.get(*l)))) { (source_note(ctx, source, note, work)) }
            }
            dd lang="zh-Hant" translate="no" { (marks(mkdwn(ctx, db, docs, &text.replace("\n", "\n\n"), &format!("{}.sources.text", path)))) }
          }
        }
      }
    }

    @if let Some(translations) = msl.translations.get(&ctx.t.lang)
    {
      @let mut first = true;
      @for (ti, entry) in translations.iter().enumerate()
      {
        (add_or(&mut first, ctx))
        (translation(ctx, db, docs, entry, &format!("{}.translations.{}.{}", path, ctx.t.lang.as_str(), ti), work))
      }
    }
  }
}

/** the details of a phrase (glosses, other readings, note), shown on hover / tap behind a ※ */
fn phrase_details(ctx: &mut Ctx, db: &DB, docs: &mut Document, part: &crate::model::yijing::Translation, path: &str) -> Option<Markup>
{
  // the glosses in the order of the phrase
  let mut glosses: Vec<(String, &String)> = Vec::new();
  for c in part.original.chars()
  {
    let k = c.to_string();
    if let Some(g) = part.gloss.get(&k) { if !glosses.iter().any(|(x, _)| *x == k) { glosses.push((k, g)); } }
  }
  for (k, g) in &part.gloss { if !glosses.iter().any(|(x, _)| x == k) { glosses.push((k.clone(), g)); } }
  if glosses.is_empty() && part.alt.is_empty() && part.note.is_none() { return None; }
  Some(html!
  {
    span.ref-mark.has-tip tabindex="0" aria-label=(ctx.t.tr_details) {
      "※"
      span.tip-body {
        @if !glosses.is_empty() {
          span.tip-glosses {
            @for (k, (c, g)) in glosses.iter().enumerate() {
              @if k > 0 { " · " }
              span lang="zh-Hant" { (mkdwn_inline(ctx, db, docs, c, &format!("{}.g", path))) } " " (g)
            }
          }
        }
        @for a in &part.alt { br; span.tip-label { (ctx.t.tr_or) " " } (mkdwn_inline(ctx, db, docs, a, &format!("{}.alt", path))) }
        @if let Some(n) = &part.note { @if !glosses.is_empty() || !part.alt.is_empty() { br; } (mkdwn_inline(ctx, db, docs, n, &format!("{}.note", path))) }
      }
    }
  })
}

/** a translation, phrase by phrase: the Chinese on the left, the translation on the right (stacked on phones) */
fn translation(ctx: &mut Ctx, db: &DB, docs: &mut Document, entry: &crate::model::yijing::TranslationEntry, path: &str, work: Work) -> Markup
{
  let marks = |m: Markup| if work == Work::Zhouyi { fw(m) } else { m };
  use crate::model::yijing::TranslationEntry;
  html!
  {
    @if let TranslationEntry::Full(f) = entry
    {
      @if f.by.is_some() || f.date.is_some() || f.note.is_some()
      {
        p.tr-by {
          @if let Some(by) = &f.by { (by) }
          @if f.by.is_some() && f.date.is_some() { " · " }
          @if let Some(d) = &f.date { (d) }
          @if let Some(n) = &f.note { " " span.ref-mark.has-tip tabindex="0" aria-label=(ctx.t.tr_details) { "※" span.tip-body { (mkdwn_inline(ctx, db, docs, n, &format!("{}.note", path))) } } }
        }
      }
    }
    div.translation {
      @for (pi, part) in entry.phrases().iter().enumerate()
      {
        @let ppath = format!("{}.{}", path, pi);
        div.tr-row {
          div.tr-zh lang="zh-Hant" translate="no" { (marks(html! {
            // a glossed character: its gloss is its tooltip
            @if !part.gloss.is_empty() && !part.original.contains('[') {
              @for c in part.original.chars() {
                @if let Some(g) = part.gloss.get(&c.to_string()) {
                  @let _ = ctx.all_chars.insert(c);
                  span.zh-elt.tr-glossed class=(format!("utf{}", c as u32)) data-tooltip=(g) { (c) }
                } @else { (mkdwn_inline(ctx, db, docs, &c.to_string(), &ppath)) }
              }
            } @else {
              (mkdwn_inline(ctx, db, docs, &part.original, &ppath))
            }
          })) }
          div.tr-t {
            (mkdwn_inline(ctx, db, docs, &part.translation, &format!("{}.t", ppath)))
            @if let Some(d) = phrase_details(ctx, db, docs, part, &ppath) { " " (d) }
          }
        }
      }
    }
  }
}

/** `drawn`: the figure is drawn line by line above (nav::line_figure), so the glyph is kept only for screen readers */
/** `base`: the page in the DB (its path finds the context page HexNN+ / HexNNLk+) */
pub fn body(ctx: &mut Ctx, db: &DB, page: &HexPage, base: &crate::model::BasePage, drawn: bool) -> Markup
{
  let mut docs = Document::new();
  html!
  {
    @if let Some(seq) = &page.seq
    {
      @if drawn { h1.vh { (seq.utf) } } @else { h1.hexagram { (seq.utf) } }
      dl.seq {
        // the King Wen number is in the navigation bar
        dt { cite data-tooltip=(ctx.t.seq_fuxi) { "fu xi" } }
        dd { (format!("#{}",seq.fuxi)) }
        dt { cite data-tooltip=(ctx.t.seq_mw) { "mw" } }
        dd { (format!("#{}",seq.mawangdui)) }
      }
    } @else {
      // the navigation bar and the figure already say which line this is
      h1.vh { (page.base.title.get(ctx.t.lang).unwrap_or_default()) }
    }
    @if let Some(name) = &page.name
    {
      h1.chinese { (name.sources.get_main()) }
      h2 { (ctx.t.name) }

      (msl(ctx, db, &mut docs, name, "name"))
    }

    // a heading only where there are other sections to tell it from (the name, on the hexagram page)
    @if page.name.is_some() { h2 { ("Zhou Yi") } }
    (msl(ctx, db, &mut docs, &page.zhouyi, "zhouyi"))

    // the context page HexNN+ / HexNNLk+ (the words in their time, the echoes in other texts)
    // and the interpretation page HexNN~ / HexNNLk~ (our readings), when there are
    (crate::view::plus::hex_links(ctx, db, base))

    @if !page.variants.is_empty()
    {
      h2 { (ctx.t.variants) }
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
              @let refs: Vec<&String> = { let mut rs: Vec<&String> = Vec::new(); for (_, x) in items.iter() { if let Some(p) = x.note(ctx.t.lang) { if !rs.contains(&p) { rs.push(p); } } } rs };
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
fn group_variants(vs: &[crate::model::yijing::variants::Variant]) -> Vec<(String, String, Vec<(usize, &crate::model::yijing::variants::Variant)>)>
{
  let mut out: Vec<(String, String, Vec<(usize, &crate::model::yijing::variants::Variant)>)> = Vec::new();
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
