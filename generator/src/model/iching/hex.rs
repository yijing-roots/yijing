
use serde::Deserialize;

use crate::model::BasePage;

#[derive(Deserialize, Debug)]
pub struct HexPage {
  #[serde(flatten)]
  pub base: BasePage,
}