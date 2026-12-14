//! The fixed phrases of the blocks that fill the markers of the character pages, in each language (what
//! research/tools/charpage.py wrote in Portuguese and charpage_en.py put into English, until 2026-12-12).
//! The per-character data (references, labels, image names) is in research/chardata/forms.json.

use crate::model::Language;

pub struct Phrases
{
  /** the heading of a bullet of old forms, its dates, and the alt text of its images, per zi.tools script */
  pub kinds: &'static [(&'static str, &'static str, &'static str)],
  /** " (forma de X)": the forms are of another character */
  pub form_of: &'static str,
  /** "N de M formas", "todas as N formas", "1 forma" (of the 小學堂) */
  pub n_of_m: fn(usize, usize) -> String,
  /** "N forma(s)" (of zi.tools, in a bullet of its own) */
  pub n_forms: fn(usize) -> String,
  /** " do " / " from the " before a source link */
  pub from: &'static str,
  /** oracle-bone groups (小學堂 labels): key, name */
  pub groups: &'static [(&'static str, &'static str)],
  /** bronze periods, short (小學堂 labels): key, "period, dates" */
  pub periods_short: &'static [(&'static str, &'static str)],
  /** a Shang bronze (period 商…) */
  pub shang: &'static str,
  /** bronze periods, long (CUHK references): key, "period, dates" */
  pub periods_long: &'static [(&'static str, &'static str)],
  /** Chu and Qin sites (the first character of a 小學堂 label), and the default of each */
  pub chu: &'static [(&'static str, &'static str)],
  pub chu_default: &'static str,
  pub qin: &'static [(&'static str, &'static str)],
  pub qin_default: &'static str,
  /** the CUHK line */
  pub cuhk_head: &'static str,
  pub cuhk_oracle: &'static str,
  pub cuhk_chu: &'static str,
  /** the Zhouyi block */
  pub not_in_received: &'static str,
  pub times: fn(usize, usize) -> String,
  pub frequent: &'static str,
  pub variants_head: &'static str,
  /** "{C} aparece como variante…" (after the character) */
  pub as_variant: &'static str,
  /** a quotation whose text is not named */
  pub quotation: &'static str,
  /** the counts in research/texts */
  pub texts_head: &'static str,
  /** the shared parts (`shared`): the summary of the folded block, its first paragraph (with the count), "here",
   * "in", and the names of the manuscripts */
  pub shared_summary: &'static str,
  pub shared_intro: fn(usize) -> String,
  pub shared_here: &'static str,
  pub shared_in: &'static str,
  /** the short lines of the common parts: their heading (with the count), "também", "(N passagens)" */
  pub shared_common: fn(usize) -> String,
  pub shared_also: &'static str,
  pub shared_passages: fn(usize) -> String,
  /** after the short lines, when some were left out */
  pub shared_more: fn(usize) -> String,
  pub shared_sources: &'static [(&'static str, &'static str)],
}

impl Phrases
{
  pub fn get(lang: Language) -> &'static Phrases
  {
    match lang { Language::PtBr => &PT, Language::En => &EN }
  }

  /** heading, dates and alt text of a zi.tools script (jiaguwen, jinwen…); the last entry (transmitted forms) for any other */
  pub fn kind(&self, k: &str) -> (&'static str, &'static str, &'static str)
  {
    const KEYS: [&str; 6] = ["jiaguwen", "jinwen", "chujian", "qinjian", "hanjian", "chuanchao"];
    let i = KEYS.iter().position(|x| *x == k).unwrap_or(5);
    self.kinds[i]
  }
}

pub fn lookup<'a>(table: &'a [(&'static str, &'static str)], key: &str) -> Option<&'static str>
{
  table.iter().find(|(k, _)| *k == key).map(|(_, v)| *v)
}

fn plural(n: usize, one: &str, many: &str) -> String { if n > 1 { many.to_owned() } else { one.to_owned() } }

static PT: Phrases = Phrases {
  kinds: &[
    ("Ossos oraculares", "Shang, c. 1250-1046 AEC", "ossos oraculares"),
    ("Bronzes", "Shang e Zhou, c. 1200-221 AEC", "bronze"),
    ("Tiras de bambu e seda de Chu", "séc. V-III AEC", "tiras de Chu"),
    ("Tiras de bambu de Qin", "séc. III AEC", "tiras de Qin"),
    ("Tiras de bambu de Han", "séc. II AEC", "tiras de Han"),
    ("Formas transmitidas", "dicionários e inscrições posteriores", "forma transmitida"),
  ],
  form_of: "forma de",
  n_of_m: |s, n| if s < n { format!("{} de {} formas", s, n) } else if n > 1 { format!("todas as {} formas", n) } else { "1 forma".to_owned() },
  n_forms: |n| format!("{} forma{}", n, plural(n, "", "s")),
  from: " do ",
  groups: &[("賓組", "grupo 賓"), ("歷組", "grupo 歷"), ("出組", "grupo 出"), ("何組", "grupo 何"), ("黃組", "grupo 黃"),
    ("無名組", "grupo 無名"), ("𠂤組", "grupo 𠂤"), ("子組", "grupo 子"), ("午組", "grupo 午"), ("花東", "花園莊東地")],
  periods_short: &[
    ("西周早期", "Zhou do Oeste inicial, c. 1046-950 AEC"), ("西周中期", "Zhou do Oeste médio, c. 950-850 AEC"),
    ("西周晚期", "Zhou do Oeste final, c. 850-771 AEC"), ("西周", "Zhou do Oeste, c. 1046-771 AEC"),
    ("春秋早期", "Primaveras e Outonos inicial, c. 770-670 AEC"), ("春秋中期", "Primaveras e Outonos médio, c. 670-570 AEC"),
    ("春秋晚期", "Primaveras e Outonos final, c. 570-476 AEC"), ("春秋", "Primaveras e Outonos, 770-476 AEC"),
    ("戰國早期", "Reinos Combatentes inicial, c. 475-400 AEC"), ("戰國中期", "Reinos Combatentes médio, c. 400-300 AEC"),
    ("戰國晚期", "Reinos Combatentes final, c. 300-221 AEC"), ("戰國", "Reinos Combatentes, 475-221 AEC"),
  ],
  shang: "Shang, antes de 1046 AEC",
  periods_long: &[
    ("商", "Shang, antes de 1046 AEC"), ("西周早期", "Zhou do Oeste, período inicial, c. 1046-950 AEC"),
    ("西周中期", "Zhou do Oeste, período médio, c. 950-850 AEC"), ("西周晚期", "Zhou do Oeste, período final, c. 850-771 AEC"),
    ("西周", "Zhou do Oeste, c. 1046-771 AEC"), ("春秋早期", "Primaveras e Outonos, período inicial, c. 770-670 AEC"),
    ("春秋中期", "Primaveras e Outonos, período médio, c. 670-570 AEC"), ("春秋晚期", "Primaveras e Outonos, período final, c. 570-476 AEC"),
    ("春秋", "Primaveras e Outonos, 770-476 AEC"), ("戰國早期", "Reinos Combatentes, período inicial, c. 475-400 AEC"),
    ("戰國中期", "Reinos Combatentes, período médio, c. 400-300 AEC"), ("戰國晚期", "Reinos Combatentes, período final, c. 300-221 AEC"),
    ("戰國", "Reinos Combatentes, 475-221 AEC"),
  ],
  chu: &[("信", "信陽, túmulo do séc. IV AEC"), ("天", "天星觀, túmulo do séc. IV AEC"), ("郭", "郭店, túmulo de c. 300 AEC"),
    ("包", "包山, túmulo de c. 316 AEC"), ("曾", "曾侯乙, túmulo de c. 433 AEC"), ("望", "望山, túmulo do séc. IV AEC"),
    ("九", "九店, túmulo do séc. IV AEC"), ("上", "上博, c. 300 AEC"), ("新", "新蔡葛陵, túmulo de c. 340 AEC"),
    ("仰", "仰天湖, túmulo do séc. IV AEC"), ("帛", "楚帛書, c. 300 AEC"), ("五", "五里牌, séc. IV AEC"), ("楊", "楊家灣, séc. IV-III AEC")],
  chu_default: "Chu, séc. IV-III AEC",
  qin: &[("睡", "睡虎地, túmulo de c. 217 AEC"), ("龍", "龍崗, c. 210 AEC"), ("放", "放馬灘, c. 230 AEC"), ("里", "里耶, c. 222-208 AEC"),
    ("青", "青川, 309 AEC"), ("關", "關沮, c. 209 AEC"), ("周", "關沮周家臺, c. 209 AEC"), ("岳", "嶽麓書院, c. 220 AEC"), ("嶽", "嶽麓書院, c. 220 AEC")],
  qin_default: "Qin, séc. III AEC",
  cuhk_head: "* Formas com referência no [[CUHK Lexis]]: ",
  cuhk_oracle: "ossos oraculares",
  cuhk_chu: "tiras de Chu",
  not_in_received: "* Não aparece no texto recebido.",
  times: |t, n| format!("* {} vez{} no texto recebido, em {} trecho{}.", t, plural(t, "", "es"), n, plural(n, "", "s")),
  frequent: "    * Expressões mais frequentes: ",
  variants_head: "* Variantes registradas pelo [[Wang Huaping 2020]] em textos que não transcrevemos por inteiro (edições antigas, comentários e citações; veja a seção \"Variantes\" de cada linha):",
  as_variant: "aparece como variante (em vez do texto recebido), segundo o [[Wang Huaping 2020]]:",
  quotation: "citação",
  texts_head: "* Quantas vezes aparece nos textos antigos que temos (edições do Wikisource): ",
  shared_summary: "Partes de desenho em comum com outras passagens",
  shared_intro: |n| format!("Os caracteres desta passagem que têm uma parte em comum com um caractere diferente de outra passagem (do Zhouyi ou do Daodejing, no texto recebido ou nos manuscritos). As partes são as da forma de hoje (as descrições IDS da CHISE: uma mesma parte de hoje pode vir de desenhos antigos diferentes), e só entram as que aparecem em até {} passagens. São relações de desenho ou de som, não de sentido: pistas para comparar, não leituras. Entre parênteses, os manuscritos em que o caractere está, quando ele não está no texto recebido.", n),
  shared_here: "aqui",
  shared_in: "em",
  shared_common: |n| format!("Partes mais comuns (em mais de {} passagens): só os outros caracteres que as têm.", n),
  shared_also: "também",
  shared_passages: |n| format!("{} passagens", n),
  shared_more: |n| format!("E mais {} parte{} comu{}, não listada{}.", n, if n > 1 { "s" } else { "" }, if n > 1 { "ns" } else { "m" }, if n > 1 { "s" } else { "" }),
  shared_sources: &[("mw-a", "Mawangdui A"), ("mw-b", "Mawangdui B"), ("mw", "Mawangdui"), ("sh", "Xangai"), ("fu", "Fuyang"), ("xp", "Xiping"), ("dh", "Dunhuang")],
};

static EN: Phrases = Phrases {
  kinds: &[
    ("Oracle bones", "Shang, c. 1250-1046 BCE", "oracle bones"),
    ("Bronzes", "Shang and Zhou, c. 1200-221 BCE", "bronze"),
    ("Chu bamboo and silk slips", "5th-3rd c. BCE", "Chu slips"),
    ("Qin bamboo slips", "3rd c. BCE", "Qin slips"),
    ("Han bamboo slips", "2nd c. BCE", "Han slips"),
    ("Transmitted forms", "later dictionaries and inscriptions", "transmitted form"),
  ],
  form_of: "form of",
  n_of_m: |s, n| if s < n { format!("{} of {} forms", s, n) } else if n > 1 { format!("all {} forms", n) } else { "1 form".to_owned() },
  n_forms: |n| format!("{} form{}", n, plural(n, "", "s")),
  from: " from the ",
  groups: &[("賓組", "賓 group"), ("歷組", "歷 group"), ("出組", "出 group"), ("何組", "何 group"), ("黃組", "黃 group"),
    ("無名組", "無名 group"), ("𠂤組", "𠂤 group"), ("子組", "子 group"), ("午組", "午 group"), ("花東", "花園莊東地")],
  periods_short: &[
    ("西周早期", "early Western Zhou, c. 1046-950 BCE"), ("西周中期", "middle Western Zhou, c. 950-850 BCE"),
    ("西周晚期", "late Western Zhou, c. 850-771 BCE"), ("西周", "Western Zhou, c. 1046-771 BCE"),
    ("春秋早期", "early Spring and Autumn, c. 770-670 BCE"), ("春秋中期", "middle Spring and Autumn, c. 670-570 BCE"),
    ("春秋晚期", "late Spring and Autumn, c. 570-476 BCE"), ("春秋", "Spring and Autumn, 770-476 BCE"),
    ("戰國早期", "early Warring States, c. 475-400 BCE"), ("戰國中期", "middle Warring States, c. 400-300 BCE"),
    ("戰國晚期", "late Warring States, c. 300-221 BCE"), ("戰國", "Warring States, 475-221 BCE"),
  ],
  shang: "Shang, before 1046 BCE",
  periods_long: &[
    ("商", "Shang, before 1046 BCE"), ("西周早期", "early Western Zhou, c. 1046-950 BCE"),
    ("西周中期", "middle Western Zhou, c. 950-850 BCE"), ("西周晚期", "late Western Zhou, c. 850-771 BCE"),
    ("西周", "Western Zhou, c. 1046-771 BCE"), ("春秋早期", "early Spring and Autumn, c. 770-670 BCE"),
    ("春秋中期", "middle Spring and Autumn, c. 670-570 BCE"), ("春秋晚期", "late Spring and Autumn, c. 570-476 BCE"),
    ("春秋", "Spring and Autumn, 770-476 BCE"), ("戰國早期", "early Warring States, c. 475-400 BCE"),
    ("戰國中期", "middle Warring States, c. 400-300 BCE"), ("戰國晚期", "late Warring States, c. 300-221 BCE"),
    ("戰國", "Warring States, 475-221 BCE"),
  ],
  chu: &[("信", "信陽, tomb of the 4th c. BCE"), ("天", "天星觀, tomb of the 4th c. BCE"), ("郭", "郭店, tomb of c. 300 BCE"),
    ("包", "包山, tomb of c. 316 BCE"), ("曾", "曾侯乙, tomb of c. 433 BCE"), ("望", "望山, tomb of the 4th c. BCE"),
    ("九", "九店, tomb of the 4th c. BCE"), ("上", "上博, c. 300 BCE"), ("新", "新蔡葛陵, tomb of c. 340 BCE"),
    ("仰", "仰天湖, tomb of the 4th c. BCE"), ("帛", "楚帛書, c. 300 BCE"), ("五", "五里牌, 4th c. BCE"), ("楊", "楊家灣, 4th-3rd c. BCE")],
  chu_default: "Chu, 4th-3rd c. BCE",
  qin: &[("睡", "睡虎地, tomb of c. 217 BCE"), ("龍", "龍崗, c. 210 BCE"), ("放", "放馬灘, c. 230 BCE"), ("里", "里耶, c. 222-208 BCE"),
    ("青", "青川, 309 BCE"), ("關", "關沮, c. 209 BCE"), ("周", "關沮周家臺, c. 209 BCE"), ("岳", "嶽麓書院, c. 220 BCE"), ("嶽", "嶽麓書院, c. 220 BCE")],
  qin_default: "Qin, 3rd c. BCE",
  cuhk_head: "* Forms with a reference in the [[CUHK Lexis]]: ",
  cuhk_oracle: "oracle bones",
  cuhk_chu: "Chu slips",
  not_in_received: "* Does not appear in the received text.",
  times: |t, n| format!("* {} time{} in the received text, in {} passage{}.", t, plural(t, "", "s"), n, plural(n, "", "s")),
  frequent: "    * Most frequent expressions: ",
  variants_head: "* Variants recorded by [[Wang Huaping 2020]] in texts we have not transcribed in full (old editions, commentaries and quotations; see the \"Variants\" section of each line):",
  as_variant: "appears as a variant (instead of the received text), according to [[Wang Huaping 2020]]:",
  quotation: "quotation",
  texts_head: "* How many times it appears in the old texts we have (Wikisource editions): ",
  shared_summary: "Parts of drawing shared with other passages",
  shared_intro: |n| format!("The characters of this passage that have a part in common with a different character of another passage (of the Zhouyi or the Daodejing, in the received text or in the manuscripts). The parts are those of today's shape (the CHISE IDS descriptions: one part of today may come from different old drawings), and only those found in at most {} passages are listed. These are relations of drawing or of sound, not of meaning: leads to compare, not readings. In parentheses, the manuscripts that have the character, when the received text does not.", n),
  shared_here: "here",
  shared_in: "in",
  shared_common: |n| format!("More common parts (in more than {} passages): only the other characters that have them.", n),
  shared_also: "also",
  shared_passages: |n| format!("{} passages", n),
  shared_more: |n| format!("And {} more common part{}, not listed.", n, if n > 1 { "s" } else { "" }),
  shared_sources: &[("mw-a", "Mawangdui A"), ("mw-b", "Mawangdui B"), ("mw", "Mawangdui"), ("sh", "Shanghai"), ("fu", "Fuyang"), ("xp", "Xiping"), ("dh", "Dunhuang")],
};
