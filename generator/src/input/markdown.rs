use pulldown_cmark::{Event, Parser};

pub fn transform_markdown(raw_md: &str) -> String {
  let parser = Parser::new(raw_md).into_offset_iter();
    
    // Simple Wikilink transformer: converts [[Page Name]] to <a href="Page-Name.html">Page Name</a>
    let transformed = parser.map(|(event, range)| match event {
        Event::Text(text) => {
            if text.contains("[[") && text.contains("]]") {
                let content = text.replace("[[", "").replace("]]", "");
                let href = format!("{}.html", content.replace(" ", "-").to_lowercase());
                Event::Html(format!("<a href=\"{}\">{}</a>", href, content).into())
            } else {
                Event::Text(text)
            }
        }
        _ => event,
    });

    let mut html_output = String::new();
    pulldown_cmark::html::push_html(&mut html_output, transformed);
    html_output
}