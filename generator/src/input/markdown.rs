use itertools::Either;
use pulldown_cmark::{CowStr, Event, Parser};
use std::{collections::HashSet, iter::Peekable, ops::Range, str::CharIndices};
use maud::{PreEscaped, html};

use crate::{db::{DB, PageOrRef}, model::Language};

fn is_chinese(c: char) -> bool 
{
    match c {
        // CJK Unified Ideographs (The main block)
        '\u{4E00}'..='\u{9FFF}' => true,
        // CJK Unified Ideographs Extension A
        '\u{3400}'..='\u{4DBF}' => true,
        // CJK Unified Ideographs Extension B-I (Astral planes)
        '\u{20000}'..='\u{323AF}' => true,
        // CJK Compatibility Ideographs
        '\u{F900}'..='\u{FAFF}' => true,
        _ => false,
    }
}

enum MarkdownExt 
{
  ChineseChar(char)
}

struct MarkdownExtIter<'a> 
{
  text: Peekable<CharIndices<'a>>,
  escaping: bool,
}

impl<'a> MarkdownExtIter<'a>
{
  pub fn new(text: &'a str ) -> Self
  {
    MarkdownExtIter { text: text.char_indices().peekable(), escaping: false }
  }
}

impl<'a> Iterator for MarkdownExtIter<'a>
{
  type Item = (MarkdownExt, Range<usize>);

  fn next(&mut self) -> Option<Self::Item> 
  {
    while let Some((i, c)) = self.text.next() 
    {
      if self.escaping
      {
        self.escaping = false;
        continue;
      }

      match c 
      {
        '\\' => {
          self.escaping = true;
        }

        _ => {
          if is_chinese(c)
          {
            return Some((MarkdownExt::ChineseChar(c), i..i+c.len_utf8()))
          }
        }
      }
    }

    None
  }
}

fn transform_text(db: &DB, lang: Language, chinese_chars: &mut HashSet<char>, text: &str) -> Option<Vec<Event<'static>>> 
{
  let mut ret_vec = Vec::new();
  let mut start = 0;
  macro_rules! advance
  {
    ($range:expr) => {
      if start != $range.start
      {
        ret_vec.push(Event::Text(CowStr::Boxed(text[start..$range.start].to_string().into_boxed_str())));
      }

      #[allow(unused_assignments)]
      {
        start = $range.end;
      }
    }
  }

  for (ext, range) in MarkdownExtIter::new(text)
  {
    match ext {
      MarkdownExt::ChineseChar(chr) => {
        chinese_chars.insert(chr);

        let mut tmp = [0u8; 4];
        let char_string = chr.encode_utf8(&mut tmp);
        match db.query_page(&char_string)
        {
          Some(PageOrRef::Page(page)) => {
            advance!(range);

            let name =
              if let Some(romanization) = &page.romanization 
                { format!("<ruby>{}<rp>{}</rp></ruby>", chr, romanization) }
              else
                { char_string.to_owned() };

            let content = match page.title.get(lang) {
                Some(v) => {
                  let location = lang.as_str().to_owned() + "/" + &page.path.join("/");
                  (html! { a href={(location)} data-tooltip={(v)} { (PreEscaped(name)) } }).into_string()
                }
                _ => name
              };
            ret_vec.push(Event::InlineHtml(CowStr::Boxed(content.into_boxed_str())))
          }
          _ => {}
        }
      }
    }
  }

  if ret_vec.is_empty()
  {
    return None;
  }

  let last_range = text.len()..text.len()+1;
  advance!(last_range);

  return Some(ret_vec);
}

pub fn transform_markdown(db: &DB, lang: Language, chinese_chars: &mut HashSet<char>, raw_md: &str) -> String 
{
  let parser = Parser::new(raw_md).into_offset_iter();
    
    let transformed = parser.flat_map(|(event, range)| match event {
        Event::Text(_) => {
          // transform_text(text.as_ref())
          match transform_text(db, lang, chinese_chars, &raw_md[range]) {
            None => 
              Either::Left(std::iter::once(event)),
            Some(vec) =>
              Either::Right(vec.into_iter())
          }
        }
        _ => Either::Left(std::iter::once(event)),
    });

    let mut html_output = String::new();
    pulldown_cmark::html::push_html(&mut html_output, transformed);
    html_output
}