use serde::Deserialize;
use std::collections::HashMap;
use crate::{ctx::Ctx, model::Language};

#[derive(Debug, Deserialize, PartialEq, Eq, Hash, Clone, Copy)]
#[serde(rename_all = "lowercase")] // Makes "Received" become "received"
pub enum HexSource
{
  /** The commonly received text */
  #[serde(alias = "si")]
  Simplified,
  /** The commonly received text */
  #[serde(alias = "re")]
  Received,
  /** Mǎwángduī Manuscripts (马王堆帛书 - 168 BCE) */
  #[serde(alias = "mw")]
  Mawangdui,
  /** Shanghai Museum Manuscript (上博楚簡 - c. 300 BCE), our own transcription
   * (Shaughnessy's is kept in content/sources/Unearthing the Changes - Xangai) */
  #[serde(alias = "sh")]
  Shanghai,
  /** Tsinghua Bie Gua (c. 300 BCE)*/
  #[serde(alias = "tsi")]
  Tsinghua,
  /** Wangjiatai Gui Cang (c. 228 BCE) */
  #[serde(alias = "wj")]
  Wangjiatai,
  /** Fuyang Zhou Yi Manuscript (Han Dynasty 阜阳汉简 - c. 165 BCE) */
  #[serde(alias = "fu")]
  Fuyang,
  /** Xiping stone classics (熹平石經, carved 175-183 CE), our own transcription of the fragments */
  #[serde(alias = "xp")]
  Xiping,
  /** Dunhuang manuscripts (敦煌寫本, Tang dynasty), our own transcription */
  #[serde(alias = "dh")]
  Dunhuang,
  /** Ma Guohan Gui Cang (馬國翰 - 1794-1857) - see page 310 The Origin and Early Development of the Zhou Changes */
  #[serde(alias = "ma")]
  MaGuohan,
  /** Tsinghua slips, 筮法 (c. 305 BCE): names of the trigrams/hexagrams */
  #[serde(alias = "tsi-sf", alias = "sf")]
  TsinghuaShifa,
  /** Mawangdui silk commentaries (168 BCE), quoting the lines */
  #[serde(alias = "mw-ezw", alias = "ezw")]
  MwErsanzi,
  #[serde(alias = "mw-xc", alias = "xc")]
  MwXici,
  #[serde(alias = "mw-zh", alias = "zh")]
  MwZhong,
  #[serde(alias = "mw-yao", alias = "yao")]
  MwYao,
  #[serde(alias = "mw-mh", alias = "mh")]
  MwMiuhe,
  #[serde(alias = "mw-zl", alias = "zl")]
  MwZhaoli,
  /** 許慎《說文解字》 (100 CE), quoting the Yi */
  #[serde(alias = "sw")]
  Shuowen,
  /** 陸德明《經典釋文》 (c. 583-589 CE), quoting the lost editions */
  #[serde(alias = "jd")]
  Shiwen,
  /** 李鼎祚《周易集解》 (Tang, c. 762 CE), quoting the Han and Wei commentators */
  #[serde(alias = "jj")]
  Jijie,
  /** 唐開成石經 (837 CE) */
  #[serde(alias = "ts")]
  TangStone,
  /** 南宋初刻本《周易注疏》 (12th c.) */
  #[serde(alias = "sn")]
  SongPrint,
  /** 阮元《周易注疏校勘記》 (c. 1808; impresso 1815-16), the variants of the old editions */
  #[serde(alias = "jk")]
  Jiaokanji,
  /** quotations of the Yi in other texts (which one is said in the variant's `e`) */
  #[serde(alias = "yin")]
  Quote,
  /** The suggested version, from the sources */
  #[serde(alias = "sg")]
  Suggested
}

impl HexSource
{
  pub const ALL: &[HexSource] = &[
    HexSource::Suggested,
    HexSource::Received,
    HexSource::Simplified,
    HexSource::Shanghai,
    HexSource::Tsinghua,
    HexSource::TsinghuaShifa,
    HexSource::Wangjiatai,
    HexSource::Mawangdui,
    HexSource::MwErsanzi,
    HexSource::MwXici,
    HexSource::MwZhong,
    HexSource::MwYao,
    HexSource::MwMiuhe,
    HexSource::MwZhaoli,
    HexSource::Fuyang,
    HexSource::Shuowen,
    HexSource::Xiping,
    HexSource::Shiwen,
    HexSource::Dunhuang,
    HexSource::Jijie,
    HexSource::TangStone,
    HexSource::SongPrint,
    HexSource::Jiaokanji,
    HexSource::MaGuohan,
    HexSource::Quote,
  ];

  pub fn alias(&self) -> &'static str
  {
    match self {
      Self::Received => "re",
      Self::Simplified => "si",
      Self::Mawangdui => "mw",
      Self::Shanghai => "sh",
      Self::Tsinghua => "tsi",
      Self::Wangjiatai => "wj",
      Self::Fuyang => "fu",
      Self::Xiping => "xp",
      Self::Dunhuang => "dh",
      Self::MaGuohan => "ma",
      Self::Suggested => "sg",
      Self::TsinghuaShifa => "tsi-sf", Self::MwErsanzi => "mw-ezw", Self::MwXici => "mw-xc", Self::MwZhong => "mw-zh",
      Self::MwYao => "mw-yao", Self::MwMiuhe => "mw-mh", Self::MwZhaoli => "mw-zl", Self::Shuowen => "sw",
      Self::Shiwen => "jd", Self::Jijie => "jj", Self::TangStone => "ts", Self::SongPrint => "sn",
      Self::Jiaokanji => "jk", Self::Quote => "yin",
    }
  }

  /** the approximate date of the source (None for the received text and for quotations, which carry
   * their own date in the variant) */
  pub fn date(&self, lang: crate::model::Language) -> Option<&'static str>
  {
    let pt = matches!(lang, crate::model::Language::PtBr);
    let (p, e) = match self {
      Self::Shanghai | Self::Tsinghua | Self::TsinghuaShifa => ("c. 300 AEC", "c. 300 BCE"),
      Self::Wangjiatai => ("séc. III AEC", "3rd c. BCE"),
      Self::Mawangdui | Self::MwErsanzi | Self::MwXici | Self::MwZhong | Self::MwYao | Self::MwMiuhe | Self::MwZhaoli => ("c. 168 AEC", "c. 168 BCE"),
      Self::Fuyang => ("c. 165 AEC", "c. 165 BCE"),
      Self::Shuowen => ("100 EC", "100 CE"),
      Self::Xiping => ("175-183 EC", "175-183 CE"),
      Self::Shiwen => ("c. 583", "c. 583"),
      Self::Dunhuang => ("séc. VII-X", "7th-10th c."),
      Self::Jijie => ("séc. VIII", "8th c."),
      Self::TangStone => ("837", "837"),
      Self::SongPrint => ("séc. XII", "12th c."),
      Self::Jiaokanji => ("1816", "1816"),
      Self::MaGuohan => ("séc. XIX", "19th c."),
      Self::Received | Self::Simplified | Self::Suggested | Self::Quote => return None,
    };
    Some(if pt { p } else { e })
  }

  pub fn to_string(&self, ctx: &Ctx) -> &'static str
  {
    match self {
      Self::Received => ctx.t.received,
      Self::Simplified => ctx.t.simplified,
      Self::Mawangdui => "Mawangdui",
      Self::Shanghai => "Shanghai",
      Self::Tsinghua => "Tsinghua",
      Self::Wangjiatai => "Wangjiatai",
      Self::Fuyang => "Fuyang",
      Self::Xiping => "Xiping",
      Self::Dunhuang => "Dunhuang",
      Self::MaGuohan => "Ma Guohan",
      Self::Suggested => ctx.t.suggested,
      // the names in Latin letters (a reader who does not read Chinese must know what is cited; the person, 2026-12-12)
      Self::TsinghuaShifa => "Tsinghua Shifa", Self::MwErsanzi => "Mawangdui Ersanzi wen", Self::MwXici => "Mawangdui Xici",
      Self::MwZhong => "Mawangdui Zhong", Self::MwYao => "Mawangdui Yao", Self::MwMiuhe => "Mawangdui Miu He",
      Self::MwZhaoli => "Mawangdui Zhao Li", Self::Shuowen => "Shuowen Jiezi", Self::Shiwen => "Jingdian Shiwen", Self::Jijie => "Zhouyi Jijie",
      Self::TangStone => "Tang Stone Classics", Self::SongPrint => "Song print", Self::Jiaokanji => "Jiaokanji", Self::Quote => "引",
    }
  }

  pub fn description(&self, ctx: &Ctx) -> &'static str
  {
    match self {
      Self::Received => ctx.t.received_desc,
      Self::Simplified => ctx.t.simplified_desc,
      Self::Mawangdui => ctx.t.mw_desc,
      Self::Shanghai => ctx.t.sh_desc,
      Self::Tsinghua => ctx.t.tsi_desc,
      Self::Wangjiatai => ctx.t.wj_desc,
      Self::Fuyang => ctx.t.fu_desc,
      Self::Xiping => ctx.t.xp_desc,
      Self::Dunhuang => ctx.t.dh_desc,
      Self::MaGuohan => ctx.t.ma_desc,
      Self::Suggested => ctx.t.suggested_desc,
      _ => self.desc_extra(ctx.t.lang == Language::PtBr),
    }
  }

  fn desc_extra(&self, pt: bool) -> &'static str
  {
    match self
    {
      Self::TsinghuaShifa => if pt { "Tiras de Tsinghua, 筮法 (c. 305 AEC): só os nomes" } else { "Tsinghua slips, 筮法 (c. 305 BCE): names only" },
      Self::MwErsanzi => if pt { "Mawangdui, comentário 二三子問 (Ersanzi wen, seda, 168 AEC), que cita as linhas" } else { "Mawangdui, the 二三子問 commentary (Ersanzi wen, silk, 168 BCE), which quotes the lines" },
      Self::MwXici => if pt { "Mawangdui, 繫辭 em seda (Xici, 168 AEC), que cita as linhas" } else { "Mawangdui, the silk 繫辭 (Xici, 168 BCE), which quotes the lines" },
      Self::MwZhong => if pt { "Mawangdui, comentário 衷 (Zhong, seda, 168 AEC), que cita as linhas" } else { "Mawangdui, the 衷 commentary (Zhong, silk, 168 BCE), which quotes the lines" },
      Self::MwYao => if pt { "Mawangdui, comentário 要 (Yao, seda, 168 AEC), que cita as linhas" } else { "Mawangdui, the 要 commentary (Yao, silk, 168 BCE), which quotes the lines" },
      Self::MwMiuhe => if pt { "Mawangdui, comentário 繆和 (Miu He, seda, 168 AEC), que cita as linhas" } else { "Mawangdui, the 繆和 commentary (Miu He, silk, 168 BCE), which quotes the lines" },
      Self::MwZhaoli => if pt { "Mawangdui, comentário 昭力 (Zhao Li, seda, 168 AEC), que cita as linhas" } else { "Mawangdui, the 昭力 commentary (Zhao Li, silk, 168 BCE), which quotes the lines" },
      Self::Shuowen => if pt { "許慎, 說文解字 (Shuowen jiezi, 100 EC), quando cita o Yi (segue a seção)" } else { "許慎, 說文解字 (Shuowen jiezi, 100 CE), when it quotes the Yi (the section follows)" },
      Self::Shiwen => if pt { "陸德明, 經典釋文 (Jingdian shiwen, c. 583 EC): as edições perdidas (segue de quem é a edição)" } else { "陸德明, 經典釋文 (Jingdian shiwen, c. 583 CE): the lost editions (whose edition follows)" },
      Self::Jijie => if pt { "李鼎祚, 周易集解 (Zhouyi jijie, Tang): os comentadores Han e Wei" } else { "李鼎祚, 周易集解 (Zhouyi jijie, Tang): the Han and Wei commentators" },
      Self::TangStone => if pt { "Estelas de pedra Tang de 開成 (唐開成石經, 837 EC)" } else { "Tang stone classics of 開成 (唐開成石經, 837 CE)" },
      Self::SongPrint => if pt { "Edição impressa do início dos Song do Sul (南宋初刻本, séc. XII)" } else { "Early Southern Song printed edition (南宋初刻本, 12th c.)" },
      Self::Jiaokanji => if pt { "阮元, 周易注疏校勘記 (c. 1808, impresso em 1815-16): as variantes das edições antigas (segue qual)" } else { "阮元, 周易注疏校勘記 (c. 1808, printed 1815-16): the variants of the old editions (which one follows)" },
      Self::Quote => if pt { "Citação do Yi em outro texto (segue qual)" } else { "A quotation of the Yi in another text (which one follows)" },
      _ => "",
    }
  }

  /** the page in content/sources that explains the source, if any */
  pub fn page(&self) -> Option<&'static str>
  {
    match self
    {
      Self::Mawangdui => Some("Zhang Zhenglang"), Self::Shanghai => Some("Shangbo III"),
      Self::Tsinghua => Some("Tsinghua Biegua"),
      Self::Wangjiatai | Self::MaGuohan => Some("Unearthing the Changes"),
      Self::Fuyang => Some("Fuyang"),
      Self::Xiping => Some("Xiping"), Self::Dunhuang => Some("Dunhuang"),
      Self::TsinghuaShifa => Some("Tsinghua Shifa"),
      Self::MwErsanzi | Self::MwXici | Self::MwZhong | Self::MwYao | Self::MwMiuhe | Self::MwZhaoli => Some("Mawangdui Yizhuan"),
      Self::Shuowen => Some("Shuowen Jiezi"), Self::Shiwen => Some("Jingdian Shiwen"), Self::Jijie => Some("Zhouyi Jijie"),
      Self::TangStone => Some("Tang Stone Classics"), Self::SongPrint => Some("Nan Song Chukeben"), Self::Jiaokanji => Some("Ruan Yuan Jiaokanji"),
      _ => None,
    }
  }
}

/** one phrase of a translation (see CLAUDE.md, "Translations") */
#[derive(Deserialize, Debug)]
pub struct Translation
{
  /** the Chinese phrase */
  #[serde(alias = "o")]
  pub original: String,
  /** its translation (markdown; `[words added by the translator]` in backticks) */
  #[serde(alias = "t")]
  pub translation: String,
  /** other possible readings of the phrase */
  #[serde(default, deserialize_with = "one_or_many")]
  pub alt: Vec<String>,
  /** a note on the phrase (markdown) */
  #[serde(default)]
  pub note: Option<String>,
  /** glosses of single characters: { 童: jovem, 蒙: encoberto } */
  #[serde(default, alias = "g")]
  pub gloss: HashMap<String, String>,
}

/** a whole translation: its phrases, and optionally who made it, when, and a note */
#[derive(Deserialize, Debug)]
pub struct FullTranslation
{
  #[serde(default)]
  pub by: Option<String>,
  #[serde(default)]
  pub date: Option<String>,
  #[serde(default)]
  pub note: Option<String>,
  pub phrases: Vec<Translation>,
}

/** a translation, written either as a plain list of phrases (the old form) or with `phrases:` */
#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum TranslationEntry
{
  Full(FullTranslation),
  Phrases(Vec<Translation>),
}

impl TranslationEntry
{
  pub fn phrases(&self) -> &[Translation]
  {
    match self { Self::Full(f) => &f.phrases, Self::Phrases(p) => p }
  }
}

/** accepts `alt: text` as well as `alt: [text, text]` */
fn one_or_many<'de, D: serde::Deserializer<'de>>(d: D) -> Result<Vec<String>, D::Error>
{
  #[derive(Deserialize)]
  #[serde(untagged)]
  enum OneOrMany { One(String), Many(Vec<String>) }
  Ok(match OneOrMany::deserialize(d)? { OneOrMany::One(s) => vec![s], OneOrMany::Many(v) => v })
}

#[derive(Deserialize, Debug)]
pub struct MultiSourceLang
{
  pub sources: MultiSource,
  /** a short note shown after a source's alias, e.g. which manuscript: `source_notes: {dh: P.2530}` */
  #[serde(default)]
  pub source_notes: HashMap<HexSource, String>,
  /** for each language, one or more translations */
  #[serde(default)]
  pub translations: HashMap<Language, Vec<TranslationEntry>>,
}

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum MultiSource
{
  Single(String),
  // Serde will now validate that keys are valid HexSource variants
  Map(HashMap<HexSource, String>),
}

impl MultiSource
{
  pub fn get(&self, source: HexSource) -> Option<&str>
  {
    match self {
      MultiSource::Single(s) => if source == HexSource::Received { Some(s) } else { None },
      MultiSource::Map(map) => {
        map.get(&source)
          .map(|s| s.as_str())
      }
    }
  }

  pub fn to_vec(&self) -> Vec<(HexSource, &str)>
  {
    let mut ret = Vec::new();
    for &source in HexSource::ALL
    {
      if let Some(v) = self.get(source)
      {
        ret.push((source, v));
      }
    }

    ret
  }

  pub fn get_main(&self) -> &str
  {
    for v in HexSource::ALL
    {
      if let Some(v) = self.get(*v)
      {
        return v
      }
    }

    unreachable!() // shouldn't be empty
  }
}