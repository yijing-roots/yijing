//! The blank-page mode (Cauê, 2026-12-19): a setting that hides our translations and our interpretations of the
//! lines, and shows the characters whose title is a sense we have decided by their drawing alone, so that the reader
//! can make their own reading from the facts. The context pages X+ keep their readings (ours and others', side by
//! side: Cauê, 2026-12-19).
//!
//! Turned on only in the settings page (/<lang>/settings.html), after a confirmation; kept in localStorage
//! (`blank`), and applied before paint by a class `blank` on <html> (`HEAD_SCRIPT`). With the mode off nothing
//! changes on the page. The css hides what the mode hides:
//! * `.ours`: our translations and the interpretation X~ on the hexagram and line pages (view/yijing/hex.rs),
//!   and our suggested text (`sg`) where it is the open text; the received text (`.blank-only`) is open there instead;
//! * `.t-ours` / `.t-drawing`: the decided title and the drawing title, side by side (`titles`);
//! * `data-drawing`: the drawing title of a tooltip (`data-tooltip`) or of a `title`, read by the script.

use maud::{Markup, html};

use crate::{ctx::Ctx, model::Language};

/** the name of the mode, in one place (Cauê may choose another one) */
pub fn name(lang: Language) -> &'static str
{
  match lang { Language::PtBr => "modo página em branco", Language::En => "blank-page mode" }
}

/** the name with a capital first letter, for a label or the start of a sentence */
fn name_cap(lang: Language) -> String
{
  let n = name(lang);
  let mut c = n.chars();
  c.next().map(|f| f.to_uppercase().chain(c).collect()).unwrap_or_default()
}

pub fn title(lang: Language) -> &'static str { if lang == Language::PtBr { "Configurações" } else { "Settings" } }

/** before paint: the class `blank` on <html> when the mode is on (no flash of the hidden texts) */
/// The mode's defaults, inline in every page: a cached old main.css (without these rules) must not show the
/// quiet line or the drawing titles to a reader who never turned the mode on.
pub const HEAD_STYLE: &str = ".t-drawing,.blank-bar,.blank-only{display:none}";
pub const HEAD_SCRIPT: &str = "try{if(localStorage.getItem('blank')==='on')document.documentElement.classList.add('blank')}catch(e){}";

/** the quiet line at the top of every page while the mode is on (hidden by the css otherwise), with a link that
 * turns it off directly */
pub fn bar(ctx: &Ctx) -> Markup
{
  let pt = ctx.t.lang == Language::PtBr;
  html!
  {
    p.blank-bar {
      (name_cap(ctx.t.lang)) (if pt { " ligado" } else { " on" })
      " · "
      a href="#" data-blank-off { (if pt { "desligar" } else { "turn off" }) }
    }
  }
}

/** a title and its drawing title side by side (html): the css shows one of them; the title alone when there is no
 * drawing title */
pub fn titles(ours: &str, drawing: Option<&str>) -> String
{
  match drawing
  {
    Some(d) => format!("<span class=\"t-ours\">{}</span><span class=\"t-drawing\">{}</span>", ours, d),
    None => ours.to_owned(),
  }
}

/** the settings page */
pub fn body(ctx: &mut Ctx) -> Markup
{
  let lang = ctx.t.lang;
  let pt = lang == Language::PtBr;
  let confirm = if pt {
    format!("No {}, as traduções e as nossas interpretações das linhas ficam escondidas, e os caracteres voltam a mostrar só o desenho, para que você possa fazer a sua própria leitura. As páginas de contexto continuam com as leituras, as nossas e as de outros, lado a lado. Tem certeza de que quer continuar?", name(lang))
  } else {
    format!("In {}, the translations and our interpretations of the lines are hidden, and the characters show only their drawing, so you can make your own reading. The context pages keep the readings, ours and others', side by side. Are you sure you want to continue?", name(lang))
  };
  let desc = if pt {
    "Esconde as nossas traduções e as nossas interpretações das linhas; os caracteres cujo título já é um sentido que decidimos mostram só o desenho. Ficam os textos, os manuscritos, as variantes, as páginas dos caracteres e as páginas de contexto, com as leituras lado a lado."
  } else {
    "Hides our translations and our interpretations of the lines; the characters whose title is already a sense we have decided show only their drawing. The texts, the manuscripts, the variants, the character pages and the context pages stay, with the readings side by side."
  };
  html!
  {
    h1.page-title { (title(lang)) }
    section.settings {
      label.setting {
        input #blank-mode type="checkbox" data-confirm=(confirm);
        span.setting-name { (name_cap(lang)) }
      }
      p.setting-desc { (desc) }
    }
  }
}
