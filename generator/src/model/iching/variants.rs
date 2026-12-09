use serde::Deserialize;
use crate::model::Language;

/** The sources of the variant readings (texts we do not transcribe in full). Add more as needed. */
#[derive(Deserialize, Debug, Clone, Copy, PartialEq, Eq)]
pub enum VariantSource
{
  /** 唐開成石經: the Tang stone classics of 開成 (837 CE) */
  #[serde(alias = "ts")] TangStone,
  /** 南宋初刻本: the early Southern Song printed edition */
  #[serde(alias = "sn")] SongPrint,
  /** 阮元《周易注疏校勘記》 */
  #[serde(alias = "jk")] Jiaokanji,
  /** 李鼎祚《周易集解》 (Tang), quoting the Han and Wei commentators */
  #[serde(alias = "jj")] Jijie,
  /** 陸德明《經典釋文》 (c. 583-589), quoting the lost editions */
  #[serde(alias = "jd")] Shiwen,
  /** 許慎《說文解字》 (100 CE), quoting the Yi */
  #[serde(alias = "sw")] Shuowen,
  /** the Mawangdui commentaries: 二三子問 */
  #[serde(alias = "ezw")] Ersanzi,
  /** 帛書繫辭 */
  #[serde(alias = "xc")] SilkXici,
  /** 衷 */
  #[serde(alias = "zh")] Zhong,
  /** 要 */
  #[serde(alias = "yao")] Yao,
  /** 繆和 */
  #[serde(alias = "mh")] Miuhe,
  /** 昭力 */
  #[serde(alias = "zl")] Zhaoli,
  /** 清華簡《筮法》 */
  #[serde(alias = "sf")] Shifa,
  /** quotations of the Yi in other early texts (say which in `e`) */
  #[serde(alias = "yin")] Quote,
}

impl VariantSource
{
  pub fn alias(&self) -> &'static str
  {
    match self
    {
      Self::TangStone => "ts", Self::SongPrint => "sn", Self::Jiaokanji => "jk", Self::Jijie => "jj",
      Self::Shiwen => "jd", Self::Shuowen => "sw", Self::Ersanzi => "ezw", Self::SilkXici => "xc",
      Self::Zhong => "zh", Self::Yao => "yao", Self::Miuhe => "mh", Self::Zhaoli => "zl",
      Self::Shifa => "sf", Self::Quote => "yin",
    }
  }

  /** the name shown on the page: the Chinese title and its romanization */
  pub fn name(&self) -> (&'static str, &'static str)
  {
    match self
    {
      Self::TangStone => ("唐石經", "Tang shijing"), Self::SongPrint => ("南宋初刻本", "Nan Song chukeben"),
      Self::Jiaokanji => ("校勘記", "Jiaokanji"), Self::Jijie => ("周易集解", "Zhouyi jijie"),
      Self::Shiwen => ("經典釋文", "Jingdian shiwen"), Self::Shuowen => ("說文", "Shuowen"),
      Self::Ersanzi => ("二三子問", "Ersanzi wen"), Self::SilkXici => ("帛書繫辭", "Xici em seda"),
      Self::Zhong => ("衷", "Zhong"), Self::Yao => ("要", "Yao"), Self::Miuhe => ("繆和", "Miu He"),
      Self::Zhaoli => ("昭力", "Zhao Li"), Self::Shifa => ("筮法", "Shifa"), Self::Quote => ("", ""),
    }
  }

  /** a group shown after the name, for the sources found together */
  pub fn group(&self, lang: Language) -> &'static str
  {
    let pt = lang == Language::PtBr;
    match self
    {
      Self::Ersanzi | Self::SilkXici | Self::Zhong | Self::Yao | Self::Miuhe | Self::Zhaoli =>
        if pt { "comentário de Mawangdui" } else { "Mawangdui commentary" },
      Self::Shifa => if pt { "tiras de Tsinghua" } else { "Tsinghua slips" },
      _ => "",
    }
  }

  pub fn description(&self, lang: Language) -> &'static str
  {
    let pt = lang == Language::PtBr;
    match self
    {
      Self::TangStone => if pt { "Estelas de pedra Tang de 開成 (唐開成石經, 837 EC)" } else { "Tang stone classics of 開成 (唐開成石經, 837 CE)" },
      Self::SongPrint => if pt { "Edição impressa do início dos Song do Sul (南宋初刻本, séc. XII)" } else { "Early Southern Song printed edition (南宋初刻本, 12th c.)" },
      Self::Jiaokanji => if pt { "阮元, 周易注疏校勘記 (1806): as variantes das edições antigas" } else { "阮元, 周易注疏校勘記 (1806): the variants of the old editions" },
      Self::Jijie => if pt { "李鼎祚, 周易集解 (Tang): os comentadores Han e Wei" } else { "李鼎祚, 周易集解 (Tang): the Han and Wei commentators" },
      Self::Shiwen => if pt { "陸德明, 經典釋文 (c. 583-589 EC): as edições perdidas (o nome que segue é a edição citada)" } else { "陸德明, 經典釋文 (c. 583-589 CE): the lost editions (the name that follows is the edition quoted)" },
      Self::Shuowen => if pt { "許慎, 說文解字 (100 EC), citando o Yi" } else { "許慎, 說文解字 (100 CE), quoting the Yi" },
      Self::Ersanzi => if pt { "Mawangdui, 二三子問 (comentário em seda, c. 168 AEC)" } else { "Mawangdui, 二三子問 (silk commentary, c. 168 BCE)" },
      Self::SilkXici => if pt { "Mawangdui, 繫辭 em seda (c. 168 AEC)" } else { "Mawangdui, silk 繫辭 (c. 168 BCE)" },
      Self::Zhong => if pt { "Mawangdui, 衷 (comentário em seda, c. 168 AEC)" } else { "Mawangdui, 衷 (silk commentary, c. 168 BCE)" },
      Self::Yao => if pt { "Mawangdui, 要 (comentário em seda, c. 168 AEC)" } else { "Mawangdui, 要 (silk commentary, c. 168 BCE)" },
      Self::Miuhe => if pt { "Mawangdui, 繆和 (comentário em seda, c. 168 AEC)" } else { "Mawangdui, 繆和 (silk commentary, c. 168 BCE)" },
      Self::Zhaoli => if pt { "Mawangdui, 昭力 (comentário em seda, c. 168 AEC)" } else { "Mawangdui, 昭力 (silk commentary, c. 168 BCE)" },
      Self::Shifa => if pt { "Tiras de Tsinghua, 筮法 (c. 305 AEC)" } else { "Tsinghua slips, 筮法 (c. 305 BCE)" },
      Self::Quote => if pt { "Citação do Yi em outro texto antigo (o nome que segue diz qual)" } else { "A quotation of the Yi in another early text (the name that follows says which)" },
    }
  }
}

#[derive(Deserialize, Debug)]
pub struct Variant
{
  /** the source */
  pub s: VariantSource,
  /** the edition or text inside the source (e.g. 荀 in the 釋文), optional */
  #[serde(default)]
  pub e: Option<String>,
  /** the received text */
  pub r: String,
  /** what the source has instead */
  pub v: String,
  /** where it was found (markdown) */
  #[serde(default)]
  pub p: Option<String>,
}
