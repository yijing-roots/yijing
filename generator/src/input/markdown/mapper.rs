use std::{collections::{HashSet, VecDeque}, ops::Range};
use maud::{PreEscaped, html};
use pulldown_cmark::{CowStr, Event, LinkType, OffsetIter, Tag, TagEnd};

use crate::{db::{PageOrRef, DB}, error, warn, input::markdown::{Transformer, document::Document, ext::{MarkdownExt, MarkdownExtIter}}, utils::absolute_adress_of_page};

/** escapes a value for an html attribute */
fn attr(s: &str) -> String
{
  s.replace('&', "&amp;").replace('"', "&quot;").replace('<', "&lt;").replace('>', "&gt;")
}

/** the drawing title of a page whose title is a decided sense, as an attribute ` data-drawing="…"` (empty
 * otherwise): the script shows it instead of the title in the blank-page mode (view::blank) */
fn drawing_attr(page: &crate::model::BasePage, lang: crate::model::Language) -> String
{
  page.drawing(lang).map(|d| format!(" data-drawing=\"{}\"", attr(d))).unwrap_or_default()
}

/** what an ideographic description character says about the placement of the parts */
fn ids_description(c: char, lang: crate::model::Language) -> Option<&'static str>
{
  let pt = matches!(lang, crate::model::Language::PtBr);
  Some(match c {
    '⿰' => if pt { "descrição: à esquerda | à direita" } else { "description: left | right" },
    '⿱' => if pt { "descrição: em cima / embaixo" } else { "description: above / below" },
    '⿲' => if pt { "descrição: esquerda | meio | direita" } else { "description: left | middle | right" },
    '⿳' => if pt { "descrição: em cima / no meio / embaixo" } else { "description: top / middle / bottom" },
    '⿴' => if pt { "descrição: o primeiro rodeia o segundo" } else { "description: the first surrounds the second" },
    '⿵' => if pt { "descrição: o primeiro rodeia o segundo por cima" } else { "description: the first surrounds the second from above" },
    '⿶' => if pt { "descrição: o primeiro rodeia o segundo por baixo" } else { "description: the first surrounds the second from below" },
    '⿷' => if pt { "descrição: o primeiro rodeia o segundo pela esquerda" } else { "description: the first surrounds the second from the left" },
    '⿸' => if pt { "descrição: o primeiro cobre o segundo pelo alto e pela esquerda" } else { "description: the first covers the second from the top left" },
    '⿹' => if pt { "descrição: o primeiro cobre o segundo pelo alto e pela direita" } else { "description: the first covers the second from the top right" },
    '⿺' => if pt { "descrição: o primeiro cobre o segundo por baixo e pela esquerda" } else { "description: the first covers the second from the bottom left" },
    '⿻' => if pt { "descrição: as duas partes se sobrepõem" } else { "description: the two parts overlap" },
    _ => return None,
  })
}

pub struct MarkdownMapper<'a>
{
  deque: VecDeque<Event<'a>>,
  div_stack: Vec<(&'static str, usize)>,

  docs: &'a mut Document,
  transformer: &'a Transformer<'a>,
  offset_iter: OffsetIter<'a>,
  chinese_chars: &'a mut HashSet<char>,
  last_range: Range<usize>,

  file_contents: &'a str,

  is_cite: bool,
  /** inside `[[X|text]]`: what closes it instead of the link's end (`""` or `</span>` for a page without a body) */
  pothole_close: Option<&'static str>,
}

/** the class `utfN` of the one character a page shows (its `inline_text`, or the name of its image), so the
 * link is highlighted with that character, and the structuring words see it (view/yijing/formula.rs) */
fn shown_char_cls(page: &crate::model::BasePage) -> String
{
  let text = page.inline_text.clone().or_else(|| DB::copy_text(page)).unwrap_or_default();
  let mut cs = text.chars();
  match (cs.next(), cs.next())
  {
    (Some(c), None) => format!(" utf{}", c as u32),
    _ => String::new(),
  }
}

impl<'a> MarkdownMapper<'a>
{
  pub fn new(chinese_chars: &'a mut HashSet<char>, docs: &'a mut Document, transformer: &'a Transformer<'a>, offset_iter: OffsetIter<'a>, file_contents: &'a str) -> Self
  {
    Self {
      deque: VecDeque::new(),
      div_stack: Vec::new(),

      docs,
      transformer,
      offset_iter,
      chinese_chars,
      last_range: 0..0,

      file_contents,

      is_cite: false,
      pothole_close: None,
    }
  }

  fn advance(&mut self)
  {
    if let Some((event, mut range)) = self.offset_iter.next() {
      self.last_range = range.clone();

      match &event {
        Event::Start(Tag::Heading { id, level, classes, attrs }) => {
          let deque_pos = self.deque.len();
          if id.is_none() {
            let mut cur_pos = self.deque.len();

            // we are jumping the heading tag, so we need to insert them at deque_pos afterwards
            self.advance();
            let start = self.last_range.start;
            while cur_pos < self.deque.len()
            {
              if let Event::End(TagEnd::Heading(heading_level)) = &self.deque[cur_pos]
              {
                if heading_level == level
                {
                  break;
                }
              }

              cur_pos += 1;
              if cur_pos >= self.deque.len()
              {
                self.advance();
              }
            }

            self.deque.insert(deque_pos, Event::Start(Tag::Heading {
              level: *level, id: Some(CowStr::from(heading_id(self.file_contents[start..self.last_range.end].trim()))), classes: classes.clone(), attrs: attrs.clone()
            }));
          } else {
            self.deque.push_back(event);
          }
        }

        Event::Text(tx) => {
          if self.is_cite && tx.chars().next() == Some('^')
          {
            range.start += 1;
          }

          self.text(&self.file_contents[range]);
          if self.deque.is_empty()
          {
            self.advance();
          }
        }

        Event::Start(Tag::Link {
          link_type: LinkType::WikiLink { has_pothole },
          dest_url,
          title,
          id
        }) => {
          // wikilink() reports why a link is invalid
          if !self.wikilink(range.clone(), &dest_url, &title, &id, *has_pothole)
          {
            self.deque.push_back(Event::InlineHtml("<a class=\"broken\">".into()));
          } else if self.deque.is_empty() {
            self.advance(); // [[X|text]] to a page without a body puts nothing before the text
          }
        }

        Event::Start(Tag::Link { title, ..}) if !self.is_cite && self.file_contents[range.start..range.end].contains("[^") => {
          self.is_cite = true;
          self.deque.push_back(Event::InlineHtml("<cite>".into()));
          self.deque.push_back(event);
        }

        Event::End(TagEnd::Link) if self.pothole_close.is_some() => {
          let close = self.pothole_close.take().unwrap_or_default();
          if close == "</a>" { self.deque.push_back(event); }
          else if !close.is_empty() { self.deque.push_back(Event::InlineHtml(close.into())); }
          else { self.advance(); }
        }

        Event::End(TagEnd::Link) if self.is_cite => {
          self.is_cite = false;
          self.deque.push_back(event);
          self.deque.push_back(Event::InlineHtml("</cite>".into()));
        }

        Event::FootnoteReference(name) => {
          let footnote = self.docs.footnote(name, true);
          if footnote.backrefs == 1
          {
            self.deque.push_back(Event::InlineHtml(format!("<a id=\"caller-{}\"></a>", name).into()));
            self.deque.push_back(event);
          } else {
            self.deque.push_back(event);
          }
        }

        Event::Start(Tag::FootnoteDefinition(name)) => {
          let footnote = self.docs.footnote(name, false);
          if footnote.backrefs == 1
          {
            let name = name.clone();
            self.deque.push_back(Event::InlineHtml(format!("<a href=\"#caller-{}\">", name).into()));
            self.deque.push_back(event);
            self.deque.push_back(Event::InlineHtml("</a>".into()));
          } else {
            self.deque.push_back(event);
          }
        }

        _ => {
          self.deque.push_back(event);
        }
      }
    }
  }

  fn finalize(&mut self)
  {
    while let Some((name, pos)) = self.div_stack.pop()
    {
      error!("{}: unterminated {}", self.transformer.mk_pos_from(pos..), name);
    }
  }

  fn consume_until_tag(&mut self, tag_end: TagEnd, keep_the_tag: bool)
  {
    let mut start = None;
    while let Some((ev, range)) = self.offset_iter.next()
    {
      if start.is_none()
      {
        start = Some(range.start);
      }

      if let Event::End(cur_end) = &ev
      {
        if tag_end == *cur_end
        {
          // keep the tag
          if keep_the_tag
          {
            self.deque.push_back(ev);
          }

          return;
        }
      }
    }

    error!("{}: could not find tag end {:?}", self.transformer.mk_pos_from(start.unwrap_or_default()..), tag_end);
  }

  fn text(&mut self, text: &'a str)
  {
    let mut start = 0;
    macro_rules! advance
    {
      ($range:expr) => {
        if start != $range.start
        {
          self.deque.push_back(Event::Text(CowStr::Boxed(text[start..$range.start].to_string().into_boxed_str())));
        }

        #[allow(unused_assignments)]
        {
          start = $range.end;
        }
      }
    }

    let items: Vec<(MarkdownExt, Range<usize>)> = MarkdownExtIter::new(text).collect();
    let longest = self.transformer.db.longest_word();
    // the pinyin of the run of Chinese characters being written (one entry per character or word; None: no
    // pinyin known), and where the run starts in `text`: at its end, `run_pinyin` writes it after the run
    let mut pinyin_run: Vec<Option<String>> = Vec::new();
    let mut run_start = 0;
    // is the item at `k` a Chinese character written right after the one before it?
    let follows = |k: usize| k < items.len() && k > 0 && matches!(items[k].0, MarkdownExt::ChineseChar(_)) && items[k].1.start == items[k - 1].1.end;
    let mut i = 0;
    while i < items.len()
    {
      // a word with a page (幽人): the longest one that starts here, its characters written one after the other
      // (a line break, a punctuation mark or any other character in between ends the run)
      // inside the text of a [[X|text]] link, a character or a word is not a link of its own (no link inside a link)
      let inside_link = matches!(self.pothole_close, Some("</a>"));
      if let (true, MarkdownExt::ChineseChar(first)) = (longest > 1 && !inside_link, &items[i].0)
      {
        let mut run = vec![*first];
        while run.len() < longest && i + run.len() < items.len()
        {
          let k = i + run.len();
          match &items[k].0 {
            MarkdownExt::ChineseChar(c) if items[k].1.start == items[k - 1].1.end => run.push(*c),
            _ => break,
          }
        }
        if let Some((n, page)) = self.transformer.db.word_at(&run).filter(|(_, p)| p.title.get(self.transformer.lang).is_some())
        {
          advance!(items[i].1.start..items[i + n - 1].1.end);
          let pinyin = self.transformer.db.follow(page).pinyin.clone();
          let html = self.word_html(page, &run[..n]);
          self.deque.push_back(Event::InlineHtml(CowStr::Boxed(html.into_boxed_str())));
          if pinyin_run.is_empty() { run_start = items[i].1.start; }
          pinyin_run.push(pinyin);
          i += n;
          if !follows(i) { self.run_pinyin(text, &pinyin_run, run_start, items[i - 1].1.end); pinyin_run.clear(); }
          continue;
        }
      }

      let (ext, range) = &items[i];
      let (ext, range) = (ext.clone(), range.clone());
      i += 1;
      advance!(range.clone());

      match ext
      {
        MarkdownExt::ChineseChar(chr) =>
        {
          self.chinese_chars.insert(chr);
          if pinyin_run.is_empty() { run_start = range.start; }
          pinyin_run.push(match self.transformer.db.query_page(&chr.to_string()) {
            Some(PageOrRef::Page(page)) => self.transformer.db.follow(page).pinyin.clone(),
            _ => None,
          });

          let mut tmp = [0u8; 4];
          let char_string = chr.encode_utf8(&mut tmp);
          let cls = format!("utf{}", chr as u32);
          match self.transformer.db.query_page(&char_string)
          {
            Some(PageOrRef::Page(page)) => {
              let page = self.transformer.db.follow(page);

              // a character the font lacks: its page's image, or the one of a usage page (X-mw, X-sh…)
              let img = page.inline_img.as_deref()
                .or_else(|| if self.transformer.db.covers(chr) { None } else { self.transformer.db.glyph_image(chr).map(|(i, _)| i) });
              let (mut name, after) =
                if let Some(inline_img) = img {
                  (format!("<img class=\"inline-img\" src=\"{}\" alt=\"\" />", inline_img), html! { span.hidden-text { (char_string.to_owned()) }})
                } else {
                  (char_string.to_owned(), PreEscaped(String::new()))
                };

              if let Some(pinyin) = &page.pinyin
              {
                name = format!("<ruby lang=\"zh-Hant\">{}<rp>{}</rp></ruby>", name, pinyin);
              }

              let content = if inside_link {
                // the link around it gives the tooltip
                (html! { span.zh-elt.(cls) lang="zh-Hant" { (PreEscaped(name)) { (after) } } }).into_string()
              } else { match (page.is_empty, page.title.get(self.transformer.lang)) {
                  (false, Some(v)) => {
                    let location = absolute_adress_of_page(page, self.transformer.lang);
                    (html! { a.zh-elt.(cls) href={(location)} lang="zh-Hant" data-tooltip={(v)} data-drawing=[page.drawing(self.transformer.lang)] { (PreEscaped(name)) { (after) } } }).into_string()
                  }
                  (true, Some(v)) => {
                    let location = absolute_adress_of_page(page, self.transformer.lang);
                    (html! { span.zh-elt.(cls) href={(location)} lang="zh-Hant" data-tooltip={(v)} data-drawing=[page.drawing(self.transformer.lang)] { (PreEscaped(name)) { (after) } } }).into_string()
                  }
                  _ => name
                } };
              self.deque.push_back(Event::InlineHtml(CowStr::Boxed(content.into_boxed_str())))
            }
            _ => {
              let db = self.transformer.db;
              let html = if let (false, Some((img, page))) = (db.covers(chr), db.glyph_image(chr)) {
                // no page of its own and not in the font: the image of its usage page, linked to it
                let title = page.title.get(self.transformer.lang).unwrap_or("");
                format!("<a class=\"zh-elt zh-img {}\" lang=\"zh-Hant\" href=\"{}\" data-tooltip=\"{}\"><img class=\"inline-img\" src=\"{}\" alt=\"\" /><span class=\"hidden-text\">{}</span></a>",
                  cls, absolute_adress_of_page(page, self.transformer.lang), attr(title), attr(img), char_string)
              } else if let Some(desc) = ids_description(chr, self.transformer.lang) {
                // an ideographic description character (⿰, ⿱…): says how the parts are placed
                format!("<span lang=\"zh-Hant\" class=\"zh-elt zh-ids {}\" data-tooltip=\"{}\">{}</span>", cls, desc, char_string)
              } else {
                format!("<span lang=\"zh-Hant\" class=\"zh-elt {}\">{}</span>", cls, char_string)
              };
              self.deque.push_back(Event::InlineHtml(CowStr::Boxed(html.into_boxed_str())))
            }
          }
          if !follows(i) { self.run_pinyin(text, &pinyin_run, run_start, range.end); pinyin_run.clear(); }
        }

        MarkdownExt::NormalChar(chr) =>
        {
          self.deque.push_back(Event::Text(CowStr::Boxed(chr.to_string().into_boxed_str())))
        }

        MarkdownExt::Div(cls) =>
        {
          if cls.is_empty()
          {
            if let Some((divname, _)) = self.div_stack.pop()
            {
              self.deque.push_back(Event::InlineHtml(CowStr::Boxed(format!("</{}>", divname).into_boxed_str())))
            }
          } else {
            let mut use_cls = false;
            let name = match cls.as_str() {
              "caption" => "caption",
              "figcaption" => "figcaption",
              _ => {
                use_cls = true;
                "div"
              }
            };

            if use_cls
            {
              self.deque.push_back(Event::InlineHtml(CowStr::Boxed(format!("<{} class=\"{}\">", name, cls).into_boxed_str())));
            } else {
              self.deque.push_back(Event::InlineHtml(CowStr::Boxed(format!("<{}>", name).into_boxed_str())));
            }

            self.div_stack.push((name, range.start));
          }
        }

        MarkdownExt::CiteStart =>
        {
          self.deque.push_back(Event::InlineHtml(CowStr::from("<cite>")));
        }

        MarkdownExt::CiteEnd =>
        {
          self.deque.push_back(Event::InlineHtml(CowStr::from("</cite>")));
        }
      }
    }

    let last_range = text.len()..text.len()+1;
    advance!(last_range);
  }

  /**
   * after a run of Chinese characters in prose, how to say it: `<span class="py">jiǎ</span>`, shown "甲 (jiǎ)" by
   * the css only where a reader of Portuguese or English needs it (the translations, the interpretation, the
   * articles in prose) and hidden everywhere else (the Chinese texts, the character pages). Not written:
   * - when a character of the run has no pinyin (no page, or a page without `pinyin`): half a reading would mislead;
   * - for a quotation: a run of more than four characters, or one that touches Chinese punctuation (閫以內者，寡人制之);
   * - inside the text of a link (the link is the word).
   * A run already in parentheses, "(有言不信)", gets the class `py-in`: the css writes "(有言不信, yǒu yán bù xìn)",
   * not parentheses inside parentheses. Several readings of one character are kept, joined by "/" (hēng/xiǎng).
   */
  fn run_pinyin(&mut self, text: &str, run: &[Option<String>], start: usize, end: usize)
  {
    const QUOTE_MARKS: &str = "，。、；：！？「」『』《》〈〉…—";
    if run.is_empty() || text[start..end].chars().count() > 4 || matches!(self.pothole_close, Some(_)) { return; }
    let Some(readings) = run.iter().map(|p| p.as_deref().map(|p| p.split('/').map(str::trim).collect::<Vec<_>>().join("/"))).collect::<Option<Vec<_>>>() else { return };
    let before = text[..start].chars().next_back();
    let after = text[end..].chars().next();
    if before.is_some_and(|c| QUOTE_MARKS.contains(c)) || after.is_some_and(|c| QUOTE_MARKS.contains(c)) { return; }
    let inside = matches!(before, Some('(' | '（')) && matches!(after, Some(')' | '）'));
    let html = format!("<span class=\"py{}\" lang=\"zh-Latn-pinyin\">{}</span>", if inside { " py-in" } else { "" }, attr(&readings.join(" ")));
    self.deque.push_back(Event::InlineHtml(CowStr::Boxed(html.into_boxed_str())));
  }

  /** a word with a page (content/chinese/幽人.md), as one link with its title as the tooltip and the class
   * `zhw-N-M…` (the code points), so the hover marks every occurrence of the word; each character inside stays a
   * `zh-elt utfN` (not a link), so the hover of the character elsewhere marks it here too, and the structuring
   * words (view/yijing/formula.rs) still see it */
  fn word_html(&mut self, page: &crate::model::BasePage, word: &[char]) -> String
  {
    let db = self.transformer.db;
    let page = db.follow(page);
    let mut inner = String::new();
    for &c in word
    {
      self.chinese_chars.insert(c);
      let glyph = if db.covers(c) { None } else { db.glyph_image(c).map(|(i, _)| i) };
      match glyph {
        Some(img) => inner.push_str(&format!("<span lang=\"zh-Hant\" class=\"zh-elt zh-img utf{}\">{}</span>", c as u32, DB::glyph_html(img, Some(&c.to_string())))),
        None => inner.push_str(&format!("<span lang=\"zh-Hant\" class=\"zh-elt utf{}\">{}</span>", c as u32, c)),
      }
    }
    if let Some(pinyin) = &page.pinyin
    {
      inner = format!("<ruby lang=\"zh-Hant\">{}<rp>{}</rp></ruby>", inner, attr(pinyin));
    }
    let cls: Vec<String> = word.iter().map(|c| (*c as u32).to_string()).collect();
    let title = attr(page.title.get(self.transformer.lang).unwrap_or(""));
    let drawing = drawing_attr(page, self.transformer.lang);
    if page.is_empty
    {
      format!("<span class=\"zh-word zhw-{}\" lang=\"zh-Hant\" data-tooltip=\"{}\"{}>{}</span>", cls.join("-"), title, drawing, inner)
    } else {
      format!("<a class=\"zh-word zhw-{}\" href=\"{}\" lang=\"zh-Hant\" data-tooltip=\"{}\"{}>{}</a>", cls.join("-"),
        attr(&absolute_adress_of_page(page, self.transformer.lang)), title, drawing, inner)
    }
  }

  #[must_use]
  fn wikilink(&mut self, range: Range<usize>, dest_url: &CowStr<'a>, title: &CowStr<'a>, id: &CowStr<'a>, has_pothole: bool) -> bool
  {
    if dest_url.starts_with('#')
    {
      let ev = Event::Start(Tag::Link {
        link_type: LinkType::Inline,
        dest_url: dest_url.clone(),
        title: title.clone(),
        id: id.clone()
      });

      self.deque.push_back(ev);
      if !has_pothole {
        self.deque.push_back(Event::Text(dest_url[1..].to_owned().into()));
        self.consume_until_tag(TagEnd::Link, true);
      }

      return true; // handled
    }

    // [[X#frag]]: a place in page X (a heading's id is its text, e.g. [[Daodejing#42]]): the link goes to X, at #frag
    let (name, frag) = match dest_url.find('#') { Some(i) => (&dest_url[..i], &dest_url[i..]), None => (dest_url.as_ref(), "") };
    if let Some(v) = self.transformer.db.query_page(name)
    {
      match v
      {
        PageOrRef::Index(index) => {
          error!("{}: invalid wikilink [[{}]]: ambiguous, it can be any of these pages: {}", self.transformer.mk_pos(range), dest_url, index.join(", "));
          return false; // did not handle
        }
        PageOrRef::Page(page) => {
          // an old name (a redirect): the link goes to the new page, and the check asks for the new name
          let page = match self.transformer.db.redirect_target(page) {
            Some(Ok(target)) => {
              warn!("{}: [[{}]] is an old name, now [[{}]]: write the new name (research/tools/rename.py rewrites the links)", self.transformer.mk_pos(range.clone()), dest_url, page.redirect.as_deref().unwrap_or(""));
              target
            }
            _ => page,
          };
          let (title, should_include_title): (CowStr, bool) = if let Some(title) = page.title.get(self.transformer.lang) {
            (title.to_owned().into(), true)
          } else {
            error!("{}: invalid wikilink [[{}]]: the page has no version in {}", self.transformer.mk_pos(range), dest_url, self.transformer.lang);
            return false;
          };

          if has_pothole
          {
            // [[X|text]]: the text, linked to X, with X's title as the tooltip; a link to one of the four words
            // 元亨利貞 (or a manuscript's form of it) gets their class (view/yijing/formula.rs)
            let four = crate::view::yijing::formula::four_page(name);
            let cls = four.as_ref().map(|c| format!(" class=\"{}\"", c)).unwrap_or_default();
            if page.is_empty
            {
              self.pothole_close = Some(if four.is_some() { "</span>" } else { "" });
              if four.is_some() { self.deque.push_back(Event::InlineHtml(format!("<span{} data-tooltip=\"{}\"{}>", cls, attr(&title), drawing_attr(page, self.transformer.lang)).into())); }
            } else {
              let href = absolute_adress_of_page(page, self.transformer.lang) + frag;
              self.pothole_close = Some("</a>");
              self.deque.push_back(Event::InlineHtml(format!("<a{} href=\"{}\" data-tooltip=\"{}\"{}>", cls, attr(&href), attr(&title), drawing_attr(page, self.transformer.lang)).into()));
            }
            return true;
          }

          if page.is_empty
          {
            if let Some(img) = &page.inline_img
            {
              self.deque.push_back(Event::InlineHtml(format!("<span class=\"zh-elt zh-img{}\" data-tooltip=\"{}\"{}>{}</span>", shown_char_cls(page), attr(&title), drawing_attr(page, self.transformer.lang), DB::glyph_html(img, DB::copy_text(page).as_deref())).into()));
            } else if let Some(text) = &page.inline_text {
              self.deque.push_back(Event::InlineHtml(format!("<span class=\"zh-elt{}\" data-tooltip=\"{}\"{}>", shown_char_cls(page), attr(&title), drawing_attr(page, self.transformer.lang)).into()));
              self.deque.push_back(Event::InlineHtml(self.transformer.db.text_with_glyphs(text, self.chinese_chars).into()));
              self.deque.push_back(Event::InlineHtml("</span>".into()));
            } else if should_include_title {
              // through text_with_glyphs: a character of the title that the font lacks is drawn with its image
              let drawing = page.drawing(self.transformer.lang).map(|d| self.transformer.db.text_with_glyphs(d, self.chinese_chars));
              let ours = self.transformer.db.text_with_glyphs(&title, self.chinese_chars);
              self.deque.push_back(Event::InlineHtml(crate::view::blank::titles(&ours, drawing.as_deref()).into()));
            }

            self.consume_until_tag(TagEnd::Link, false);
            return true;
          }

          let dest_url = absolute_adress_of_page(page, self.transformer.lang) + frag;
          // [[X#frag]] without a text: X's title, then the place
          let title: CowStr = if frag.is_empty() { title } else { format!("{} §{}", title, &frag[1..]).into() };
          let ev = Event::Start(Tag::Link {
            link_type: LinkType::Inline,
            dest_url: dest_url.clone().into(),
            title: title.clone(),
            id: id.clone()
          });

          if let Some(img) = &page.inline_img
          {
            // a character drawn as an image: same tooltip and colour as the other characters
            self.deque.push_back(Event::InlineHtml(format!("<a class=\"zh-elt zh-img{}\" data-tooltip=\"{}\"{} href=\"{}\">{}", shown_char_cls(page), attr(&title), drawing_attr(page, self.transformer.lang), dest_url, DB::glyph_html(img, DB::copy_text(page).as_deref())).into()));
            self.consume_until_tag(TagEnd::Link, true);
          } else if let Some(text) = &page.inline_text {
            self.deque.push_back(Event::InlineHtml(format!("<a class=\"zh-elt{}\" data-tooltip=\"{}\"{} href=\"{}\">", shown_char_cls(page), attr(&title), drawing_attr(page, self.transformer.lang), dest_url).into()));
            self.deque.push_back(Event::InlineHtml(self.transformer.db.text_with_glyphs(text, self.chinese_chars).into()));
            self.consume_until_tag(TagEnd::Link, true);
          } else if let (true, Some(d)) = (should_include_title, page.drawing(self.transformer.lang)) {
            // a title that is a decided sense: the link carries the drawing title too (view::blank)
            let d = if frag.is_empty() { d.to_owned() } else { format!("{} §{}", d, &frag[1..]) };
            self.deque.push_back(Event::InlineHtml(format!("<a href=\"{}\" title=\"{}\" data-drawing=\"{}\">", attr(&dest_url), attr(&title), attr(&d)).into()));
            let ours = self.transformer.db.text_with_glyphs(&title, self.chinese_chars);
            let drawing = self.transformer.db.text_with_glyphs(&d, self.chinese_chars);
            self.deque.push_back(Event::InlineHtml(crate::view::blank::titles(&ours, Some(&drawing)).into()));
            self.consume_until_tag(TagEnd::Link, false);
            self.deque.push_back(Event::InlineHtml("</a>".into()));
          } else if should_include_title {
            self.deque.push_back(ev);
            self.deque.push_back(Event::InlineHtml(self.transformer.db.text_with_glyphs(&title, self.chinese_chars).into()));
            self.consume_until_tag(TagEnd::Link, true);
          } else {
            self.deque.push_back(ev);
          }

          return true;
        }
      }
    } else {
      error!("{}: invalid wikilink [[{}]]: no such page", self.transformer.mk_pos(range), dest_url);

      return false;
    }
  }
}

impl<'a> Iterator for MarkdownMapper<'a>
{
  type Item = Event<'a>;

  fn next(&mut self) -> Option<Self::Item>
  {
    let popped = self.deque.pop_front();
    if popped.is_some()
    {
      return popped
    }

    self.advance();
    let popped = self.deque.pop_front();
    if popped.is_some()
    {
      return popped;
    }

    self.finalize();
    None
  }
}

#[cfg(test)]
mod tests
{
  use std::path::PathBuf;

use pulldown_cmark::{Event, Options, Parser, Tag, TagEnd};

  use crate::{db::DB, input::markdown::{Document, Transformer, mapper::MarkdownMapper}, model::BasePage, output::assert_no_error};

  macro_rules! do_with_mapper
  {
    ($text:expr, $name: ident, $inner:block) => {
      let mut chinese_chars = std::collections::HashSet::new();
      let mut docs = Document::new();
      let db = DB::new();
      let transformer = Transformer::new(&db, crate::model::Language::En, $text, "test".to_owned(), 0);
      let mut $name = MarkdownMapper::new(
        &mut chinese_chars,
        &mut docs,
        &transformer,
        Parser::new_ext($text,
          Options::ENABLE_TABLES | Options::ENABLE_FOOTNOTES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS |
          Options::ENABLE_SMART_PUNCTUATION | Options::ENABLE_HEADING_ATTRIBUTES | Options::ENABLE_GFM | Options::ENABLE_SUPERSCRIPT |
          Options::ENABLE_SUBSCRIPT | Options::ENABLE_WIKILINKS).into_offset_iter(),
        $text
      );

      $inner
    }
  }

  macro_rules! do_with_mapper_nodb
  {
    ($text:expr, $name: ident, $db: ident, $inner:block) => {
      let mut chinese_chars = std::collections::HashSet::new();
      let mut docs = Document::new();
      let transformer = Transformer::new(&$db, crate::model::Language::En, $text, "test".to_owned(), 0);
      let mut $name = MarkdownMapper::new(
        &mut chinese_chars,
        &mut docs,
        &transformer,
        Parser::new_ext($text,
          Options::ENABLE_TABLES | Options::ENABLE_FOOTNOTES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS |
          Options::ENABLE_SMART_PUNCTUATION | Options::ENABLE_HEADING_ATTRIBUTES | Options::ENABLE_GFM | Options::ENABLE_SUPERSCRIPT |
          Options::ENABLE_SUBSCRIPT | Options::ENABLE_WIKILINKS).into_offset_iter(),
        $text
      );

      $inner
    }
  }

  #[test]
  fn simple_text()
  {
    do_with_mapper!("hello", mapper, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("hello".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });
  }

  #[test]
  fn div()
  {
    do_with_mapper!("::: hello\nyay\n:::", mapper, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("<div class=\"hello\">".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::Text("yay".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("</div>".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });

    do_with_mapper!("before\n::: hello\nyay\n:::\nafter", mapper, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("before".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("<div class=\"hello\">".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::Text("yay".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("</div>".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::Text("after".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });
  }

  #[test]
  fn div_bug()
  {
    do_with_mapper!("before\n::: figcaption\ntesting [^cite inside](https://example.com)\n:::\nafter", mapper, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("before".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("<figcaption>".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::Text("testing ".into())));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("<cite>".into())));
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Link {
        link_type: pulldown_cmark::LinkType::Inline,
        dest_url: "https://example.com".into(),
        title: "".into(),
        id: "".into()
      })));
      assert_eq!(mapper.next(), Some(Event::Text("cite inside".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Link)));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("</cite>".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("</figcaption>".into())));
      assert_eq!(mapper.next(), Some(Event::SoftBreak));
      assert_eq!(mapper.next(), Some(Event::Text("after".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });
  }

  #[test]
  fn wikilink()
  {
    let mut db = DB::new();
    let mut page = BasePage::default();
    page.title = crate::model::MultiLang::Single("some title".to_owned());
    db.add_page(&mut PathBuf::from("page"), page, false);
    db.on_populated_pages();

    do_with_mapper_nodb!("a [[page]] b", mapper, db, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("a ".into())));
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Link {
        link_type: pulldown_cmark::LinkType::Inline,
        dest_url: "/en/page.html".into(),
        title: "some title".into(),
        id: "".into()
      })));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("some title".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Link)));
      assert_eq!(mapper.next(), Some(Event::Text(" b".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });

    do_with_mapper_nodb!("a [[unknown]] b", mapper, db, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("a ".into())));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("<a class=\"broken\">".into())));
      assert_eq!(mapper.next(), Some(Event::Text("unknown".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Link)));
      assert_eq!(mapper.next(), Some(Event::Text(" b".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });
  }

  /** [[X#frag]] links to a place in X; [[X#frag|text]] shows the text */
  #[test]
  fn wikilink_fragment()
  {
    let html = pothole_html("[[page#42]] e [[page#42|cap. 42]]");
    assert_eq!(html, "<p><a href=\"/en/page.html#42\" title=\"some title §42\">some title §42</a> e \
<a href=\"/en/page.html#42\" data-tooltip=\"some title\">cap. 42</a></p>");
    assert_no_error();
  }

  #[test]
  fn wikilink_empty()
  {
    let mut db = DB::new();
    let mut page = BasePage::default();
    page.title = crate::model::MultiLang::Single("some title".to_owned());
    // add_page sets is_empty from its argument (a page whose body is empty)
    db.add_page(&mut PathBuf::from("page"), page, true);
    db.on_populated_pages();

    do_with_mapper_nodb!("a [[page]] b", mapper, db, {
      assert_eq!(mapper.next(), Some(Event::Start(Tag::Paragraph)));
      assert_eq!(mapper.next(), Some(Event::Text("a ".into())));
      assert_eq!(mapper.next(), Some(Event::InlineHtml("some title".into())));
      assert_eq!(mapper.next(), Some(Event::Text(" b".into())));
      assert_eq!(mapper.next(), Some(Event::End(TagEnd::Paragraph)));
      assert_eq!(mapper.next(), None);
      assert_no_error();
    });
  }

  /** the html of a markdown text, with pages 元 and 𥝢-sh (both with a body), "page" and "empty" (without one) */
  fn pothole_html(text: &str) -> String
  {
    let mut db = DB::new();
    for (path, title, inline, empty) in [("chinese/元", "head", None, false), ("chinese/usage/𥝢-sh", "𥝢 for 利", Some("𥝢"), false),
      ("chinese/貞", "consult", None, true), ("page", "some title", None, false), ("empty", "a term", None, true)]
    {
      let mut page = BasePage::default();
      page.title = crate::model::MultiLang::Single(title.to_owned());
      page.inline_text = inline.map(|s: &str| s.to_owned());
      db.add_page(&mut PathBuf::from(path), page, empty);
    }
    db.on_populated_pages();
    let mut transformer = Transformer::new(&db, crate::model::Language::En, text, "test".to_owned(), 0);
    transformer.transform_markdown(&mut Document::new(), &mut std::collections::HashSet::new(), text).trim().to_owned()
  }

  /** a wikilink to an old name (a redirect) links to the new page, with its title */
  #[test]
  fn wikilink_redirect()
  {
    let mut db = DB::new();
    for (path, title, redirect) in [("sources/Jiyun", "Jiyun", None), ("sources/集韻", "old title", Some("Jiyun"))]
    {
      let mut page = BasePage::default();
      page.title = crate::model::MultiLang::Single(title.to_owned());
      page.redirect = redirect.map(|r: &str| r.to_owned());
      db.add_page(&mut PathBuf::from(path), page, redirect.is_some());
    }
    db.on_populated_pages();
    let text = "see [[集韻]]";
    let mut transformer = Transformer::new(&db, crate::model::Language::En, text, "test".to_owned(), 0);
    let html = transformer.transform_markdown(&mut Document::new(), &mut std::collections::HashSet::new(), text);
    assert_eq!(html.trim(), "<p>see <a href=\"/en/sources/Jiyun.html\" title=\"Jiyun\">Jiyun</a></p>");
  }

  /** [[X|text]] shows the text, linked to X; to one of the four words 元亨利貞, with their class */
  #[test]
  fn pothole()
  {
    assert_eq!(pothole_html("a [[page|other words]] b"), "<p>a <a href=\"/en/page.html\" data-tooltip=\"some title\">other words</a> b</p>");
    assert_eq!(pothole_html("[[page|*it*]]"), "<p><a href=\"/en/page.html\" data-tooltip=\"some title\"><em>it</em></a></p>");
    assert_eq!(pothole_html("[[元|primordial]] offering"),
      "<p><a class=\"fw-four fw-tr fw-yuan\" href=\"/en/chinese/元.html\" data-tooltip=\"head\">primordial</a> offering</p>");
    assert_eq!(pothole_html("[[𥝢-sh|favourable]]"),
      "<p><a class=\"fw-four fw-tr fw-li\" href=\"/en/chinese/usage/𥝢-sh.html\" data-tooltip=\"𥝢 for 利\">favourable</a></p>");
    // a page without a body: no link; the text alone, or in a span for the four words
    assert_eq!(pothole_html("[[empty|words]] [[貞|test]]"),
      "<p>words <span class=\"fw-four fw-tr fw-zhen\" data-tooltip=\"consult\">test</span></p>");
    // the plain forms keep working, and a link after a pothole ends normally
    assert_eq!(pothole_html("[[page|x]] [[page]] [x](http://a.b)"),
      "<p><a href=\"/en/page.html\" data-tooltip=\"some title\">x</a> <a href=\"/en/page.html\" title=\"some title\">some title</a> <a href=\"http://a.b\">x</a></p>");
    assert_eq!(pothole_html("[[元]]"), "<p><a href=\"/en/chinese/%E5%85%83.html\" title=\"head\">head</a></p>");
    // a page that shows one character: its class utfN (the 𥝢 of Shanghai is seen as 利 by formula.rs)
    assert_eq!(pothole_html("[[𥝢-sh]]"),
      "<p><a class=\"zh-elt utf153442\" data-tooltip=\"𥝢 for 利\" href=\"/en/chinese/usage/𥝢-sh.html\">𥝢</a></p>");
    assert_no_error();
  }

  /** the html of a markdown text, with the pages 幽人 (a word), 幽 and 人 (characters), studies/月幾望 */
  fn word_html(text: &str) -> String
  {
    let mut db = DB::new();
    for (path, title, pinyin) in [("chinese/幽人", "the hidden one", Some("yōu rén")), ("chinese/幽", "dark", None), ("chinese/人", "person", None),
      ("chinese/幽人貞", "longer", None), ("studies/月幾望", "study", None)]
    {
      let mut page = BasePage::default();
      page.title = crate::model::MultiLang::Single(title.to_owned());
      page.pinyin = pinyin.map(|s: &str| s.to_owned());
      db.add_page(&mut PathBuf::from(path), page, false);
    }
    db.on_populated_pages();
    let mut transformer = Transformer::new(&db, crate::model::Language::En, text, "test".to_owned(), 0);
    transformer.transform_markdown(&mut Document::new(), &mut std::collections::HashSet::new(), text).trim().to_owned()
  }

  /** a word with a page is linked whole, the longest first; not across punctuation, spaces or line breaks */
  #[test]
  fn words()
  {
    let w = "<a class=\"zh-word zhw-24189-20154\" href=\"/en/chinese/幽人.html\" lang=\"zh-Hant\" data-tooltip=\"the hidden one\">\
<ruby lang=\"zh-Hant\"><span lang=\"zh-Hant\" class=\"zh-elt utf24189\">幽</span><span lang=\"zh-Hant\" class=\"zh-elt utf20154\">人</span><rp>yōu rén</rp></ruby></a>";
    let you = "<a class=\"zh-elt utf24189\" href=\"/en/chinese/幽.html\" lang=\"zh-Hant\" data-tooltip=\"dark\">幽</a>";
    let ren = "<a class=\"zh-elt utf20154\" href=\"/en/chinese/人.html\" lang=\"zh-Hant\" data-tooltip=\"person\">人</a>";
    let ji = "<span lang=\"zh-Hant\" class=\"zh-elt utf21513\">吉</span>";
    assert_eq!(word_html("幽人吉"), format!("<p>{}{}</p>", w, ji));
    // longest first: 幽人貞 wins over 幽人
    assert!(word_html("幽人貞").contains("data-tooltip=\"longer\""));
    assert_eq!(word_html("幽，人"), format!("<p>{}，{}</p>", you, ren));
    assert_eq!(word_html("幽 人"), format!("<p>{} {}</p>", you, ren));
    assert_eq!(word_html("幽\n人"), format!("<p>{}\n{}</p>", you, ren));
    assert_eq!(word_html("人幽人幽"), format!("<p>{}{}{}</p>", ren, w, you));
    // inside emphasis, and in a wikilink to the word
    let py = "<span class=\"py\" lang=\"zh-Latn-pinyin\">yōu rén</span>";
    assert_eq!(word_html("**幽人**"), format!("<p><strong>{}{}</strong></p>", w, py));
    assert!(word_html("[[幽人]]").contains("href=\"/en/chinese/%E5%B9%BD%E4%BA%BA.html\""));
    // a page with a Chinese name outside content/chinese is not a word
    assert!(!word_html("月幾望").contains("zh-word"));
    assert_no_error();
  }

  /** the pinyin after a short run of characters that all have it; not for a quotation (Chinese punctuation, more
   * than four characters) nor when a character has none; "(…)" around the run gives the class py-in */
  #[test]
  fn run_pinyin()
  {
    let py = |s: &str| word_html(s).matches("class=\"py").count();
    assert_eq!(py("o 幽人 aqui"), 1);
    assert!(word_html("(幽人)").contains("class=\"py py-in\""));
    assert_eq!(py("幽人吉"), 0);            // 吉 has no page here
    assert_eq!(py("幽人，幽人"), 0);         // a quotation
    assert_eq!(py("幽人幽人幽人"), 0);       // more than four
    assert_eq!(py("幽人 e 幽人"), 2);
  }

  /** the html of a markdown text, with the interpretation pages Hex07~, Hex07L1~, Hex08~ in the db */
  fn tilde_html(text: &str) -> String
  {
    let mut db = DB::new();
    for name in ["Hex07~", "Hex07L1~", "Hex08~"]
    {
      let mut page = BasePage::default();
      page.title = crate::model::MultiLang::Single(format!("{} - interpretation", name.trim_end_matches('~')));
      db.add_page(&mut PathBuf::from(format!("yijing/interpretation/{}", name)), page, false);
    }
    db.on_populated_pages();
    let mut transformer = Transformer::new(&db, crate::model::Language::En, text, "test".to_owned(), 0);
    transformer.transform_markdown(&mut Document::new(), &mut std::collections::HashSet::new(), text)
  }

  /** the interpretation pages X~: wikilinks work (several in one paragraph), and the ~ of a page name in prose is
   * literal (pulldown-cmark does not open or close a subscript with a ~ right after a letter or digit) */
  #[test]
  fn tilde_pages()
  {
    assert_eq!(tilde_html("[[Hex07~]] e [[Hex07L1~]] e [[Hex08~]]").trim(),
      "<p><a href=\"/en/yijing/interpretation/Hex07~.html\" title=\"Hex07 - interpretation\">Hex07 - interpretation</a> e \
<a href=\"/en/yijing/interpretation/Hex07L1~.html\" title=\"Hex07L1 - interpretation\">Hex07L1 - interpretation</a> e \
<a href=\"/en/yijing/interpretation/Hex08~.html\" title=\"Hex08 - interpretation\">Hex08 - interpretation</a></p>");
    for prose in ["Hex07~ e Hex08~", "Hex07~, Hex08~ (Hex07L1~/Hex08~).", "Hex07~a e Hex08~b", "shǎo ~ shā"]
    {
      assert_eq!(tilde_html(prose).trim(), format!("<p>{}</p>", prose));
    }
    // subscript and strikethrough still work where they are meant
    assert_eq!(tilde_html("a ~b~ c").trim(), "<p>a <sub>b</sub> c</p>");
    assert_eq!(tilde_html("a ~~b~~ c").trim(), "<p>a <del>b</del> c</p>");
    assert_no_error();
  }
}

/** the id of a heading: its text, with [[X|text]] written as text and [[X]] as X */
fn heading_id(s: &str) -> String
{
  let mut out = String::new();
  let mut rest = s;
  while let Some(a) = rest.find("[[")
  {
    out.push_str(&rest[..a]);
    match rest[a + 2..].find("]]") {
      Some(b) => {
        let inner = &rest[a + 2..a + 2 + b];
        out.push_str(inner.rsplit('|').next().unwrap_or(inner));
        rest = &rest[a + 2 + b + 2..];
      }
      None => { out.push_str(&rest[a..]); rest = ""; }
    }
  }
  out.push_str(rest);
  out
}

#[cfg(test)]
mod heading_id_tests
{
  #[test]
  fn heading_id()
  {
    assert_eq!(super::heading_id("[[Yuan|元]]"), "元");
    assert_eq!(super::heading_id("O [[Hex07]] e mais"), "O Hex07 e mais");
    assert_eq!(super::heading_id("Cauê"), "Cauê");
  }
}
