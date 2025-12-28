use gray_matter::Matter;
use gray_matter::engine::YAML;
use iching::ctx::Ctx;
use iching::input::markdown::transform_markdown;
use iching::model::BasePage;
use iching::view::main::layout;
use notify::RecursiveMode;
use std::path::Path;
use std::*;
use notify::Watcher;


fn build_site() -> anyhow::Result<()> {
    println!("Rebuilding site...");
    let dist = Path::new("dist");
    if !dist.exists() { fs::create_dir(dist)?; }

    let matter = Matter::<YAML>::new();
    let ctx = Ctx::new(iching::model::Language::En);

    for entry in walkdir::WalkDir::new("content").into_iter().filter_map(|e| e.ok()) {
        if entry.path().extension().map_or(false, |ext| ext == "md") {
            let raw = fs::read_to_string(entry.path())?;
            let parsed = matter.parse(&raw);
            
            // Type-safe metadata
            let meta: BasePage = parsed.data.unwrap().deserialize()?;
            let html_body = transform_markdown(&parsed.content);
            
            // Render template
            let final_html = layout(meta.title.get(ctx.lang), html_body, &ctx);
            
            // Save to dist/
            let file_name = entry.path().file_stem().unwrap().to_str().unwrap();
            let dest_path = dist.join(format!("{}.html", file_name));
            fs::write(dest_path, final_html.into_string())?;
        }
    }
    println!("Done!");
    Ok(())
}

// --- 5. Background Watcher ---

fn main() -> anyhow::Result<()> {
    // Initial build
    build_site()?;

    // Setup Watcher
    let (tx, rx) = std::sync::mpsc::channel();
    let mut watcher = notify::recommended_watcher(move |res| {
        match res {
            Ok(_) => { tx.send(()).unwrap(); }
            Err(e) => println!("Watch error: {:?}", e),
        }
    })?;

    watcher.watch(Path::new("content"), RecursiveMode::Recursive)?;

    println!("👀 Watching for changes in /content...");
    for _ in rx {
        // Debounce simple: just trigger build on any event
        if let Err(e) = build_site() {
            println!("Build failed: {}", e);
        }
    }

    Ok(())
}