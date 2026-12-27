//! The structuring words of the Zhouyi (元亨利貞 and the verdicts 吉 凶 悔 吝 厲 无咎): in the texts of the hexagram
//! and line pages, each character of such a word gets the class `fw`, so the CSS can show them quietly. The four
//! words 元亨利貞 (and the manuscripts' forms of them: 享 and Shanghai's 卿 for 亨, Shanghai's 𥝢 for 利) get also
//! `fw-four` and one of `fw-yuan`, `fw-heng`, `fw-li`, `fw-zhen`, for an emphasis of their own.
//! Works on the html made by the markdown mapper, where every Chinese character is its own `zh-elt` element.
//! The patterns are all here, in one place.

/** the words, longest first where they overlap; a character is marked only inside one of these */
const WORDS: &[&str] = &[
  "元永貞", "元羕貞", "元亨", "元享", "元卿", "元吉", // 元 only with these (not in 元夫…); Shanghai writes 羕 for 永
  "无咎", "無咎", "亡咎",
  // the manuscripts write 享 (Mawangdui…) and 卿 (Shanghai) for 亨, and Shanghai 𥝢 for 利 (as the link [[𥝢-sh]],
  // which the mapper gives the class of the character it shows)
  "亨", "享", "卿", "利", "𥝢", "貞", "吉", "凶", "悔", "吝", "閵", "厲",
];

/** which of the four words 元亨利貞 a character writes, if any (in the formulas of WORDS; see also `four_page`) */
fn four(c: char) -> Option<&'static str>
{
  match c
  {
    '元' => Some("yuan"),
    '亨' | '享' | '卿' => Some("heng"),
    '利' | '𥝢' => Some("li"),
    '貞' => Some("zhen"),
    _ => None,
  }
}

/**
 * the class of a wikilink to the page of one of the four words or of a manuscript's form of it (元, 亨, 享, 卿, 利,
 * 𥝢-sh, 貞), so a translation can mark the word it renders: `[[元|primordial]]` (`page` is the name in the link)
 */
pub fn four_page(page: &str) -> Option<String>
{
  let name = page.rsplit('/').next().unwrap_or(page);
  let mut cs = name.chars();
  let c = cs.next()?;
  match cs.as_str()
  {
    "" | "-sh" | "-mw" => four(c).map(|w| format!("fw-four fw-tr fw-{}", w)),
    _ => None,
  }
}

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

/** the text of an html fragment, without the tags and the pinyin (`<rp>…</rp>`, and the `<span class="py…">…</span>`
 * written after a run of characters, see input/markdown/mapper.rs `run_pinyin`) */
fn visible_text(html: &str) -> String
{
  let mut out = String::new();
  let mut rest = html;
  loop
  {
    let (k, close) = match (rest.find("<rp>"), rest.find("<span class=\"py")) {
      (Some(a), Some(b)) if b < a => (b, "</span>"),
      (Some(a), _) => (a, "</rp>"),
      (None, Some(b)) => (b, "</span>"),
      (None, None) => break,
    };
    out.push_str(&rest[..k]);
    rest = rest[k..].find(close).map(|e| &rest[k + e + close.len()..]).unwrap_or("");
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

/** the html with the class `fw` on every character of a structuring word (and `fw-four fw-…` on 元亨利貞) */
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
  for (k, (at, c, _)) in cs.iter().enumerate()
  {
    if !marked[k] { continue; }
    out.push_str(&html[from..*at]);
    out.push_str("fw ");
    if let Some(w) = four(*c) { out.push_str("fw-four fw-"); out.push_str(w); out.push(' '); }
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
      if c.starts_with("fw fw-four ") { ch } else if c.starts_with("fw ") { '*' } else { '.' }
    }).collect()
  }

  #[test]
  fn words()
  {
    // the four: their own letter; the verdicts: *
    assert_eq!(marks("元亨，利貞"), "元亨利貞");
    assert_eq!(marks("黃裳元吉"), "..元*");
    assert_eq!(marks("九二：元夫"), "...."); // 元 alone is not marked
    assert_eq!(marks("王用亨于岐山"), "......");
    assert_eq!(marks("鍵元享利貞"), ".元享利貞");
    assert_eq!(marks("无不利，无咎"), "..利**");
    assert_eq!(marks("无，咎"), "..");
    // Shanghai: 卿 for 亨, 𥝢 for 利, 羕 for 永
    assert_eq!(marks("亡忘元卿𥝢貞"), "..元卿𥝢貞");
    assert_eq!(marks("元羕貞吉"), "元*貞*");
    assert_eq!(marks("元永貞"), "元*貞");
  }

  /** Shanghai's 𥝢, written as the link [[𥝢-sh]] (an `a.zh-elt` with the class of 𥝢 and the character as text) */
  #[test]
  fn link()
  {
    let link = "<a class=\"zh-elt utf153442\" data-tooltip=\"x\" href=\"/pt-br/chinese/usage/𥝢-sh.html\">𥝢</a>";
    let html = format!("{}{}{}{}", el('元'), el('卿'), link, el('貞'));
    assert_eq!(super::mark(&html).matches("fw fw-four").count(), 4);
    assert!(super::mark(&html).contains("class=\"fw fw-four fw-li zh-elt utf153442\""));
  }

  /** a word with a page (幽人, an `a.zh-word` around its characters) does not hide the formula after it */
  #[test]
  fn word_link()
  {
    let word = format!("<a class=\"zh-word zhw-24189-20154\" href=\"/x\" data-tooltip=\"x\"><ruby lang=\"zh-Hant\">{}{}<rp>yōu rén</rp></ruby></a>", el('幽'), el('人'));
    let out = super::mark(&format!("{}{}{}", word, el('貞'), el('吉')));
    assert!(out.contains("class=\"zh-word zhw-24189-20154\""));
    assert_eq!(out.matches("class=\"fw ").count(), 2);
    assert!(out.contains("class=\"fw fw-four fw-zhen zh-elt utf35998\""));
  }

  #[test]
  fn classes()
  {
    let out = super::mark(&text("元亨吉"));
    assert!(out.contains("class=\"fw fw-four fw-yuan zh-elt"));
    assert!(out.contains("class=\"fw fw-four fw-heng zh-elt"));
    assert!(out.contains("class=\"fw zh-elt"));
  }

  #[test]
  fn pages()
  {
    use super::four_page;
    assert_eq!(four_page("元").as_deref(), Some("fw-four fw-tr fw-yuan"));
    assert_eq!(four_page("卿").as_deref(), Some("fw-four fw-tr fw-heng"));
    assert_eq!(four_page("𥝢-sh").as_deref(), Some("fw-four fw-tr fw-li"));
    assert_eq!(four_page("chinese/貞").as_deref(), Some("fw-four fw-tr fw-zhen"));
    assert_eq!(four_page("元亨利貞"), None);
    assert_eq!(four_page("吉"), None);
    assert_eq!(four_page("貞 - occurrences"), None);
  }
}
