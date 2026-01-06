use fontcull::subset_font_to_woff2;
use gray_matter::Matter;
use gray_matter::engine::YAML;
use iching::ctx::Ctx;
use iching::db::DB;
use iching::input::markdown::Transformer;
use iching::model::iching::hex::HexPage;
use iching::model::{BasePage, Language};
use iching::utils::relative_adress_of_page;
use iching::view::main::layout;
use itertools::Itertools;
use maud::PreEscaped;
use notify::RecursiveMode;
use std::collections::HashSet;
use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use std::*;
use notify::Watcher;

fn build_db() -> anyhow::Result<DB>
{
  let mut db = DB::new();
  let matter = Matter::<YAML>::new();
  for entry in walkdir::WalkDir::new("../content").into_iter().filter_map(|e| e.ok())
  {
    if entry.path().extension().map_or(false, |ext| ext == "md")
    {
      println!("building db for path {:?}", entry.path());
      let raw = fs::read_to_string(entry.path())?;
      let parsed = matter.parse(&raw);
      let json: serde_json::Value = parsed.data.unwrap().into();

      // Type-safe metadata
      let meta: BasePage = serde_path_to_error::deserialize(json)?;
      let mut path = entry.into_path().strip_prefix("../content").unwrap().to_path_buf();
      path.set_extension("");
      db.add_page(&mut path, meta);
    }
  }

  db.on_populated_pages();
  Ok(db)
}

fn build_font(source: PathBuf, chars: &HashSet<char>) -> anyhow::Result<()>
{
  println!("building font {:?}", &source);
  let font_data = fs::read(&source)?;
  // let face = Face::from_file(&source, 0).unwrap();
  // let subset = Subset::new();
  // subset.add_chars(&chars.iter().map(|chr| *chr as u32).collect::<Vec<_>>());
  // subset.clear_drop_table();
  // subset.adjust_layout();
  // let new_font = subset.run_subset(&face).face_data();
  // let ttf_binary = new_font.get_data();
  // let woff2_binary = compress(ttf_binary, String::from(""), 1, true)
  //   .expect("Failed to compress subset");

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
  let mut all_chars = HashSet::new();
  let mut first_next = true;
  let mut all_ttfs = HashSet::new();
  for &lang in Language::ALL
  {
    let is_first = first_next;
    first_next = false;
    let ctx = Ctx::new(lang);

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
          path.set_extension(format!("{}.md", lang.as_str()));
          if !fs::exists(&path)?
          {
            path = entry.path().to_path_buf();
          }

          let raw = fs::read_to_string(path)?;
          let parsed = matter.parse(&raw);
          let json: serde_json::Value = parsed.data.unwrap().into();

          let body = if entry.path().iter().contains(&OsStr::new(&"hex"))
          {
            let meta: HexPage = serde_path_to_error::deserialize(json)?;

            continue;
          } else {
            // Type-safe metadata
            let transformer = Transformer::new(db, lang, &raw, entry.path().to_str().unwrap().to_owned(), parsed.orig.len() - parsed.content.len());
            let html_body = transformer.transform_markdown(&mut all_chars, &parsed.content);
            PreEscaped(html_body)
          };

          // Render template
          let final_html = layout(title, body, &ctx);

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
  }
  println!("Done!");

  for font in all_ttfs
  {
    build_font(font, &all_chars)?;
  }
  Ok(())
}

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
    // Debounce simple: just trigger build on any event
    if let Err(e) = build_site(&db)
    {
      println!("Build failed: {}", e);
    }
  }

  Ok(())
}