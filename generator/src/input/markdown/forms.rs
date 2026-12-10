//! Compact layout for the "Formas antigas" sections (historical forms of a character).
//!
//! The content writes each form as a list item with an image and a caption, either one form per item
//! (`* Ossos oraculares (...): ![..](img) — [[Zi Tools]] 44_3_1.`) or many forms per item, separated by
//! ` · ` (`* ![..](img) 合集 29418 · ![..](img) 合集 858`). Inside such a section, every list item that
//! contains images is rewritten as a row of cards (`li.forms > span.form > img + span.cap`), so the CSS
//! can lay them out as a compact grid with the caption under each image. Everything else passes as is.

use std::collections::VecDeque;
use pulldown_cmark::{CowStr, Event, HeadingLevel, Tag, TagEnd};

/** heading ids (the heading's source text) that start a section of historical forms */
const SECTIONS: &[&str] = &["Formas antigas", "Old forms", "Historical forms"];

pub struct FormsIter<'a, I: Iterator<Item = Event<'a>>>
{
  inner: I,
  out: VecDeque<Event<'a>>,
  /** level of the "Formas antigas" heading we are in */
  section: Option<HeadingLevel>,
  /** a heading start was seen; close the wrapper div after the heading ends */
  open_after_heading: bool,
  /** the events of the innermost list item, while it may still be a row of forms */
  item: Option<Vec<Event<'a>>>,
}

impl<'a, I: Iterator<Item = Event<'a>>> FormsIter<'a, I>
{
  pub fn new(inner: I) -> Self
  {
    Self { inner, out: VecDeque::new(), section: None, open_after_heading: false, item: None }
  }

  fn flush_item_raw(&mut self)
  {
    if let Some(evs) = self.item.take()
    {
      self.out.push_back(Event::Start(Tag::Item));
      self.out.extend(evs);
    }
  }

  fn handle(&mut self, ev: Event<'a>)
  {
    match &ev
    {
      Event::Start(Tag::Heading { level, id, .. }) => {
        self.flush_item_raw();
        if let Some(cur) = self.section
        {
          if *level <= cur
          {
            self.section = None;
            self.out.push_back(Event::Html("</div>\n".into()));
          }
        }
        if self.section.is_none() && id.as_ref().map_or(false, |id| SECTIONS.contains(&id.as_ref()))
        {
          self.section = Some(*level);
          self.open_after_heading = true;
        }
        self.out.push_back(ev);
      }
      Event::End(TagEnd::Heading(_)) if self.open_after_heading => {
        self.open_after_heading = false;
        self.out.push_back(ev);
        self.out.push_back(Event::Html("<div class=\"old-forms\">\n".into()));
      }
      _ if self.section.is_none() => self.out.push_back(ev),
      Event::Start(Tag::Item) => {
        self.flush_item_raw();
        self.item = Some(Vec::new());
      }
      Event::End(TagEnd::Item) => {
        if let Some(evs) = self.item.take()
        {
          self.emit_item(evs);
        } else {
          self.out.push_back(ev);
        }
      }
      Event::Start(Tag::List(_)) | Event::Start(Tag::Paragraph) | Event::Start(Tag::BlockQuote(_)) | Event::Start(Tag::CodeBlock(_)) => {
        // not a simple row of forms: keep the item as it was written
        self.flush_item_raw();
        self.out.push_back(ev);
      }
      _ => {
        if let Some(evs) = self.item.as_mut()
        {
          evs.push(ev);
        } else {
          self.out.push_back(ev);
        }
      }
    }
  }

  /** writes a buffered list item: as a row of forms if it has images, otherwise unchanged */
  fn emit_item(&mut self, evs: Vec<Event<'a>>)
  {
    let n_images = evs.iter().filter(|e| matches!(e, Event::Start(Tag::Image { .. }))).count();
    if n_images == 0
    {
      self.out.push_back(Event::Start(Tag::Item));
      self.out.extend(evs);
      self.out.push_back(Event::End(TagEnd::Item));
      return;
    }

    // split into: the text before the first image, then (image events, caption events) per image
    let mut prefix: Vec<Event<'a>> = Vec::new();
    let mut forms: Vec<(Vec<Event<'a>>, Vec<Event<'a>>)> = Vec::new();
    let mut in_image = false;
    for ev in evs
    {
      match &ev
      {
        Event::Start(Tag::Image { .. }) => { in_image = true; forms.push((vec![ev], Vec::new())); }
        Event::End(TagEnd::Image) => { in_image = false; forms.last_mut().unwrap().0.push(ev); }
        _ if in_image => forms.last_mut().unwrap().0.push(ev),
        _ => match forms.last_mut() {
          Some(f) => f.1.push(ev),
          None => prefix.push(ev),
        }
      }
    }

    let mut prefix = trim_events(prefix);
    self.out.push_back(Event::Html("<li class=\"forms\">".into()));
    if n_images > 1 && !prefix.is_empty()
    {
      // a label for the whole row
      self.out.push_back(Event::InlineHtml("<span class=\"forms-label\">".into()));
      self.out.extend(prefix.drain(..));
      self.out.push_back(Event::InlineHtml("</span>".into()));
    }
    for (img, cap) in forms
    {
      let mut cap = trim_events(cap);
      if !prefix.is_empty()
      {
        // one form: what was written before the image is part of its caption
        let mut all = std::mem::take(&mut prefix);
        if !cap.is_empty() { all.push(Event::Text(" — ".into())); }
        all.extend(cap);
        cap = all;
      }
      self.out.push_back(Event::InlineHtml("<span class=\"form\">".into()));
      self.out.extend(img);
      if !cap.is_empty()
      {
        self.out.push_back(Event::InlineHtml("<span class=\"cap\">".into()));
        self.out.extend(cap);
        self.out.push_back(Event::InlineHtml("</span>".into()));
      }
      self.out.push_back(Event::InlineHtml("</span>".into()));
    }
    self.out.push_back(Event::Html("</li>\n".into()));
  }
}

const SEPARATORS: &[char] = &[' ', '\t', '·', '—', '–', ':', ';', ',', '.'];

/** removes the separators (` · `, ` — `, `:`) and soft breaks at both ends of a caption */
fn trim_events<'a>(mut evs: Vec<Event<'a>>) -> Vec<Event<'a>>
{
  loop
  {
    match evs.first()
    {
      Some(Event::SoftBreak) | Some(Event::HardBreak) => { evs.remove(0); }
      Some(Event::Text(t)) => {
        let s = t.trim_start_matches(SEPARATORS);
        if s.is_empty() { evs.remove(0); } else { evs[0] = Event::Text(CowStr::Boxed(s.to_owned().into_boxed_str())); break; }
      }
      _ => break,
    }
  }
  loop
  {
    match evs.last()
    {
      Some(Event::SoftBreak) | Some(Event::HardBreak) => { evs.pop(); }
      Some(Event::Text(t)) => {
        // keep a closing period that belongs to an abbreviation like "p." or "c."? captions end with a reference, so a final "." is dropped
        let s = t.trim_end_matches(SEPARATORS);
        let l = evs.len() - 1;
        if s.is_empty() { evs.pop(); } else { evs[l] = Event::Text(CowStr::Boxed(s.to_owned().into_boxed_str())); break; }
      }
      _ => break,
    }
  }
  evs
}

impl<'a, I: Iterator<Item = Event<'a>>> Iterator for FormsIter<'a, I>
{
  type Item = Event<'a>;

  fn next(&mut self) -> Option<Self::Item>
  {
    loop
    {
      if let Some(ev) = self.out.pop_front()
      {
        return Some(ev);
      }
      match self.inner.next()
      {
        Some(ev) => self.handle(ev),
        None => {
          self.flush_item_raw();
          if self.section.take().is_some()
          {
            self.out.push_back(Event::Html("</div>\n".into()));
          }
          if self.out.is_empty() { return None; }
        }
      }
    }
  }
}
