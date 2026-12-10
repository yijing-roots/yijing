//! The structuring words of the Zhouyi (元亨利貞 and the verdicts 吉 凶 悔 吝 厲 无咎): in the texts of the hexagram
//! and line pages, each character of such a word gets the class `fw`, so the CSS can show them quietly.
//! Works on the html made by the markdown mapper, where every Chinese character is its own `zh-elt` element.
//! The patterns are all here, in one place.

/** the words, longest first where they overlap; a character is marked only inside one of these */
const WORDS: &[&str] = &[
  "元永貞", "元亨", "元享", "元吉", // 元 only with these (not in 元夫…)
  "无咎", "無咎", "亡咎",
  // the manuscripts (Mawangdui…) write 享 for 亨
  "亨", "享", "利", "貞", "吉", "凶", "悔", "吝", "閵", "厲",
];

/** contexts where the word is not the formula word: 用亨 / 用享 is "to offer" (王用亨于岐山) */
const NOT: &[&str] = &["用亨", "用享"];

/** the Chinese characters of the html, in order: (offset of the class value, the character, whether it follows
 * the previous one directly, with only markup between) */
fn chars(html: &str) -> Vec<(usize, char, bool)>
{
  let mut out: Vec<(usize, char, bool)> = Vec::new();
  let mut last_end: Option<usize> = None;
  let mut i = 0;
  while let Some(k) = html[i..].find("class=\"zh-elt")
  {
    let at = i + k;
    let tag_start = html[..at].rfind('<').unwrap_or(at);
    let tag_end = at + html[at..].find('>').unwrap_or(0);
    let tag = &html[tag_start..tag_end];
    let c = tag.find(" utf").and_then(|u| {
      let d: String = tag[u + 4..].chars().take_while(|c| c.is_ascii_digit()).collect();
      d.parse::<u32>().ok().and_then(char::from_u32)
    });
    if let Some(c) = c
    {
      // adjacent when the text between the previous character and this one is only that character (with its
      // pinyin and hidden copy): no punctuation, no space
      let adjacent = match (last_end, out.last())
      {
        (Some(prev), Some(&(_, pc, _))) => {
          let between = visible_text(&html[prev..tag_start]);
          between.chars().all(|x| x == pc)
        }
        _ => false,
      };
      out.push((at + "class=\"".len(), c, adjacent));
      last_end = Some(tag_end);
    }
    i = tag_end.max(at + 1);
  }
  out
}

/** the text of an html fragment, without the tags and the pinyin (`<rp>…</rp>`) */
fn visible_text(html: &str) -> String
{
  let mut out = String::new();
  let mut rest = html;
  while let Some(k) = rest.find("<rp>")
  {
    out.push_str(&rest[..k]);
    rest = rest[k..].find("</rp>").map(|e| &rest[k + e + 5..]).unwrap_or("");
  }
  out.push_str(rest);
  let mut text = String::new();
  let mut in_tag = false;
  for c in out.chars()
  {
    match c { '<' => in_tag = true, '>' => in_tag = false, _ if !in_tag && !c.is_whitespace() => text.push(c), _ => {} }
  }
  text
}

/** does `word` start at `i` of the characters, all adjacent? */
fn starts(cs: &[(usize, char, bool)], i: usize, word: &str) -> bool
{
  let w: Vec<char> = word.chars().collect();
  i + w.len() <= cs.len() && w.iter().enumerate().all(|(k, c)| cs[i + k].1 == *c && (k == 0 || cs[i + k].2))
}

/** the html with the class `fw` on every character of a structuring word */
pub fn mark(html: &str) -> String
{
  let cs = chars(html);
  let mut marked = vec![false; cs.len()];
  let mut blocked = vec![false; cs.len()];
  for i in 0..cs.len()
  {
    for n in NOT
    {
      if starts(&cs, i, n) { for k in 0..n.chars().count() { blocked[i + k] = true; } }
    }
  }
  let mut i = 0;
  while i < cs.len()
  {
    match WORDS.iter().find(|w| starts(&cs, i, w))
    {
      Some(w) => {
        let n = w.chars().count();
        if !(i..i + n).any(|k| blocked[k]) { for k in i..i + n { marked[k] = true; } }
        i += n;
      }
      None => i += 1,
    }
  }
  let mut out = String::with_capacity(html.len() + 8 * cs.len());
  let mut from = 0;
  for (k, (at, _, _)) in cs.iter().enumerate()
  {
    if !marked[k] { continue; }
    out.push_str(&html[from..*at]);
    out.push_str("fw ");
    from = *at;
  }
  out.push_str(&html[from..]);
  out
}

#[cfg(test)]
mod tests
{
  fn el(c: char) -> String { format!("<span lang=\"zh-Hant\" class=\"zh-elt utf{}\">{}</span>", c as u32, c) }
  fn text(s: &str) -> String { s.chars().map(|c| if c.is_ascii_punctuation() || "，。：；".contains(c) { c.to_string() } else { el(c) }).collect() }
  fn marks(s: &str) -> String
  {
    let out = super::mark(&text(s));
    out.split("class=\"").skip(1).map(|c| {
      let ch = char::from_u32(c[c.find("utf").unwrap() + 3..].split('"').next().unwrap().parse().unwrap()).unwrap();
      if c.starts_with("fw ") { ch } else { '.' }
    }).collect()
  }

  #[test]
  fn words()
  {
    assert_eq!(marks("元亨，利貞"), "元亨利貞");
    assert_eq!(marks("黃裳元吉"), "..元吉");
    assert_eq!(marks("九二：元夫"), "...."); // 元 alone is not marked
    assert_eq!(marks("王用亨于岐山"), "......");
    assert_eq!(marks("鍵元享利貞"), ".元享利貞");
    assert_eq!(marks("无不利，无咎"), "..利无咎");
    assert_eq!(marks("无，咎"), "..");
  }
}
