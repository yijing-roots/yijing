//! The "work in progress" marks (`--wip FILE`): the published site is main plus the open PRs labelled `live`,
//! and a page that one of those PRs changes says so near its top, with a link to the PR.
//!
//! The file is JSON, written by the workflow (and by research/tools/live.py): a content path, relative to
//! content/, to the PRs that change it:
//! `{"yijing/interpretation/Hex07~.pt-br.md": [{"number": 4, "title": "Hex07", "url": "https://…/pull/4"}]}`.
//! Any language file of a page (`X.md`, `X.pt-br.md`, `X.en.md`) marks the page in every language.

use std::collections::BTreeMap;
use std::path::Path;

use maud::{Markup, html};
use serde::Deserialize;

use crate::{ctx::Ctx, model::{BasePage, Language}};

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Pr
{
  pub number: u64,
  pub title: String,
  pub url: String,
}

/** the PRs of each page, by the page's path without extension and language (`yijing/interpretation/Hex07~`) */
#[derive(Debug, Default)]
pub struct Wip(BTreeMap<String, Vec<Pr>>);

/** the page key of a content path: no `.md`, no `.<lang>` before it; None for a file that is not a page */
fn page_key(file: &str) -> Option<String>
{
  let stem = file.trim_start_matches("./").trim_start_matches("content/").strip_suffix(".md")?;
  let stem = match stem.rsplit_once('.') {
    Some((s, l)) if Language::from_str(l).is_some() => s,
    _ => stem,
  };
  Some(stem.to_owned())
}

impl Wip
{
  /** from the JSON text; the PRs of a page are sorted by number, each once */
  pub fn parse(json: &str) -> anyhow::Result<Wip>
  {
    let raw: BTreeMap<String, Vec<Pr>> = serde_json::from_str(json)?;
    let mut map: BTreeMap<String, Vec<Pr>> = BTreeMap::new();
    for (file, prs) in raw
    {
      let Some(key) = page_key(&file) else { continue };
      let list = map.entry(key).or_default();
      for pr in prs { if !list.iter().any(|p| p.number == pr.number) { list.push(pr); } }
      list.sort_by_key(|p| p.number);
    }
    Ok(Wip(map))
  }

  /** read from the file (read at every build: live.py rewrites it while the watcher runs) */
  pub fn load(file: &Path) -> anyhow::Result<Wip>
  {
    let text = std::fs::read_to_string(file).map_err(|e| anyhow::anyhow!("--wip {}: {}", file.display(), e))?;
    Wip::parse(&text).map_err(|e| anyhow::anyhow!("--wip {}: {}", file.display(), e))
  }

  /** the PRs of a page; for a hexagram or line page X, also those of its interpretation page X~, whose text is
   * shown in X (`yijing/hex/Hex07` and `yijing/interpretation/Hex07~`) */
  pub fn prs(&self, page: &BasePage) -> Vec<Pr>
  {
    let mut out: Vec<Pr> = self.0.get(&page.path.join("/")).cloned().unwrap_or_default();
    if let ([.., hex], Some(name)) = (page.path.as_slice().split_last().map_or(&[][..], |(_, f)| f), page.path.last())
    {
      if hex == "hex" && crate::view::plus::is_hex_name(name)
      {
        for pr in self.0.get(&format!("yijing/interpretation/{}~", name)).into_iter().flatten()
        {
          if !out.iter().any(|p| p.number == pr.number) { out.push(pr.clone()); }
        }
        out.sort_by_key(|p| p.number);
      }
    }
    out
  }

  /** the quiet note at the top of a page that an open `live` PR changes (empty otherwise) */
  pub fn note(&self, ctx: &Ctx, page: &BasePage) -> Markup { note(ctx.t.lang, &self.prs(page)) }
}

fn note(lang: Language, prs: &[Pr]) -> Markup
{
  let label = match lang { Language::PtBr => "Em andamento:", Language::En => "In progress:" };
  html!
  {
    @if !prs.is_empty()
    {
      p.wip
      {
        (label) " "
        @for (i, pr) in prs.iter().enumerate()
        {
          @if i > 0 { ", " }
          a href=(pr.url) { "PR #" (pr.number) " — " (pr.title) }
        }
      }
    }
  }
}

#[cfg(test)]
mod tests
{
  use super::*;

  #[test]
  fn keys_and_note()
  {
    let wip = Wip::parse(r#"{
      "yijing/interpretation/Hex07~.pt-br.md": [{"number": 4, "title": "Hex07 <draft>", "url": "https://github.com/o/r/pull/4"}],
      "yijing/interpretation/Hex07~.md": [{"number": 4, "title": "Hex07 <draft>", "url": "https://github.com/o/r/pull/4"},
                                          {"number": 2, "title": "Other", "url": "https://github.com/o/r/pull/2"}],
      "chinese/師.en.md": [{"number": 5, "title": "x", "url": "u"}],
      "chinese/img-wbg.png": [{"number": 6, "title": "x", "url": "u"}]
    }"#).unwrap();
    assert_eq!(wip.0.len(), 2);
    let hex = &wip.0["yijing/interpretation/Hex07~"];
    assert_eq!(hex.iter().map(|p| p.number).collect::<Vec<_>>(), vec![2, 4]);
    assert!(wip.0.contains_key("chinese/師"));
    assert_eq!(page_key("history/Western Zhou.md").as_deref(), Some("history/Western Zhou"));
    assert_eq!(page_key("studies/元亨利貞+.en.md").as_deref(), Some("studies/元亨利貞+"));

    let pt = note(Language::PtBr, hex).into_string();
    assert!(pt.starts_with(r#"<p class="wip">Em andamento: <a href="https://github.com/o/r/pull/2">PR #2 — Other</a>, "#), "{}", pt);
    assert!(pt.contains("PR #4 — Hex07 &lt;draft&gt;"), "{}", pt);
    assert!(note(Language::En, hex).into_string().contains("In progress: "));
    assert_eq!(note(Language::En, &[]).into_string(), "");

    // the hexagram page Hex07 shows the text of Hex07~: its PRs mark Hex07 too, with Hex07's own, each once
    let wip = Wip::parse(r#"{
      "yijing/interpretation/Hex07~.pt-br.md": [{"number": 4, "title": "a", "url": "u"}],
      "yijing/hex/Hex07.md": [{"number": 4, "title": "a", "url": "u"}, {"number": 3, "title": "b", "url": "u"}]
    }"#).unwrap();
    let mut page = BasePage::default();
    page.path = vec!["yijing".into(), "hex".into(), "Hex07".into()];
    assert_eq!(wip.prs(&page).iter().map(|p| p.number).collect::<Vec<_>>(), vec![3, 4]);
    page.path = vec!["yijing".into(), "hex".into(), "Hex08".into()];
    assert!(wip.prs(&page).is_empty());
  }
}
