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

fn render(photos: &[Photo]) -> String
{
  let figure = |p: &Photo| match &p.cap
  {
    Some(c) => format!("<figure class=\"photo\">{}<figcaption>{}</figcaption></figure>\n", p.img, c),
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

pub fn gallery(html: &str) -> String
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
        out.push(render(&photos).trim_end().to_owned());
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
    let out = super::gallery(html);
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
    let out = super::gallery(html);
    assert!(out.contains("<div class=\"older\">\n<figure class=\"photo\"><img src=\"/b.png\" alt=\"B\" /><figcaption>Y</figcaption></figure>"), "{}", out);
    assert!(!out.contains("older-photos"), "{}", out);
  }

  #[test]
  fn one_photo_unchanged()
  {
    let html = "<p><img src=\"/a.png\" alt=\"A\" /></p>\n<p><figcaption>\nX\n</figcaption></p>\n<p>b</p>";
    assert_eq!(super::gallery(html), html);
  }
}
