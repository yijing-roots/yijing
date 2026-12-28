# yi jing studies project
## Overview

This project goals are the following:

* Provide a faithful reference of old chinese texts and manuscripts, sticking with what is found in each manuscript and helping compare multiple versions
* Be an open source tool to aid in their interpretation by providing a reference to each chinese character, and easily finding where else that same character is used
* Provide a collectively built interpretation by building upon interpretation of each character
* Restore and revive the ancient knowledge contained within these texts with creativity, discernment and truth.

The idea behind this project has come from an observation of the Yi Jing manuscripts, and how tracing back the original drawings offer a profound and meaningful way to analyze those texts: the words may have changed meaning throughout time, but their underlying drawing contain the and the evolution of the Chinese language.

## Premises
### 1 - We welcome multitude and multiplicity of views
While it is in this project's goal to provide an interpretation of the chinese texts, the more viewpoints we have, the more perspectives we have, the better. Because of that, this project stands against arguments of authority, and from interpretation dogma that may close ourselves to the truth of what is in fact true.

We welcome different interpretations and different observations of what a character's drawing might reference. We welcome relevant contextual details about life in the period of 1000-500 BCE. We put ourselves in the shoes of the rural society of Ancient China so that we understand the metaphors. We trust that ancient texts, at the dawn of Chinese writing, used drawings intentionally rather than phonetically, and we explore this territory with open-mindedness.

### 2 - We welcome facts, and separate them from interpretation
Facts are:
* Where is this word also used? Are there other texts or poems where it appears? What time period were these texts in?
* What is actually in the manuscripts? What is actually seen in them?
* What other texts or found archeological artifacts can enrich our view and give context regarding a word, practice, cultural tradition
* What chinese traditions or sayings are still in place that might help clarify a certain word or practice

Intepretations are:
* What is the meaning of this word?
* What does this drawing stand for? What word does this drawing actually reference?
* What other filological studies were made after this word, and what are their view?
* What does this word derive from?
* Modern chinese interpretation of a word

In this project, we welcome both. Facts need to be verified and care must be exercised so that the information in there is as close to the truth as possible. Interpretations, as mentioned in the first premise, are very welcome and the more we have, the better

### 3 - We keep it simple
Our goal isn't to be a verbose academic work, that requires a specialized vocabulary. We - just like the original Yi Jing - prefer simplicity, ease of understand, and succintness over verbosity. When a word contains many references, from different times, we may want to provide a extended/related articles so that we can still provide all the facts, while keeping the main article succint.

Note that succint does not mean that we hide or silence the multitude of views.

## Project Structure
### generator folder
The generator is a Rust project that crawls through the content folder, reads the markdown files and generates an html structure in the `dist` folder. Its main features are:

* Contains support for front matter. Some content is almost entirely written as front matter (e.g. the hexagrams and lines)
* Multi-language output
    * Front matter has some fields that contain multi-language support, such as `title`
    * All pages can add language-specific content by adding a `myarticle.{lang}.md`, file - like `myarticle.pt-br.md`
* Converts [[wikilinks]] into actual paths
    * The link text is updated with the title in the current contextual language
    * There is support for an inline image instead of a title (used mostly for custom chinese characters)
    * There is a `is_empty` flag that can be used so that links aren't generated, only the title is replaced - useful for translating terms into language-specific ones
* Special output for Hexagrams and Hexagram lines (inside `content/yijing/hex`): the figure alone on the first screen; open, the name, the received text, our translations and the summary of our interpretation (X~); folded behind small arrows (`<details>`, 2026-12-14, Cauê asked: simple for those who do not study the Yi): Manuscritos (all the sources side by side, and the variants under a quiet label; Cauê, 2026-12-15), As nossas vozes (the rest of X~); last, the "contexto →" link to X+. The Ten Wings are not shown on these pages (Cauê's decision, 2026-12-14). The Daodejing chapters fold their sources the same way. See notes/conventions.md "The folded groups".
* Contains some markdown extensions:
    * Most extensions that [pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark/) supports
    * `^` at the start of a line:  \<cite\>citation\</cite\> (citation ends at the end of that line)
    * `::: <classname>` start of a special div block
        * some special classnames make different html tags: figcaption, caption
        * `:::` marks the end of that block
    * See the code for these extensions at `generator/src/input/markdown/ext.rs`, and how they are outputted at `generator/src/input/markdown/mapper.rs`
* Character pages (`content/chinese/C.pt-br.md` / `C.en.md`) are written by hand, with marker lines that the generator fills at build time (`src/charblocks`, since 2026-12-12; before, research/tools/charpage.py wrote the pages from templates in research/charmanual):
    * `@FORMS@` / `@FORMS:X@`: the old forms of C (or of its component X), from `research/chardata/forms.json`, which `research/tools/chardata.py` writes from the 小學堂 / zi.tools / CUHK caches (local only: run it after fetching; `addforms.py` and `research/chardata/forms.yaml` choose the forms)
    * `@ZHOUYI@`: C in the received Zhouyi and in the variants of the hexagram pages, counted live
    * `@TEXTS@`: how many times C is in `research/texts`, per period (`research/texts/periods.yaml`)
    * `@COMPONENTS@` (component pages): where the component is, in our pages and manuscripts, and by today's form from `research/ids/ids.txt` (CJKVI/CHISE IDS; that folder alone is GPL v2 or later, see its README); replaced compuse.py
    * shared parts (2026-12-14, the person asked; not a marker): at the end of each context page `X+` of a hexagram or line, and of each chapter page `Daodejing NN`, a folded block (`<details>`) lists the other passages (hexagrams, lines, chapters; received text and manuscripts) where a *different* character shares a rare part of today's shape (IDS) with a character of this one, e.g. 淒 (Shanghai, Hex64L3) and 妻 (Hex09L3); drawing or sound, not meaning; the commoner parts (13-40 passages) get a short line with the characters only (谷: 浴, 欲, 俗…), at most 5 per page. `src/charblocks/shared.rs` (the count limit, the excluded parts; a chapter is linked only when its page exists); details in notes/conventions.md
    * the fixed phrases of the blocks, in both languages, are in `src/charblocks/phrases.rs`; `cargo run -- --expand DIR` writes the pages with the markers filled, to see what the generator reads
* Special output for Chinese words:
    * Each chinese word being outputted contains a special markup so that all words of the same character are highlighted when a mouse over happens
    * If there is an article available for that specific Chinese word, it is linked in the HTML automatically (no need to add a wikilink for it), and its title is shown as a tooltip when a mouse over happens
    * Words of more than one character (2026-12-13, the person asked): a page `content/chinese/幽人.md` (+ `.pt-br.md` / `.en.md`, title like the character pages) makes 幽人 one link wherever the two characters are written together (prose, hexagram texts, `mw`/`sh`…), the longest word first; not across punctuation, spaces or line breaks. Hover marks every 幽人; the characters inside stay marked when 幽 or 人 is hovered elsewhere, and reach their own pages from the word's page. `@ZHOUYI@` and `@TEXTS@` work on a word page. Details in notes/conventions.md.
* Blank-page mode (Cauê, 2026-12-19; `view/blank.rs`, the name in one place there): a setting on the page Configurações / Settings (linked in the footer), turned on after a confirmation and kept in localStorage, that hides our translations and the X~ interpretation on hexagram and line pages (class `.ours`) and shows a decided character or word page by its `drawing_title` (front matter of the stub, `pt-br:` / `en:`, e.g. 屯 "um traço curvo com um nó ou broto (屯)") in its title, links and tooltips. The context pages X+ keep their readings. A page whose title becomes a decided sense (no "(a interpretar)") needs a `drawing_title`.
* Chinese font stripping - Collects all chinese words used and strips the web fonts so that only the characters used are available

You can run the generator with `cargo run` (if `generator/target` is not executable for your user, set `CARGO_TARGET_DIR` to another folder): it builds the site, prints a summary of the problems, and keeps watching for changes, rebuilding when changes are detected. `cargo run -- --check` builds once, prints the summary and exits (code 1 when there are errors); add `--no-fonts` to skip the slow font subsetting. The fonts are subset in a background thread, after the html is written. Code: `src/build/` (reading the pages, writing the html, the font thread, the image check), `src/report.rs` (the problems), `src/config.rs` (folders, `--verbose`, `--base`).

### content folder
This is where the main content goes.

Note that images should contain a suffix `-wbg` when they have a white background, so that the dark theme inverts them in the CSS output.

#### content/assets
Contains the raw fonts used, some terms that are only used in translations, and some chinese-related assets (we later started adding those assets directly to the chinese folder, this could use some unification)

#### content/chinese

Contains the Chinese word references. Most of these currently don't contain any real textual references (you can find which do have more content by searching for the ones that have .pt-br versions). They are either here as:
    * a test
    * so that we can provide an inline image for the ones that either don't have a unicode definition or that are missing from our font (note that there are many characters that use a non-chinese unicode region E000..F8FF that were taken from Shaughnessy PDF reference of the Shangai manuscripts)
    * discussion about usage in the manuscripts (in the `usage` dir) - contain some discussion about the identification of some characters that are hard to identify from the manuscripts

Note that when a character doesn't exist in the Unicode standard, it is preferred to be referenced through its IDS form

#### content/history
Articles on history and cultural references (e.g. Western Zhou, Rituals and sacrifices, Bronze vessels).

#### content/studies
Studies of words and passages of the Zhouyi (moved from history on 2026-12-09, the user asked for a better organisation): 元亨利貞 (a short page; the full study is 元亨利貞+), 貞 - occurrences, 月幾望, and the pages on interesting comments of the 校釋 (Hex39 - 蹇 and 謇, Hex48 - 繘井, Hex60L1 - 戶庭 and 戶牖); History and customs (the lines that allude to events and customs, with the records; 2026-12-10); Shanghai marks (the red and black marks of the Shanghai strips: a table computed by `research/tools/shmarks.py` from the `sh` values, and the theories; 2026-12-11); Hidden speech (聞一多 on the 象 of the Yi and the 興 of the Shijing as 隱, the fish as the hidden word for the mate; 2026-12-12).

#### content/tradition
How the Yi was used and transmitted: Early quotations (the early quotations of the Zhouyi), Changing lines. Wikilinks are by page name, so moving a page between folders does not break links.

#### content/daodejing
The Daodejing (老子), a section of its own like the Zhou Yi, since it may be translated one day (Cauê, 2026-12-14): the central page `Daodejing` (the list of the chapters) and one page per chapter, `Daodejing 01` … `Daodejing 81` (two digits; cite `[[Daodejing 05]]`), written by `research/tools/laozi.py page`. Like the hexagram pages, a chapter's front matter has `text:` with `sources` (`re` the received text, 王弼's edition; `mw-a` / `mw-b` the Mawangdui silk copies A and B, the Wikisource transcription, see [[Mawangdui Laozi]]; `gd` Guodian, not yet), `source_notes` (per language: the columns of the silk, its order) and `translations` (empty), all facts but the translations; the generator shows them side by side (`view/laozi.rs`, with the hexagram code). The old names (`Daodejing 5`, in content/studies/Daodejing) are redirects.

#### content/yijing/context
The companion pages of the hexagrams and lines (the words in their time, the manuscripts, the old commentaries, readings): `Hex01+` (judgement), `Hex01L1+` (line), `Hex01_ALL+` (用九/用六): they are the extended pages (`X+`, see Core conventions) of the hexagram and line pages, which link to them ("contexto") and are linked back ("← Hex01L1") by the generator. Titles stay "Hex01L1 - contexto" (pt-br) / "Hex01L1 - context" (en).

#### content/yijing/interpretation
The interpretation pages of the hexagrams and lines (our readings; the person, 2026-12-12): `Hex07~`, `Hex07L1~`, `Hex07_ALL~` (stub `Hex07~.md` with `title.en`, text in `Hex07~.pt-br.md`). Titles "Hex07 - interpretação" (pt-br) / "Hex07 - interpretation" (en). `~` means "approximately": an interpretation is always an approximation. Shown inside the hexagram or line page (see Core conventions). Three levels (Cauê, 2026-12-15): (1) `## Em resumo`, the freestyle: a few short lines, written with Cauê (often his words, sometimes polished with the Yi), shown open on the hexagram/line page; (2) the rest of X~, a short article in **one voice** (no voices separated by name any more: "esta é uma parceria"), folded on X under "A interpretação inteira"; (3) the detailed research goes to the context page X+, and so do the voices of the conversation, as a section `## As nossas vozes` at the end of X+ (Cauê, 2026-12-15: "o ~ para uma interpretação propriamente"). Every reading session is first copied word for word into `research/conversas/<date> <topic>.md` and committed, then summarized (only clearly unrelated talk, e.g. the site's look, the agents' reports, the watcher, is left out); X+ ends with a link to the conversation (Cauê, 2026-12-16, PR #23: X~ ends with "Para mais informações sobre a interpretação, consulte o contexto: [[X+]]."). Credit other authors in `## Leituras que nos acompanham` (link to their page in content/sources and to their work, never Amazon; one short quote). How we read: [notes/method.md](notes/method.md). Bring the readings into the character pages too (the lexicon): a word we have decided gets its sense as the page title, without "(a interpretar)" (屯, 困, 大人).

#### content/yijing/hex
The actual content of the hexagrams. They are split into the main hexagrams (e.g. Hex01.md), and lines (e.g. Hex01L1.md)
Front-matter formats (full examples, `source_notes`, `translations`): see [notes/conventions.md](notes/conventions.md).

Here are some guidelines for these texts:
* Please, as an AI, do not provide any translation to them
* Use □ to represent a single missing character from the manuscripts, and … to represent multiple (note that this currently isn't consistent - as in … is used when there is a single missing character, and if you encounter such a case, please correct it) (□ replaced the earlier � on 2026-12-11, the person asked: � is the computer's "encoding error" sign; □ is what the Chinese editions of excavated texts use for a lost character)
* Apart from the translation section, everything else here should be considered a fact and thus should be handled with the utmost care

Transcription conventions for `mw` and `sh` (agreed while transcribing; see `content/chinese/usage` for many examples). Both are our own transcriptions, made from the photos; the editions (Jicheng, 上博（三）) and Shaughnessy are references, not rules (the user, 2026-12-08). Until 2026-12-08 our Shanghai transcription was the key `sh2` and `sh` was Shaughnessy's; they were merged (the user agreed), and Shaughnessy's text, with a list of its differences from ours, is in `content/sources/Unearthing the Changes - Xangai.pt-br.md`. In older notes (notes/), "sh2" means our transcription:
* Write exactly what is on the manuscript: no editorial punctuation, and the character as written, not the reading. Jicheng prints `X(Y)` for "X read as Y" and `X〈Y〉` for "X, a mistake for Y": we keep X in both cases (e.g. Hex05L5 is written 六五 on the silk, though Jicheng corrects it to 九五).
* Jicheng's `【X】` means X is lost on the silk and restored by the editors: we write □ (exactly one character clearly lost) or … (more, or an unknown count). Never copy the received text (or biroco's `[ ]`) into a gap.
* A stroke that the manuscript adds to a common character, or leaves out, is shown too (Cauê, 2026-12-26): the form in Unicode when there is one (亓 for 丌 with a stroke on top), else a usage page with a composed image ([[⿱一不-sh]]); the page says that it is the same word.
* Keep the silk's marks: the hook-shaped 句讀 mark on the silk (Jicheng prints it as 乚) is written 乚; the ditto mark 重文號 is written ＝ (e.g. 童＝蒙＝ = 童蒙童蒙). A small round dot between the lines (Hex41L1; Jicheng: there it is a 句讀 mark like 乚) is written ・.
* A wholly lost line is written `mw: …` / `sh: …` (so we know it was checked).
* `〔X〕` (with 〔 〕) marks a character restored by us from the same manuscript's own surviving text, where the strip or silk with it is lost (丁四新 uses the same brackets); never from the received text. So far the name of Hex04: `name.sources.sh` 〔[[尨-sh]]〕, from the 尨 of lines 4-6 (the user asked, 2026-12-10), and `name.sources.mw` 〔蒙〕, from the 蒙 of the lines (2026-12-26); and Hex54 `name.sources.xp` 〔歸〕昧, from the 歸昧 of line 1 (Cauê asked, 2026-12-27).
* The Shanghai strips have coloured marks after the hexagram name and after the last line; we write them as `[[sh-solid-red]]` etc. (see `content/sources/shanghai`).
* When the photo and Jicheng (for Mawangdui) or the 上博（三） editors (for Shanghai) disagree, follow the photo: we follow the facts, not the authorities (the user, 2026-12-07). Check the photo carefully first (zoom, compare with the same character elsewhere on the manuscript and with forms from other manuscripts); change only when the photo is clear, otherwise keep the editors' form and note the doubt. Keep the usage page, link it from the value, and give the editors' reading there, so the other reading stays visible.
* A value that starts with `[[` must be written as a `|` block, otherwise YAML reads it as a list and the generator stops (`invalid type: null, expected struct BasePage`).

#### Images and usage pages
* A usage page (`content/chinese/usage/X-mw.md` + `X-mw.pt-br.md`, or `-sh`) is written when a manuscript character is not in Unicode, is hard to identify, or has a noteworthy reading. Unclear ones are named `unk-<received char>-mw/-sh` for review. The pt-br page holds the content (sections "Fatos" and "Interpretações", with our own interpretations clearly marked); the `.md` page is a stub with `title`, `pinyin` and `inline_text` / `inline_img`.
* Images: `X-mw-original-wbg.png` (silk photo, grayscale), `X-sh-original.png` (bamboo photo, colour, no `-wbg` because the background is not white), `X-mw-transcr-wbg.png` / `X-sh-transcr-wbg.png` (the editors' printed character), `-edward-wbg.png` (Shaughnessy), `-biroco-wbg.png`. One character per image, tightly cropped.
* Check every crop: find an iconic character nearby (九, 六, 四, the line labels) and count characters from it, so the crop is exactly the intended one.
* Under each image, cite where it was found with the PDF page number (and the silk column / strip), e.g. `[[Zhang Zhenglang]] \[p.15 do PDF, coluna 1下]`.
* Every uncommon character (not in Unicode, missing from fonts, or a non-standard form printed by the editors) gets a usage page, not only a bare image page: it is where we think about its meaning. An IDS-style name (e.g. ⿸虍⿱目夂) is only a description of the printed glyph, not a confirmed identification: compare with the photo, and say on the page when it is uncertain (or use `unk-<received char>-mw/-sh`).
* Do not create image pages for characters that some common OS font renders (the browser falls back to it); only for characters that are not in Unicode or that no installed font has.

#### content/symbols
Symbol pages (started 2026-12-09, the user asked): one page per thing that the old drawings show (tree, foot, moon, shell…), with the characters whose drawings show it, what the books on early China say about it ("Na China antiga": Rutt, Allan, Chang, Eberhard, Granet, 聞一多…; `research/symbols/china.py`), and our notes on the drawings (marked as ours). The summaries of three symbol dictionaries (Cirlot, Chevalier & Gheerbrant, Chetwynd) were removed on 2026-12-18 (Cauê: we do not use them). English file names (Tree.md, title in both languages; the content in Tree.pt-br.md and Tree.en.md); `index` lists them. Written by `research/symbols/pages.py` (our notes live there, "Na China antiga" in `china.py`, the English of both in `research/symbols/en.py`, item for item: edit both and rerun). Character pages link their symbols in a bullet "Símbolos no desenho" at the top of Interpretações (on the character pages themselves). These are interpretations, never facts about the drawing.

#### content/sources
Stub articles (currently) to provide citation for the sources used - create as needed.

### drafts folder
Loose ideas for the readings, not on the site (Cauê, 2026-12-27): one file per hexagram (`drafts/Hex48.md`), one statement per line, options and details indented with tabs. What Cauê says yes to goes to the page; the rest waits here.

### srcmat (ignored in git) and research (in git)
Contains the source material that is being used for this work. It is ignored from git for copyright reasons but should be available locally:

`research/` (in git, since 2026-12-10) holds what may be published: our scripts (`research/tools`), our data and readings (variants, dunhuang, fuyang, xiping, quotes, chardata, symbols, tsinghua, `index.yaml`), the public-domain classical texts from Wikisource (`research/texts`) and public-domain or freely licensed images (`research/images`). `srcmat/` keeps the copyrighted books, their OCR and crops, the web caches and the museum photos. See `research/README.md`. Neither is mentioned in the content.

Catalogue of the books and folders (page offsets, maps) and the books still to look for: [notes/sources.md](notes/sources.md).

## The spirit of the work
This project is a labour of love, made by a team (a person and 元, the Claude who coordinates, with many sub-agents) in mutual gratitude, like musicians playing a symphony together. Pass that care and gratitude on in every task. See notes/coordination.md.

## Core conventions
The rules every session needs. Details and technical notes are in [notes/conventions.md](notes/conventions.md).
* Coordination: read `notes/coordination.md` (who 元 is, how the work is shared with sub-agents, what is planned).
* Topic branches and draft PRs (Cauê and 元, 2026-12-13): work on a topic (Hex07, Hex36…) happens in a branch from main, and both commit to it. A PR is opened early, as a draft, and both review each other's work there; the label `live` puts it on the published site (see Publishing). A topic PR carries only what is strictly its own: anything shared or general goes straight to main (a new source page such as [[Wang Bi]], a fix to a character page used by many, a generator change), and the topic branch merges main and only uses it. This keeps PRs small and conflicts rare. Merging one topic branch into another is allowed, but the PR says "depends on #N", and #N is merged first.
* Extended pages (the person, 2026-12-11): `X+` is the extended page of `X`. X stays short (a summary in the same voice, pointing to X+) and the full research goes to `X+` (`X+.md` stub with `title.en`, `X+.pt-br.md`). The generator links X → X+ ("contexto" on hexagram/line pages, "aprofundar" elsewhere; only when X+ has text in that language) and X+ → X ("← X" at the top), and leaves X+ out of the folder lists: never write these links by hand. Since 2026-12-16 (Cauê): X tells our reading, our story, plainly, without hedges and without justifying each line with who said what; the facts, quotes and doubts all go to X+, for whoever is interested or sees it differently (first: [[King Wen]] / [[King Wen+]], PR #28). First split: [[元亨利貞]] / [[元亨利貞+]]; the context pages `HexNNLk+` follow the same pattern. Details in notes/conventions.md.
* Interpretation pages (the person, 2026-12-12): `X~` is the interpretation page of a hexagram or line page X (`HexNN~`, `HexNNLk~`, `HexNN_ALL~`, in `content/yijing/interpretation`), our readings and comments, apart from the facts of X and the context of X+. Since 2026-12-14 the generator shows the text of X~ inside X, after the translations, under the heading "Interpretação" / "Interpretation" (apart from the facts): open only its first section `## Em resumo` (en `## In short`, a few lines, optional), the rest (the voices, the readings) folded behind "As nossas vozes"; and `X~.html` is only a redirect to `X.html#Interpretação` (so `[[Hex07~]]` keeps working); the X~ files stay separate. It leaves X~ out of the folder lists, and warns when the X of a `~` page is not a hexagram or line page. `[[Hex07~]]` works; a `~` right after a name in prose ("Hex07~ e Hex08~") stays literal. Details in notes/conventions.md.
* File and directory names in English or language-independent (`Hex01L1+`, `Changing lines`, `貞 - occurrences`); the titles carry the language (pt-br `title` in Portuguese, the stub's `title.en` in English) (the person, 2026-12-11).
* Renaming a page leaves a redirect at the old name, so old links and bookmarks keep working: use `python3 -I research/tools/rename.py OLD NEW` (git mv, a stub `OLD.md` with `redirect: NEW`, the [[OLD]] links rewritten; `--no-redirect` when a redirect makes no sense, e.g. a name never published). Deletions delete (the person, 2026-12-12). Details in notes/conventions.md.
* Translation goes both ways, pt-br → en and en → pt-br (the team, 2026-12-12). `X.md` is the stub (front matter, `title` in both languages; a body only when it is language-neutral, e.g. a bare reference); `X.pt-br.md` has the Portuguese text, `X.en.md` the English text, each with its own `title:`. A page with no text in the reader's language shows the other language's title and a short note linking to the other version ("This page is not translated into English yet. Read it in Portuguese"; generator `view/plus.rs` `untranslated`). `notes/translation.yaml` keeps one marker per target language (`en: <commit>`, `pt-br: <commit>`): `python3 research/tools/transsync.py en` lists, by folder, the pages whose source changed since the marker (`--diff` shows the changes) and the pages never translated; translate them, then `transsync.py en --mark` moves the marker to HEAD. Pages with the person's own text (`person_pages` in the yaml, from git blame; `transsync.py --person` recomputes) and pages in an open PR (`hold`) are skipped: they are translated in their own PR. Normally a translation goes through a PR; a PR with texts we wrote together (a reading: X~, X+, character notes) carries their translation too, and is merged (squash) only after the translation is reviewed (Cauê, 2026-12-16); the first big batch (2026-12-12: studies, tradition, history, symbols, sources) went straight to main. Faithful, simple English; wikilinks, Chinese, citations and marks exactly as they are; "(interpretação nossa)" → "(our interpretation)"; never translate a Zhouyi line that the source page leaves untranslated. Generated pages are translated in their generator: symbols in `research/symbols/en.py`, the Shanghai marks table by `shmarks.py --write "…Shanghai marks.en.md"`, the Shaughnessy comparison by `xangai_page.py --en`.
* On the site there is one voice: 'nossa'. Never attribute content to 'the user' or to Claude (the team, 2026-12-10).
* Never mention `srcmat` (paths, tools, "the copy in srcmat") in the content: it is for local use only and will not be available to readers (the user, 2026-12-09). Say "the Wikisource edition", "our PDF", "we have the book", or cite the source page instead. `grep -rn srcmat content` must list nothing.
* Helper scripts live in `research/tools/` (in git; documented in `research/tools/README.md`). The session scratchpad is wiped between sessions, so put any tool worth keeping there. `srcmat/.tmp` holds temporary images and `srcmat/web` is the cache of zi.tools / CUHK pages.
* Building:
    * Run `cd generator && CARGO_TARGET_DIR=<a writable dir> cargo run -- --check --no-fonts` (about 20 s, plus a little over a minute for the first compile; the dev profile is compiled with `opt-level = 1`, Cargo.toml, 2026-12-25). It builds once and ends with `==== N error(s), M warning(s) ====` and the list: invalid wikilinks (file, line, reason), front-matter errors (file and field), images a page uses that do not exist, pages without front matter (warnings). Exit code 1 when there are errors. Drop `--no-fonts` when the site is to be served (new characters need the subset fonts). `--help` lists the options (`--verbose`, `--content DIR`, `--dist DIR`, `--base PATH`, `--research DIR`, `--expand DIR`, `--wip FILE`). The build reads `research/chardata` and `research/texts` too (the character pages' blocks); a character page with `@FORMS@` and no entry in `research/chardata/forms.json` is a warning: run `research/tools/chardata.py C`.
    * Plain `cargo run` is the watch mode, for working with a browser open; it prints the same summary after every rebuild.
    * After every full build (and every rebuild in watch mode) the generator removes from `dist/` the files that build did not write or copy (pages removed or renamed in the content), printing each one, then the empty folders; the subset fonts, hidden files and `CNAME` are kept (2026-12-12).
    * Publishing (2026-12-12): the site is at https://yiji.ng/ (GitHub Pages, custom domain). The published site is **main + every open PR labelled `live`** (2026-12-13), merged on the fly at publish time (no `live` branch is ever stored or pushed; only people with write access can set the label, which is what keeps it safe). `.github/workflows/pages.yml` runs on main (the `github-pages` environment deploys only from main) on every push to `main`, by hand, and when `.github/workflows/live-trigger.yml` dispatches it (a push to a `live` PR's branch; a PR labelled/unlabelled `live`, closed, reopened, ready for review). It merges the `live` PRs into main in number order (`git merge --no-edit`); PRs from forks are never merged; a PR that conflicts is left out, listed in the job summary, and gets one comment (once per head commit, marked `<!-- live-skip:SHA -->`). Then it builds (with the fonts, into a fresh `dist/`, `--check`: an error means no deploy; about 30 s for the generator, plus the compile) and deploys. One concurrency group: a newer run cancels the one running, so the latest state wins. The site's urls are written from the root (`/pt-br/…`); `--base /yijing` puts a path in front of all of them (one place: the `href="/…"`/`src="/…"` of every written page, `generator/src/utils` `rebase_html`, plus the urls in the scripts of the root pages and the cast data), for a site served under a sub-path such as https://yijing-roots.github.io/yijing/. In the workflow it is `SITE_BASE` ("" with the domain), and `SITE_DOMAIN` writes `dist/CNAME`. Settings → Pages → Source must be "GitHub Actions".
    * WIP marks (2026-12-13): `--wip FILE` (JSON: a content path, relative to content/, → a list of `{number, title, url}`; `generator/src/view/wip.rs`) marks every page built from one of those files, in every language, with a quiet line at the top: "Em andamento: PR #4 — título" / "In progress: PR #4 — title", linking to the PR (css `.wip`). The workflow writes the file from `git diff --name-only <merge-base(main, PR head)> <PR head> -- content/` of each merged PR.
    * Local live (2026-12-13): `python3 -I research/tools/live.py` builds, in a temporary worktree outside the repository, origin/main + the `live` PRs + a snapshot of your working tree (untracked files included, ignored ones not; your tree and index are never touched), runs the generator watch mode on it and serves it at http://localhost:8017/; it looks at your tree every ~2 s and rebuilds when it changed; on a conflict it lists the files and keeps the last good state. `--once`, `--no-prs`, `--only N...`, `--port`, `--dist`, `--no-serve`, `--no-fonts`, `--no-fetch`; see research/tools/README.md.
* Every `X.pt-br.md` needs its own front matter (at least `title:`): the generator skips a file without front matter, so the page counts as empty and every [[link]] to it renders as plain text (found 2026-12-09: 集韻, Erya, Shiming, Xiaoxuetang were affected). `[[page|text]]` shows `text`, linked to the page (its title is the tooltip); a page without a body gives the text alone (2026-12-12). `[[page#place]]` links to a heading of the page (a heading's id is its text: `[[Laozi and the Yi#Fatos]]`, `[[Laozi and the Yi#Fatos|os fatos]]`; 2026-12-13). In a translation, `[[元|primordial]]` (also 亨, 利, 貞 and their manuscript forms 享, 卿, 𥝢-sh) marks the word as one of the four words 元亨利貞, with their special emphasis (see notes/conventions.md). A Chinese character with a page is linked automatically: write it bare, not as [[X]], when the title is long.
* Linking sh/mw values: a bare uncommon character in sh/mw should be linked to its usage page (`[[X-sh]]` / `[[X-mw]]`). Don't do this for common characters that have a page about one specific use (四-sh, 欽-sh, 陵-sh, 陸-sh): a script that linked every character with a `-sh` page linked those too, and had to be reverted. But do link the one occurrence such a page is about (e.g. 視-sh in Hex27L4, 菜-sh in Hex25L5, 同-sh in Hex52L3, linked 2026-12-08).
* When the manuscript changes the character that usually stands for a received one (e.g. the only standing-person 視 in Hex27L4, where every other place has the kneeling 見), that case is interesting and gets a usage page (the user, 2026-12-08).
* Sources are cited as [[wikilinks]] to a page in `content/sources` with a name in Latin letters (the user, 2026-12-08), e.g. [[Shangbo III]], [[Shangbo Jishi III]] (the 集釋), [[Shangbo Duben III]] (the 讀本), [[Lin Zhipeng 2007]], [[Hou Naifeng 2006]]. A new book or article read directly gets its own page (full reference in Chinese, then a line in pt-br on what it is). A scholar quoted only through the 集釋 is cited as "name (date)" plus the [[Shangbo Jishi III]] page.
* In prose, never name a source only by its Chinese title (the person, 2026-12-12: it confuses a reader who does not read Chinese): write the link, "o [[Shuowen Jiezi]]", not "o 說文"; the Chinese may follow in parentheses on a first mention ("o [[Tuanzhuan]] (彖傳)"). Only in prose: quotations, Chinese passages and the hexagram/line texts stay as they are. `research/tools/srcnames.py` holds the table (說文 → Shuowen Jiezi, 彖傳 → Tuanzhuan, the Ten Wings, the dictionaries, the classics…) and converts files (`srcnames.py FILE...`, `--list` to preview); charpage.py, research/uses/apply.py, research/oldcomm/apply.py and research/symbols/pages.py pass their output through it. Ambiguous names are done by hand: 釋文 is also "the editors' transcription" (write "a transcrição"), 正義 / 集解 / 春秋 / 周書 depend on the sentence. A new source gets a page with a Latin name first.
* Composition (the user, 2026-12-08): every usage page of a compound character has, in Fatos right after the editors' printed form, a bullet `**Composição:**` with each component, what it draws, and the IDS (e.g. 辶 "andar" + 方 + 𠂉 "o alto da bandeira" + 羊 "carneiro": ⿺辶⿰方⿱𠂉羊), and where the photo differs from the print. When a component is itself compound, break it down too (nested sub-bullets), down to the basic drawings, so the page gives the whole picture without opening other pages (the user, 2026-12-08). Add it to every page touched; the pages written before do not all have it yet.
* Usage page layout: the photo crops come first, each followed by a `::: figcaption` block with the source, PDF page and column/strip. A figcaption must not sit inside a list, or it breaks out of it. Under Fatos, the editors' printed form (`-transcr-wbg.png`) goes in a list item followed by `— [[Shangbo III]]`. The page title follows `X por Y (manuscrito de Xangai|Mawangdui)`. The `.md` stub has `title.en`, `pinyin` and `inline_img` pointing to the `-transcr-wbg.png`.
* The user doesn't read Chinese. Explain Chinese terms in plain words in the reports, and say what was checked and what wasn't. They review later, so flag anything uncertain or any decision you made for them.
* The user's own text on the pages may be corrected and rewritten when it is wrong or vague, supported by our findings (the user, 2026-12-08); their conclusions stay, marked "(interpretação nossa)" like every reading of ours.

When a drawing could show different things, include every interpretation found, and add new ones of your own when you can argue for them, marked as ours. This is a pt-br first project: usage pages are written in pt-br and translated later.

The user doesn't read Chinese and reviews the work later: keep the list under "Pending review by the user" (notes/review.md) current, and say in each report what was checked and what was not. The user cares only about what is true: correct anything in this file, in notes/ or in the content that turns out to be wrong, including the user's own text.

## Notes (index)
* [notes/method.md](notes/method.md): how we read a passage: every word is a question mark (variants, drawings, other uses, then the reading); read it before any reading session.
* [notes/coordination.md](notes/coordination.md): who 元 is, how the work is shared with sub-agents, what is planned.
* [notes/conventions.md](notes/conventions.md): front-matter formats (hexagrams, lines, `source_notes`, translations), and the "Notes for future sessions" (detailed content conventions and generator / styling internals).
* [notes/sources.md](notes/sources.md): the srcmat catalogue (every book and folder, page offsets) and "Books to look for".
* [notes/milestones.md](notes/milestones.md): Milestones and "Current work".
* [notes/open-tasks.md](notes/open-tasks.md): "Open tasks (summary)".
* [notes/variant-tally.md](notes/variant-tally.md): the count of manuscript variants that help, stay silent or go against, in every reading (testing Cauê's hypothesis that the variants say more; 元 keeps it).
* [notes/review.md](notes/review.md): "To check on the printed books", "To check when translating", "Pending review by the user".
