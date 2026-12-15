use std::{iter::Peekable, ops::Range, str::CharIndices};

pub fn is_chinese(c: char) -> bool
{
  match c {
    // --- Basic Multilingual Plane (BMP) ---
    // CJK Unified Ideographs (The "Main" Block)
    '\u{4E00}'..='\u{9FFF}' => true,

    // CJK Unified Ideographs Extension A
    '\u{3400}'..='\u{4DBF}' => true,

    // CJK Compatibility Ideographs
    '\u{F900}'..='\u{FAFF}' => true,

    // Radicals & Strokes
    '\u{2E80}'..='\u{2EFF}' | // Radicals Supplement
    '\u{2F00}'..='\u{2FDF}' | // Kangxi Radicals
    '\u{31C0}'..='\u{31EF}' | // CJK Strokes
    '\u{2FF0}'..='\u{2FFF}' => true, // Ideographic Description Characters

    // --- Supplementary Ideographic Plane (Plane 2 & 3) ---

    // Extension B through I (The range you had, but specifically mapped)
    '\u{20000}'..='\u{2A6DF}' | // Ext B (U+2996D is here!)
    '\u{2A700}'..='\u{2B73F}' | // Ext C
    '\u{2B740}'..='\u{2B81F}' | // Ext D
    '\u{2B820}'..='\u{2CEAF}' | // Ext E
    '\u{2CEB0}'..='\u{2EBEF}' | // Ext F
    '\u{30000}'..='\u{3134F}' | // Ext G
    '\u{31350}'..='\u{323AF}' | // Ext H
    '\u{2EBF0}'..='\u{2EE5F}' => true, // Ext I

    // CJK Compatibility Ideographs Supplement
    '\u{2F800}'..='\u{2FA1F}' => true,

    // Extension J (Plane 3 - Unicode 16.0+)
    '\u{33400}'..='\u{342FF}' => true,
    // Extra (from PDF)
    '\u{E000}'..='\u{F8FF}' => true,
    _ => false,
  }
}

#[derive(Clone)]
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