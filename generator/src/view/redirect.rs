//! The page left at an old name (a page renamed with `redirect: NEW` in its front matter): it sends the reader to
//! the new page in the same language, keeping the #fragment, so that old links and bookmarks keep working.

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
  let url = format!("{}{}", base, url_path(path));
  // the url is already escaped for html; in the script, a `\` and the `</` of `</script>` must not end it
  let js = url.replace('\\', "\\\\").replace("</", "<\\/");
  let label = match lang {
    Language::PtBr => "Esta página mudou de nome:",
    Language::En => "This page has been renamed:",
  };
  format!(concat!(
    "<!DOCTYPE html><html lang=\"{lang}\"><head><meta charset=\"utf-8\"><title>{title}</title>",
    "<script>location.replace(\"{js}\" + location.hash);</script>",
    "<meta http-equiv=\"refresh\" content=\"0; url={url}\"><link rel=\"canonical\" href=\"{url}\">",
    "<meta name=\"robots\" content=\"noindex\"></head>",
    "<body><p>{label} <a href=\"{url}\">{title}</a></p></body></html>\n"),
    lang = lang.as_str(), title = esc(title), js = js, url = url, label = label)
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
  }
}
