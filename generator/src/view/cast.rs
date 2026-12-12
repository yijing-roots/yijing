//! The cast page (/<lang>/cast/): the team's casting code (content/assets/cast.js), in the site's style.
//! Everything stays on the reader's device: the question and the result are kept in the URL fragment (#…),
//! which browsers never send to the server; the page makes no request to other sites.

use maud::{Markup, PreEscaped, html};

use crate::ctx::Ctx;
use crate::model::Language;
use crate::view::yijing::nav::{self, HexInfo};

pub fn title(lang: Language) -> &'static str { if lang == Language::PtBr { "Consulta" } else { "Cast" } }

/** what the script needs about each hexagram: its name, the labels of its lines, the pages that exist */
fn data(ctx: &Ctx, hexes: &[HexInfo]) -> String
{
  let lang = ctx.t.lang;
  let pt = lang == Language::PtBr;
  // per hexagram (King Wen order): [name, labels of the lines from the bottom (comma-separated), our translation
  // of the name (or ""), which line pages exist (bits 1-6),
  // whether there is a 用九 / 用六 page]; the urls are made from `base`
  let hex: Vec<serde_json::Value> = hexes.iter().map(|h| serde_json::json!([
    h.num, h.name, h.labels.join(","), h.name_t.get(&lang).cloned().unwrap_or_default(),
    (0..6).filter(|k| h.lines[*k]).map(|k| 1 << k).sum::<u8>(),
    h.all,
  ])).collect();
  // (a json value, not an href: the base path is put here)
  let base = crate::utils::site_url(&nav::hex_url(lang, 1));
  let base = base.trim_end_matches("Hex01.html");
  let t = |p: &str, e: &str| if pt { p.to_owned() } else { e.to_owned() };
  let v = serde_json::json!({
    "lang": if pt { "pt" } else { "en" },
    "base": base,
    "hex": hex,
    "t": {
      "noQuestion": t("(sem pergunta)", "(no question)"),
      "question": t("Pergunta", "Question"),
      "date": t("Data", "Date"),
      "copied": t("copiado", "copied"),
    }
  });
  // a </script> inside the json would end the script element
  v.to_string().replace("</", "<\\/")
}

pub fn body(ctx: &mut Ctx, hexes: &[HexInfo]) -> Markup
{
  let pt = ctx.t.lang == Language::PtBr;
  let t = |p: &'static str, e: &'static str| if pt { p } else { e };
  for h in hexes { ctx.all_chars.extend(h.name.chars()); ctx.all_chars.extend(h.labels.concat().chars()); }
  ctx.all_chars.extend("用九六".chars());
  html!
  {
    h1.vh { (title(ctx.t.lang)) }
    div.cast id="cast" {
      p.cast-question hidden {}
      div.hexfig-wrap {
        div.hexfig.cast-fig role="img" {}
        // not a link itself: each of its lines links to its page
        div.zhi hidden { span.zhi-arrow { "→" } span.hexfig.small {} }
      }
      p.cast-names hidden {}
      p.cast-lines hidden {}
      div.cast-ask {
        textarea id="question" rows="3" placeholder=(t("Escreva sua pergunta aqui...", "Enter your question here...")) aria-label=(t("Pergunta", "Question")) {}
        button id="cast-btn" type="button" { (t("Jogar", "Cast")) }
      }
      div.cast-after hidden {
        pre.cast-code {}
        p.cast-actions {
          button id="copy-code" type="button" { (t("Copiar", "Copy")) }
          " "
          a.cast-new href="#" { (t("Nova consulta", "New cast")) }
          " "
          a.cast-ext target="_blank" rel="noopener noreferrer" title="Gnostic Book of Changes (James DeKorne)" { "GBCh" }
        }
      }
    }
    script id="cast-data" type="application/json" { (PreEscaped(data(ctx, hexes))) }
    script src="/assets/cast.js" {}
  }
}

/** /cast/: goes to the reader's language, keeping the fragment (and the query of the old links) */
pub const CAST_ROOT: &str = r#"<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Yi Jing</title>
<script>location.replace(((navigator.languages || [navigator.language || ""]).some(l => /^pt/i.test(l)) ? "{base}/pt-br/cast/" : "{base}/en/cast/") + location.search + location.hash);</script>
<link rel="stylesheet" href="/assets/main.css"></head><body><main><p><a href="/pt-br/cast/">Português</a> · <a href="/en/cast/">English</a></p></main></body></html>"#;
