use pulldown_cmark::{Options, Parser};
use std::{collections::HashSet, ops::{Range, RangeFrom}};

use crate::{db::DB, input::markdown::{document::Document, mapper::MarkdownMapper}, model::Language, output::{FilePositionData, Pos}};

pub struct Transformer<'a>
{
  pub(super) db: &'a DB,
  pub(super) lang: Language,
  fpos: FilePositionData,
  path: String,
  offset: usize,
  file_len: usize,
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
      file_len: file_contents.len(),
    }
  }

  pub(super) fn mk_pos(&self, range: Range<usize>) -> Pos<'_>
  {
    Pos::from_range(&self.path, (range.start + self.offset)..(range.end + self.offset), &self.fpos)
  }

  pub(super) fn mk_pos_from(&self, range: RangeFrom<usize>) -> Pos<'_>
  {
    Pos::from_range(&self.path, (range.start + self.offset)..(self.file_len), &self.fpos)
  }

  pub fn transform_markdown(&mut self, docs: &mut Document, chinese_chars: &mut HashSet<char>, raw_md: &str) -> String
  {
    let parser = Parser::new_ext(raw_md,
      Options::ENABLE_TABLES | Options::ENABLE_FOOTNOTES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS |
      Options::ENABLE_SMART_PUNCTUATION | Options::ENABLE_HEADING_ATTRIBUTES | Options::ENABLE_GFM | Options::ENABLE_SUPERSCRIPT |
      Options::ENABLE_SUBSCRIPT | Options::ENABLE_WIKILINKS).into_offset_iter();

    let iter = super::forms::FormsIter::new(MarkdownMapper::new(chinese_chars, docs, self, parser, raw_md));

    let mut html_output = String::new();
    pulldown_cmark::html::push_html(&mut html_output, iter);

    let (db, lang) = (self.db, self.lang);
    super::photos::gallery(&html_output, &|href: &str| {
      let name = super::photos::url_page_name(href)?;
      match db.query_page(&name)?
      {
        crate::db::PageOrRef::Page(p) => db.follow(p).short.as_ref()?.get(lang).map(|s| s.to_owned()),
        _ => None,
      }
    })
  }

}