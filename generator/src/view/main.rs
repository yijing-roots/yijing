use maud::{DOCTYPE, Markup, html};

use crate::{ctx::Ctx, model::Language};

/** `alts`: the same page in every language it exists in (language, absolute url) */
/** `drawing`: the title by the drawing alone, shown in the blank-page mode (view::blank) */
pub fn layout(title: &str, drawing: Option<&str>, cls: &str, body: Markup, ctx: &Ctx, alts: &[(Language, String)]) -> maud::Markup {
    let lang = ctx.t.lang.as_str();
    html! {
        (DOCTYPE)
        html lang= { (lang) } {
            head {
                meta charset="utf-8";
                meta name="viewport" content="width=device-width, initial-scale=1";
                title data-drawing=[drawing] { (title) }
                link rel="stylesheet" href="/assets/main.css";
                style { (maud::PreEscaped(crate::view::blank::HEAD_STYLE)) }
                script { (maud::PreEscaped(crate::view::blank::HEAD_SCRIPT)) }
            }
            body {
                header.site {
                    a.site-title href=(format!("/{}/index.html", lang)) { "Yi Jing" span.site-sub { " · Studies Project" } }
                    nav {
                        a href=(format!("/{}/yijing/hex/index.html", lang)) { (ctx.t.nav_hexagrams) }
                        // Símbolos left the header (Cauê, 2026-12-13): the symbol pages are not yet ours; reached from the home page
                        a href=(format!("/{}/cast/", lang)) { (crate::view::cast::title(ctx.t.lang)) }
                        a.guide-link href=(format!("/{}/guide.html", lang)) title=(crate::view::guide::title(ctx.t.lang)) aria-label=(crate::view::guide::title(ctx.t.lang)) { "?" }
                        @if alts.len() > 1
                        {
                            span.langs {
                                @for (l, url) in alts
                                {
                                    @if *l == ctx.t.lang { span.cur-lang { (l.as_str()) } } @else { a href=(url) hreflang=(l.as_str()) { (l.as_str()) } }
                                }
                            }
                        }
                    }
                }
                main.container {
                    (crate::view::blank::bar(ctx))
                    article.(cls) { (body) }
                }
                // a quiet footer: the spirit of the work and the gratitude (Cauê, 2026-12-16)
                footer.site {
                    a href=(format!("/{}/About.html", lang)) { (about_title(ctx.t.lang)) }
                    span.sep { " · " }
                    a href=(format!("/{}/settings.html", lang)) { (crate::view::blank::title(ctx.t.lang)) }
                }
                script src="/assets/script.js" {}
            }
        }
    }
}

/** the title of the page content/About, for the footer and the home page */
pub fn about_title(lang: crate::model::Language) -> &'static str {
    match lang { crate::model::Language::PtBr => "Sobre este trabalho", crate::model::Language::En => "About this work" }
}
