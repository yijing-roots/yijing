//! The site generator. `cargo run` builds the site into `../dist` and rebuilds it when `../content` changes;
//! `cargo run -- --check` builds once, prints a summary of the problems and fails when there are errors.

use yijing::build::{self, check, fonts::FontWorker};
use yijing::{config, report};
use notify::{RecursiveMode, Watcher};
use std::path::PathBuf;
use std::time::Duration;

const USAGE: &str = "usage: cargo run [-- OPTIONS]

  (no option)    build the site, then watch ../content and rebuild on changes
  --check        build once, print a summary of the problems, exit 1 if there are errors
  --no-fonts     do not subset the web fonts (faster; the fonts in dist/ are left as they are)
  --verbose      print every file read and written
  --content DIR  read the content from DIR (default ../content)
  --dist DIR     write the site to DIR (default ../dist)
  --research DIR the research folder (default: research/ beside the content folder): the data of the
                 character pages' blocks (research/chardata) and the texts they count (research/texts)
  --expand DIR   write the character pages with their markers (@FORMS@, @ZHOUYI@…) filled into DIR,
                 as the generator reads them, and exit
  --base PATH    the path the site is served under, put in front of every url from the root
                 (default none: the site is the root of its host; `--base /yijing` for
                 https://yijing-roots.github.io/yijing/). dist/ itself is laid out the same
  --wip FILE     a JSON file of the content files changed by open PRs ({path: [{number, title, url}]},
                 paths relative to the content folder, e.g. yijing/hex/Hex07.md): each of those pages
                 says 'In progress: PR #N — title' near its top (the file is read again at every build)";

struct Options { check: bool, fonts: bool, expand: Option<PathBuf> }

fn parse_args() -> Options
{
  let mut o = Options { check: false, fonts: true, expand: None };
  let mut args = std::env::args().skip(1);
  while let Some(a) = args.next()
  {
    match a.as_str() {
      "--check" | "--once" => o.check = true,
      "--watch" => o.check = false,
      "--no-fonts" => o.fonts = false,
      "--verbose" | "-v" => config::set_verbose(true),
      "--content" => config::set_content(PathBuf::from(args.next().expect("--content needs a folder"))),
      "--dist" => config::set_dist(PathBuf::from(args.next().expect("--dist needs a folder"))),
      "--research" => config::set_research(PathBuf::from(args.next().expect("--research needs a folder"))),
      "--expand" => o.expand = Some(PathBuf::from(args.next().expect("--expand needs a folder"))),
      "--wip" => config::set_wip(PathBuf::from(args.next().expect("--wip needs a JSON file"))),
      "--base" => config::set_base(&args.next().expect("--base needs a path, e.g. /yijing")),
      "-h" | "--help" => { println!("{}", USAGE); std::process::exit(0); }
      _ => { eprintln!("unknown option {}\n{}", a, USAGE); std::process::exit(2); }
    }
  }
  o
}

/** one build: the pages, then (in the background) the fonts; returns whether it got to the end */
fn build_once(opts: &Options, fonts: &FontWorker) -> bool
{
  report::clear();
  let result = build::build_db().and_then(|db| build::build_site(&db));
  match result {
    Ok(built) => {
      check::missing_images(&built);
      build::remove_stale(&built);
      if opts.fonts { fonts.request(&built.ttfs, &built.chars); }
      true
    }
    Err(e) => { report::error(format!("build stopped: {:#}", e)); false }
  }
}

fn main()
{
  let opts = parse_args();
  if let Some(dir) = &opts.expand
  {
    match build::expand_pages(dir) {
      Ok(n) => println!("{} page(s) written to {}", n, dir.display()),
      Err(e) => report::error(format!("--expand: {:#}", e)),
    }
    std::process::exit(if report::print_summary() > 0 { 1 } else { 0 });
  }
  let fonts = FontWorker::start();

  if opts.check
  {
    build_once(&opts, &fonts);
    // the font errors count too
    fonts.finish();
    let errors = report::print_summary();
    std::process::exit(if errors > 0 { 1 } else { 0 });
  }

  build_once(&opts, &fonts);
  report::print_summary();

  let (tx, rx) = std::sync::mpsc::channel();
  let mut watcher = match notify::recommended_watcher(move |res| {
    match res {
      Ok(_) => { let _ = tx.send(()); }
      Err(e) => eprintln!("Watch error: {:?}", e),
    }
  }) {
    Ok(w) => w,
    Err(e) => { eprintln!("Error: cannot watch for changes: {}", e); std::process::exit(1); }
  };
  if let Err(e) = watcher.watch(config::content(), RecursiveMode::Recursive)
  {
    eprintln!("Error: cannot watch {:?}: {}", config::content(), e);
    std::process::exit(1);
  }

  println!("Watching for changes in {}...", config::content().display());
  while rx.recv().is_ok()
  {
    // an editor saves in several steps: wait for the changes to settle, then build once
    while rx.recv_timeout(Duration::from_millis(200)).is_ok() {}
    build_once(&opts, &fonts);
    report::print_summary();
  }
}
