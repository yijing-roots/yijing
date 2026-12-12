//! A source named only by its Chinese title (說文, 韓詩外傳…) in the lines of a block becomes the link to its
//! page in content/sources ([[Shuowen Jiezi]]): the same rule as research/tools/srcnames.py `convert_line`
//! (which the old charpage.py applied to its blocks), with the same table. Keep the two tables alike.

use std::sync::OnceLock;

use regex::Regex;

pub const NAMES: &[(&str, &str)] = &[
  ("說文解字注", "Duanzhu Shuowen"), ("段注", "Duanzhu Shuowen"),
  ("說文解字", "Shuowen Jiezi"), ("說文", "Shuowen Jiezi"),
  ("爾雅", "Erya"), ("釋名", "Shiming"), ("廣雅", "Guangya"), ("方言", "Fangyan"), ("玉篇", "Yupian"),
  ("廣韻", "Guangyun"), ("集韻", "Jiyun"), ("康熙字典", "Kangxi Zidian"), ("漢語大字典", "Hanyu Da Zidian"),
  ("一切經音義", "Yiqiejing Yinyi"), ("汗簡", "Hanjian"), ("古文四聲韻", "Guwen Sishengyun"),
  ("集篆古文韻海", "Jizhuan Guwen Yunhai"),
  ("彖傳", "Tuanzhuan"), ("象傳", "Xiangzhuan"), ("繫辭傳", "Xici"), ("繫辭", "Xici"), ("說卦", "Shuogua"),
  ("序卦", "Xugua"), ("雜卦", "Zagua"), ("文言", "Wenyan"), ("十翼", "Ten Wings"),
  ("二三子問", "Ersanzi wen"), ("繆和", "Miao He"), ("昭力", "Zhao Li"), ("易之義", "Yi zhi yi"),
  ("春秋左氏傳", "Zuozhuan"), ("左氏傳", "Zuozhuan"), ("左傳", "Zuozhuan"), ("國語", "Guoyu"),
  ("詩經", "Shijing"), ("毛詩", "Shijing"), ("毛傳", "Mao Zhuan"), ("尚書", "Shangshu"), ("周禮", "Zhouli"),
  ("禮記", "Liji"), ("儀禮", "Yili"), ("史記", "Shiji"), ("漢書", "Hanshu"), ("後漢書", "Hou Hanshu"),
  ("白虎通", "Baihutong"), ("淮南子", "Huainanzi"), ("莊子", "Zhuangzi"), ("論語", "Lunyu"), ("孟子", "Mengzi"),
  ("荀子", "Xunzi"), ("呂氏春秋", "Lushi Chunqiu"), ("墨子", "Mozi"), ("韓非子", "Hanfeizi"), ("管子", "Guanzi"),
  ("老子", "Laozi"), ("道德經", "Laozi"), ("公羊傳", "Gongyang Zhuan"), ("穀梁傳", "Guliang Zhuan"),
  ("戰國策", "Zhanguo Ce"), ("晏子春秋", "Yanzi Chunqiu"), ("說苑", "Shuoyuan"), ("新序", "Xinxu"),
  ("韓詩外傳", "Hanshi Waizhuan"), ("春秋繁露", "Chunqiu Fanlu"), ("鹽鐵論", "Yantielun"), ("論衡", "Lunheng"),
  ("法言", "Fayan"), ("潛夫論", "Qianfu Lun"), ("山海經", "Shanhaijing"), ("楚辭", "Chuci"), ("孝經", "Xiaojing"),
  ("文選", "Wenxuan"),
  ("周易正義", "Zhouyi Zhengyi"), ("周易集解", "Zhouyi Jijie"), ("周易本義", "Zhouyi Benyi"),
  ("經典釋文", "Jingdian Shiwen"), ("毛詩正義", "Maoshi Zhengyi"), ("伊川易傳", "Yichuan Yizhuan"),
  ("程傳", "Yichuan Yizhuan"), ("歸藏", "Guicang"), ("子夏傳", "Zixia Zhuan"), ("九家易", "Jiujia Yi"),
];
/** the Mawangdui commentaries, written "[[Mawangdui Yizhuan]] (二三子問)" by the older charpage.py */
const MWD: &[(&str, &str)] = &[("二三子問", "Ersanzi wen"), ("繫辭", "Mawangdui Xici"), ("衷", "Yi zhi yi"), ("易之義", "Yi zhi yi"),
  ("要", "Yao"), ("繆和", "Miao He"), ("昭力", "Zhao Li")];

fn page(name: &str) -> &'static str { NAMES.iter().find(|(k, _)| *k == name).map(|(_, v)| *v).unwrap_or("") }

/** a Chinese character (as srcnames.py's HAN, whose class also takes the hyphen in) or Chinese punctuation */
fn bad(c: char) -> bool
{
  let u = c as u32;
  c == '-' || (0x2E80..=0x2FFF).contains(&u) || u == 0x3005 || u == 0x3007 || (0x3021..=0x3029).contains(&u)
    || (0x3038..=0x303B).contains(&u) || (0x3400..=0x4DBF).contains(&u) || (0x4E00..=0x9FFF).contains(&u)
    || (0xF900..=0xFAFF).contains(&u) || (0x20000..=0x3FFFF).contains(&u)
    // punctuation: 　、。〃 〆 〈…〠 〰…〷 〼…〿 and the fullwidth forms
    || (0x3000..=0x3004).contains(&u) || u == 0x3006 || (0x3008..=0x3020).contains(&u) || (0x3030..=0x3037).contains(&u)
    || (0x303C..=0x303F).contains(&u) || (0xFF00..=0xFFEF).contains(&u)
}

struct Res { mwd: Regex, redundant: Regex, name: Regex, mask: Regex, head: Regex }

fn res() -> &'static Res
{
  static R: OnceLock<Res> = OnceLock::new();
  R.get_or_init(|| {
    let mut names: Vec<&str> = NAMES.iter().map(|(k, _)| *k).collect();
    names.sort_by(|a, b| b.chars().count().cmp(&a.chars().count()));
    let alt = names.iter().map(|n| regex::escape(n)).collect::<Vec<_>>().join("|");
    let mwd = MWD.iter().map(|(k, _)| regex::escape(k)).collect::<Vec<_>>().join("|");
    Res {
      mwd: Regex::new(&format!(r"\[\[Mawangdui Yizhuan\]\] \(({})\)", mwd)).unwrap(),
      redundant: Regex::new(&format!(r"《?({})》? \(\[\[([^\]|]+)\]\](\)|, )", alt)).unwrap(),
      name: Regex::new(&format!(r"(《?)({})(》?)", alt)).unwrap(),
      mask: Regex::new(r"\[\[[^\]]*\]\]|\]\([^)]*\)|`[^`]*`|<[^>]*>|\{[^{}]*@[^{}]*\}|「[^」]*」|『[^』]*』|“[^”]*”").unwrap(),
      head: Regex::new(r"^\s*[*-] \*\*$").unwrap(),
    }
  })
}

fn prev_char(s: &str, i: usize) -> Option<char> { s[..i].chars().next_back() }

pub fn convert_line(line: &str) -> String
{
  let r = res();
  let line = r.mwd.replace_all(line, |c: &regex::Captures| {
    format!("[[{}]]", MWD.iter().find(|(k, _)| *k == &c[1]).map(|(_, v)| *v).unwrap_or(""))
  }).into_owned();
  // "說文 ([[Shuowen Jiezi]])" / "說文 ([[Shuowen Jiezi]], p.3)": the link was already there
  let mut out = String::new();
  let mut last = 0;
  let mut pos = 0;
  while let Some(c) = r.redundant.captures_at(&line, pos)
  {
    let m = c.get(0).unwrap();
    if prev_char(&line, m.start()).map_or(false, bad)
    {
      // Python's look-behind: no match may start here; try from the next character
      pos = m.start() + line[m.start()..].chars().next().map_or(1, |ch| ch.len_utf8());
      continue;
    }
    let p = page(&c[1]);
    if &c[2] == p
    {
      out.push_str(&line[last..m.start()]);
      out.push_str(&if &c[3] == ")" { format!("[[{}]]", p) } else { format!("[[{}]] (", p) });
      last = m.end();
    }
    pos = m.end();
    if pos >= line.len() { break; }
  }
  out.push_str(&line[last..]);
  let line = out;

  let masked: Vec<(usize, usize)> = r.mask.find_iter(&line).map(|m| (m.start(), m.end())).collect();
  let mut out = String::new();
  let mut last = 0;
  for c in r.name.captures_iter(&line)
  {
    let m = c.get(0).unwrap();
    let (s, e) = (m.start(), m.end());
    if masked.iter().any(|(a, b)| *a <= s && s < *b) || s < last { continue; }
    let p = page(&c[2]);
    let (open, close) = (!c[1].is_empty(), !c[3].is_empty());
    if prev_char(&line, s).map_or(false, bad) { continue; }
    if open && !close { continue; }
    let nxt = line[e..].chars().next();
    let mut colon = false;
    if nxt == Some('：') && close { colon = true; } else if nxt.map_or(false, bad) { continue; }
    if !open && close { continue; }
    // the head of a commentary bullet, **子夏傳** (via [[Jingdian Shiwen]]): a label
    if r.head.is_match(&line[..s]) && line[e..].starts_with("**") { continue; }
    // a gloss right after its own link: [[Shuowen Jiezi]] (說文)
    if let Some(before) = line[..s].strip_suffix(" (")
    {
      let b = before.trim_end_matches('*');
      if before.len() - b.len() <= 2 && b.ends_with(&format!("[[{}]]", p)) { continue; }
    }
    // a label right before its own link: **二三子問** ([[Ersanzi wen]], col. 3)
    let after = line[e..].trim_start_matches('*');
    if line[e..].len() - after.len() <= 2 && after.starts_with(" ([[")
    {
      let inner = &after[4..];
      if let Some(end) = inner.find("]]") { let l = &inner[..end]; if l == p || (l.starts_with("Mawangdui ") && !l.contains(']')) { continue; } }
    }
    out.push_str(&line[last..s]);
    out.push_str(&format!("[[{}]]", p));
    if colon { out.push_str(": "); }
    last = e + if colon { '：'.len_utf8() } else { 0 };
  }
  out.push_str(&line[last..]);
  out
}

#[cfg(test)]
mod tests
{
  use super::convert_line;

  #[test]
  fn names()
  {
    assert_eq!(convert_line("    * [[Hex52L3]]: 夤 → 𦟘 — 韓詩外傳, p.366; [[Jingdian Shiwen]] (鄭本), p.366"),
      "    * [[Hex52L3]]: 夤 → 𦟘 — [[Hanshi Waizhuan]], p.366; [[Jingdian Shiwen]] (鄭本), p.366");
    assert_eq!(convert_line("x) 古文四聲韻, dinastia Song, forma de 塞 ([[Zi Tools]] 1)"), "x) [[Guwen Sishengyun]], dinastia Song, forma de 塞 ([[Zi Tools]] 1)");
    // touching Chinese: stays
    assert_eq!(convert_line("[[Zhouyi Jijie]] (崔憬引《子夏傳》), p.56"), "[[Zhouyi Jijie]] (崔憬引《子夏傳》), p.56");
    assert_eq!(convert_line("o 《說文》：x"), "o [[Shuowen Jiezi]]: x");
    assert_eq!(convert_line("說文 ([[Shuowen Jiezi]], p.3)"), "[[Shuowen Jiezi]] (p.3)");
    assert_eq!(convert_line("[[Shuowen Jiezi]] (說文) e 「說文」"), "[[Shuowen Jiezi]] (說文) e 「說文」");
    assert_eq!(convert_line("* **子夏傳** (via x)"), "* **子夏傳** (via x)");
    assert_eq!(convert_line("**二三子問** ([[Ersanzi wen]], col. 3)"), "**二三子問** ([[Ersanzi wen]], col. 3)");
    assert_eq!(convert_line("[[Mawangdui Yizhuan]] (衷)"), "[[Yi zhi yi]]");
  }
}
