//! Writing the files of dist/ in a few background threads: on a slow disk (a FUSE mount) each write waits for the
//! disk, and the pages are ready faster than they are written. A file always goes to the same thread (by its
//! path), so two writes of one file keep their order. `finish` waits for every write and gives the first error.

use std::collections::hash_map::DefaultHasher;
use std::hash::{Hash, Hasher};
use std::path::{Path, PathBuf};
use std::sync::mpsc::{channel, Sender};
use std::sync::{Arc, Mutex};
use std::thread::JoinHandle;

const THREADS: usize = 8;

enum Job
{
  /** write the text into the file */
  Write(PathBuf, String),
  /** copy the file (the source, the destination), unless the destination is already a copy of it */
  Copy(PathBuf, PathBuf),
}

pub struct Writer
{
  txs: Vec<Sender<Job>>,
  threads: Vec<JoinHandle<()>>,
  error: Arc<Mutex<Option<anyhow::Error>>>,
}

/** whether `dest` is already a copy of `src` (same size, and not older): the images are not copied again at every
 * build (fs::copy gives the copy the time it was made, so a source changed later is newer) */
fn same_file(src: &Path, dest: &Path) -> bool
{
  let (Ok(s), Ok(d)) = (std::fs::metadata(src), std::fs::metadata(dest)) else { return false };
  let (Ok(sm), Ok(dm)) = (s.modified(), d.modified()) else { return false };
  d.is_file() && s.len() == d.len() && dm >= sm
}

fn run(job: Job) -> anyhow::Result<()>
{
  let dest = match &job { Job::Write(d, _) | Job::Copy(_, d) => d };
  if let Some(dir) = dest.parent() { std::fs::create_dir_all(dir).map_err(|e| anyhow::anyhow!("{}: {}", dir.display(), e))?; }
  match job {
    Job::Write(dest, text) => std::fs::write(&dest, text).map_err(|e| anyhow::anyhow!("{}: {}", dest.display(), e)),
    Job::Copy(src, dest) => {
      if same_file(&src, &dest) { return Ok(()); }
      std::fs::copy(&src, &dest).map(|_| ()).map_err(|e| anyhow::anyhow!("copy {} to {}: {}", src.display(), dest.display(), e))
    }
  }
}

impl Writer
{
  pub fn start() -> Writer
  {
    let error: Arc<Mutex<Option<anyhow::Error>>> = Arc::new(Mutex::new(None));
    let (mut txs, mut threads) = (Vec::new(), Vec::new());
    for _ in 0..THREADS
    {
      let (tx, rx) = channel::<Job>();
      let error = error.clone();
      threads.push(std::thread::spawn(move || {
        for job in rx
        {
          if let Err(e) = run(job) { error.lock().unwrap().get_or_insert(e); }
        }
      }));
      txs.push(tx);
    }
    Writer { txs, threads, error }
  }

  fn send(&self, dest: &Path, job: Job)
  {
    let mut h = DefaultHasher::new();
    dest.hash(&mut h);
    let _ = self.txs[(h.finish() as usize) % self.txs.len()].send(job);
  }

  pub fn write(&self, dest: &Path, text: String) { self.send(dest, Job::Write(dest.to_path_buf(), text)); }

  pub fn copy(&self, src: &Path, dest: &Path) { self.send(dest, Job::Copy(src.to_path_buf(), dest.to_path_buf())); }

  /** waits for every write; the first error, if any */
  pub fn finish(self) -> anyhow::Result<()>
  {
    drop(self.txs);
    for t in self.threads { let _ = t.join(); }
    match self.error.lock().unwrap().take() { Some(e) => Err(e), None => Ok(()) }
  }
}
