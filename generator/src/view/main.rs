use maud::{DOCTYPE, Markup, html};

use crate::ctx::Ctx;

pub fn layout(title: &str, cls: &str, body: Markup, ctx: &Ctx) -> maud::Markup {
    html! {
        (DOCTYPE)
        html lang= { (ctx.t.lang.as_str()) } {
            head {
                meta charset="utf-8";
                title { (title) }
                // link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css";
                link rel="stylesheet" href="/assets/main.css";
            }
            body {
                main.container {
                    nav {
                        ul { li { strong { "Yi Jing Studies Project" } } }
                        ul { li { a href="/" { "Home" } } }
                    }
                    article.(cls) { (body) }
                    script src="/assets/script.js" {}
                }
            }
        }
    }
}