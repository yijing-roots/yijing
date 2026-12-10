use fontcull::subset_font_to_woff2;
use gray_matter::Matter;
use gray_matter::engine::YAML;
use iching::ctx::Ctx;
use iching::db::DB;
use iching::input::markdown::{Document, Transformer};
use iching::model::iching::hex::HexPage;
use iching::model::{BasePage, ChinesePage, Language};
use iching::utils::relative_adress_of_page;
use iching::view::chinese;
use iching::view::iching::{hex, nav};
use iching::view::index;
use iching::view::main::layout;
use maud::PreEscaped;
use notify::RecursiveMode;
use std::collections::HashSet;
use std::ffi::OsStr;
use std::path::Path;
use std::*;
use notify::Watcher;

fn build_db() -> anyhow::Result<DB>
{
  let mut db = DB::new();
  // the characters our Chinese font lacks are drawn with their images (see DB::glyph_image)
  if let Err(e) = db.load_font_chars(Path::new("../content/assets/LXGWWenKaiMonoTC-Regular.ttf"))
  {
    println!("Error: could not read the font's characters: {}", e);
  }
  let matter = Matter::<YAML>::new();
  for entry in walkdir::WalkDir::new("../content").into_iter().filter_map(|e| e.ok())
  {
    if entry.path().extension().map_or(false, |ext| ext == "md")
    {
      println!("building db for path {:?}: {:?}", entry.path(), entry.path().file_name());
      let raw = fs::read_to_string(entry.path())?;
      let parsed = matter.parse(&raw);
      if parsed.data.is_none()
      {
        continue;
      }

      let json: serde_json::Value = parsed.data.unwrap().into();

      // Type-safe metadata
      let meta: BasePage = serde_path_to_error::deserialize(json)?;
      let mut path = entry.into_path().strip_prefix("../content").unwrap().to_path_buf();
      path.set_extension("");
      let is_empty = parsed.content.trim().is_empty();
      db.add_page(&mut path, meta, is_empty);
    } else {
    }
  }

  db.on_populated_pages();
  Ok(db)
}

fn build_font(source: &Path, chars: &HashSet<char>) -> anyhow::Result<()>
{
  println!("building font {:?}", source);
  let font_data = fs::read(source)?;
  let woff2_binary = subset_font_to_woff2(&font_data, &chars)?;
  let path = source.strip_prefix("../content")?;
  let mut dest_path = Path::new("../dist").join(path);
  dest_path.set_extension("woff2");
  fs::create_dir_all(dest_path.with_file_name(""))?;
  fs::write(dest_path, &woff2_binary)?;

  Ok(())
}

fn build_site(db: &DB) -> anyhow::Result<()>
{
  println!("Rebuilding site...");
  let dist = Path::new("../dist");
  if !dist.exists() { fs::create_dir(dist)?; }

  let matter = Matter::<YAML>::new();
  let mut ctx = Ctx::new(Language::PtBr);
  let mut first_next = true;
  let mut all_ttfs = HashSet::new();
  let hexes = nav::load_hexagrams(Path::new("../content/iching/hex"))?;
  for &lang in Language::ALL
  {
    ctx = ctx.with_lang(lang);
    let is_first = first_next;
    first_next = false;

    for entry in walkdir::WalkDir::new("../content").into_iter().filter_map(|e| e.ok())
    {
      if entry.path().extension().map_or(false, |ext| ext.to_str().unwrap().ends_with("md"))
      {
        if let Some(page) = db.query_path(entry.path(), lang)
        {
        if let Some(title) = page.title.get(lang)
        {
          let mut path = entry.path().to_path_buf();
          println!("building path {:?} for lang {} title {}", path, lang, title);
          // the title is shown too (h1, tooltips, lists): keep its characters in the stripped font
          ctx.all_chars.extend(title.chars());
          path.set_extension(format!("{}.md", lang.as_str()));
          if !fs::exists(&path)?
          {
            path = entry.path().to_path_buf();
          }

          let raw = fs::read_to_string(path)?;
          let parsed = matter.parse(&raw);

          let (body, cls) = if entry.path().iter().find(|v| v == &OsStr::new(&"hex")).is_some() {
            let json: serde_json::Value = parsed.data.unwrap().into();
            let meta: HexPage = serde_path_to_error::deserialize(json)?;
            let stem = entry.file_name().to_str().unwrap_or("").split('.').next().unwrap_or("").to_owned();
            let nav = nav::hex_nav(&mut ctx, &hexes, &stem);
            let fig = nav::line_figure(&mut ctx, &hexes, &stem);
            let body = hex::body(&mut ctx, db, &meta);
            (maud::html! { (nav) (fig) (body) }, "hex")
          } else if entry.path().parent().map(|v| v.iter().last() == Some(&OsStr::new(&"chinese"))) == Some(true) {
            let json: serde_json::Value = parsed.data.unwrap().into();
            let mut meta: ChinesePage = serde_path_to_error::deserialize(json)?;
            meta.base = page.clone();

            let mut transformer = Transformer::new(db, lang, &raw, entry.path().to_str().unwrap().to_owned(), parsed.orig.len() - parsed.content.len());
            let html_body = transformer.transform_markdown(&mut Document::new(), &mut ctx.all_chars, &parsed.content);
            let mut name = entry.path().to_path_buf();
            while name.extension().is_some()
            {
              name.set_extension("");
            }

            (chinese::body(&mut ctx, db, &meta, name.file_name().unwrap().to_str().unwrap(), html_body), "dict")
          } else {
            // Type-safe metadata
            let mut transformer = Transformer::new(db, lang, &raw, entry.path().to_str().unwrap().to_owned(), parsed.orig.len() - parsed.content.len());
            let html_body = transformer.transform_markdown(&mut Document::new(), &mut ctx.all_chars, &parsed.content);
            // the page title, unless the page writes its own
            let body = if html_body.contains("<h1") { html_body } else {
              format!("{}{}", maud::html! {
                @if let Some(img) = &page.inline_img { img.title-glyph src=(img) alt=""; }
                h1.page-title { (PreEscaped(db.text_with_glyphs(title, &mut ctx.all_chars))) }
              }.into_string(), html_body)
            };
            (PreEscaped(body), "wiki")
          };

          // Render template
          let alts: Vec<(Language, String)> = Language::ALL.iter().rev()
            .filter(|l| page.title.get(**l).is_some())
            .map(|l| (*l, iching::utils::absolute_adress_of_page(page, *l)))
            .collect();
          let final_html = layout(title, cls, body, &ctx, &alts);

          // Save to dist/
          let file_name = relative_adress_of_page(page, lang);
          let dest_path = dist.join(file_name);
          fs::create_dir_all(dest_path.with_file_name(""))?;
          fs::write(dest_path, final_html.into_string())?;
        }
        }
      } else if is_first && entry.metadata()?.is_file() {
        if entry.path().extension().map_or(false, |ext| ext == "ttf")
        {
          all_ttfs.insert(entry.path().to_path_buf());
          continue;
        }

        let path = entry.path().strip_prefix("../content")?;
        let dest_path = dist.join(path);
        fs::create_dir_all(dest_path.with_file_name(""))?;
        println!("copy {:?} to {:?}", entry.path(), dest_path);
        fs::copy(entry.path(), dest_path)?;
      }
    }
    // generated pages: home, the index of the hexagrams, the lists of the folders
    let alts_for = |sub: &str| -> Vec<(Language, String)> {
      Language::ALL.iter().rev().map(|l| (*l, format!("/{}/{}", l.as_str(), sub))).collect()
    };
    let mut write_page = |sub: &str, title: &str, cls: &str, body: maud::Markup, ctx: &Ctx| -> anyhow::Result<()> {
      let html = layout(title, cls, body, ctx, &alts_for(sub));
      let dest = dist.join(lang.as_str()).join(sub);
      fs::create_dir_all(dest.with_file_name(""))?;
      fs::write(dest, html.into_string())?;
      Ok(())
    };
    let body = index::home(&mut ctx, db, hexes.len());
    write_page("index.html", ctx.t.home_title, "home", body, &ctx)?;
    let body = nav::hex_index(&mut ctx, &hexes);
    write_page("iching/hex/index.html", ctx.t.hex_index_title, "hexindex", body, &ctx)?;
    for (folder, title, _) in index::sections(&ctx)
    {
      let body = index::folder_index(&mut ctx, db, title, folder);
      write_page(&format!("{}/index.html", folder), title, "wiki", body, &ctx)?;
    }
  }

  // the site root: go to the reader's language
  fs::write(dist.join("index.html"), ROOT_INDEX)?;
  println!("Done!");

  for font in all_ttfs
  {
    build_font(&font, &ctx.all_chars)?;
  }
  Ok(())
}

const ROOT_INDEX: &str = r#"<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Yi Jing</title>
<script>location.replace((navigator.languages || [navigator.language || ""]).some(l => /^pt/i.test(l)) ? "/pt-br/index.html" : "/en/index.html");</script>
<link rel="stylesheet" href="/assets/main.css"></head><body><main><p><a href="/pt-br/index.html">Português</a> · <a href="/en/index.html">English</a></p></main></body></html>"#;

// --- 5. Background Watcher ---
fn main() -> anyhow::Result<()>
{
  // Setup Watcher
  let (tx, rx) = std::sync::mpsc::channel();
  let mut watcher = notify::recommended_watcher(move |res| {
    match res {
      Ok(_) => { tx.send(()).unwrap(); }
      Err(e) => println!("Watch error: {:?}", e),
    }
  })?;

  let db = build_db()?;
  // Initial build
  build_site(&db)?;

  watcher.watch(Path::new("../content"), RecursiveMode::Recursive)?;

  println!("Watching for changes in /content...");
  for _ in rx
  {
    let db_build = build_db();
    if let Ok(db) = db_build
    {
      if let Err(e) = build_site(&db)
      {
        println!("Build failed: {}", e);
      }
    }
    else
    {
      println!("db build failed: {}", db_build.err().unwrap());
    }
    // Debounce simple: just trigger build on any event
  }

  Ok(())
}