use maud::{html, Markup};
use crate::{ctx::Ctx, model::iching::hex::HexPage};

fn main_hexagram(page: &HexPage, ctx: &Ctx) -> Markup
{
}

fn lines(page: &HexPage, ctx: &Ctx) -> Markup
{
  todo!()
}

pub fn body(page: &HexPage, ctx: &Ctx) -> Markup
{
  if page.seq.is_some() && page.name.is_some()
  {
    main_hexagram(page, ctx)
  } else {
    lines(page, ctx)
  }
}