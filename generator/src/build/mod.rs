//! Building the site: read every page into the DB, then write the html of every page in every language,
//! the generated pages (home, indexes) and a copy of the other files. The fonts are subset elsewhere
//! (`fonts`), from the characters collected here, so that the html is ready first.

pub mod fonts;
pub mod files;
mod writer;
pub mod check;

use std::collections::HashSet;
use std::ffi::OsStr;
use std::fs;
use std::path::{Path, PathBuf};

use gray_matter::Matter;
use gray_matter::engine::YAML;
use maud::PreEscaped;

use crate::charblocks;
use crate::config;
use crate::ctx::Ctx;
use crate::db::DB;
use crate::input::markdown::{Document, Transformer};
use crate::model::yijing::hex::HexPage;
use crate::model::laozi::LaoziPage;
use crate::model::{BasePage, ChinesePage, Language};
use crate::utils::relative_adress_of_page;
use crate::view::chinese;
use crate::view::yijing::{hex, nav};
use crate::view::{blank, cast, guide, index, plus};
use crate::view::main::layout;
use crate::{error, info, warn};

/** the path of a content file, for messages: `content/chinese/X.md` */
pub fn shown(path: &Path) -> String
{
  path.strip_prefix(config::content()).map(|p| format!("content/{}", p.display())).unwrap_or_else(|_| path.display().to_string())
}

/** reads a front matter into T; a problem is reported with the file and the field */
fn front_matter<T: serde::de::DeserializeOwned>(path: &Path, json: serde_json::Value) -> Option<T>
{
  if json.is_null()
  {
    // gray_matter gives no data when the YAML cannot be parsed
    error!("{}: the front matter is empty or is not valid YAML", shown(path));
    return None;
  }
  match serde_path_to_error::deserialize(json) {
    Ok(m) => Some(m),
    Err(e) => { error!("{}: front matter, field `{}`: {}", shown(path), e.path(), e.inner()); None }
  }
}

fn is_markdown(path: &Path) -> bool
{
  path.extension().map_or(false, |ext| ext == "md")
}

/** reads the front matter of every page (a page with a broken front matter is reported and left out) */
pub fn build_db() -> anyhow::Result<DB>
{
  plus::clear_text_cache();
  files::clear();
  let mut db = DB::new();
  // the characters our Chinese font lacks are drawn with their images (see DB::glyph_image)
  let font = config::content().join("assets/LXGWWenKaiMonoTC-Regular.ttf");
  if let Err(e) = db.load_font_chars(&font)
  {
    error!("{}: could not read the font's characters: {}", shown(&font), e);
  }
  let matter = Matter::<YAML>::new();
  for entry in walkdir::WalkDir::new(config::content()).into_iter().filter_map(|e| e.ok())
  {
    if !is_markdown(entry.path()) { continue; }
    info!("reading {}", shown(entry.path()));
    let raw = fs::read_to_string(entry.path())?;
    files::insert(entry.path(), &raw);
    let parsed = matter.parse(&raw);
    let Some(data) = parsed.data else {
      warn!("{}: no front matter: the page is left out, and links to it show as plain text", shown(entry.path()));
      continue;
    };
    let json: serde_json::Value = data.into();
    let Some(meta) = front_matter::<BasePage>(entry.path(), json) else { continue };
    let mut path = entry.path().strip_prefix(config::content())?.to_path_buf();
    path.set_extension("");
    // the hexagram and line pages (yijing/hex) are written from their front matter: never empty, so that
    // [[Hex07L3]] is a link (found 2026-12-12: links to the line pages showed only the title)
    let is_empty = parsed.content.trim().is_empty() && !path.starts_with("yijing/hex");
    db.add_page(&mut path, meta, is_empty);
  }

  files::set_full();
  db.on_populated_pages();
  for (path, problem) in db.check_redirects() { error!("content/{}.md: {}", path, problem); }
  Ok(db)
}

/** what a build produced, for the checks and the fonts */
pub struct Built
{
  /** every character used in the pages (to subset the fonts) */
  pub chars: HashSet<char>,
  /** the fonts to subset */
  pub ttfs: Vec<PathBuf>,
  /** the html files written, with the content file each comes from */
  pub pages: Vec<(PathBuf, PathBuf)>,
  /** every file of dist/ that this build wrote or copied, or that the font thread writes (the rest is stale) */
  pub files: HashSet<PathBuf>,
  /** the `src="…"` urls of each html file written (check::missing_images) */
  pub srcs: std::collections::HashMap<PathBuf, Vec<String>>,
}

/** one page in one language: its html body and its css class, or None when it cannot be built */
fn page_body(ctx: &mut Ctx, db: &DB, blocks: &charblocks::Data, hexes: &[nav::HexInfo], matter: &Matter<YAML>, entry: &Path, page: &BasePage, title: &str, lang: Language) -> anyhow::Result<Option<(PreEscaped<String>, &'static str)>>
{
  // the translation of the page, if there is one
  let mut path = entry.to_path_buf();
  path.set_extension(format!("{}.md", lang.as_str()));
  if !files::exists(&path) { path = entry.to_path_buf(); }
  let raw = read_page(blocks, entry, &path, lang)?;
  let parsed = matter.parse(&raw);
  ctx.file = shown(&path);
  let json = || -> serde_json::Value { parsed.data.clone().map(|d| d.into()).unwrap_or_default() };
  let offset = parsed.orig.len() - parsed.content.len();

  if entry.iter().any(|v| v == OsStr::new("hex"))
  {
    let Some(meta) = front_matter::<HexPage>(&path, json()) else { return Ok(None) };
    let stem = entry.file_name().and_then(|f| f.to_str()).unwrap_or("").split('.').next().unwrap_or("").to_owned();
    let nav = nav::hex_nav(ctx, hexes, &stem);
    let fig = nav::line_figure(ctx, hexes, &stem);
    let drawn = !fig.0.is_empty();
    let body = hex::body(ctx, db, &meta, page, drawn);
    // a hexagram page: the navigation and the figure fill the first screen, alone (Cauê, 2026-12-14; css .first-screen)
    if meta.seq.is_some() { return Ok(Some((maud::html! { div.first-screen { (nav) (fig) } (body) }, "hex"))); }
    return Ok(Some((maud::html! { (nav) (fig) (body) }, "hex")));
  }

  let mut transformer = Transformer::new(db, lang, &raw, shown(&path), offset);
  let html_body = transformer.transform_markdown(&mut Document::new(), &mut ctx.all_chars, &parsed.content);

  // a chapter of the Laozi (content/daodejing/Daodejing NN.md): the text of each source, like a hexagram page
  // (the texts are in the stub NN.md: a NN.pt-br.md with its own words and title takes them from there)
  let laozi_json = || -> anyhow::Result<serde_json::Value> {
    if json().get("text").is_some() || path == entry { return Ok(json()); }
    Ok(matter.parse(&files::read(entry)?).data.map(|d| d.into()).unwrap_or_default())
  };
  if is_laozi_chapter(entry) && laozi_json()?.get("text").is_some()
  {
    let Some(meta) = front_matter::<LaoziPage>(entry, laozi_json()?) else { return Ok(None) };
    let body = crate::view::laozi::body(ctx, db, &meta, title, html_body);
    let more = plus::link(ctx, db, page, ctx.t.extended_link);
    return Ok(Some((maud::html! { (body) (more) }, "wiki laozi")));
  }

  if entry.parent().and_then(|v| v.file_name()) == Some(OsStr::new("chinese"))
  {
    let Some(mut meta) = front_matter::<ChinesePage>(&path, json()) else { return Ok(None) };
    meta.base = page.clone();
    let mut name = entry.to_path_buf();
    while name.extension().is_some() { name.set_extension(""); }
    let name = name.file_name().and_then(|n| n.to_str()).unwrap_or("").to_owned();
    let note = plus::untranslated(ctx, page);
    let body = chinese::body(ctx, db, &meta, &name, html_body, note);
    let more = plus::link(ctx, db, page, ctx.t.extended_link);
    return Ok(Some((maud::html! { (body) (more) }, "dict")));
  }

  // the page title, unless the page starts with its own (a `# heading` first in the body; a `#` heading further
  // down is a part of the page, and the title still leads); a companion page X+ / X~ starts with the way back to X
  // a page with no text in this language says so after its title, with a link to the language it has
  let back = plus::back(ctx, db, page).into_string();
  let note = plus::untranslated(ctx, page).into_string();
  let body = if html_body.trim_start().starts_with("<h1") { format!("{}{}{}", back, note, html_body) } else {
    format!("{}{}{}{}", back, maud::html! {
      @if let Some(img) = &page.inline_img { img.title-glyph src=(img) alt=""; }
      h1.page-title { (PreEscaped(db.text_with_glyphs(title, &mut ctx.all_chars))) }
    }.into_string(), note, html_body)
  };
  // the extended page X+, when there is one
  let body = format!("{}{}", body, plus::link(ctx, db, page, ctx.t.extended_link).into_string());
  // the articles in prose (studies, history, tradition): there the pinyin of the Chinese words is shown after them
  // (css `article.prose .py`; input/markdown/mapper.rs `run_pinyin`). Not in the context pages X+: full of Chinese
  // words side by side, the pinyin was noise (Cauê, 2026-12-31)
  let prose = matches!(page.path.first().map(String::as_str), Some("studies" | "history" | "tradition"));
  Ok(Some((PreEscaped(body), if prose { "wiki prose" } else { "wiki" })))
}

/** a page of content/daodejing (the chapters are the ones with a `text` in their front matter) */
fn is_laozi_chapter(entry: &Path) -> bool
{
  entry.strip_prefix(config::content()).map_or(false, |p| p.starts_with("daodejing"))
}

/** the name of a character page (content/chinese/C.md, C.pt-br.md…: C), None for any other page */
fn char_name(entry: &Path) -> Option<String>
{
  if entry.parent().and_then(|v| v.file_name()) != Some(OsStr::new("chinese")) { return None; }
  let name = entry.file_name()?.to_str()?.split('.').next()?.to_owned();
  Some(name)
}

/** the text of a page file, with the markers of a character page filled, and the shared parts at the end of a
 * context page or a chapter of the Daodejing (see `charblocks`) */
fn read_page(blocks: &charblocks::Data, entry: &Path, path: &Path, lang: Language) -> anyhow::Result<String>
{
  let raw = files::read(path)?;
  Ok(match char_name(entry) {
    Some(c) => blocks.expand(&raw, &c, lang, &shown(path)),
    None => {
      let name = entry.file_name().and_then(|f| f.to_str()).and_then(|f| f.split('.').next()).unwrap_or("");
      blocks.with_shared(&raw, name, lang)
    }
  })
}

/** writes the character pages with their markers filled into DIR (C.pt-br.md, C.en.md: what the generator
 * reads), to see or compare what the blocks give; only the pages that have markers */
pub fn expand_pages(dir: &Path) -> anyhow::Result<usize>
{
  let blocks = charblocks::Data::load(config::content(), config::research());
  fs::create_dir_all(dir)?;
  let mut n = 0;
  for entry in fs::read_dir(config::content().join("chinese"))?
  {
    let path = entry?.path();
    let Some(file) = path.file_name().and_then(|f| f.to_str()).map(|s| s.to_owned()) else { continue };
    let parts: Vec<&str> = file.split('.').collect();
    if parts.len() != 3 || parts[2] != "md" { continue; }
    let Some(lang) = Language::from_str(parts[1]) else { continue };
    let raw = fs::read_to_string(&path)?;
    if !raw.contains("\n@") { continue; }
    let stub = path.with_file_name(format!("{}.md", parts[0]));
    fs::write(dir.join(&file), read_page(&blocks, &stub, &path, lang)?)?;
    n += 1;
  }
  Ok(n)
}

/** a page as it is written: with the base path (`--base`) put in front of its root-absolute urls */
fn rebased(contents: &str) -> String { crate::utils::rebase_html(contents, config::base()) }

/** the files of dist/ being written (in the background, `writer`), and what is gathered from the pages as they are
 * written, so that they need not be read again: the characters outside ASCII (to subset the fonts; a bit per code
 * point, much faster than a HashSet for the millions of characters of the site) and the `src="…"` of each page
 * (for check::missing_images) */
struct Written
{
  writer: writer::Writer,
  bits: Vec<u64>,
  srcs: std::collections::HashMap<PathBuf, Vec<String>>,
}

impl Written
{
  fn new() -> Self { Written { writer: writer::Writer::start(), bits: vec![0; 0x110000 / 64], srcs: Default::default() } }
  /** writes a page of the site (its html ready, with the base path) */
  fn page(&mut self, dest: &Path, html: String)
  {
    for c in html.chars().filter(|c| !c.is_ascii()) { let c = c as usize; self.bits[c / 64] |= 1 << (c % 64); }
    self.srcs.insert(dest.to_path_buf(), check::srcs(&html));
    self.writer.write(dest, html);
  }
  fn chars(bits: &[u64]) -> impl Iterator<Item = char> + '_
  {
    bits.iter().enumerate().filter(|(_, w)| **w != 0)
      .flat_map(|(i, w)| (0..64).filter(move |b| w & (1 << b) != 0).filter_map(move |b| char::from_u32((i * 64 + b) as u32)))
  }
}

/** writes the redirect page of an old name (`redirect: NEW`) in this language, when NEW is a page that has it
 * (a missing NEW was reported by build_db); returns the file written. The html has the base path already. */
fn write_redirect(db: &DB, page: &BasePage, lang: Language, out: &mut Written) -> anyhow::Result<Option<PathBuf>>
{
  let Some(Ok(target)) = db.redirect_target(page) else { return Ok(None) };
  let Some(title) = target.title.get(lang) else { return Ok(None) };
  let dest = config::dist().join(relative_adress_of_page(page, lang));
  info!("redirect {} to {}", dest.display(), target.path.join("/"));
  let html = crate::view::redirect::html(&crate::utils::absolute_adress_of_page(target, lang), title, lang, config::base());
  out.page(&dest, html);
  Ok(Some(dest))
}

/** writes the whole site (without the fonts) */
pub fn build_site(db: &DB) -> anyhow::Result<Built>
{
  println!("Rebuilding site...");
  let dist = config::dist();
  fs::create_dir_all(dist)?;

  let matter = Matter::<YAML>::new();
  let mut ctx = Ctx::new(Language::PtBr);
  // the files written in the background, and what is gathered from the pages
  let mut out = Written::new();
  let mut built = Built { chars: HashSet::new(), ttfs: Vec::new(), pages: Vec::new(), files: HashSet::new(), srcs: Default::default() };
  let mut hexes = nav::load_hexagrams(&config::content().join("yijing/hex"))?;
  nav::resolve_names(&mut hexes, db);
  // what the markers of the character pages are filled with
  let blocks = charblocks::Data::load(config::content(), config::research());
  // the pages changed by the open `live` PRs (--wip): an unreadable file is an error, and no page is marked
  let wip = match config::wip() {
    Some(f) => crate::view::wip::Wip::load(f).unwrap_or_else(|e| { crate::report::error(format!("{:#}", e)); Default::default() }),
    None => Default::default(),
  };
  for (li, &lang) in Language::ALL.iter().enumerate()
  {
    ctx = ctx.with_lang(lang);

    for entry in walkdir::WalkDir::new(config::content()).into_iter().filter_map(|e| e.ok())
    {
      let path = entry.path();
      if is_markdown(path)
      {
        let Some(page) = db.query_path(path, lang) else { continue };
        if page.redirect.is_some()
        {
          // an old name: a page that sends to the new one, in every language the new page has
          if let Some(dest) = write_redirect(db, page, lang, &mut out)? { built.pages.push((dest, path.to_path_buf())); }
          continue;
        }
        if let Some(target) = plus::interpretation_of(db, page)
        {
          // an interpretation page X~: its text is shown in X, and X~.html sends the reader there
          if let Some(title) = target.title.get(lang)
          {
            let dest = dist.join(relative_adress_of_page(page, lang));
            let html = crate::view::redirect::interpretation(&crate::utils::absolute_adress_of_page(target, lang),
              plus::interpretation_anchor(lang), title, lang, config::base());
            out.page(&dest, html);
            built.pages.push((dest, path.to_path_buf()));
          }
          continue;
        }
        let Some(title) = page.title.get(lang) else { continue };
        info!("building {} ({})", shown(path), lang);
        if li == 0 { if let Some(problem) = plus::check_interpretation(db, page) { crate::warn!("{}: {}", shown(path), problem); } }
        // the title is shown too (h1, tooltips, lists): keep its characters in the stripped font
        ctx.all_chars.extend(title.chars());

        let Some((body, cls)) = page_body(&mut ctx, db, &blocks, &hexes, &matter, path, page, title, lang)? else { continue };
        // a page that an open `live` PR changes says so first
        let body = maud::html! { (wip.note(&ctx, page)) (body) };
        let alts: Vec<(Language, String)> = Language::ALL.iter().rev()
          .filter(|l| page.title.get(**l).is_some())
          .map(|l| (*l, crate::utils::absolute_adress_of_page(page, *l)))
          .collect();
        // in the blank-page mode: the title by the drawing; a hexagram's name without our translation (Hex04 - …)
        let drawing = page.drawing(lang).or_else(|| page.path.iter().any(|f| f == "hex").then(|| title.split_once(" - ").map(|(h, _)| h)).flatten());
        let html = layout(title, drawing, cls, body, &ctx, &alts);
        let dest = dist.join(relative_adress_of_page(page, lang));
        out.page(&dest, rebased(&html.into_string()));
        built.pages.push((dest, path.to_path_buf()));
      } else if li == 0 && entry.file_type().is_file() {
        // the other files are copied once; the fonts are subset later
        if path.extension().map_or(false, |ext| ext == "ttf")
        {
          built.ttfs.push(path.to_path_buf());
          built.files.insert(dist.join(path.strip_prefix(config::content())?).with_extension("woff2"));
          continue;
        }
        let dest = dist.join(path.strip_prefix(config::content())?);
        info!("copy {} to {:?}", shown(path), dest);
        out.writer.copy(path, &dest);
        built.files.insert(dest);
      }
    }

    // generated pages: home, the index of the hexagrams, the lists of the folders
    let alts_for = |sub: &str| -> Vec<(Language, String)> {
      Language::ALL.iter().rev().map(|l| (*l, format!("/{}/{}", l.as_str(), sub))).collect()
    };
    let mut write_page = |sub: &str, title: &str, cls: &str, body: maud::Markup, ctx: &Ctx| -> anyhow::Result<()> {
      let html = layout(title, None, cls, body, ctx, &alts_for(sub));
      let dest = dist.join(lang.as_str()).join(sub);
      out.page(&dest, rebased(&html.into_string()));
      built.pages.push((dest, PathBuf::from(format!("(generated) {}/{}", lang.as_str(), sub))));
      Ok(())
    };
    let body = index::home(&mut ctx, db, hexes.len());
    write_page("index.html", ctx.t.home_title, "home", body, &ctx)?;
    let body = nav::hex_index(&mut ctx, &hexes);
    write_page("yijing/hex/index.html", ctx.t.hex_index_title, "hexindex", body, &ctx)?;
    let body = cast::body(&mut ctx, &hexes);
    write_page("cast/index.html", cast::title(lang), "cast", body, &ctx)?;
    let body = guide::body(&mut ctx);
    write_page("guide.html", guide::title(lang), "wiki guide", body, &ctx)?;
    let body = blank::body(&mut ctx);
    write_page("settings.html", blank::title(lang), "wiki", body, &ctx)?;
    for (folder, title, _) in index::sections(&ctx)
    {
      let body = index::folder_index(&mut ctx, db, title, folder);
      write_page(&format!("{}/index.html", folder), title, "wiki", body, &ctx)?;
    }
  }

  // the site root: go to the reader's language
  // (the urls in their scripts are made with the base here; `rebased` adds it to the href/src)
  out.writer.write(&dist.join("index.html"), rebased(&ROOT_INDEX.replace("{base}", config::base())));
  out.writer.write(&dist.join("cast/index.html"), rebased(&cast::CAST_ROOT.replace("{base}", config::base())));
  built.files.extend([dist.join("index.html"), dist.join("cast/index.html")]);
  built.files.extend(built.pages.iter().map(|(dest, _)| dest.clone()));
  let Written { writer, bits, srcs } = out;
  // every file written before the checks look at dist/
  writer.finish()?;
  println!("Done!");
  built.chars = std::mem::take(&mut ctx.all_chars);
  // the characters collected above are only the Chinese ones: the CJK punctuation (。，：「」〈〉…), the
  // fullwidth forms and the rest would otherwise be drawn by another font (found 2026-12-12), so every
  // character of the written pages is kept too (the subset keeps only those the font has)
  built.chars.extend(Written::chars(&bits));
  built.srcs = srcs;
  Ok(built)
}

const ROOT_INDEX: &str = r#"<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Yi Jing</title>
<script>location.replace((navigator.languages || [navigator.language || ""]).some(l => /^pt/i.test(l)) ? "{base}/pt-br/index.html" : "{base}/en/index.html");</script>
<link rel="stylesheet" href="/assets/main.css"></head><body><main><p><a href="/pt-br/index.html">Português</a> · <a href="/en/index.html">English</a></p></main></body></html>"#;

/** removes from dist/ the files this build did not write (pages deleted or renamed in the content, old copies),
 * and then the folders left empty; prints each one. Only the files under dist/ are looked at (links are not
 * followed), the hidden ones (`.nojekyll`…) and `CNAME` are kept, and nothing is done when the content folder
 * is inside dist/ or dist/ looks like a repository. Returns the files removed. */
pub fn remove_stale(built: &Built) -> Vec<PathBuf> { remove_stale_in(config::dist(), config::content(), &built.files) }

fn remove_stale_in(dist: &Path, content: &Path, files: &HashSet<PathBuf>) -> Vec<PathBuf>
{
  let (Ok(d), Ok(c)) = (dist.canonicalize(), content.canonicalize()) else { return Vec::new() };
  if c.starts_with(&d) || d.join(".git").exists() || files.is_empty()
  {
    warn!("{}: not cleaned (it holds the content or a repository)", dist.display());
    return Vec::new();
  }
  let keep = |e: &walkdir::DirEntry| {
    let name = e.file_name().to_string_lossy();
    e.depth() > 0 && (name.starts_with('.') || (e.depth() == 1 && name == "CNAME"))
  };
  let mut removed = Vec::new();
  let mut dirs = Vec::new();
  for entry in walkdir::WalkDir::new(dist).follow_links(false).into_iter().filter_entry(|e| !keep(e)).filter_map(|e| e.ok())
  {
    let path = entry.path();
    if !path.starts_with(dist) { continue; }
    if entry.file_type().is_dir() { if entry.depth() > 0 { dirs.push(path.to_path_buf()); } continue; }
    if files.contains(path) { continue; }
    match fs::remove_file(path) {
      Ok(()) => { println!("removed {} (not in this build)", path.display()); removed.push(path.to_path_buf()); }
      Err(e) => warn!("{}: could not remove: {}", path.display(), e),
    }
  }
  // the deepest first; a folder that still has files is not removed (remove_dir fails)
  for dir in dirs.iter().rev() { if fs::remove_dir(dir).is_ok() { println!("removed {}/ (empty)", dir.display()); } }
  removed
}

#[cfg(test)]
mod tests
{
  use std::collections::HashSet;
  use std::fs;
  use std::path::PathBuf;

  #[test]
  fn remove_stale()
  {
    let root = std::env::temp_dir().join(format!("yijing-stale-{}", std::process::id()));
    let _ = fs::remove_dir_all(&root);
    let (dist, content) = (root.join("dist"), root.join("content"));
    for f in ["pt-br/a.html", "pt-br/old/b.html", "assets/f.woff2", ".nojekyll", "CNAME", "pt-br/a b+.html"] {
      let p = dist.join(f); fs::create_dir_all(p.parent().unwrap()).unwrap(); fs::write(p, "x").unwrap();
    }
    fs::create_dir_all(&content).unwrap();
    let keep: HashSet<PathBuf> = ["pt-br/a.html", "assets/f.woff2"].iter().map(|f| dist.join(f)).collect();
    let mut removed = super::remove_stale_in(&dist, &content, &keep);
    removed.sort();
    assert_eq!(removed, vec![dist.join("pt-br/a b+.html"), dist.join("pt-br/old/b.html")]);
    assert!(!dist.join("pt-br/old").exists());
    for f in ["pt-br/a.html", "assets/f.woff2", ".nojekyll", "CNAME"] { assert!(dist.join(f).exists(), "{}", f); }
    // never when the content is inside the folder to clean
    assert!(super::remove_stale_in(&root, &content, &keep).is_empty());
    assert!(dist.join(".nojekyll").exists());
    fs::remove_dir_all(&root).unwrap();
  }
}
