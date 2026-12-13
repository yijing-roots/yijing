//! Where the content is read from and where the site is written (set once, from the command line).

use std::path::{Path, PathBuf};
use std::sync::OnceLock;
use std::sync::atomic::{AtomicBool, Ordering};

static CONTENT: OnceLock<PathBuf> = OnceLock::new();
static DIST: OnceLock<PathBuf> = OnceLock::new();
static BASE: OnceLock<String> = OnceLock::new();
static RESEARCH: OnceLock<PathBuf> = OnceLock::new();
static WIP: OnceLock<PathBuf> = OnceLock::new();
static VERBOSE: AtomicBool = AtomicBool::new(false);

/** the content folder (default `../content`, relative to `generator/`) */
pub fn content() -> &'static Path { CONTENT.get_or_init(|| PathBuf::from("../content")) }
/** the research folder, beside the content (default `../research`): research/chardata, research/texts */
pub fn research() -> &'static Path
{
  RESEARCH.get_or_init(|| content().parent().map(|p| p.join("research")).unwrap_or_else(|| PathBuf::from("../research")))
}
pub fn set_research(p: PathBuf) { let _ = RESEARCH.set(p); }
/** the JSON file of the pages changed by the open `live` PRs (`--wip FILE`, see view::wip); none by default */
pub fn wip() -> Option<&'static Path> { WIP.get().map(|p| p.as_path()) }
pub fn set_wip(p: PathBuf) { let _ = WIP.set(p); }
/** the output folder (default `../dist`) */
pub fn dist() -> &'static Path { DIST.get_or_init(|| PathBuf::from("../dist")) }

/** the path the site is served under: "" when it is the root of its host (the default), `/yijing` for
 * https://yijing-roots.github.io/yijing/; every root-absolute url the site writes starts with it */
pub fn base() -> &'static str { BASE.get_or_init(String::new) }
/** sets the base path; `yijing`, `/yijing` and `/yijing/` are the same, `/` and `` mean none */
pub fn set_base(b: &str) { let _ = BASE.set(normalize_base(b)); }

pub fn normalize_base(b: &str) -> String
{
  let b = b.trim().trim_matches('/');
  if b.is_empty() { String::new() } else { format!("/{}", b) }
}

pub fn set_content(p: PathBuf) { let _ = CONTENT.set(p); }
pub fn set_dist(p: PathBuf) { let _ = DIST.set(p); }

/** print a line for every file read and written */
pub fn verbose() -> bool { VERBOSE.load(Ordering::Relaxed) }
pub fn set_verbose(v: bool) { VERBOSE.store(v, Ordering::Relaxed) }
