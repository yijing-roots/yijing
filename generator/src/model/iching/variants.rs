use serde::Deserialize;
use crate::model::iching::sources::HexSource;

/** A variant reading from a source we do not transcribe in full (the sources are HexSource values). */
#[derive(Deserialize, Debug)]
pub struct Variant
{
  /** the source */
  pub s: HexSource,
  /** the edition or text inside the source (e.g. 荀 in the 釋文), optional */
  #[serde(default)]
  pub e: Option<String>,
  /** what `e` means, shown when the mouse is over it (optional) */
  #[serde(default)]
  pub et: Option<String>,
  /** the received text */
  pub r: String,
  /** what the source has instead */
  pub v: String,
  /** the date of the quotation (for `yin`: of the event and of the text), shown after `e` (optional) */
  #[serde(default)]
  pub d: Option<String>,
  /** where it was found (markdown) */
  #[serde(default)]
  pub p: Option<String>,
}
