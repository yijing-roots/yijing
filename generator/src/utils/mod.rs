use crate::model::{BasePage, Language};


pub fn relative_adress_of_page(page: &BasePage, lang: Language) -> String
{
  let location = format!("{}/{}.html", lang.as_str(), &page.path.join("/"));
  location
}

pub fn absolute_adress_of_page(page: &BasePage, lang: Language) -> String
{
  format!("/{}", relative_adress_of_page(page, lang))
}
/** a root-absolute url of the site (`/pt-br/index.html`) as it is served: with the base path in front */
pub fn site_url(path: &str) -> String { format!("{}{}", crate::config::base(), path) }

/** puts the base path in front of every root-absolute url of an html page (`href="/…"`, `src="/…"`; not the
 * `//host/…` ones): the one place where the base is added to the pages, so the views, the wikilinks and the
 * urls written by hand in the markdown (images `/chinese/pict/…`) all keep writing urls from the root */
pub fn rebase_html(html: &str, base: &str) -> String
{
  if base.is_empty() { return html.to_owned(); }
  let mut out = String::with_capacity(html.len() + 1024);
  let mut rest = html;
  loop
  {
    // the nearest `href="/` or `src="/`
    let next = ["href=\"/", "src=\"/"].iter().filter_map(|pat| rest.find(pat).map(|i| (i, pat.len()))).min();
    let Some((i, len)) = next else { out.push_str(rest); break };
    out.push_str(&rest[..i + len - 1]);
    let url = &rest[i + len - 1..];
    if !url.starts_with("//") { out.push_str(base); }
    rest = url;
    out.push('/');
    rest = &rest[1..];
  }
  out
}

#[cfg(test)]
mod tests
{
  use super::rebase_html;

  #[test]
  fn rebase()
  {
    let html = r##"<a href="/pt-br/a b.html">x</a><img src="/chinese/pict/元.png"><a href="//cdn.x/y">z</a><a href="https://a.b/c">w</a><a href="#n">n</a><span data-href="/x">"##;
    assert_eq!(rebase_html(html, ""), html);
    assert_eq!(rebase_html(html, "/yijing"),
      r##"<a href="/yijing/pt-br/a b.html">x</a><img src="/yijing/chinese/pict/元.png"><a href="//cdn.x/y">z</a><a href="https://a.b/c">w</a><a href="#n">n</a><span data-href="/yijing/x">"##);
    assert_eq!(rebase_html(r#"<a href="/">h</a>"#, "/b"), r#"<a href="/b/">h</a>"#);
  }

  #[test]
  fn base()
  {
    use crate::config::normalize_base;
    assert_eq!(normalize_base(""), "");
    assert_eq!(normalize_base("/"), "");
    assert_eq!(normalize_base("yijing"), "/yijing");
    assert_eq!(normalize_base("/yijing/"), "/yijing");
    assert_eq!(normalize_base("/a/b"), "/a/b");
  }
}
