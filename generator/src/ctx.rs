use crate::model::Language;


pub struct Ctx {
  pub lang: Language,
}

impl Ctx {
  pub fn new(lang: Language) -> Self
  {
    Self { lang }
  }
}