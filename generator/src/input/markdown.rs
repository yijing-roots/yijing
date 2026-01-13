use itertools::Either;
use pulldown_cmark::{CowStr, Event, LinkType, Options, Parser, Tag};
use std::{collections::HashSet, iter::Peekable, ops::Range, str::CharIndices};
use maud::{PreEscaped, html};

use crate::{db::{DB, PageOrRef}, error, model::Language, output::{FilePositionData, Pos}, utils::absolute_adress_of_page};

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

pub struct Transformer<'a>
{
  db: &'a DB,
  lang: Language,
  fpos: FilePositionData,
  path: String,
  offset: usize,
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

impl<'a> Transformer<'a>
{
  pub fn new(db: &'a DB, lang: Language, file_contents: &str, path: String, offset: usize) -> Self
  {
    Self {
      db,
      lang,
      fpos: FilePositionData::from_contents(file_contents),
      path,
      offset
    }
  }

  pub fn transform_markdown(&self, chinese_chars: &mut HashSet<char>, raw_md: &str) -> String
  {
    let parser = Parser::new_ext(raw_md, Options::all()).into_offset_iter();
    let transformed = parser.flat_map(|(event, range)| match event {
        Event::Text(_) => {
          match self.text(chinese_chars, &raw_md[range]) {
            None =>
              Either::Left(std::iter::once(event)),
            Some(vec) =>
              Either::Right(vec.into_iter())
          }
        }

        Event::Start(Tag::Link {
          link_type: LinkType::WikiLink { has_pothole },
          dest_url,
          title,
          id
        }) => {
          if let Some(link) = self.wikilink(range.clone(), &dest_url, &title, &id, has_pothole)
          {
            Either::Left(std::iter::once(link))
          } else {
            Either::Left(std::iter::once(Event::InlineHtml(("<a class=\"broken\">").into())))
          }
        }
        _ => Either::Left(std::iter::once(event)),
    });

    let mut html_output = String::new();
    pulldown_cmark::html::push_html(&mut html_output, transformed);
    html_output
  }

  fn text(&self, chinese_chars: &mut HashSet<char>, text: &str) -> Option<Vec<Event<'static>>>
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
      match ext
      {
        MarkdownExt::ChineseChar(chr) =>
        {
          chinese_chars.insert(chr);

          let mut tmp = [0u8; 4];
          let char_string = chr.encode_utf8(&mut tmp);
          let cls = format!("u{}", chr as u32);
          match self.db.query_page(&char_string)
          {
            Some(PageOrRef::Page(page)) => {
              advance!(range);

              let name =
                if let Some(romanization) = &page.romanization
                  { format!("<ruby lang=\"zh-Hant\">{}<rp>{}</rp></ruby>", chr, romanization) }
                else
                  { char_string.to_owned() };

              let content = match page.title.get(self.lang) {
                  Some(v) => {
                    let location = absolute_adress_of_page(page, self.lang);
                    (html! { a.zh-elt.(cls) href={(location)} lang="zh-Hant" data-tooltip={(v)} { (PreEscaped(name)) } }).into_string()
                  }
                  _ => name
                };
              ret_vec.push(Event::InlineHtml(CowStr::Boxed(content.into_boxed_str())))
            }
            _ => {
              advance!(range);
              ret_vec.push(Event::InlineHtml(CowStr::Boxed(format!("<span lang=\"zh-Hant\" class=\"zh-elt {}\">{}</span>", cls, char_string).into_boxed_str())))
            }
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

  fn mk_pos(&self, range: Range<usize>) -> Pos<'_>
  {
    Pos::from_range(&self.path, (range.start + self.offset)..(range.end + self.offset), &self.fpos)
  }

  fn wikilink<'b>(&self, range: Range<usize>, dest_url: &CowStr<'b>, title: &CowStr<'b>, id: &CowStr<'b>, has_pothole: bool) -> Option<Event<'b>>
  {
    println!("dest_url {} title {} id {}", dest_url, title, id);
    if let Some(v) = self.db.query_page(dest_url.as_ref())
    {
      match v {
        PageOrRef::Index(index) => {
          error!("{}: Ambiguous reference to {}: It can reference the following pages: {}", self.mk_pos(range), dest_url, index.join(", "));
          return None;
        }
        PageOrRef::Page(page) => {
          let title = if has_pothole && title.len() > 0 {
            title.clone()
          } else {
            if let Some(title) = page.title.get(self.lang) {
              title.to_owned().into()
            } else {
              error!("{}: Page {} is not available in language {}", self.mk_pos(range), dest_url, self.lang);
              return None;
            }
          };

          return Some(Event::Start(Tag::Link {
            link_type: LinkType::Inline,
            dest_url: absolute_adress_of_page(page, self.lang).into(),
            title,
            id: id.clone()
          }));
        }
      }
    } else {
      error!("{}: Could not find reference to {}", self.mk_pos(range), dest_url);
    }

    None
  }
}

