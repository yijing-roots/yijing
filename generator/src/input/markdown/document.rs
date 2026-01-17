use std::collections::HashMap;


pub struct Document
{
  footnotes: HashMap<String, FootNote>,
}

#[derive(Clone, Copy)]
pub struct FootNote
{
  pub index: usize,
  pub backrefs: usize,
}

impl Document
{
  pub fn new() -> Self
  {
    Self {
      footnotes: HashMap::new()
    }
  }

  pub fn footnote(&mut self, id: &str, increment: bool) -> FootNote
  {
    let len = self.footnotes.len();
    let ret = self.footnotes.entry(id.to_owned())
      .or_insert(FootNote { index: len + 1, backrefs: 0 });
    if increment
    {
      ret.backrefs += 1;
    }

    *ret
  }
}