use maud::{DOCTYPE, PreEscaped, html};

use crate::ctx::Ctx;

pub fn layout(title: &str, body: String, ctx: &Ctx) -> maud::Markup {
    html! {
        (DOCTYPE)
        html lang= { (ctx.lang.as_str()) } {
            head {
                meta charset="utf-8";
                title { (title) }
                // Using Pico CSS for simplicity as discussed
                link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css";
            }
            body {
                main.container {
                    nav {
                        ul { li { strong { "My Wiki" } } }
                        ul { li { a href="/" { "Home" } } }
                    }
                    article { (PreEscaped(body)) }
                }
            }
        }
    }
}