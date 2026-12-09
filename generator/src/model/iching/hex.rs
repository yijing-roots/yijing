
use std::collections::HashMap;

use serde::Deserialize;

use crate::model::{BasePage, MultiLang, iching::sources::MultiSourceLang};

#[derive(Deserialize, Debug)]
pub struct HexPage
{
  #[serde(flatten)]
  pub base: BasePage,

  /** if this is a main hexagram, the sequence number */
  pub seq: Option<SeqNumber>,
  /** if this is a main hexagram, the name associated with it */
  pub name: Option<MultiSourceLang>,

  /** the judgement (易經) */
  pub zhouyi: MultiSourceLang,
  /** the commentary (彖傳) */
  pub tuanzhuan: MultiSourceLang,
  /** the image (象傳) */
  pub xiangzhuan: Option<MultiSourceLang>,
  /** Shuo Gua - Trigram Discussion (說卦) (only main hexagram) */
  pub shuogua: Option<MultiSourceLang>,
  /** Xu Gua - commentary on the sequence of the hexagrams (序卦) (only main hexagram) */
  pub xugua: Option<MultiSourceLang>,
  /** Za Gua - commentary on the paired hexagrams (雜卦) (only main hexagram) */
  pub zagua: Option<MultiSourceLang>,
  /** Wenyan Zhuan - commentary on the words - only available for hex1 and hex2 */
  pub wenyan: Option<MultiSourceLang>,

  /** variant readings recorded by the commentaries and collations: source, received text, variant, reference */
  #[serde(default)]
  pub variants: Vec<Variant>,

  /** interpretations of the meaning */
  #[serde(default)]
  pub interpretations: HashMap<String, MultiLang>,
}

#[derive(Deserialize, Debug)]
pub struct Variant
{
  /** the source (markdown: a wikilink to its page) */
  pub s: String,
  /** the received text */
  pub r: String,
  /** what the source has instead */
  pub v: String,
  /** where it was found */
  #[serde(default)]
  pub p: Option<String>,
}

#[derive(Deserialize, Debug)]
pub struct SeqNumber
{
  pub kingwen: u8,
  pub fuxi: u8,
  pub utf: String,
  /** taken from http://www.ciolek.com/spec/sivin-hexagrams.html */
  #[serde(alias = "mw")]
  pub mawangdui: u8,
}