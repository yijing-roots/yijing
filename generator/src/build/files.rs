//! The markdown files of the content folder, read once per build (`build_db` fills it): the same page is read
//! several times in a build (the DB, each language, the character blocks, the companion pages X+ / X~), and on a
//! slow disk (a FUSE mount) every open and every `exists` costs. A file that is not a markdown file of the content
//! folder, or a build that did not fill the cache (`--expand`), is read from the disk as before.

use std::collections::HashMap;
use std::io;
use std::path::{Path, PathBuf};
use std::sync::{LazyLock, RwLock};

struct Files
{
  /** whether the cache has every markdown file of the content folder (then a path not in it does not exist) */
  full: bool,
  texts: HashMap<PathBuf, String>,
}

static FILES: LazyLock<RwLock<Files>> = LazyLock::new(|| RwLock::new(Files { full: false, texts: HashMap::new() }));

/** forgets the files (at the start of a build: they may have changed) */
pub fn clear()
{
  let mut f = FILES.write().unwrap();
  f.full = false;
  f.texts.clear();
}

/** keeps the text of a file read by the walk of the content folder */
pub fn insert(path: &Path, text: &str) { FILES.write().unwrap().texts.insert(path.to_path_buf(), text.to_owned()); }

/** every markdown file of the content folder is in the cache now */
pub fn set_full() { FILES.write().unwrap().full = true; }

/** a markdown file of the content folder, whose presence the cache knows when it is full */
fn known(path: &Path) -> bool
{
  path.extension().map_or(false, |e| e == "md") && path.starts_with(crate::config::content())
}

/** the text of a file (fs::read_to_string) */
pub fn read(path: &Path) -> io::Result<String>
{
  {
    let f = FILES.read().unwrap();
    if let Some(t) = f.texts.get(path) { return Ok(t.clone()); }
    if f.full && known(path) { return Err(io::Error::new(io::ErrorKind::NotFound, format!("{}: no such file", path.display()))); }
  }
  std::fs::read_to_string(path)
}

/** whether a file exists (Path::exists) */
pub fn exists(path: &Path) -> bool
{
  {
    let f = FILES.read().unwrap();
    if f.texts.contains_key(path) { return true; }
    if f.full && known(path) { return false; }
  }
  path.exists()
}
