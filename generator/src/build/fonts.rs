//! Subsetting the web fonts to the characters the site uses. It is slow, so it runs in its own thread:
//! the html is written first, and in watch mode a page rebuild never waits for the fonts. When several
//! requests pile up, only the latest is built; when the characters have not changed, nothing is done.

use std::collections::HashSet;
use std::path::{Path, PathBuf};
use std::sync::mpsc::{Receiver, Sender, channel};
use std::thread::JoinHandle;
use std::fs;

use fontcull::subset_font_to_woff2;

use crate::config;
use crate::build::shown;
use crate::error;

struct Request { ttfs: Vec<PathBuf>, chars: HashSet<char> }

pub struct FontWorker
{
  tx: Option<Sender<Request>>,
  handle: Option<JoinHandle<()>>,
}

fn build_font(source: &Path, chars: &HashSet<char>) -> anyhow::Result<()>
{
  let font_data = fs::read(source)?;
  let woff2 = subset_font_to_woff2(&font_data, chars)?;
  let mut dest = config::dist().join(source.strip_prefix(config::content())?);
  dest.set_extension("woff2");
  if let Some(dir) = dest.parent() { fs::create_dir_all(dir)?; }
  fs::write(dest, &woff2)?;
  Ok(())
}

fn run(rx: Receiver<Request>)
{
  let mut last: Option<HashSet<char>> = None;
  while let Ok(mut req) = rx.recv()
  {
    // only the latest request matters
    while let Ok(newer) = rx.try_recv() { req = newer; }
    if last.as_ref() == Some(&req.chars) { println!("fonts: no new characters"); continue; }
    for font in &req.ttfs
    {
      println!("fonts: building {}", shown(font));
      if let Err(e) = build_font(font, &req.chars) { error!("{}: could not subset the font: {}", shown(font), e); }
    }
    println!("fonts: done");
    last = Some(req.chars);
  }
}

impl FontWorker
{
  pub fn start() -> Self
  {
    let (tx, rx) = channel();
    let handle = std::thread::spawn(move || run(rx));
    Self { tx: Some(tx), handle: Some(handle) }
  }

  /** asks for the fonts to be subset to these characters (returns at once) */
  pub fn request(&self, ttfs: &[PathBuf], chars: &HashSet<char>)
  {
    if let Some(tx) = &self.tx { let _ = tx.send(Request { ttfs: ttfs.to_vec(), chars: chars.clone() }); }
  }

  /** waits until the fonts asked for are written */
  pub fn finish(mut self)
  {
    drop(self.tx.take());
    if let Some(h) = self.handle.take() { let _ = h.join(); }
  }
}
