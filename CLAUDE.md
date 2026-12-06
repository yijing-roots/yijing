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
* Special output for Hexagrams and Hexagram lines (inside `content/iching/hex`)
* Contains some markdown extensions:
    * Most extensions that [pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark/) supports
    * `^` at the start of a line:  \<cite\>citation\</cite\> (citation ends at the end of that line)
    * `::: <classname>` start of a special div block
        * some special classnames make different html tags: figcaption, caption
        * `:::` marks the end of that block
    * See the code for these extensions at `generator/src/input/markdown/ext.rs`, and how they are outputted at `generator/src/input/markdown/mapper.rs`
* Special output for Chinese words:
    * Each chinese word being outputted contains a special markup so that all words of the same character are highlighted when a mouse over happens
    * If there is an article available for that specific Chinese word, it is linked in the HTML automatically (no need to add a wikilink for it), and its title is shown as a tooltip when a mouse over happens
* Chinese font stripping - Collects all chinese words used and strips the web fonts so that only the characters used are available

You can run the generator by running `cargo run`. It runs in the background and watches for changes, rebuilding when changes are detected. It's currently in a raw state and there are many things that can be improved in it - in terms of project structure, error reporting, and rebuilding (font updates take a long time to finish)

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
Additional supporting articles related to history, traditions and cultural references

#### content/iching/hex
The actual content of the hexagrams. They are split into the main hexagrams (e.g. Hex01.md), and lines (e.g. Hex01L1.md)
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
    # sh = Shanghai Museum Manuscript (Shaughnessy transcription)
    sh: 尨
    # sh2 = Shanghai Museum Manuscript (alternate = our own transcription)
    sh2: 尨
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
    mw:
      # note here that we use … to indicate missing sections, and there are some `-mw` pages that reference usages specific to this manuscript
      …求童蒙，童蒙求我；初筮吉，再參[[擯-mw]]，[[擯-mw]]即不吉, 利貞。
    sh:
      蒙亨匪我求童蒙童蒙求我 初噬告再三瀆瀆則不告利貞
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
    mw: |
      初六，廢蒙，利用刑人，用説桎梏；已往，閵。
tuanzhuan: # commentary
  sources:
    re: |
      利用刑人，以正法也。
```

Here are some guidelines for these texts:
* Please, as an AI, do not provide any translation to them
* Use � to represent a single missing character from the manuscripts, and … to represent multiple (note that this currently isn't consistent - as in … is used when there is a single missing character, and if you encounter such a case, please correct it)
* Apart from the translation section, everything else here should be considered a fact and thus should be handled with the utmost care

#### content/sources
Stub articles (currently) to provide citation for the sources used - create as needed.

### srcmat (ignored in git)
Contains the source material that is being used for this work. It is ignored from git for copyright reasons but should be available locally:

* bambu-shanghai.pdf: 《上海博物館藏戰國楚竹書（三）》 source material for the Shanghai Manuscripts, as well as discussion and transcription
    * pages 3-10: overview of the manuscripts
    * pages 13-70: zoomed-in view - this is the view we want when taking pictures for character-specific discussions (search in content/chinese/pict for `-sh` files to see examples)
    * pages 217-250: comparison between shanghai manuscript, transcription, mawangdui manuscript, transcription and received
    * pages 264-308: transcription and discussion of characters - for characters whose transcriptions aren't clear, we want to use this as a _reference_ (not as the source of truth). We should include their interpretations for these cases, as well as any explanations that they may include.

* mawangdui-hi.pdf: 《馬王堆帛書周易經傳校讀》 source material for the Mawangdui Manuscripts
    * pages 3-37: original silk manuscripts. Note that the silk strips span through multiple pages. This is the view we want when taking pictures for character-specific discussions (search for `-mw` files in content/chinese/pict for examples)

* mawangdui-jicheng.pdf: 《長沙馬王堆漢墓簡帛集成》（參）source material for the Mawangdui Manuscript discussion
    * pages 15-41: transcription and transcription discussion - for characters whose transcriptions aren't clear, we want to use this as a _reference_ (not as the source of truth). We should include their interpretations for these cases, as well as any explanations that they may include.

* mawangdui-edward.pdf: The Classic of Changes, by Edward L. Shaughnessy
    * pages 38-180: Shaughnessy's transcription and translation of Mawangdui's manuscripts (as well as the received text + translation)

* edward-manuscripts.pdf: Unearthing the Changes, by Edward L. Shaughnessy
    * This entire PDF was already transcribed into this project, and provides the source of the sh, tsi, fu, ma, wj sections

* mw-sh-re-unicode.pdf: biroco.com (Joe Shmo)'s rendition in unicode of Mawangdui, Shanghai and Received texts (as well as simplified one, which is ignored)
    * This is the main source for mw and sh2 sections. Transcribing this into this project is the current task at hand
    * Note that some characters aren't in Unicode when they aren't available - for example, at the start of page 2 we have `"（帛）尚九，抗龍有<unknown character>"` - the unknown character being represented by just an image - you can see how it was transcribed by looking into [[Hex01L1]] - it was transcribed to a usage page, 悔-mw (see 悔-mw.pt-br). These are the characters that need to be consulted in the references listed above.
    * Note that the author sometimes uses `[` and `]` to indicate a missing portion in the manuscript. In these cases, it adds the received text's contents. Please do not do that - use either � or …, as our standard defines.

Please note that I don't read Chinese, so please let me know if you find anything else that may be interesting in this material, and also these pages may be wrong. If so, please correct them.

## Milestones

* [x] Initial structure
* [x] Initial generator work + styling
* [ ] Source transcriptions
    * [x] Transcriptions of sh, tsi, fu, ma, wj from edward-manuscripts.pdf
    * [-] Transcriptions of sh2 and mw (in progress)


Currently, please finish the transcriptions, by following the work that has already been done (pay extra attention to `content/chinese/usage` and `content/chinese/pict` to see examples on how the unknown characters were transcribed). When there are questions about what the drawing/pictograms actually reference, please include all possible interpretations. Feel free to add new ones based on your own view and understanding. But please make sure that you find arguments that justify your claims. Also, despite this document having been written in english, this is a pt-br first project, so please add usage pages in pt-br, which we will at a later time translate.

I imagine that one of the tasks that might help is to analyze the project structure and source material, and maybe provide an easy machine-readable index of these files, and how to navigate efficiently through them. Thank you.