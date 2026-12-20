//! Generated pages: the home page and the lists of pages of a folder.

use maud::{Markup, html};

use crate::{ctx::Ctx, db::DB, model::BasePage, utils::absolute_adress_of_page, view::plus};

/** (folder, title, description) of the sections listed on the home page, after hexagrams and symbols */
pub fn sections(ctx: &Ctx) -> Vec<(&'static str, &'static str, &'static str)>
{
  vec![
    ("studies", ctx.t.sec_studies, ctx.t.sec_studies_desc),
    ("tradition", ctx.t.sec_tradition, ctx.t.sec_tradition_desc),
    ("history", ctx.t.sec_history, ctx.t.sec_history_desc),
    ("sources", ctx.t.sec_sources, ctx.t.sec_sources_desc),
  ]
}

/** the pages of a folder that exist in the current language (not the companion pages X+ and X~: X links to them) */
pub fn folder_pages<'a>(ctx: &Ctx, db: &'a DB, folder: &str) -> Vec<(&'a BasePage, String)>
{
  let mut v: Vec<(&BasePage, String)> = db.pages_in(&[folder]).into_iter()
    .filter(|p| !p.is_empty && p.path.last().map_or(true, |l| l != "index" && !plus::is_companion(l)))
    .filter_map(|p| p.title.get(ctx.t.lang).map(|t| (p, t.to_owned())))
    .collect();
  v.sort_by(|a, b| a.1.to_lowercase().cmp(&b.1.to_lowercase()));
  v
}

pub fn folder_index(ctx: &mut Ctx, db: &DB, title: &str, folder: &str) -> Markup
{
  let pages = folder_pages(ctx, db, folder);
  for (_, t) in &pages { for c in t.chars() { ctx.all_chars.insert(c); } }
  html!
  {
    h1.page-title { (title) }
    ul.page-list {
      @for (p, t) in &pages { li { a href=(absolute_adress_of_page(p, ctx.t.lang)) { (t) } } }
    }
  }
}

/** where the project lives (text and code), for the "Contribute" entry */
const REPOSITORY: &str = "https://github.com/yijing-roots/yijing";

pub fn home(ctx: &mut Ctx, db: &DB, n_hex: usize) -> Markup
{
  let lang = ctx.t.lang.as_str();
  // the chapters of the Laozi (the pages of content/daodejing other than the central one)
  let n_laozi = db.pages_in(&["daodejing"]).into_iter()
    .filter(|p| p.path.last().map_or(false, |l| l.starts_with("Daodejing ")) && p.redirect.is_none()).count();
  let secs: Vec<_> = sections(ctx).into_iter()
    .map(|(f, t, d)| (f, t, d, folder_pages(ctx, db, f).len()))
    .filter(|s| s.3 > 0)
    .collect();
  html!
  {
    h1.page-title.home-title { (ctx.t.home_title) }
    div.home-intro {
      @for p in ctx.t.home_intro { p { (p) } }
    }
    // the list speaks for itself: its heading only for screen readers
    h2.home-explore.vh { (ctx.t.home_explore) }
    ul.entries {
      li { a href=(format!("/{}/yijing/hex/index.html", lang)) { span.entry-title { (ctx.t.hex_index_title) } span.entry-desc { (ctx.t.hex_index_desc) } } span.count { (n_hex) } }
      // the Daodejing, a section of its own (2026-12-14): its central page lists the chapters
      @if n_laozi > 0
      {
        li { a href=(format!("/{}/daodejing/Daodejing.html", lang)) { span.entry-title { (ctx.t.sec_daodejing) } span.entry-desc { (ctx.t.sec_daodejing_desc) } } span.count { (n_laozi) } }
      }
      li { a href=(format!("/{}/symbols/index.html", lang)) { span.entry-title { (ctx.t.nav_symbols) } span.entry-desc { (ctx.t.symbols_desc) } } }
      @for (f, t, d, n) in &secs
      {
        li { a href=(format!("/{}/{}/index.html", lang, f)) { span.entry-title { (t) } span.entry-desc { (d) } } span.count { (n) } }
      }
      li { a href=(format!("/{}/About.html", lang)) { span.entry-title { (crate::view::main::about_title(ctx.t.lang)) } span.entry-desc { (if ctx.t.lang == crate::model::Language::PtBr { "o espírito do trabalho, e a quem agradecemos" } else { "the spirit of the work, and whom we thank" }) } } }
      li { a href=(REPOSITORY) rel="external" { span.entry-title { (ctx.t.contribute_title) " ↗" } span.entry-desc { (ctx.t.contribute_desc) } } }
    }
  }
}
