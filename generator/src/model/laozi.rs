//! A chapter of the Laozi (content/daodejing/Daodejing NN.md): like a hexagram page, its front matter has the
//! text of each source (re, gd, mw-a, mw-b), their notes and the translations; the body has the way around.

use serde::Deserialize;

use crate::model::{BasePage, yijing::MultiSourceLang};

#[derive(Deserialize, Debug)]
pub struct LaoziPage
{
  #[serde(flatten)]
  pub base: BasePage,
  /** the chapter in each source, with `source_notes` and `translations` (see notes/conventions.md) */
  pub text: MultiSourceLang,
}
