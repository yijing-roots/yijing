//! Checks made on the written html: images that a page uses but that do not exist.

use std::fs;
use std::path::PathBuf;

use crate::config;
use crate::build::{Built, shown};
use crate::error;

/** decodes %XX escapes of a url path */
fn decode(s: &str) -> String
{
  let b = s.as_bytes(); let mut out = Vec::with_capacity(b.len()); let mut i = 0;
  while i < b.len()
  {
    if b[i] == b'%' && i + 2 < b.len() {
      if let Ok(v) = u8::from_str_radix(&s[i + 1..i + 3], 16) { out.push(v); i += 3; continue; }
    }
    out.push(b[i]); i += 1;
  }
  String::from_utf8_lossy(&out).into_owned()
}

/** every `src="/…"` of the written pages must be a file of the site */
pub fn missing_images(built: &Built)
{
  let mut reported = std::collections::HashSet::new();
  for (html, source) in &built.pages
  {
    let Ok(text) = fs::read_to_string(html) else { continue };
    for part in text.split("src=\"").skip(1)
    {
      let Some(end) = part.find('"') else { continue };
      let url = &part[..end];
      if !url.starts_with('/') || url.starts_with("//") { continue; }
      // the site is served under the base path (`--base`), and written into dist/ without it
      let in_site = url.strip_prefix(config::base()).filter(|u| u.starts_with('/')).unwrap_or(url);
      let path: PathBuf = config::dist().join(decode(in_site.split(['?', '#']).next().unwrap_or("")).trim_start_matches('/'));
      if !path.exists() && reported.insert((source.clone(), url.to_owned()))
      {
        let from = if source.starts_with(config::content()) { shown(source) } else { source.display().to_string() };
        error!("{}: missing image {}", from, decode(url));
      }
    }
  }
}
