# Conventions (details)

Moved from CLAUDE.md on 2026-12-10. The core rules stay in CLAUDE.md.

## Hexagram and line front matter
These currently are defined entirely by front matter. Here's an example:

```yaml
title:
  pt-br: Hex04 - Encobrimento
  en: Hex04
seq: # the sequence number
  kingwen: 4
  fuxi: 17
  utf: ䷃
  # mw is a shorthand for Mawangdui
  mw: 13
name:
  sources:
    # re = received
    re: 蒙
    # sh = Shanghai Museum Manuscript (our own transcription; until 2026-12-08 this was `sh2`,
    # and `sh` held Shaughnessy's, now kept in content/sources/Unearthing the Changes - Xangai.pt-br.md)
    sh: 尨
    # Tsinghua Bie Gua (note that we support our markdown extensions on all these fields)
    tsi: |
      [[unk-char-mang]]
    # Mǎwángduī Manuscripts
    mw: 蒙
    # Fuyang Zhou Yi Manuscript
    fu: 蒙
    # Ma Guohan Gui Cang
    ma: 蒙
    # not contained here: wj for Wangjiatai Gui Cang, sg for our suggested version
  translations:
    pt-br:
      -
        # translations' o means original, and t means translation
        - o: 蒙
          t: Encobrimento

zhouyi: # judgement
  sources:
    re: |
      蒙：亨。
      匪我求童蒙，童蒙求我。
      初筮告，再三瀆，瀆則不告。
      利貞。
    # mw/sh follow the manuscript exactly: no punctuation, ＝ is the silk's ditto mark,
    # 乚 is a mark written on the silk, … marks lost text, and there are some `-mw` pages that
    # reference usages specific to this manuscript
    mw: …求童＝蒙＝求我初筮吉再參[[擯-mw]]＝即不吉利貞乚
    # (sh is … here: this part of the Shanghai strips is lost)
    fu:
      …我求童蒙求我…三瀆則不…
  translations:
    pt-br:
      # please disregard this translation - this is old and the effort has greatly improved since then
      - - o: 蒙：亨
          t: "Encoberto: bênçãos"
        - o: 匪我求童蒙
          t: O ego não busca a cegueira encoberta,
        - o: 童蒙求我。
          t: A cegueira encoberta `[é o que]` busca o ego
        - o: 初筮告
          t: Na primeira vez, a divinação é solene
        - o: 再三瀆
          t: Na segunda, terceira - profanação `[tornar o sagrado mundano]`.
        - o: 瀆則不告。
          t: Nesse caso, não é solene
        - o: 利貞。
          t: É benéfico `[manter a]` firmeza aos preceitos da natureza.
tuanzhuan: # commentary
  sources:
    re:
      蒙，山下有險，險而止，蒙。蒙亨，以亨行時中也。
      匪我求童蒙，童蒙求我，志應也。初噬告，以剛中也。
      再三瀆，瀆則不告，瀆蒙也。
      蒙以養正，聖功也。
xiangzhuan: # image
  sources:
    re: 山下出泉，蒙；君子以果行育德。
```

Here's an example of a line:

```yaml
title:
  en: Hexagram 04 Line 1
  pt-br: Hexagrama 04 Linha 1

zhouyi: # judgement
  sources:
    re: |
      初六：發蒙，利用刑人，用說桎梏，以往吝。
    mw: 初六廢蒙利用㓝人乚用說桎梏巳往閵
tuanzhuan: # commentary
  sources:
    re: |
      利用刑人，以正法也。
```

Source notes (2026-12-10): `source_notes:` next to `sources:` (under `name`, `zhouyi`, …) gives a short note for a source, shown after its alias as "dh · P.2530", e.g.

```yaml
zhouyi:
  sources:
    dh: 初九賁其趾舍車而徒
  source_notes:
    dh: P.2530
```

When the source has a page (`HexSource::page()`) and a heading of that page contains the note, the note links to that section (e.g. [[Dunhuang]] "Pelliot chinois 2530 (P.2530)"). Every `dh` value has one (which Dunhuang manuscript), written by `research/dunhuang/notes.py` from the `p*.tsv` lists (it only inserts the two lines; lines from Hex61L3 on are marked P.3872 B, as the 校釋 cites them). The same field can carry fragment numbers for `xp` or strip numbers for `sh`.

Variants (`variants:`, a list; written by `research/variants/insert.py` from `research/variants/variants.tsv`): each item has `s` (the source key), optional `e` (the edition or text inside the source, as the 校釋 writes it), `et` (what `e` means, the tooltip of `e`), `d` (the date, for `yin`), then `r` (the received text), `v` (what the source has), `p` (where it was found: "[[Wang Huaping 2020]] p.N", markdown, behind the ※ of the hexagram page and in the @ZHOUYI@ blocks of the character pages) and `p_en` (2026-12-12, optional): `p` in English, for the items whose `p` has Portuguese words (a note in parentheses); the English pages use `p_en` and fall back to `p`. Write it with the same source links and page numbers, and keep the Chinese as it is. In `variants.tsv` it is the optional 7th column (without the " · [[page]]" that insert.py adds from `pages.tsv`), so a rerun of insert.py keeps it. `et` and `d` are still Portuguese only (they show in Portuguese on the English pages).

```yaml
variants:
  - s: jd
    e: "姚"
    et: "edição de Yao Xin (姚)"
    r: "隍"
    v: "湟"
    p: "[[Wang Huaping 2020]] p.93 (o [[Jingdian Shiwen]] da edição 通志堂, no Wikisource, traz 姚作皇)"
    p_en: "[[Wang Huaping 2020]] p.93 (the [[Jingdian Shiwen]] of the 通志堂 edition, on Wikisource, has 姚作皇)"
```

Translations (`translations:` under `name`, `zhouyi`, … ; one list per language, each item one translation). An item is either the old plain list of phrases (`- - o: … t: …`, still read) or, preferably, a map with `phrases:` and optional `by`, `date`, `note` (about the whole translation). Each phrase has `o` (the Chinese) and `t` (the translation, markdown; words the translator adds go in backticks with brackets: `` `[é o que]` ``; the words that render 元亨利貞 can be written `[[元|primordial]]`, `[[貞|consultar]]`…, to give them the emphasis of the four words), and optionally `g` (glosses of single characters: shown as the tooltip of that character; a multi-character key is shown only in the details), `alt` (other readings, one or a list), `note`. The page shows only the Chinese and the translation, phrase by phrase; glossed characters are dotted-underlined, and `g`/`alt`/`note` are behind a ※ (hover / tap). Two items in the same language are shown one after the other, separated by "ou". Example:

```yaml
  translations:
    pt-br:
      - by: Fulano
        date: 2026-12
        note: Uma nota sobre a tradução inteira.
        phrases:
          - o: 匪我求童蒙
            t: Não sou eu que busco o jovem `[ainda]` encoberto
            g: {童: jovem, 蒙: encoberto}
            alt: [Não é o ego que busca a cegueira]
            note: 匪 pode ser lido 非.
```

## Notes for future sessions
Things learned while working that are not obvious from the files:
* English text (2026-12-12): `X.en.md` with its own `title:` is the English body; the generator takes `X.{lang}.md` when it exists, else the body of `X.md` (so a body left in a stub shows in every language: keep stub bodies language-neutral, or move them). `is_empty` is global, so links to a page that has text only in Portuguese still point to the /en/ page, which then shows the note "This page is not translated into English yet. Read it in Portuguese" (`view/plus.rs` `untranslated`, `.untranslated` in main.css; the strings are in `ctx.rs` `Translations`). Older English bodies still sit in some stubs of `content/chinese` (豚, some `custom/` and `pict/unk-char-*` pages): they show in pt-br too when there is no `.pt-br.md`; move them to `X.en.md` when those pages are translated (some are person pages, see `notes/translation.yaml`). Tracking of what is to translate: `research/tools/transsync.py` (CLAUDE.md, Core conventions).
* Sources by name (the person, 2026-12-12): in the pt-br and en prose a source is never named only in Chinese; it is the [[Latin-name]] link to its page in `content/sources` (titles of the new pages are "Latin (Chinese), what it is": "Tuanzhuan (彖傳), o comentário dos julgamentos"). `research/tools/srcnames.py` converts a name only where it stands in prose: not touching a Chinese character or Chinese punctuation (so 「…」, 孔穎達引《子夏傳》, 上博竹書三．周易 stay), not inside a link, a url, a {quotation @BOOK} of curated.md, or 「」『』“”; 《說文》 loses its 《》; a gloss after its own link (`[[Shuowen Jiezi]] (說文)`) and the bold head of a commentary bullet (`* **子夏傳** (via …)`, read by research/oldcomm/zh.py) stay. Not in the table (by hand): 釋文 (the Jingdian Shiwen, or the editors' transcription of a manuscript: "a transcrição do editor"), 正義, 集解, 本義, 春秋 (the chronicle or the period), 周書, single characters (詩, 書, 易, 象). The variant rows of the hexagram pages name their sources in Latin too (`HexSource::name`, e.g. "Shuowen Jiezi", "Mawangdui Ersanzi wen"). The Mawangdui commentaries in the character pages' variant lists are linked to their own pages ([[Ersanzi wen]], [[Miao He]]…), and a quotation whose reference already links the book shows only the reference.
* Conflicting identifications (the user, 2026-12-08): when scholars read a form differently, fetch historical images of the basic components each reading proposes (e.g. 勹 / 司 / 乳 / 夗 for ⿹勹子-sh), put them under Formas antigas, and compare them with the photo in a short note ("Comparação com a foto").
* Page titles ("X por Y (manuscrito …)") are placeholders: later they will be replaced by the meaning in our interpretation, because the title is shown as a tooltip over the character in the texts, which helps reading and translating a passage (the user, 2026-12-07).
* Shaughnessy's Private Use Area characters (`content/chinese/custom`): the svg images are much more legible in the text than png crops (the user). When a PUA glyph is the same form as an sh2 usage page, the `sh` value links the usage page, the usage page's `inline_img` is the PUA svg, and the PUA page only points to the usage page (done for 50 codepoints, 2026-12-07). Not merged, because the forms differ: EA45 (now merged with ⿱竺土-sh: the photo has 土 below), EA6F (⿱青示-sh: his 示 is on the right, the photo has it below), EA74 (⿺辶复), EB0B (⿲𠂤水𠂤), EB14 (⿱化止), EA87 (𫏡: the photo shows 豫). The PUAs whose sh2 is a Unicode character were not looked at.
* The image-only pages that are still used only in Shaughnessy's text (now on the page `Unearthing the Changes - Xangai`) or in the tsi/wj/ma/fu sources are listed under the "Usage pages" milestone (notes/milestones.md). The sh2 page of the same character usually already names Shaughnessy's form.
* Character images in the texts: prefer svg. For a form that is not in Unicode, compose one from the site font with `research/tools/compose_svg.py OUT.svg CHAR:x0,y0,x1,y1[:clip=a,b] ...` (needs fontTools: unzip its py3-none-any wheel and set FT_PATH). Done for ⿱宀躳-mw and ⿱𦣻九-sh. The user remembers some CSS/JS that composed IDS automatically; it was not found in content/assets or the generator (2026-12-08).
* The historical-form images are kept in the repository (decided by the user, 2026-12-07), so they survive if zi.tools goes offline. Always cite their source.

* Design principle (the team, 2026-12-10): the empty spaces are as important as the full ones, as the broken line of a hexagram is made of emptiness. Leave room around things; let the voids on the page be present (e.g. the cast page shows only the figure at first).
* Styling (2026-12-09): the CSS is `content/assets/main.css` (dark theme only; `-wbg` images are inverted; inline character images get `invert + brightness(2.5)` with `mix-blend-mode: lighten`, because many crops are light grey on white). Tooltips are one `position: fixed` box made by `content/assets/script.js` (from `data-tooltip`, or the `.tip-body` html of a `.has-tip` element, e.g. the ※ references of the variants), so they never widen the page. "Formas antigas" sections are turned into a grid of image cards by `generator/src/input/markdown/forms.rs` (each image + the text after it, separators ` · ` / ` — ` dropped; one image per bullet or many per bullet both work). The photos at the top of a usage page (an image alone in its paragraph + `::: figcaption`, the older ones in `::: older-photos`) are gathered by `generator/src/input/markdown/photos.rs` into `div.photos` (a row of the photos, then a row of small cards for the older ones), when two or more follow each other with no text between; a photo that has its own sentence stays where it is. In a gallery, a caption that starts with a link to a source page with a `short:` label (front matter, per language: set on Hunan Museum, Zhang Zhenglang, Jicheng I/III, Shangbo III, Tsinghua IV) is shown short (label · column or strip · HexNNLn), and the whole caption is the tooltip of the photo. The pages have `<meta name="viewport">` (2026-12-09): the base CSS sizes are for phones, with media queries at 700px and 1024px; test at 390px and 1280px. Screenshots: `firefox --headless --screenshot` works (no Chrome / playwright on the machine).
* Characters the font lacks (2026-12-09): the generator reads which characters `LXGWWenKaiMonoTC-Regular.ttf` covers (`DB::load_font_chars`); a character it lacks is drawn with its page's `inline_img`, or else with the `inline_img` of a usage page `X-mw` / `X-sh` / `X-fu`… (`DB::glyph_image`), in the texts, in `inline_text` links and in page titles. Characters the font has are never replaced. Page titles are added to the stripped font's character set. Since 2026-12-12 the subset also keeps every character of the written pages (the CJK punctuation 。，：「」〈〉, fullwidth forms, bopomofo were missing and drawn by another font), and wikilink titles go through `text_with_glyphs` too (a title with a character the font lacks showed a box). The font, LXGW WenKai **TC**, draws the inherited (舊字形, 傳承字形) printed forms and maps variant code points to one glyph: 為 and 爲 are both drawn 爲, 兌/兑, 戶/户/戸, 內/内, 敓/敚, 敎/教, 眞/真, 俞/兪, 產/産, 呂/吕, 宮/宫… (95 such pairs among the characters we use; check with fontTools: two code points with the same glyph name in the cmap). Since 2026-12-12 those code points come from a small helper font, `content/assets/IansuiVariants-Regular.ttf` (Iansui 芫荽, OFL, the same Klee One base; 62 characters, made by `research/tools/variantfont.py`, which also prints the css `unicode-range`): main.css declares it after LXGW in the same family, for weights 400 and 500, so the browser draws 為 as 為 and 爲 as 爲 (checked in headless Firefox). The generator subsets it like every .ttf (about 20 KB). Iansui alone cannot replace LXGW: it lacks 1,113 of our characters (繘, 虩, 臲卼, 柅…). Rerun variantfont.py when new variant pairs appear in the content. 户 is left out (Iansui draws it as a coriander leaf). The IDS characters (⿰⿱…) are in the font (drawn as dashed boxes, which is their normal look); they are muted and have a tooltip saying how the parts are placed.
* Generated pages (not in `content`, made in `main.rs` after the page loop): the home page `/<lang>/index.html` (texts in `ctx.rs`, `home_intro`), the hexagram index `/<lang>/yijing/hex/index.html` and the lists `/<lang>/{studies,tradition,history,sources}/index.html` (`view/index.rs`); `/index.html` sends the reader to pt-br or en. The navigation bar of the hexagram and line pages is `view/yijing/nav.rs`. Do not add a `content/index.md`: `[[index]]` is used for `symbols/index` and would become ambiguous.
* `cargo test` passes (the `wikilink_empty` test was fixed 2026-12-10).
* Titles never cut (2026-12-12): the hexagram index shows the part of the title after " - " under the name, wrapping only between words (no hyphenation, no broken words: "Encobrimen-to" was split before), with a trailing parenthetical ("O Mestre (o centro da multidão)") as a quieter line of its own (`nav::split_subtitle`, `span.meaning-sub`); on phones the grid has three columns, so a word of about twelve letters fits. The hexagram and line pages do not show the front-matter title (only the tab `<title>` and the hidden h1); the "← X" back link and the tooltips wrap.
* A `# heading` in a page body (2026-12-12): styled like the page title (`h1.page-title`: no uppercase, `--text-large`), not the browser's loud h1. When it is the first thing in the body it stands for the title and the front-matter title is not shown (before, any h1 anywhere in the body hid the title; now only a leading one does: `build/mod.rs`). Further down it opens a part of the page, centred, with the section gap.
* Line pages show the hexagram drawn with html bars (`nav::line_figure`, css `.hexfig`), sized to match the font glyph of the hexagram page. Yang/yin comes from the label of each line's `re` text (九 / 六), so a line page whose `re` does not start with its label (初九, 六二…) makes the figure disappear for the whole hexagram. Checked 2026-12-09: all 64 are distinct.
* The hexagram pages draw the figure with the same bars (the glyph stays in a hidden h1 for screen readers); each line links to its page, its tooltip says where it leads (初九 · 乾之姤 · 44). Line pages show, small, beside the figure, the hexagram the line leads to (之卦, the 左傳's way of naming a line), linked; 用九/用六 lead to 坤/乾 (`nav::zhi`, 2026-12-10).
* Explanations live on the generated page `/<lang>/guide.html` (`view/guide.rs`; linked by the "?" in the header): sources, signs (□ … 〔〕 ＝ 乚 ・ ⿰ ※ → [ ]), figures, variants. Keep the text pages free of help text; add new explanations there (2026-12-10).
* The cast page `/<lang>/cast/` (`view/cast.rs` + `content/assets/cast.js`; `/cast/` sends to the reader's language): the team's casting code (draws unchanged), with the state only in the URL fragment (`#l=…&c=…&d=…&q=…`, never sent to the server); no external requests; old `?lines=&changing=` links are moved into the fragment. The result links to our hexagram and line pages (every line of both figures links to its line page); the name shown beside the number is our own translation (`name.translations.<lang>`, first phrase), or nothing. The site is "Yi Jing" (yiji.ng): paths and code say `yijing` (renamed from `iching` 2026-12-10; the repository folder keeps its name).
* The structuring words (元亨利貞, 吉 凶 悔 吝 厲 无咎) get the class `fw` in the texts of the hexagram and line pages (all source rows and the Chinese column of the translations), shown as a faint emphasis dot under the character (著重號). The patterns are all in `generator/src/view/yijing/formula.rs` (元 only in 元亨/元享/元卿/元吉/元永貞/元羕貞; 亨/享 not after 用; 利 and 貞 everywhere; the manuscripts' 享 and 閵 included).
* The four words 元亨利貞 have an emphasis of their own (the person asked, 2026-12-12): besides `fw` they get `fw-four` and `fw-yuan` / `fw-heng` / `fw-li` / `fw-zhen`, shown as the open circle of the old punctuation (圈點) in gold (`--four-color` in main.css), while the verdicts keep the faint dot. Since 2026-12-12 (the person found the circle unbalanced) both marks are drawn with `::after` instead of `text-emphasis` (which drew the font's ○ heavy, at half the text size, under the right half of the box): centred under the glyph, on one centre line a small gap below its lowest stroke, sized in em of the character (dot 0.12em, ring 0.26em with a 0.04em line, about the weight of LXGW's thin strokes; minimum 3px / 6px on phones), the ring in a slightly softened gold (`--four-mark`), the dot `--fw-mark`. Characters drawn as images (𥝢 of Shanghai) get the same mark. Covered: 元 (in the patterns above, 元吉 included: we treat 元亨利貞 as a set), 亨 and 享, Shanghai's 卿 (亨) and 𥝢 (利; written `[[𥝢-sh]]`: a wikilink to a page that shows one character gets that character's class `utfN`, so formula.rs sees it, and the hover highlights it with the others). Not covered: Mawangdui's 和 for 利 in Hex61 (和涉大川), a one-off; marking every 和 would be wrong. In the translations, `[[元|primordial]]` (a wikilink with display text to 元, 亨, 享, 卿, 利, 𥝢-sh or 貞) gets the classes `fw-four fw-tr fw-…`: the same gold, with a thin solid underline in a faint gold, set low (circles do not suit Latin letters; dotted is the sign of a glossed character; until 2026-12-12 it was dotted). A plain `[[貞]]` (a cross-reference in prose) is not marked.
* **Extended pages `X+`** (the person, 2026-12-11): the page `X` stays short (keep it simple) and the full research goes to `X+` (`X+.md` stub with `title.en`, `X+.pt-br.md` with the content), in any folder (usually beside X; the context pages of the hexagrams and lines are in `content/yijing/context`). The generator (`view/plus.rs`) does the linking, so do not write these links by hand:
    * X shows a quiet link to X+ at the end of its text (class `context-link`): "contexto" / "context" on the hexagram and line pages (`HexNN+`, `HexNNLk+`, `HexNN_ALL+` for 用九/用六, linked right after the Zhouyi text), "aprofundar" / "in depth" on every other page (wiki and character pages). Only when X+ has text in the reader's language: the English context pages are still only titles, so the English line pages show no link.
    * X+ starts with "← title of X" above its title (class `plus-back`); the context pages therefore no longer begin with a hand-written `[[HexNNLk]]` (removed 2026-12-11; `ctxcheck.py` reports one if it comes back).
    * The folder lists (studies, history…) leave the X+ pages out: they are reached from X.
    * `[[X+]]` works as a wikilink; `+` is literal in the URL (`/pt-br/studies/元亨利貞+.html`) and the file servers we tried serve it (python http.server, with `+` or `%2B`).
    * Lookup by name: X+ is found by its file name (like a wikilink); if the name is ambiguous, the X+ in X's own folder.
* **Interpretation pages `X~`** (the person, 2026-12-12): the second companion of the hexagram and line pages, with our readings and comments: `HexNN~`, `HexNNLk~`, `HexNN_ALL~` in `content/yijing/interpretation` (stub `Hex07~.md` with `title.en`, `Hex07~.pt-br.md` with the text; titles "Hex07 - interpretação" / "Hex07 - interpretation"). `~` = "approximately": an interpretation is always an approximation. The same code as X+ (`view/plus.rs`, the "companion" pages):
    * The hexagram/line page shows "contexto · interpretação" in one `p.context-link` after the Zhouyi text (`plus::hex_links`), each link only when its page has text in the reader's language.
    * X~ starts with "← X" (class `plus-back`, like X+); it does not link to X+ (X is one click away; a hand-written `[[Hex07+]]` works if wanted).
    * The folder lists leave X~ out (`plus::is_companion`).
    * A `~` page whose X is not a hexagram or line page in `yijing/hex` (name `HexNN`, `HexNNLk`, `HexNN_ALL`) gets a warning in the check summary (nothing would link to it).
    * Markdown: `[[Hex07~]]` works, several in one paragraph too. The parser has ENABLE_SUBSCRIPT (`~x~` = subscript) and ENABLE_STRIKETHROUGH (`~~x~~`), but a `~` right after a letter or digit can neither open nor close them (like `_` inside a word), so "Hex07~ e Hex08~" in prose stays literal (test `mapper::tests::tilde_pages`). The content had no `~x~` subscript nor `~~` on 2026-12-12 (only "shǎo ~ shā", with spaces, which is literal). Subscript stays on: without it pulldown-cmark reads a single `~x~` as strikethrough. Avoid writing `~word~` with spaces around when a literal tilde is meant.
    * URL: `~` is an unreserved URL character: `/pt-br/yijing/interpretation/Hex07~.html` is served by python http.server (with `~` or `%7E`) and opens from file://.
* Quiet hexagram/line pages (2026-12-10, end of main.css): section headings are small spaced labels; the line pages have no visible title (hidden h1) and no "Zhou Yi" heading; no "wen #" (the number is in the nav); linked characters and source aliases show their underline only on hover (the dotted gloss underline stays). Only one weight of Crimson Pro (800) is loaded, so it cannot set running text.
* Headless Firefox screenshots: the profile cached old html, so new elements were missing from the shots. `user.js` in the screenshot profile now turns the cache off.
* maud: `span.a class=(x)` writes two `class` attributes (the browser uses only the first). Write `span class=(format!("a {}", x))` instead.
* Rare characters as svg (2026-12-10): `research/tools/compose_ids.py IDS OUT.svg [r=0.4] [in=x0,y0,x1,y1]` composes a character from its IDS with glyphs of the site font, on the font's em box (viewBox `0 -880 1000 1000`), so the svg sits on the line like a font character (CSS `img.inline-img[src$=".svg"]`: height 1em, `vertical-align: -0.12em`, `filter: invert(80%)` for the text colour). Parts missing from the font are expanded through its `EXPAND` table. 80 -mw/-sh usage pages now use such an svg (`content/chinese/pict/<page>-wbg.svg`); their png crops stay on the pages. Compare every new svg with the editors' print before using it: ⿺走耳-mw, ⿰尢也-sh, 杲-sh (the photo differs from the print), 巂-mw, 𪊬-sh, 𢼸-sh (𡵂 not in the font), ⿰糸𠄨-sh (𠄨 not in the font) were left as png, and so were the -fu pages, `custom/` (Shaughnessy's PUA) and the `pict/unk-char-*` pages.
* Copy and paste of rare characters: an image that stands for a character is followed by a `span.hidden-text` with the character (or the IDS of the page name: `DB::copy_text`), transparent and laid over the image, so selecting and copying a line gives complete Chinese text.
* Taps on phones (`script.js`, `interceptsTap`): a tap on a Chinese character, an IDS mark, ※, "?" or any element whose tooltip is not a link shows the tooltip in the bottom bar (with » to the character's page); every other link (navigation, source names, lines of the figure) opens directly. Tested with a copy of the page with `isTouchDevice = true` and synthetic `touchend` events.
* (Fixed by 2026-12-10: 𢷺 and 𫅪 are shown as their `inline_img`.)
* **Publishing and the base path** (2026-12-12, the person asked): the site is published on GitHub Pages at https://yiji.ng/ (custom domain) by `.github/workflows/pages.yml` on every push to `main` (since 2026-12-13 also when `live-trigger.yml` dispatches it, and with the open PRs labelled `live` merged in first: see the next item): a fresh `dist/`, `cargo run --release -- --check --base "$SITE_BASE" --dist ../dist` with the fonts (an error stops the deploy), then `.nojekyll` and `CNAME` (from `SITE_DOMAIN`), upload-pages-artifact and deploy-pages. The build needs only the repository (checked from a fresh clone: no srcmat, no research). The views, the wikilinks and the markdown all write urls from the root (`/pt-br/…`, `/chinese/pict/…`); `--base PATH` (`config::base()`) is added in one place, when a page is written (`utils::rebase_html`: every `href="/…"` and `src="/…"` that is not `//host`), plus the two things that are not attributes: the redirects of the root pages (`{base}` in `ROOT_INDEX` / `CAST_ROOT`) and the `base` of the cast data (`utils::site_url`); the css uses relative `url(./…)` and the js builds its urls from the cast data. Without `--base` the output is byte for byte what it was (checked with a diff of the whole dist). A sub-path site (https://yijing-roots.github.io/yijing/ if the domain is dropped: `SITE_BASE: /yijing`, `SITE_DOMAIN: ""`) was tested by serving `<tmp>/yijing/` with `python3 -m http.server`: 22,053 distinct urls of the pages all resolve, none outside /yijing, and css, fonts, photos load (headless Firefox). A new hand-made url in a `<script>` or a data attribute other than href/src would need `site_url`.
* **The `live` PRs on the site** (2026-12-13, Cauê and 元): the published site is main + the open PRs labelled `live`. Why a dispatch: the `github-pages` environment has a branch policy (custom, only `main`), so the deploy must run on the main ref; `live-trigger.yml` (on `push` to any other branch, filtered to branches that are the head of an open `live` PR, and on `pull_request` events that touch a `live` PR or the label) runs `gh workflow run pages.yml --ref main` with GITHUB_TOKEN (`actions: write`; a workflow_dispatch made with GITHUB_TOKEN does start a run). Both triggers are kept: a `pull_request` event does not run while the PR conflicts with main (no merge commit), and a `push` runs the workflow file of the pushed branch (an old branch without the file does not trigger). A doubled dispatch is harmless: `concurrency: pages` with `cancel-in-progress: true`. The build job checks out main with full history (`persist-credentials: false`: the repository is public), fetches `refs/pull/N/head`, merges with `git merge --no-edit` as github-actions[bot]; a conflict or a failed fetch is aborted and the PR left out (job summary + a comment marked `<!-- live-skip:SHA -->`, posted once per head SHA). The WIP file (`--wip`, generator `view/wip.rs`) is written from each merged PR's `git diff --name-only <merge-base> <head> -- content/`: any language file of a page marks the page in every language (key = the path without `.md` and `.<lang>`); a PR that merged another topic branch also marks that branch's pages. The note is prepended to the article body of every page kind (wiki, character, hexagram), before the `← X` link; css `.wip` (muted, small, italic). Caution: a `live` PR's generator code and content run in the build job (which can comment on PRs): that is why only people with write access can set the label, and forks are never merged. `research/tools/live.py` makes the same merge locally with `git merge-tree --write-tree` (no worktree touched until the result is ready; then `git reset --hard` of the temporary worktree writes only the changed files, so the watcher rebuilds once); the PR heads are fetched into `refs/live/N` of the local repository.
* **Renames and redirects** (2026-12-12, the person asked): a page whose front matter has `redirect: NAME` (a wikilink target, as in [[NAME]]; usually the stub `OLD.md`, for every language; the `title` is kept but only describes the old page) is an old name. The generator (`build::write_redirect`, html in `view/redirect.rs`) writes it, in every language the new page has, as a tiny page: a script `location.replace(NEW + location.hash)` (keeps the #fragment), a `meta refresh`, `link rel=canonical`, `robots noindex` and a plain link; the base path (`--base`) is put in every url there (that page does not go through `rebase_html`). Redirects are left out of the folder lists (`DB::pages_in`) and are not "empty pages" for the checks. A wikilink [[OLD]] still links to the new page (with its title), but the check warns `[[OLD]] is an old name, now [[NEW]]`: so the content stays on the new names and the warning catches templates or scripts that still write the old one; a bare Chinese character whose page is a redirect follows it silently. The check reports as errors a redirect to a missing or ambiguous page, to another redirect (a chain: point it to the final page) and loops (`DB::check_redirects`). Tool: `research/tools/rename.py OLD NEW [--no-redirect] [-n]` (OLD a name or a content path; NEW a name, or `folder/Name` to move): `git mv` of OLD.md / OLD.pt-br.md / OLD.en.md (not the companions OLD+ / OLD~: it says when they exist), the stub with the old titles and `redirect: NEW`, every `[[OLD]]`, `[[OLD|…]]`, `[[folder/OLD]]` rewritten in content/ and research/ (not research/texts, images), the files listed, and the lines that name the old files or have 'OLD' as a string in a script (e.g. the srcnames.py table) listed to check by hand. It refuses a NEW name that already exists anywhere (links would be ambiguous). No redirects were added for the renames of 2026-12-11/12 (Jiyun, the English file names, the context pages): nothing outside linked to them yet (the person). Tested: unit tests (db, mapper, view::redirect) and an old url served with `python3 -m http.server` in headless Firefox, with a #fragment and with `--base /yijing`: it lands on the new page, at the fragment.
* **Stale files in dist/** (2026-12-12, the person asked): after every build that gets to the end (`--check` and each rebuild of the watch mode) `build::remove_stale` removes the files of `dist/` that the build did not write or copy (`Built::files`: the pages, the copies, the root pages and the `.woff2` the font thread writes, so `--no-fonts` keeps them), printing each, then the empty folders. It keeps hidden files and `CNAME`, follows no links, and does nothing when the content folder is inside `dist/` or `dist/` has a `.git`. A page whose front matter fails is not written, so its old html is removed too (the error is reported).
* **Word pages** (2026-12-13, the person asked in the review of PR #3): a page in `content/chinese/` whose name is two or more Chinese characters (`幽人.md`, not a usage page, not a redirect) is a word. `DB::collect_words` (on `on_populated_pages`) keeps them by first character, longest first; `MarkdownMapper::text` checks, at each Chinese character, the run of Chinese characters that follow it directly in the same text event (a line break, punctuation, a space, markup such as `**` or an escape end the run) and writes the longest word found with `word_html`: `<a class="zh-word zhw-24189-20154" href data-tooltip>` (a `span` when the page has no body; ruby with the page's `pinyin`) around one `span.zh-elt.utfN` per character (not links, so no nested `<a>`). The hover (`script.js`) takes the `.zh-word` first and marks every `.zhw-…`, so all occurrences of the word light up; hovering a lone 幽 elsewhere still marks the 幽 inside the word (its `utfN`). formula.rs still sees each character (幽人貞吉 keeps the marks of 貞吉). Pages with Chinese names in other folders (studies/元亨利貞, studies/月幾望) are not words. Not covered: the Chinese column of a translation phrase with glosses (`g`), which is written character by character. `@ZHOUYI@` and `@TEXTS@` count the whole word (they already took a string). `[[幽人]]` is a normal wikilink (shows the title).
* **Shared parts** (2026-12-14, Cauê asked: an index of the passages that use the same parts, to find relations between the texts, kept out of the main page). `generator/src/charblocks/shared.rs`, appended by `charblocks::Data::with_shared` (called from `build::read_page`) at the end of the text of a context page `HexNN+` / `HexNNLk+` / `HexNN_ALL+` and of a chapter page `Daodejing NN` (the name comes from `shared::ddj_page` only), in each language whose text has a body (an English stub with no text is left alone). It is a `<details class="shared-parts">` (folded; css in main.css), with a short paragraph (what it is: drawing or sound, not meaning; today's shape) and one bullet per part: `* **妻**: aqui 淒 (Xangai); 妻 em [[Hex09L3|Hex09L3]], …; 緀 em …`. Rules: the passages are every hexagram and line page (all the texts of `zhouyi.sources`: re, mw, sh, fu, xp, dh; a `[[X-sh]]` link counts as X, a usage page named by an IDS as that IDS; marks, `unk-…` and 乚 are left out) and the 81 chapters of the Daodejing (the `text.sources` of `content/daodejing/Daodejing NN.md`: re, mw-a, mw-b, shown as "Mawangdui A/B"; `research/texts/道德經` when a chapter page has none); the parts of a character are the immediate parts of its first IDS in `research/ids/ids.txt`, going down only through the subtrees without a character of their own, plus the character itself; a part is shown only when it is in at most `MAX_UNITS` (12) passages and not in `EXCLUDE` (water, heart, mouth, person, hand, and pieces of today's shape that are strokes or join different old drawings: 亽 丆 乛 龴 𡗗 龷 龶 𣥂 𧘇…); another passage is listed only when a *different* character carries the part (the same character is on the character pages); the rarest part first, the characters in the order of their first passage, the passages in the text's order; the manuscripts in parentheses only when the received text of that passage does not have the character. A chapter of the Daodejing is counted always but linked (and listed) only when a page with its name exists, so the build stays without errors while the chapter pages move. A part in more than 12 passages and at most `MAX_COMMON` (40) gets a short line instead, after a sentence that introduces them: `* **谷**: aqui 谷, 浴 (Mawangdui A, Mawangdui B); também 容, 裕, 欲, 俗, 谿, 卻 (33 passagens)` (the other characters only, at most 8; Cauê's idea, 2026-12-14); at most `MAX_COMMON_LINES` (5) of them per page, first those this passage writes with more than one character (a manuscript's variant, like the silk's 浴 for 谷 in chapter 6), then the rarest; the others only counted ("E mais N partes comuns, não listadas."). Numbers (2026-12-14, with the silk of the Daodejing): a context page has 2 full lines in the median (13 at most) and 6 lines in all in the median (18 at most, Hex48+; 5 pages have no block); a chapter 8 full lines in the median (27 at most) and 13 in all (32 at most, chapter 20). Guodian is not read yet (`gd`, when the chapter pages have it, comes in by itself).
* **The chapters of the Laozi** (2026-12-14, Cauê asked: the Daodejing is a section of its own, `content/daodejing`): `Daodejing NN.md` has, like a hexagram page, `text:` with `sources` (`re` the received text, 王弼's edition; `mw-a` / `mw-b` the Mawangdui silk copies A (甲本) and B (乙本), the Wikisource transcription; `gd` Guodian when it is transcribed), `source_notes` and `translations` (the same format as the hexagram pages; empty for now), and a body with the way ← / →. All written by `research/tools/laozi.py page` (rerun it after changing the script; do not edit the pages by hand while the script writes them). The generator (`build/mod.rs` → `view/laozi.rs`) reads a page of `content/daodejing` with a `text` key (from the stub, also when a `.pt-br.md` exists) as `model::laozi::LaoziPage` and shows the sources with the hexagram code (`view::yijing::hex::sources_and_translations`, with `Work::Laozi`: the same rows, aliases, notes, character links and hover; the oracle words 元亨利貞 吉凶… are not marked; the received text has its own description and links to [[Laozi]], `HexSource::description_in` / `page_in`). The sources are `HexSource` values (`Guodian` gd, `MwLaoziA` mw-a, `MwLaoziB` mw-b; the guide lists them under "No Daodejing"). `source_notes` may now be given per language (`mw-a: {pt-br: colunas 9-12, en: columns 9-12}`; a plain string still works, for every language). CSS: `article.laozi` takes the quiet source rows of `article.hex`, and its notes go under the alias in a narrow column.
