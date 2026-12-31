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
    let text = crate::build::files::read(&dir.join(format!("{}.{}.md", page, ctx.t.lang.as_str())))
      .or_else(|_| crate::build::files::read(&dir.join(format!("{}.md", page)))).ok()?;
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

/** the rows of the sources that `pick` keeps, side by side (None when there is none): the received text open on the
 * page, the others (the manuscripts) in the folded group. `tips_below`: the longer notes (`source_tips`) are written
 * in full under the rows, where their Chinese words keep their links and hover, and the ※ of the row points to them
 * (Cauê, 2026-12-19: in a tooltip the Haihun glosses could not be clicked); else (a row open on the page, e.g. `sg`)
 * they stay behind the ※, on hover / tap */
fn source_rows(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work, tips_below: bool, pick: impl Fn(HexSource) -> bool) -> Option<Markup>
{
  let marks = |m: Markup| if work == Work::Zhouyi { fw(m) } else { m };
  // the simplified text is not very useful for our work here
  let rows: Vec<(HexSource, &str)> = msl.sources.to_vec().into_iter().filter(|(s, _)| *s != HexSource::Simplified && pick(*s)).collect();
  if rows.is_empty() { return None; }
  let lang = ctx.t.lang;
  let tip_of = |source: &HexSource| msl.source_tips.get(source).and_then(|n| n.get(lang).or_else(|| Language::ALL.iter().find_map(|l| n.get(*l)))).map(|t| t.to_owned());
  let tip_id = |source: &HexSource| format!("nota-{}-{}", path, source.alias());
  let below: Vec<(HexSource, String)> = if tips_below { rows.iter().filter_map(|(s, _)| tip_of(s).map(|t| (*s, t))).collect() } else { Vec::new() };
  Some(html!
  {
    section.sources
    {
      dl {
        @for (source, text) in rows
        {
          dt {
            (source_cite_in(ctx, source, work))
            // a longer note: written under the rows, the ※ points to it; or behind the ※ (shown on hover / tap)
            @if let Some(tip) = tip_of(&source) {
              @if tips_below {
                " " a.ref-mark href=(format!("#{}", tip_id(&source))) aria-label=(ctx.t.tr_details) { "※" }
              } @else {
                " " span.ref-mark.has-tip tabindex="0" aria-label=(ctx.t.tr_details) { "※" span.tip-body { (mkdwn_inline(ctx, db, docs, &tip, &format!("{}.source_tips", path))) } }
              }
            }
            // a note in the reader's language, or the one there is (after the ※, so the ※ stays by the alias when
            // the note goes under it)
            @if let Some(note) = msl.source_notes.get(&source).and_then(|n| n.get(ctx.t.lang).or_else(|| Language::ALL.iter().find_map(|l| n.get(*l)))) { (source_note(ctx, source, note, work)) }
          }
          dd lang="zh-Hant" translate="no" { (marks(mkdwn(ctx, db, docs, &text.replace("\n", "\n\n"), &format!("{}.sources.text", path)))) }
        }
      }
      @if !below.is_empty()
      {
        div.src-tips {
          @for (source, tip) in &below
          {
            p.src-tip id=(tip_id(source)) {
              span.src-tip-mark { "※ " } (source_cite_in(ctx, *source, work)) span.sep { " · " }
              (mkdwn_inline(ctx, db, docs, tip, &format!("{}.source_tips", path)))
            }
          }
        }
      }
    }
  })
}

/** the text of a passage open on the page: our suggested text (`sg`, the text we read, chosen from the sources) when
 * there is one, else the received text (Cauê, 2026-12-16, Hex55L2); the received text then stays with the others in
 * the folded group. In the blank-page mode (view::blank) the received text is open instead, and `sg` stays only in
 * the folded group (Cauê, 2026-12-19): both are written, the css shows one (`.ours` / `.blank-only`) */
fn received(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work) -> Option<Markup>
{
  if !msl.sources.to_vec().iter().any(|(s, _)| *s == HexSource::Suggested)
  {
    return source_rows(ctx, db, docs, msl, path, work, false, |s| s == HexSource::Received);
  }
  let sg = source_rows(ctx, db, docs, msl, path, work, false, |s| s == HexSource::Suggested);
  let re = source_rows(ctx, db, docs, msl, path, work, false, |s| s == HexSource::Received);
  Some(html!
  {
    @if let Some(s) = sg { div.ours { (s) } }
    @if let Some(r) = re { div.blank-only { (r) } }
  })
}

/** the sources of a passage side by side, the received text first, to compare: the manuscripts, the stone
 * classics… (in the folded group; None when there is only the received text) */
fn manuscripts(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work) -> Option<Markup>
{
  if !msl.sources.to_vec().iter().any(|(s, _)| *s != HexSource::Received && *s != HexSource::Simplified) { return None; }
  source_rows(ctx, db, docs, msl, path, work, true, |_| true)
}

/** our translations of a passage, in the reader's language (open on the page; hidden in the blank-page mode,
 * view::blank) */
fn translations(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work) -> Markup
{
  html!
  {
    @if let Some(translations) = msl.translations.get(&ctx.t.lang).filter(|t| !t.is_empty())
    {
      div.ours {
      @let mut first = true;
      @for (ti, entry) in translations.iter().enumerate()
      {
        (add_or(&mut first, ctx))
        (translation(ctx, db, docs, entry, &format!("{}.translations.{}.{}", path, ctx.t.lang.as_str(), ti), work))
      }
      }
    }
  }
}

/** a folded group: its name behind a small arrow, opened with a click (no script: `<details>`); `key` names the
 * kind of fold, and the script keeps it open on the next pages when the reader left it open (Cauê, 2026-12-15) */
pub fn fold(key: &str, label: &str, inner: Markup) -> Markup
{
  html!
  {
    details.fold data-fold=(key) {
      summary { (label) }
      div.fold-body { (inner) }
    }
  }
}

/** a chapter of the Laozi: the received text and the translations open, the other sources (the silk copies,
 * Guodian) folded, like on the hexagram pages */
pub fn sources_and_translations(ctx: &mut Ctx, db: &DB, docs: &mut Document, msl: &MultiSourceLang, path: &str, work: Work) -> Markup
{
  let open = received(ctx, db, docs, msl, path, work);
  let tr = translations(ctx, db, docs, msl, path, work);
  let other = manuscripts(ctx, db, docs, msl, path, work);
  html!
  {
    @if let Some(o) = open { (o) }
    (tr)
    @if let Some(m) = other { (fold("manuscripts", ctx.t.fold_manuscripts, m)) }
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

/** The brackets that end a translated name, "O Que Bate à Porta (encontrar…)", go in a span of their own: css .name-tr
 * .aside puts them on a line apart, smaller (Vão and Cauê, 2026-12-31). Only here: titles and links keep one line. */
fn name_aside(name: Markup) -> Markup
{
  const OPEN: &str = "<div class=\"tr-t\">";
  let s = name.into_string();
  let mut parts = s.split(OPEN);
  let mut out = parts.next().unwrap_or_default().to_owned();
  for part in parts
  {
    out.push_str(OPEN);
    let end = part.find("</div>").unwrap_or(part.len());
    let (text, rest) = part.split_at(end);
    match text.rfind(" (").filter(|_| text.ends_with(')'))
    {
      Some(i) if i > 0 =>
        out.push_str(&format!("{} <span class=\"aside\">{}</span>", &text[..i], &text[i + 1..])),
      _ => out.push_str(text),
    }
    out.push_str(rest);
  }
  maud::PreEscaped(out)
}

/**
 * A hexagram or line page. Open: the figure, the name, the received text, our translations and the summary of our
 * interpretation (the page X~, under its own heading: a reading, kept apart from the facts). Folded, each behind a
 * small arrow: the manuscripts side by side (with the sequence numbers) and, in the same group, the variants recorded
 * in the old texts; then the rest of the interpretation (X~). Last, the link to the context page X+. The Ten Wings are not shown (Cauê, 2026-12-14).
 *
 * `drawn`: the figure is drawn line by line above (nav::line_figure), so the glyph is kept only for screen readers.
 * `base`: the page in the DB (its path finds the context page HexNN+ and the interpretation page HexNN~).
 */
pub fn body(ctx: &mut Ctx, db: &DB, page: &HexPage, base: &crate::model::BasePage, drawn: bool) -> Markup
{
  let mut docs = Document::new();
  let docs = &mut docs;
  let z = Work::Zhouyi;

  // open
  let name_tr = page.name.as_ref().map(|n| translations(ctx, db, docs, n, "name", z));
  let name_zh = page.name.as_ref().map(|n| mkdwn_inline(ctx, db, docs, n.sources.get_main(), "name.sources"));
  let text = received(ctx, db, docs, &page.zhouyi, "zhouyi", z);
  let text_tr = translations(ctx, db, docs, &page.zhouyi, "zhouyi", z);
  let interp = crate::view::plus::interpretation(ctx, db, base);
  let links = crate::view::plus::hex_links(ctx, db, base);

  // folded
  let name_ms = page.name.as_ref().and_then(|n| manuscripts(ctx, db, docs, n, "name", z));
  let text_ms = manuscripts(ctx, db, docs, &page.zhouyi, "zhouyi", z);
  let vars = variants(ctx, db, docs, page);

  html!
  {
    @if let Some(seq) = &page.seq
    {
      @if drawn { h1.vh { (seq.utf) } } @else { h1.hexagram { (seq.utf) } }
    } @else {
      // the navigation bar and the figure already say which line this is
      h1.vh { (page.base.title.get(ctx.t.lang).unwrap_or_default()) }
    }
    @if page.name.is_some()
    {
      // the name is a live character like the others (its page, its tooltip, every other 困 marked on hover);
      // our translation of it right under it, as its caption (css .name-tr)
      @if let Some(n) = &name_zh { h1.chinese { (n) } }
      @if let Some(tr) = name_tr { div.name-tr.ours { (name_aside(tr)) } }
      h2.vh { ("Zhou Yi") }
    }
    @if let Some(t) = text { (t) }
    (text_tr)

    // the interpretation: the heading and the summary, open (the voices come after the manuscripts)
    (interp.open)

    // the variants recorded in the old texts are inside "Manuscritos", after the texts, under a quiet label
    // (Cauê, 2026-12-15: no reason to keep them apart)
    @if page.seq.is_some() || name_ms.is_some() || text_ms.is_some() || vars.is_some()
    {
      (fold("manuscripts", ctx.t.fold_manuscripts, html! {
        @if let Some(seq) = &page.seq
        {
          dl.seq {
            // the King Wen number is in the navigation bar
            dt { cite data-tooltip=(ctx.t.seq_fuxi) { "fu xi" } }
            dd { (format!("#{}",seq.fuxi)) }
            dt { cite data-tooltip=(ctx.t.seq_mw) { "mw" } }
            dd { (format!("#{}",seq.mawangdui)) }
            @if let Some(gc) = seq.gc
            {
              dt { cite data-tooltip=(ctx.t.seq_gc) { "gc" } }
              dd { (format!("#{}",gc)) }
            }
          }
        }
        // on a hexagram page, the name and the judgement apart
        @let both = name_ms.is_some() && text_ms.is_some();
        @if let Some(m) = name_ms { @if both { h3 { (ctx.t.name) } } (m) }
        @if let Some(m) = text_ms { @if both { h3 { ("Zhou Yi") } } (m) }
        @if let Some(v) = vars { h3 { (ctx.t.variants) } (v) }
      }))
    }
    // the rest of the interpretation, after the facts (Cauê, 2026-12-14)
    @if let Some(v) = interp.voices { (v) }
    // the Ten Wings are not shown here any more (Cauê, 2026-12-14: Confucius's "you must" confuses more than it
    // helps; it is not what the Zhou Yi shows). They stay in the files (tuanzhuan, xiangzhuan, wenyan).

    // the context page HexNN+ / HexNNLk+ (the words in their time, the echoes in other texts), when there is one:
    // last, a link to another page, apart from the arrows that open in place
    (links)
  }
}

/** the variant readings recorded in the old texts and the collations (None when there is none) */
fn variants(ctx: &mut Ctx, db: &DB, docs: &mut Document, page: &HexPage) -> Option<Markup>
{
  if page.variants.is_empty() { return None; }
  Some(html!
  {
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
              @if let Some(e) = &x.e { " " span lang="zh-Hant" translate="no" data-tooltip=[x.et.as_deref()] { (mkdwn_inline(ctx, db, docs, e, &format!("variants.{}.e", i))) } }
              // when: the quotation's own date, or the source's
              @if let Some(d) = &x.d { " " span.vdate { (d) } }
              @else if let Some(d) = x.s.date(ctx.t.lang) { " " span.vdate.short { (d) } }
            }
          }
          dd {
            span lang="zh-Hant" translate="no" { (mkdwn_inline(ctx, db, docs, &format!("{} → {}", r, v), &format!("variants.{}.v", gi))) }
            @let refs: Vec<&String> = { let mut rs: Vec<&String> = Vec::new(); for (_, x) in items.iter() { if let Some(p) = x.note(ctx.t.lang) { if !rs.contains(&p) { rs.push(p); } } } rs };
            @if !refs.is_empty()
            {
              // the references are shown on hover / tap only, to keep the list minimal
              " "
              span.ref-mark.has-tip tabindex="0" aria-label=(ctx.t.variants_ref) {
                "※"
                span.tip-body {
                  @for (k, p) in refs.iter().enumerate() { @if k > 0 { br; } (mkdwn_inline(ctx, db, docs, p, &format!("variants.{}.p{}", gi, k))) }
                }
              }
            }
          }
          }
        }
      }
    }
  })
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

#[cfg(test)]
mod tests
{
  use super::*;

  fn aside(s: &str) -> String { name_aside(maud::PreEscaped(format!("<div class=\"tr-t\">{s}</div>x"))).into_string() }

  #[test]
  fn the_final_brackets_of_a_name_are_set_apart()
  {
    assert_eq!(aside("A Muda (pequena)"), "<div class=\"tr-t\">A Muda <span class=\"aside\">(pequena)</span></div>x");
    assert_eq!(aside("Encobrimento"), "<div class=\"tr-t\">Encobrimento</div>x");
    assert_eq!(aside("A (b) c"), "<div class=\"tr-t\">A (b) c</div>x");
  }
}
