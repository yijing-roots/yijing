//! The problems found while building (broken links, bad front matter, missing images…): printed when found,
//! and kept so that `--check` can print a summary at the end and fail when there are errors.

use std::collections::BTreeMap;
use std::sync::Mutex;

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
pub enum Level { Error, Warning }

static PROBLEMS: Mutex<Vec<(Level, String)>> = Mutex::new(Vec::new());

pub fn error(msg: String)
{
  eprintln!("Error: {}", msg);
  PROBLEMS.lock().unwrap().push((Level::Error, msg));
}

pub fn warning(msg: String)
{
  eprintln!("warning: {}", msg);
  PROBLEMS.lock().unwrap().push((Level::Warning, msg));
}

/** forgets the problems of the previous build (watch mode) */
pub fn clear() { PROBLEMS.lock().unwrap().clear(); }

/** the problems found so far, without repetitions (a page is built once per language), with their count */
pub fn summary() -> Vec<(Level, String, usize)>
{
  let mut seen: BTreeMap<(Level, String), usize> = BTreeMap::new();
  for (l, m) in PROBLEMS.lock().unwrap().iter() { *seen.entry((*l, m.clone())).or_default() += 1; }
  seen.into_iter().map(|((l, m), n)| (l, m, n)).collect()
}

/** prints the summary; returns the number of errors */
pub fn print_summary() -> usize
{
  let all = summary();
  let errors: Vec<_> = all.iter().filter(|(l, _, _)| *l == Level::Error).collect();
  let warnings: Vec<_> = all.iter().filter(|(l, _, _)| *l == Level::Warning).collect();
  println!();
  println!("==== {} error(s), {} warning(s) ====", errors.len(), warnings.len());
  for (title, list) in [("Errors", &errors), ("Warnings", &warnings)]
  {
    if list.is_empty() { continue; }
    println!("{}:", title);
    for (_, m, _) in list.iter() { println!("  {}", m); }
  }
  errors.len()
}
