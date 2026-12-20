//! The page "how to read this site" (/<lang>/guide.html): the sources, the signs, the figures, the variants.
//! The explanations live here, so that the text pages show only the texts.

use maud::{Markup, html};

use crate::ctx::Ctx;
use crate::model::Language;
use crate::model::yijing::{HexSource, Work};

/** the sources that are transcribed line by line (the others appear only in the variants) */
const MAIN: &[HexSource] = &[
  HexSource::Received, HexSource::Shanghai, HexSource::Tsinghua, HexSource::Wangjiatai, HexSource::Mawangdui,
  HexSource::Fuyang, HexSource::Haihun, HexSource::Xiping, HexSource::Dunhuang, HexSource::MaGuohan,
];

fn cite(ctx: &Ctx, s: HexSource, work: Work) -> Markup
{
  html!
  {
    @if let Some(page) = s.page_in(work) {
      cite { a href=(format!("/{}/sources/{}.html", ctx.t.lang.as_str(), page.replace(' ', "%20"))) { (s.alias()) } }
    } @else { cite { (s.alias()) } }
  }
}

fn sources(ctx: &Ctx, list: &[HexSource]) -> Markup { sources_in(ctx, list, Work::Zhouyi) }

fn sources_in(ctx: &Ctx, list: &[HexSource], work: Work) -> Markup
{
  html!
  {
    section.sources { dl {
      // short: the name and the date; the whole description on hover, and on the source's page
      @for s in list {
        dt { (cite(ctx, *s, work)) }
        dd data-tooltip=(s.description_in(ctx, work)) { (s.to_string(ctx)) @if let Some(d) = s.date(ctx.t.lang) { " " span.vdate { (d) } } }
      }
    } }
  }
}

pub fn title(lang: Language) -> &'static str { if lang == Language::PtBr { "Como ler" } else { "How to read" } }

pub fn body(ctx: &mut Ctx) -> Markup
{
  let pt = ctx.t.lang == Language::PtBr;
  let t = |p: &'static str, e: &'static str| if pt { p } else { e };
  let others: Vec<HexSource> = HexSource::ALL.iter().copied()
    .filter(|s| !MAIN.contains(s) && !HexSource::LAOZI.contains(s) && !matches!(s, HexSource::Simplified | HexSource::Suggested)).collect();

  // (sign, what it means)
  let signs: Vec<(Markup, &str)> = vec![
    (html! { "□" }, t("um caractere perdido no manuscrito", "one character lost on the manuscript")),
    (html! { "…" }, t("mais de um caractere perdido, ou um número que não se sabe", "more than one character lost, or an unknown number")),
    (html! { "〔 〕" }, t("perdido no manuscrito; restituído a partir do próprio manuscrito", "lost on the manuscript; restored from the manuscript itself")),
    (html! { "＝" }, t("sinal de repetição escrito no manuscrito: repete o caractere anterior (童＝蒙＝ se lê 童蒙童蒙)", "a repetition mark written on the manuscript: repeat the character before it (童＝蒙＝ reads 童蒙童蒙)")),
    (html! { "乚" }, t("marca em forma de gancho escrita no manuscrito (uma pausa)", "a hook-shaped mark written on the manuscript (a pause)")),
    (html! { "・" }, t("ponto escrito no manuscrito", "a dot written on the manuscript")),
    (html! { "⿰ ⿱" }, t("um caractere que não existe no Unicode: as caixas dizem como as partes se juntam (⿰ lado a lado, ⿱ uma sobre a outra)", "a character that is not in Unicode: the boxes say how its parts are joined (⿰ side by side, ⿱ one above the other)")),
    (html! { span.tr-glossed { "字" } }, t("o sentido do caractere, ao passar o mouse (ou tocar)", "the meaning of the character, on hover (or tap)")),
    (html! { "※" }, t("detalhes e referências, ao passar o mouse (ou tocar)", "details and references, on hover (or tap)")),
    (html! { "→" }, t("nas variantes, o texto recebido → o que a fonte escreve; ao lado da figura de uma linha, a figura a que ela leva", "in the variants, the received text → what the source writes; beside the figure of a line, the figure it leads to")),
    (html! { "[ ]" }, t("palavras que o tradutor acrescenta", "words the translator adds")),
  ];
  for c in signs.iter().flat_map(|(m, d)| m.0.chars().chain(d.chars()).collect::<Vec<_>>()) { ctx.all_chars.insert(c); }
  for s in HexSource::ALL { ctx.all_chars.extend(s.description(ctx).chars().chain(s.to_string(ctx).chars())); }
  ctx.all_chars.extend(ctx.t.laozi_received_desc.chars());
  ctx.all_chars.extend("乾之姤左傳昭公二十九年".chars());

  html!
  {
    h1.page-title { (title(ctx.t.lang)) }

    h2 id="sources" { (t("As fontes", "The sources")) }
    (sources(ctx, MAIN))
    h3 { (t("Nas variantes", "In the variants")) }
    (sources(ctx, &others))
    h3 { (t("No Daodejing", "In the Daodejing")) }
    (sources_in(ctx, HexSource::LAOZI, Work::Laozi))

    h2 id="signs" { (t("Os sinais", "The signs")) }
    section.sources.signs { dl {
      @for (m, d) in &signs { dt lang="zh-Hant" { (m) } dd { (d) } }
    } }

    h2 id="lines" { (t("As figuras", "The figures")) }
    p { (t(
      "Na página de uma linha, ela é a mais clara da figura; a que lhe corresponde no outro trigrama (1 e 4, 2 e 5, 3 e 6), um pouco menos apagada. Ao lado, pequena, a figura a que a linha leva quando muda. É o modo mais antigo de nomear uma linha: o 左傳 (513 AEC) chama a primeira linha de 乾 「乾之姤」.",
      "On a line page, the line is the brightest of the figure; the one that matches it in the other trigram (1 and 4, 2 and 5, 3 and 6), a little less faint. Beside it, small, the figure the line leads to when it changes. This is the oldest way of naming a line: the 左傳 (513 BCE) calls the first line of 乾 「乾之姤」.")) }

    h2 id="variants" { (t("As variantes", "The variants")) }
    p { (t(
      "Outros textos antigos que escrevem a passagem de outro jeito e que não transcrevemos por inteiro. À esquerda, a fonte, com a edição ou o texto dentro dela e a data; à direita, o texto recebido → o que a fonte escreve.",
      "Other early texts that write the passage differently and that we do not transcribe in full. On the left, the source, with the edition or text inside it and the date; on the right, the received text → what the source writes.")) }
  }
}
