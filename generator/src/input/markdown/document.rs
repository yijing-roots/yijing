use std::collections::HashMap;


pub struct Document
{
  footnotes: HashMap<String, FootNote>,
}

struct FootNote
{
  index: usize,
  backrefs: usize,
}

impl Document
{
  pub fn new() -> Self
  {
    Self {
      footnotes: HashMap::new()
    }
  }

  pub fn footnote_idx(&mut self, id: &str, increment: bool) -> usize
  {
    let len = self.footnotes.len();
    let ret = self.footnotes.entry(id.to_owned())
      .or_insert(FootNote { index: len + 1, backrefs: 0 });
    if increment
    {
      ret.backrefs += 1;
    }

    ret.index
  }
}