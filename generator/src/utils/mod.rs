use crate::model::{BasePage, Language};


pub fn relative_adress_of_page(page: &BasePage, lang: Language) -> String
{
  let location = format!("{}/{}.html", lang.as_str(), &page.path.join("/"));
  location
}

pub fn absolute_adress_of_page(page: &BasePage, lang: Language) -> String
{
  format!("/{}", relative_adress_of_page(page, lang))
}