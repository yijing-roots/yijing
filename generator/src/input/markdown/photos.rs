//! The photos at the top of a usage page as one gallery (like the "Formas antigas" grid).
//!
//! The content writes each photo as an image alone in its paragraph followed by a `::: figcaption` block, and
//! the older photos inside a `::: older-photos` block. A run of two or more such photos (with nothing else
//! between them) becomes `div.photos`, with a row `div.main` of the photos (larger) and a row `div.older` of the
//! older photos (small cards), each `figure.photo (img + figcaption)`. A single photo, and everything else, passes as is. Works on the html of the page.

struct Photo { img: String, cap: Option<String>, older: bool }

fn is_img(line: &str) -> bool
{
  line.starts_with("<p><img ") && line.ends_with(" /></p>") && line.matches("<img").count() == 1
}

/** an image whose caption follows in the same paragraph (no blank line between them in the markdown) */
fn is_img_open(line: &str, next: Option<&&str>) -> bool
{
  line.starts_with("<p><img ") && line.ends_with(" />") && line.matches("<img").count() == 1
    && next.map_or(false, |n| n.starts_with("<figcaption>"))
}

const OLD_OPEN: &str = "<p><div class=\"older-photos\"></p>";
const CLOSE: &str = "<p></div></p>";

/** the page name of a site url (`/pt-br/sources/Hunan%20Museum.html` → `Hunan Museum`) */
pub fn url_page_name(href: &str) -> Option<String>
{
  let file = href.rsplit('/').next()?.strip_suffix(".html")?;
  let bytes = file.as_bytes();
  let mut out = Vec::with_capacity(bytes.len());
  let mut i = 0;
  while i < bytes.len()
  {
    if bytes[i] == b'%' && i + 2 < bytes.len()
    {
      if let Ok(b) = u8::from_str_radix(&file[i + 1..i + 3], 16) { out.push(b); i += 3; continue; }
    }
    out.push(bytes[i]);
    i += 1;
  }
  String::from_utf8(out).ok()
}

fn strip_tags(html: &str) -> String
{
  let mut out = String::new();
  let mut in_tag = false;
  for c in html.chars()
  {
    match c { '<' => in_tag = true, '>' => in_tag = false, _ if !in_tag => out.push(c), _ => {} }
  }
  out.split_whitespace().collect::<Vec<_>>().join(" ")
}

/** the number right after `word ` in `text` (and what follows it without a space, e.g. `27下`) */
fn after<'t>(text: &'t str, words: &[&str]) -> Option<&'t str>
{
  for w in words
  {
    if let Some(i) = text.find(&format!("{} ", w))
    {
      let rest = &text[i + w.len() + 1..];
      if !rest.starts_with(|c: char| c.is_ascii_digit()) { continue; }
      let end = rest.find(|c: char| c == ',' || c == ']' || c == ' ' || c == ';' || c == ')').unwrap_or(rest.len());
      return Some(&rest[..end]);
    }
  }
  None
}

fn number(text: &str) -> Option<u32>
{
  let d: String = text.chars().take_while(|c| c.is_ascii_digit()).collect();
  d.parse().ok()
}

/** the place of the hexagram or line in a caption: `Hexagrama 45 Linha 6`, `Hex45L6`, `Hex41` → `Hex45L6` / `Hex41` */
fn hex_place(text: &str) -> Option<String>
{
  for (h, l) in [("Hexagrama ", " Linha "), ("Hexagram ", " Line ")]
  {
    if let Some(i) = text.find(h)
    {
      let rest = &text[i + h.len()..];
      if let Some(n) = number(rest)
      {
        let after_n = rest.trim_start_matches(|c: char| c.is_ascii_digit());
        return Some(match after_n.strip_prefix(l).and_then(number)
        {
          Some(line) => format!("Hex{:02}L{}", n, line),
          None => format!("Hex{:02}", n),
        })
      }
    }
  }
  let i = text.find("Hex")?;
  let rest = &text[i + 3..];
  let n = number(rest)?;
  let after_n = rest.trim_start_matches(|c: char| c.is_ascii_digit());
  Some(match after_n.strip_prefix('L').and_then(number)
  {
    Some(line) => format!("Hex{:02}L{}", n, line),
    None => format!("Hex{:02}", n),
  })
}

/** a caption that starts with a link to a source with a short label: the short label, the column or strip and
 * the line; the whole caption goes to the tooltip of the photo */
fn short_caption(cap: &str, short: &dyn Fn(&str) -> Option<String>) -> Option<String>
{
  let rest = cap.strip_prefix("<a href=\"")?;
  let href = &rest[..rest.find('"')?];
  let label = short(href)?;
  let close = cap.find("</a>")? + "</a>".len();
  let open_end = cap.find('>')? + 1;
  let text = strip_tags(&cap[close..]);
  let mut parts = vec![format!("{}{}</a>", &cap[..open_end].replacen("<a ", "<a class=\"src\" ", 1), esc(&label))];
  if let Some(c) = after(&text, &["coluna", "column", "colunas", "columns"]) { parts.push(esc(c)); }
  else if let Some(t) = after(&text, &["tira", "strip", "tiras", "strips"]) { parts.push(format!("{} {}", if text.contains("tira") { "tira" } else { "strip" }, esc(t))); }
  if text.contains("infraverm") { parts.push("infravermelho".into()); }
  else if text.contains("infrared") { parts.push("infrared".into()); }
  if let Some(h) = hex_place(&text) { parts.push(h); }
  // each part kept whole on its line (a column such as 27下 must not break)
  Some(parts.iter().map(|p| format!("<span>{}</span>", p)).collect::<Vec<_>>().join(" · "))
}

fn esc(s: &str) -> String
{
  s.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;").replace('"', "&quot;")
}

fn render(photos: &[Photo], short: &dyn Fn(&str) -> Option<String>) -> String
{
  let figure = |p: &Photo| match &p.cap
  {
    Some(c) => match short_caption(c, short)
    {
      Some(sc) => format!("<figure class=\"photo has-tip\">{}<figcaption>{}</figcaption><span class=\"tip-body\">{}</span></figure>\n", p.img, sc, c),
      None => format!("<figure class=\"photo\">{}<figcaption>{}</figcaption></figure>\n", p.img, c),
    },
    None => format!("<figure class=\"photo\">{}</figure>\n", p.img),
  };
  let (older, main): (Vec<&Photo>, Vec<&Photo>) = photos.iter().partition(|p| p.older);
  let mut s = String::from("<div class=\"photos\">\n");
  for (cls, row) in [("main", &main), ("older", &older)]
  {
    if row.is_empty() { continue; }
    s.push_str(&format!("<div class=\"{}\">\n", cls));
    for p in row { s.push_str(&figure(p)); }
    s.push_str("</div>\n");
  }
  s.push_str("</div>\n");
  s
}

/** tries to read a run of photos from `lines[i..]`; returns the photos and the index after the run */
fn run(lines: &[&str], mut i: usize) -> Option<(Vec<Photo>, usize)>
{
  let mut photos: Vec<Photo> = Vec::new();
  let mut older = false;
  let mut end = i;
  while i < lines.len()
  {
    let l = lines[i].trim_end();
    if l.is_empty() { i += 1; continue; }
    if l == OLD_OPEN && !older { older = true; i += 1; continue; }
    if l == CLOSE && older { older = false; i += 1; end = i; continue; }
    if is_img_open(l, lines.get(i + 1))
    {
      let img = l["<p>".len()..].to_owned();
      let mut k = i + 1;
      while k < lines.len() && !lines[k].trim_end().ends_with("</figcaption></p>") { k += 1; }
      if k == lines.len() { return None; }
      let block = lines[i + 1..=k].join("\n");
      let b = block.trim_end();
      let cap = b["<figcaption>".len()..b.len() - "</figcaption></p>".len()].trim().to_owned();
      i = k + 1;
      photos.push(Photo { img, cap: Some(cap), older });
      if !older { end = i; }
      continue;
    }
    if !is_img(l) { break; }
    let img = l["<p>".len()..l.len() - "</p>".len()].to_owned();
    i += 1;
    // its caption, if it comes next
    let mut j = i;
    while j < lines.len() && lines[j].trim().is_empty() { j += 1; }
    let mut cap = None;
    if j < lines.len() && lines[j].starts_with("<p><figcaption>")
    {
      let mut k = j;
      while k < lines.len() && !lines[k].trim_end().ends_with("</figcaption></p>") { k += 1; }
      if k == lines.len() { return None; }
      let block = lines[j..=k].join("\n");
      let inner = block.trim_end()["<p><figcaption>".len()..block.trim_end().len() - "</figcaption></p>".len()].trim().to_owned();
      cap = Some(inner);
      i = k + 1;
    }
    photos.push(Photo { img, cap, older });
    if !older { end = i; }
  }
  // an older-photos block left open: not ours to change
  if older || photos.len() < 2 { return None; }
  Some((photos, end))
}

/** `short` gives the short label of the page a link points to (a source), if it has one */
pub fn gallery(html: &str, short: &dyn Fn(&str) -> Option<String>) -> String
{
  if !html.contains("<p><img ") { return html.to_owned(); }
  let lines: Vec<&str> = html.split('\n').collect();
  let mut out: Vec<String> = Vec::with_capacity(lines.len());
  let mut i = 0;
  while i < lines.len()
  {
    let l = lines[i].trim_end();
    if is_img(l) || l == OLD_OPEN || is_img_open(l, lines.get(i + 1))
    {
      if let Some((photos, next)) = run(&lines, i)
      {
        out.push(render(&photos, short).trim_end().to_owned());
        i = next;
        continue;
      }
    }
    out.push(lines[i].to_owned());
    i += 1;
  }
  out.join("\n")
}

#[cfg(test)]
mod tests
{
  #[test]
  fn two_photos()
  {
    let html = "<p>a</p>\n<p><img src=\"/a.png\" alt=\"A\" /></p>\n<p><figcaption>\nX\n</figcaption></p>\n<p><div class=\"older-photos\"></p>\n<p><img src=\"/b.png\" alt=\"B\" /></p>\n<p><figcaption>\nY\n</figcaption></p>\n<p></div></p>\n<p>b</p>";
    let out = super::gallery(html, &|_| None);
    assert!(out.contains("<div class=\"photos\">"), "{}", out);
    assert!(out.contains("<div class=\"main\">\n<figure class=\"photo\"><img src=\"/a.png\" alt=\"A\" /><figcaption>X</figcaption></figure>"), "{}", out);
    assert!(out.contains("<div class=\"older\">\n<figure class=\"photo\"><img src=\"/b.png\" alt=\"B\" /><figcaption>Y</figcaption></figure>"), "{}", out);
    assert!(out.starts_with("<p>a</p>") && out.ends_with("<p>b</p>"), "{}", out);
    assert!(!out.contains("older-photos"), "{}", out);
  }

  #[test]
  fn caption_in_the_same_paragraph()
  {
    let html = "<p><img src=\"/a.png\" alt=\"A\" /></p>\n<p><figcaption>\nX\n</figcaption></p>\n<p><div class=\"older-photos\"></p>\n<p><img src=\"/b.png\" alt=\"B\" />\n<figcaption>\nY\n</figcaption></p>\n<p></div></p>";
    let out = super::gallery(html, &|_| None);
    assert!(out.contains("<div class=\"older\">\n<figure class=\"photo\"><img src=\"/b.png\" alt=\"B\" /><figcaption>Y</figcaption></figure>"), "{}", out);
    assert!(!out.contains("older-photos"), "{}", out);
  }

  #[test]
  fn short_caption()
  {
    let short = |h: &str| (super::url_page_name(h).as_deref() == Some("Hunan Museum")).then(|| "Museu de Hunan".to_owned());
    let cap = "<a href=\"/pt-br/sources/Hunan%20Museum.html\" title=\"T\">Museu de Hunan, base</a> — foto de 2009, coluna 2<span class=\"zh-elt\">上</span>, Hexagrama 12 Linha 2";
    assert_eq!(super::short_caption(cap, &short).unwrap(),
      "<span><a class=\"src\" href=\"/pt-br/sources/Hunan%20Museum.html\" title=\"T\">Museu de Hunan</a></span> · <span>2上</span> · <span>Hex12L2</span>");
    let cap = "<a href=\"/pt-br/sources/Hunan%20Museum.html\">X</a> [p.36 do PDF, tira 20, 2º pedaço, no julgamento do Hex25, após 亓]";
    assert_eq!(super::short_caption(cap, &short).unwrap(), "<span><a class=\"src\" href=\"/pt-br/sources/Hunan%20Museum.html\">Museu de Hunan</a></span> · <span>tira 20</span> · <span>Hex25</span>");
    assert!(super::short_caption("<a href=\"/pt-br/sources/Other.html\">X</a> y", &short).is_none());
  }

  #[test]
  fn one_photo_unchanged()
  {
    let html = "<p><img src=\"/a.png\" alt=\"A\" /></p>\n<p><figcaption>\nX\n</figcaption></p>\n<p>b</p>";
    assert_eq!(super::gallery(html, &|_| None), html);
  }
}
