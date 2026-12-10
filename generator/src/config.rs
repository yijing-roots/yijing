//! Where the content is read from and where the site is written (set once, from the command line).

use std::path::{Path, PathBuf};
use std::sync::OnceLock;
use std::sync::atomic::{AtomicBool, Ordering};

static CONTENT: OnceLock<PathBuf> = OnceLock::new();
static DIST: OnceLock<PathBuf> = OnceLock::new();
static VERBOSE: AtomicBool = AtomicBool::new(false);

/** the content folder (default `../content`, relative to `generator/`) */
pub fn content() -> &'static Path { CONTENT.get_or_init(|| PathBuf::from("../content")) }
/** the output folder (default `../dist`) */
pub fn dist() -> &'static Path { DIST.get_or_init(|| PathBuf::from("../dist")) }

pub fn set_content(p: PathBuf) { let _ = CONTENT.set(p); }
pub fn set_dist(p: PathBuf) { let _ = DIST.set(p); }

/** print a line for every file read and written */
pub fn verbose() -> bool { VERBOSE.load(Ordering::Relaxed) }
pub fn set_verbose(v: bool) { VERBOSE.store(v, Ordering::Relaxed) }
