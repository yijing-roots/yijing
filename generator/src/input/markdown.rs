use itertools::Either;
use pulldown_cmark::{CowStr, Event, LinkType, Options, Parser, Tag, TagEnd};
use std::{collections::HashSet, iter::{Once, Peekable}, ops::Range, str::CharIndices, vec};
use maud::{PreEscaped, html};

use crate::{db::{DB, PageOrRef}, error, model::Language, output::{FilePositionData, Pos}, utils::absolute_adress_of_page};

type EitherOnceOrMulti<T> = Either<Once<T>, vec::IntoIter<T>>;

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
  ChineseChar(char),
  NormalChar(char),
  Div(String),
  CiteStart,
  CiteEnd,
}

pub struct Transformer<'a>
{
  db: &'a DB,
  lang: Language,
  fpos: FilePositionData,
  path: String,
  offset: usize,

  div_stack: Vec<(&'static str, usize)>,
}

struct MarkdownExtIter<'a>
{
  text: Peekable<CharIndices<'a>>,
  escaping: bool,
  last_pos: usize,
  in_cite: bool,
  first_char_in_line: bool,
}

impl<'a> MarkdownExtIter<'a>
{
  pub fn new(text: &'a str ) -> Self
  {
    MarkdownExtIter { text: text.char_indices().peekable(), escaping: false, last_pos: 0, in_cite: false, first_char_in_line: true }
  }
}

impl<'a> MarkdownExtIter<'a>
{
  fn next_name_or_linebreak(&mut self) -> Option<String>
  {
    let mut start = false;
    let mut name = String::new();
    while let Some((_, c)) = self.text_next()
    {
      if !start
      {
        if c == '\n'
        {
          return None;
        }

        if c.is_whitespace()
        {
          continue;
        }

        start = true;
      } else if c.is_whitespace() {
        break;
      }

      name.insert(name.len(), c);
    }

    Some(name)
  }

  fn text_next(&mut self) -> Option<(usize, char)>
  {
    self.text.next().map(|(pos, chr)| {
      self.last_pos = pos + chr.len_utf8();
      if chr == '\n' || chr == '\r'
      {
        self.first_char_in_line = true;
      } else if self.first_char_in_line && !chr.is_whitespace() {
        self.first_char_in_line = false;
      }

      (pos, chr)
    })
  }
}

impl<'a> Iterator for MarkdownExtIter<'a>
{
  type Item = (MarkdownExt, Range<usize>);

  fn next(&mut self) -> Option<Self::Item>
  {
    let was_first_char = self.first_char_in_line;
    while let Some((i, c)) = self.text_next()
    {
      if self.escaping
      {
        self.escaping = false;
        return Some((MarkdownExt::NormalChar(c), i-1..i+c.len_utf8()));
      }

      if self.in_cite && self.first_char_in_line
      {
        self.in_cite = false;
        return Some((MarkdownExt::CiteEnd, i..i));
      }

      match c
      {
        '\\' =>
        {
          self.escaping = true;
        }

        '^' =>
        {
          if was_first_char && !self.in_cite
          {
            self.in_cite = true;
            return Some((MarkdownExt::CiteStart, i..(i+1)));
          }
        }

        ':' if self.text.peek().map(|v| v.1 == ':') == Some(true) =>
        {
          self.text_next(); // consume second :
          if self.text.peek().map(|v| v.1 == ':') == Some(true)
          {
            self.text_next();
            // start parsing div
            let name = self.next_name_or_linebreak();
            return Some((MarkdownExt::Div(name.unwrap_or(String::new())), i..self.last_pos))
          } else {
            // consider it an escaped ::
            return Some((MarkdownExt::NormalChar(':'), i..self.last_pos));
          }
        }

        _ =>
        {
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
      offset,
      div_stack: Vec::new(),
    }
  }

  pub fn transform_markdown(&mut self, chinese_chars: &mut HashSet<char>, raw_md: &str) -> String
  {
    let parser = Parser::new_ext(raw_md,
      Options::ENABLE_TABLES | Options::ENABLE_FOOTNOTES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS |
      Options::ENABLE_SMART_PUNCTUATION | Options::ENABLE_HEADING_ATTRIBUTES | Options::ENABLE_GFM | Options::ENABLE_SUPERSCRIPT |
      Options::ENABLE_SUBSCRIPT | Options::ENABLE_WIKILINKS).into_offset_iter();

    let mut next_heading = None;
    let mut ignore_until = None;
    let mut is_cite = false;
    let transformed = parser.flat_map(|(event, mut range)| {
      if let Some(to_ignore) = ignore_until
      {
        match event
        {
          Event::End(tag_end) =>
            if tag_end == to_ignore
            {
              ignore_until = None;
            }
          _ => {
            return Either::Right(Vec::new().into_iter());
          }
        }
      }

      match &event {
        Event::Start(Tag::Heading { id, .. }) => {
          if id.is_none() {
            next_heading = Some(event);
            Either::Right(Vec::new().into_iter())
          } else {
            Either::Left(std::iter::once(event))
          }
        }

        Event::Text(tx) => {
          if is_cite
          {
            range.start += 1;
          }

          let mut events = Vec::new();
          if let Some(Event::Start(Tag::Heading { level, classes, attrs , id: _id})) = std::mem::replace(&mut next_heading, None)
          {
            events.push(Event::Start(Tag::Heading { level, id: Some(CowStr::from(&raw_md[range.clone()])), classes, attrs }))
          }

          match self.text(chinese_chars, &raw_md[range])
          {
            None =>
            {
              if is_cite
              {
                events.push(Event::Text(tx.trim_start_matches('^').to_owned().into()));
              } else {
                events.push(event);
              }
            }

            Some(mut vec) =>
            {
              events.append(&mut vec);
            }
          }

          Either::Right(events.into_iter())
        }

        Event::Start(Tag::Link {
          link_type: LinkType::WikiLink { has_pothole },
          dest_url,
          title,
          id
        }) => {
          if let Some((link, ignore)) = self.wikilink(range.clone(), &dest_url, &title, &id, *has_pothole)
          {
            if ignore
            {
              ignore_until = Some(TagEnd::Link);
            }

            link
          } else {
            error!("{}: invalid wikilink reference {}", self.mk_pos(range), dest_url);
            Either::Left(std::iter::once(Event::InlineHtml(("<a class=\"broken\">").into())))
          }
        }

        Event::Start(Tag::Link { title, ..}) if raw_md[range.start..range.end].contains("[^") => {
          is_cite = true;
          Either::Right(vec![Event::InlineHtml("<cite>".into()), event].into_iter())
        }

        Event::End(TagEnd::Link) if is_cite => {
          is_cite = false;
          Either::Right(vec![event, Event::InlineHtml("</cite>".into())].into_iter())
        }

        _ => {
          Either::Left(std::iter::once(event))
        }
      }
    });

    let mut html_output = String::new();
    pulldown_cmark::html::push_html(&mut html_output, transformed);

    while let Some((name, pos)) = self.div_stack.pop()
    {
      error!("{}: unterminated {}", self.mk_pos(pos..raw_md.len()), name);
    }

    html_output
  }

  fn text(&mut self, chinese_chars: &mut HashSet<char>, text: &str) -> Option<Vec<Event<'static>>>
  {
    let mut ret_vec = Vec::new();
    let mut start = 0;
    macro_rules! advance
    {
      ($range:expr) => {
        if start != $range.start
        {
          ret_vec.push(Event::Text(CowStr::Boxed(text[start..$range.start].to_string().into_boxed_str()))); }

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
          let cls = format!("utf{}", chr as u32);
          match self.db.query_page(&char_string)
          {
            Some(PageOrRef::Page(page)) => {
              advance!(range);

              let mut name =
                if let Some(inline_img) = &page.inline_img {
                  format!("<img class=\"inline-img\" src=\"{}\" />", inline_img)
                } else {
                  char_string.to_owned()
                };

              if let Some(pinyin) = &page.pinyin
              {
                name = format!("<ruby lang=\"zh-Hant\">{}<rp>{}</rp></ruby>", name, pinyin);
              }

              let content = match (page.is_empty, page.title.get(self.lang)) {
                  (false, Some(v)) => {
                    let location = absolute_adress_of_page(page, self.lang);
                    (html! { a.zh-elt.(cls) href={(location)} lang="zh-Hant" data-tooltip={(v)} { (PreEscaped(name)) } }).into_string()
                  }
                  (true, Some(v)) => {
                    let location = absolute_adress_of_page(page, self.lang);
                    (html! { span.zh-elt.(cls) href={(location)} lang="zh-Hant" data-tooltip={(v)} { (PreEscaped(name)) } }).into_string()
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

        MarkdownExt::NormalChar(chr) =>
        {
          advance!(range);
          ret_vec.push(Event::Text(CowStr::Boxed(chr.to_string().into_boxed_str())))
        }

        MarkdownExt::Div(name) =>
        {
          advance!(range);
          if name.is_empty()
          {
            if let Some((divname, _)) = self.div_stack.pop()
            {
              ret_vec.push(Event::InlineHtml(CowStr::Boxed(format!("</{}>", divname).into_boxed_str())))
            }
          } else {
            let name = match name.as_str() {
              "caption" => "caption",
              "figcaption" => "figcaption",
              _ => "div"
            };
            ret_vec.push(Event::InlineHtml(CowStr::Boxed(format!("<{}>", name).into_boxed_str())));

            self.div_stack.push((name, range.start));
          }
        }

        MarkdownExt::CiteStart =>
        {
          advance!(range);
          ret_vec.push(Event::InlineHtml(CowStr::from("<cite>")));
        }

        MarkdownExt::CiteEnd =>
        {
          advance!(range);
          ret_vec.push(Event::InlineHtml(CowStr::from("</cite>")));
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

  fn wikilink<'b>(&self, range: Range<usize>, dest_url: &CowStr<'b>, title: &CowStr<'b>, id: &CowStr<'b>, has_pothole: bool) -> Option<(EitherOnceOrMulti<Event<'b>>, bool)>
  {
    if dest_url.starts_with('#')
    {
      let ev = Event::Start(Tag::Link {
        link_type: LinkType::Inline,
        dest_url: dest_url.clone(),
        title: title.clone(),
        id: id.clone()
      });

      return if has_pothole {
        Some((Either::Left(std::iter::once(ev).into_iter()), false))
      } else {
        Some((Either::Right(vec![ev, Event::Text(dest_url[1..].to_owned().into())].into_iter()), true))
      }
    }

    if let Some(v) = self.db.query_page(dest_url.as_ref())
    {
      match v
      {
        PageOrRef::Index(index) => {
          error!("{}: Ambiguous reference to {}: It can reference the following pages: {}", self.mk_pos(range), dest_url, index.join(", "));
          return None;
        }
        PageOrRef::Page(page) => {
          let (title, should_include_title) = if has_pothole && title.len() > 0 {
            (title.clone(), false)
          } else {
            if let Some(title) = page.title.get(self.lang) {
              (title.to_owned().into(), true)
            } else {
              error!("{}: Page {} is not available in language {}", self.mk_pos(range), dest_url, self.lang);
              return None;
            }
          };
          let ev = Event::Start(Tag::Link {
            link_type: LinkType::Inline,
            dest_url: absolute_adress_of_page(page, self.lang).into(),
            title: title.clone(),
            id: id.clone()
          });

          if let Some(img) = &page.inline_img
          {
            return Some((Either::Right(vec![ev, Event::InlineHtml(format!("<img class=\"inline-img\" src=\"{}\" />", img).into())].into_iter()), true));
          } else if should_include_title {
            return Some((Either::Right(vec![ev, Event::Text(title)].into_iter()), true))
          } else {
            return Some((Either::Left(std::iter::once(ev)), false));
          }
        }
      }
    } else {
      error!("{}: Could not find reference to {}", self.mk_pos(range), dest_url);
    }

    None
  }
}