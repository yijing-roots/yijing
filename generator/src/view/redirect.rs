//! The page left at an old name (a page renamed with `redirect: NEW` in its front matter): it sends the reader to
//! the new page in the same language, keeping the #fragment, so that old links and bookmarks keep working.
//! Also the page `X~` of a hexagram or line page X, whose text is shown in X (see `interpretation`).

use crate::model::Language;

/** a url path for an attribute and for the meta refresh: `%`, spaces, `#`, `?` and quotes escaped */
fn url_path(path: &str) -> String
{
  path.replace('%', "%25").replace(' ', "%20").replace('#', "%23").replace('?', "%3F").replace('"', "%22").replace('<', "%3C").replace('>', "%3E")
}

fn esc(s: &str) -> String
{
  s.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;").replace('"', "&quot;")
}

/**
 * the html of a redirect page: to `path` (from the site root, `/pt-br/sources/Jiyun.html`), titled with the new
 * page's title. The base path (`--base`) is put in front here, in every url (the page is written as it is, not
 * through `utils::rebase_html`). The script goes first, with the fragment; the meta refresh is for a reader
 * without scripts, and the link for one where neither works.
 */
pub fn html(path: &str, title: &str, lang: Language, base: &str) -> String
{
  let label = match lang {
    Language::PtBr => "Esta página mudou de nome:",
    Language::En => "This page has been renamed:",
  };
  page(path, None, title, lang, base, label)
}

/**
 * the html of the page `X~` of a hexagram or line page X: its text is shown in X, under the heading
 * "Interpretação" (`fragment`), so the page sends the reader there; a link to a place in it (`X~#Cauê`) keeps its
 * own fragment (the ids of its headings are the same in X).
 */
pub fn interpretation(path: &str, fragment: &str, title: &str, lang: Language, base: &str) -> String
{
  let label = match lang {
    Language::PtBr => "A interpretação está na página",
    Language::En => "The interpretation is on the page",
  };
  page(path, Some(fragment), title, lang, base, label)
}

fn page(path: &str, fragment: Option<&str>, title: &str, lang: Language, base: &str, label: &str) -> String
{
  let url = format!("{}{}", base, url_path(path));
  // the url is already escaped for html; in the script, a `\` and the `</` of `</script>` must not end it
  let js_str = |s: &str| s.replace('\\', "\\\\").replace("</", "<\\/");
  let js = js_str(&url);
  // the fragment: the old url's own, else the given one
  let (hash, full) = match fragment {
    Some(f) => { let f = url_path(f); (format!("(location.hash || \"#{}\")", js_str(&f)), format!("{}#{}", url, f)) }
    None => ("location.hash".to_owned(), url.clone()),
  };
  format!(concat!(
    "<!DOCTYPE html><html lang=\"{lang}\"><head><meta charset=\"utf-8\"><title>{title}</title>",
    "<script>location.replace(\"{js}\" + {hash});</script>",
    "<meta http-equiv=\"refresh\" content=\"0; url={full}\"><link rel=\"canonical\" href=\"{url}\">",
    "<meta name=\"robots\" content=\"noindex\"></head>",
    "<body><p>{label} <a href=\"{full}\">{title}</a></p></body></html>\n"),
    lang = lang.as_str(), title = esc(title), js = js, hash = hash, url = url, full = full, label = label)
}

#[cfg(test)]
mod tests
{
  use super::*;

  #[test]
  fn redirect_page()
  {
    let h = html("/pt-br/history/Bronze vessels.html", "O caldeirão (鼎) & os vasos", Language::PtBr, "");
    assert!(h.contains("<meta http-equiv=\"refresh\" content=\"0; url=/pt-br/history/Bronze%20vessels.html\">"), "{}", h);
    assert!(h.contains("<link rel=\"canonical\" href=\"/pt-br/history/Bronze%20vessels.html\">"));
    // the script keeps the fragment (#…) of the old url
    assert!(h.contains("location.replace(\"/pt-br/history/Bronze%20vessels.html\" + location.hash)"));
    assert!(h.contains("<a href=\"/pt-br/history/Bronze%20vessels.html\">O caldeirão (鼎) &amp; os vasos</a>"));
    assert!(h.contains("<html lang=\"pt-br\">"));
    // the base path, in every url, once
    let h = html("/en/sources/Jiyun.html", "Jiyun", Language::En, "/yijing");
    assert_eq!(h.matches("/yijing/en/sources/Jiyun.html").count(), 4, "{}", h);
    assert!(!h.contains("/yijing/yijing"));
    assert!(!h.contains("\"/en/"));
    // names with a # or ? or a quote stay one path
    assert!(html("/en/a#b?c\".html", "t", Language::En, "").contains("url=/en/a%23b%3Fc%22.html\""));
    // an interpretation page: to the heading of X, unless the old url has its own fragment
    let h = interpretation("/pt-br/yijing/hex/Hex10L2.html", "Interpretação", "Hexagrama 10 Linha 2", Language::PtBr, "");
    assert!(h.contains("location.replace(\"/pt-br/yijing/hex/Hex10L2.html\" + (location.hash || \"#Interpretação\"))"), "{}", h);
    assert!(h.contains("url=/pt-br/yijing/hex/Hex10L2.html#Interpretação\""));
    assert!(h.contains("<link rel=\"canonical\" href=\"/pt-br/yijing/hex/Hex10L2.html\">"));
  }
}
