use std::{iter::Peekable, ops::Range, str::CharIndices};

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

pub enum MarkdownExt
{
  ChineseChar(char),
  NormalChar(char),
  Div(String),
  CiteStart,
  CiteEnd,
}

pub struct MarkdownExtIter<'a>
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