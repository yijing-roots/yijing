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

You can run the generator by running `cargo run` (if `generator/target` is not executable for your user, set `CARGO_TARGET_DIR` to another folder). It prints `Done!` after the first build; check its output for `invalid wikilink reference` and `Error:` lines. It runs in the background and watches for changes, rebuilding when changes are detected. It's currently in a raw state and there are many things that can be improved in it - in terms of project structure, error reporting, and rebuilding (font updates take a long time to finish)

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

Here are some guidelines for these texts:
* Please, as an AI, do not provide any translation to them
* Use � to represent a single missing character from the manuscripts, and … to represent multiple (note that this currently isn't consistent - as in … is used when there is a single missing character, and if you encounter such a case, please correct it)
* Apart from the translation section, everything else here should be considered a fact and thus should be handled with the utmost care

Transcription conventions for `mw` and `sh` (agreed while transcribing; see `content/chinese/usage` for many examples). Both are our own transcriptions, made from the photos; the editions (Jicheng, 上博（三）) and Shaughnessy are references, not rules (the user, 2026-12-08). Until 2026-12-08 our Shanghai transcription was the key `sh2` and `sh` was Shaughnessy's; they were merged (the user agreed), and Shaughnessy's text, with a list of its differences from ours, is in `content/sources/Unearthing the Changes - Xangai.pt-br.md`. In older notes below, "sh2" means our transcription:
* Write exactly what is on the manuscript: no editorial punctuation, and the character as written, not the reading. Jicheng prints `X(Y)` for "X read as Y" and `X〈Y〉` for "X, a mistake for Y": we keep X in both cases (e.g. Hex05L5 is written 六五 on the silk, though Jicheng corrects it to 九五).
* Jicheng's `【X】` means X is lost on the silk and restored by the editors: we write � (exactly one character clearly lost) or … (more, or an unknown count). Never copy the received text (or biroco's `[ ]`) into a gap.
* Keep the silk's marks: the hook-shaped 句讀 mark on the silk (Jicheng prints it as 乚) is written 乚; the ditto mark 重文號 is written ＝ (e.g. 童＝蒙＝ = 童蒙童蒙). A small round dot between the lines (Hex41L1; Jicheng: there it is a 句讀 mark like 乚) is written ・.
* A wholly lost line is written `mw: …` / `sh: …` (so we know it was checked).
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
Symbol pages (started 2026-12-09, the user asked): one page per thing that the old drawings show (tree, foot, moon, shell…), with what the three symbol dictionaries say about it (comparative mythology and Jung's archetypes of the collective unconscious), what they say about China (not checked unless said), and our notes on the drawings (marked as ours). English file names (Tree.md, title in both languages; the content in Tree.pt-br.md); `index` lists them. Written by `srcmat/symbols/pages.py` (the summaries live there: edit them there and rerun). Character pages link their symbols in a bullet "Símbolos no desenho" at the top of Interpretações (in the templates `srcmat/charmanual/C.md`). These are interpretations, never facts about the drawing.

#### content/sources
Stub articles (currently) to provide citation for the sources used - create as needed.

### srcmat (ignored in git)
Contains the source material that is being used for this work. It is ignored from git for copyright reasons but should be available locally:

Page numbers below are **PDF page numbers** (the books' printed numbers differ). `srcmat/index.yaml` lists, for every hexagram, its page in each PDF; `srcmat/tools/` holds the helper scripts (see `srcmat/tools/README.md`).

* bambu-shanghai-2.pdf (preferred: high resolution, colour) and bambu-shanghai.pdf (same page numbers in the Zhouyi part, lower quality): 《上海博物館藏戰國楚竹書（三）》, ed. 馬承源 (2003) — source page [[Shangbo III]]
    * pp.7-14: overview photos of the strips
    * pp.17-74: strip close-ups, strip N on about p.16+N, several pieces per page read right to left. The editors' transcription is printed beside the strips (red marks printed in red). This is the view for character crops.
    * pp.135-218: 釋文考釋 (transcription + notes), strip 1 on p.140. Use as a _reference_ (not the source of truth) and quote its explanations.
    * pp.220-254: comparison table (Shanghai, Mawangdui, received); pp.255-263: notes on the red/black marks
* mawangdui-hi.pdf: 張政烺《馬王堆帛書周易經傳校讀》 — source page [[Zhang Zhenglang]]
    * pp.14-25: the silk photos of the Zhouyi. Upper (上) and lower (下) halves of the same columns are on facing pages, with column numbers printed at the bottom (p.14: 1上-16上, p.15: 1下-16下, p.16-17: 17-31, p.18-19: 32-46, p.20-21: 47-64, p.22-23: 65-80, p.24-25: 81-96). Grayscale, about 300 dpi. A hexagram does not always start a new column.
* mawangdui-tudo.pdf: the whole of 張政烺's book (the same as mawangdui-hi.pdf, which has only the photos; 235 pages, image-only; found 2026-12-08). Book page = PDF page - 11 in the 校勘記 part. Contents: photos, 《六十四卦》釋文 (book p.45), 《六十四卦》校勘記 (book pp.69-94, PDF pp.80-105: a facsimile of 張政烺's handwritten collation notes, two manuscript sheets per page, numbered by note; messy and hard to read, but the source of Jicheng's notes), then the 二三子問, 繫辭, 易之義, 要 and 繆和 transcriptions and notes. For the Mawangdui literature pass.
* mawangdui apenas caracteres.pdf: 廖名春《馬王堆帛書周易經傳釋文》 (postface dated 1994-12, 清華園), as reprinted in the 續修四庫全書 (經部 易類); 56 pages, image-only, a punctuated transcription in regular characters with [ ] restorations (found 2026-12-08). Another reference for mw, not the source of truth.
* `764086540-Filename-马王堆帛书汉字构形系统研究-PDF.pdf` (root of srcmat): 王貴元《馬王堆帛書漢字構形系統研究》 (廣西教育出版社, 1999; ISBN 7-5435-2750-2; 574 pages, image-only; checked: the real book; found 2026-12-08): the character forms of the Mawangdui silk. Not read yet.
* `srcmat/texts/BOOK/*.txt`: early texts downloaded from zh.wikisource (2026-12-09, `srcmat/tools/wsget.py`): 詩經, 尚書, 春秋左氏傳, 國語, 論語, 道德經, 孟子, and an incomplete 說文解字 (15 files, many characters missing). Used by `srcmat/tools/charpage.py` to count and quote early uses.
* books/lianshaoming-shuzheng.pdf: 連劭名《帛書〈周易〉疏證》 (中華書局, 2012; 496 pages, image-only; added by the user 2026-12-08): a commentary on the meaning of the silk text, line by line. Not read yet; for the translations.
* books/hounaifeng-huijiao-sample.pdf: the publisher's sample of 侯乃峰《〈周易〉文字彙校集釋》 (台灣古籍, 2009): preface, introduction, conventions, contents and only Hex01-02 (37 pages). The full book is worth finding.
* books/dingsixin-jiaozhu.pdf: 丁四新《楚竹書與漢帛書〈周易〉校注》 (上海古籍出版社, 2011-04; ISBN 978-7-5325-5770-7; checked: the real book, 576 pages, image-only, clean print; added by the user 2026-12-08) — source page [[Ding Sixin 2011]]. Book page = 0-based PDF index − 15 (index 268 = p.253; pymupdf `d[268]`). Shanghai text pp.3-183, Mawangdui pp.187-504 (in Mawangdui order; contents on PDF indexes 12-15), 易傳 pp.505-542, bibliography pp.543-557. For every phrase: the text, the other sources, and the readings of the scholars (it quotes 張政烺's 校勘記 in print, and articles such as 王輝 1986, 何琳儀《戰國古文字典》). 〔 〕 = restored.
* mawangdui-jicheng.pdf: 《長沙馬王堆漢墓簡帛集成》（參）— source page [[Jicheng III]]
    * pp.15-41: transcription (in Mawangdui order) with inline column markers such as `1上`, and notes. Use as a _reference_ and quote its notes for unclear characters. Its base text is 張政烺's.
* mawangdui-edward.pdf: Shaughnessy, The Classic of Changes (1996) — [[Edward - Classic of Changes]]
    * Mawangdui hexagram number n: Chinese on p.52+2n, translation on p.53+2n. Its text layer is unusable (crop images instead).
* edward-manuscripts.pdf: Shaughnessy, Unearthing the Changes (2014) — [[Unearthing the Changes]]
    * Already transcribed into this project (sh, tsi, fu, ma, wj). Shanghai section pp.96-163: the "(Strips N)" page is the manuscript with footnotes discussing hard characters; the next page is the received text. Its Private Use Area characters (U+E000-F8FF) are kept as they are and have pages in `content/chinese/custom`.
* mw-sh-re-unicode.pdf: biroco.com (Joe Shmo)'s rendition in unicode of Mawangdui, Shanghai and Received texts (as well as simplified one, which is ignored)
    * A useful pointer for mw and sh, but not the source of truth: it normalises characters (e.g. 終 for the silk's 冬, 野 for 墅) and fills lacunae from the received text with `[ ]`. Do not copy those - use � or …. Characters it cannot encode are images (parsed into `srcmat/biroco.yaml` + `srcmat/biroco_img/`).
* `Han Xiping Stone Fragments/`: 羅振玉《漢熹平石經殘字集錄》, scanned pages `e0004297_NNNN.png` from ctext.org (https://ctext.org/library.pl?if=gb&res=114009; the page images are at library.ctext.org/e0004297/). Han dynasty stone classics (熹平石經, carved 175-183 CE; the Yi text is the 梁丘 version).
    * p.12: summary (周易: 16 stones, 604 characters known to Luo). pp.14-23: 周易 (p.14 starts with 蒙/需/訟; p.17: 下經 家人 to 歸妹; p.23 ends with 序卦); p.24 starts 尚書.
    * It is not a photo: Luo writes out (寫定) each fragment in regular script, one stone row per column, □ for lost characters, with the received text in small characters beside it and a note (「右…合今本校讀，行均七十三字」) on where it falls and how it differs from the received text.
* `Xiping Shanghai Museum fragment/`: the 熹平石經 周易 stone in the Shanghai Museum (https://www.shanghaimuseum.net/mu/frontend/pg/article/id/CI00160755).
    * The two museum images (`upload_202410_*.jpg`) show only the 繫辭下 face (a photo and a rubbing).
    * `douban note shanghai stone xiping/`: a saved douban note (苏台栖乌, 2025-03-21, https://www.douban.com/note/871359909/). It has one full photo of the other face (`p100720770_yBdR.jpg`, 1080×1620): 下經 from 巽 to 未濟 and the start of 彖傳上, 15 rows, 256 characters. It also has about 20 close-ups of single words, and the note's transcription of what is legible. The note says this stone (in the museum since 1951) is not in 馬衡《漢石經集存》. The museum's second Yi stone (家人 to 歸妹, formerly 文素松's) is in 集存 (plate 88) and in Luo p.17.
* `Dunhuang Manuscripts/`: Pelliot chinois 2532 (BnF, via the IDP: https://idp.bl.uk/collection/E08626EE16FB244FB7D8F9367D288FC9/?return=%2Fcollection%2F%3Fterm%3DPelliot%2Bchinois%2B2532), a Tang copy of 王弼's 周易注 (text, 象 and 彖 commentary, with Wang Bi's notes in small characters). Five images, about 1500 px wide; reading order (right to left) `1-…Recto-4-0` (the start, with the Pelliot label) → `RECTO-0` → `1` → `2` → `3` (the end, with the title 周易第四). They cover the 彖 of 解 (Hex40) to the end of 益 (Hex42). It writes 無, not 无.
* `上海博物馆的镇馆书法…熹平石经_网易订阅.html` and its `_files/` (added by the user 2026-12-09): a saved 163.com article (https://www.163.com/dy/article/JRBEER980514BE1D.html) on the Shanghai Museum Xiping stone. Its large photos (`Untitled_011, 017, 022, 027, 028, 032`) show both faces; 022 is a closer view of the Zhouyi face (the stand also hides the bottom). Used to read 利 in Hex57 (小亨利�攸往).
* `Dunhuang Manuscripts perhaps/` (added by the user, who was not sure what it is; looked at 2026-12-09): three photos (`everything.jpg`, `right.jpg`, `left.jpg`) of one paper fragment with the label 周易正義殘卷，存三十二行 and the number 188071: it is 傅斯年圖書館 (Academia Sinica, Taipei) Dunhuang manuscript 188071, 「周易正義 卷三」, 「卷軸，三十二行，行約四十字」, 27.9 × 39.8 cm, dated 唐? (618-904?), site 「敦煌?」 (the library itself is not sure it is from Dunhuang); record https://lib.ihp.sinica.edu.tw/03-rare/dunhuang/metadatahtml/188071.htm (images a01, a02, c linked from it). A 32-column fragment, not a whole scroll. The user asked to add it to our collection (2026-12-09): its line openings are now `dh` values in Hex22L1-L5 (with …; 賁於丘園 in L5), see [[Dunhuang]]; the library's own images (188071_a01, a02, c) were saved in the same folder. It is a manuscript of 孔穎達's 周易正義 (the Tang sub-commentary), on 賁 (Hex22): it quotes the lines only by their first and last words (初九賁其趾至義弗乘, 六二賁其須至與上興…), so it gives few characters of the Zhouyi text; useful for variants. Not transcribed.
* `阜阳汉简《周易》研究.pdf` (219 pages, image-only): 韓自強《阜陽漢簡〈周易〉研究》 (上海古籍, 2004) — source page [[Fuyang]]. The page images are stored inverted and the pages rotated: render with `srcmat/tools/fupage.py PDFINDEX OUT.png [PARTS]`. Plates (photo beside the editor's hand tracing 摹本, strip numbers printed) from PDF index 13 (p.14 of the PDF); the 釋文 (one column per strip, with the 今本與帛書 note and 按 notes on doubtful placements) from index 56 (book p.46; book page = index − 10). Strips 222 onwards (book pp.70-76) are not placed by the editor. `srcmat/fuyang/hzq.txt` is our reading of the 釋文 (strips 1-221), `notes.txt` our notes, `build.py` builds the `fu` values.
* Arrived 2026-12-09 (added by the user; image-only, not read yet):
    * `汉石经集存.pdf` (265 pages): 馬衡《漢石經集存》, photos of the 熹平石經 fragments.
    * `周易卦爻辞校释(精)_出土文献综合研究专刊.pdf` and `卦爻辞校释 部分2.pdf` (232 pages each; part 2 starts around Hex31): 王化平《〈周易〉卦爻辭校釋》 (出土文獻綜合研究專刊 19; 西南師範大學出版社, 2020-12; ISBN 978-7-5697-0481-5). For every line: 【異文】 (variants: 上博, 帛書, 阜陽, 別卦, 釋文, 開成石經…, with the scholars' readings), 【易傳】 (the 象/彖) and 【釋義】 (his explanation). A collation of the 阮元 base text with 開成石經, Shanghai, Tsinghua, Mawangdui, Fuyang, Dunhuang, the Han-Wei stones, quotations in the classics, and Qing collation studies.
* Also added by the user 2026-12-09 (root of srcmat, not looked at yet; the user: read them after the current tasks): `〈周易〉文字彙校集釋.pdf` (侯乃峰, the full book), `阜阳汉简《周易》研究.pdf` (韓自強, Fuyang photos), `清華大學藏戰國竹簡.pdf` and `清華大學藏戰國竹簡(貳)釋文.pdf` (Tsinghua; check which volume has the 別卦), `周易溯源.pdf` (李學勤), `何琳儀.pdf` (which work: to check), `出土 简 帛 "周 易" 疏证.pdf` (趙建偉). Strike them from "Books to look for" once identified.
* Books on Chinese symbolism suggested to the user (2026-12-09, from memory, not in srcmat): 聞一多《周易義證類纂》 and 《神話與詩》; Sarah Allan, *The Way of Water and Sprouts of Virtue* (1997) and *The Shape of the Turtle* (1991); 葉舒憲《詩經的文化闡釋》, 《中國神話哲學》; 王小盾《中國早期思想與符號研究》; Granet, *Fêtes et chansons anciennes de la Chine* (1919); Rutt, *Zhouyi: A Bronze Age Document* (1996); Eberhard, *A Dictionary of Chinese Symbols* (late folk symbols); 林巳奈夫 on bronze motifs; K. C. Chang, *Art, Myth, and Ritual* (1983).
* Books on early Chinese symbolism (added by the user 2026-12-09, root of srcmat), used for the "Na China antiga" sections of `content/symbols` (data in `srcmat/symbols/china.py`): Rutt, *The Book of Changes (Zhouyi): A Bronze Age Document* — [[Rutt]] (printed page = PDF − 14; also useful for the translations); K. C. Chang, *Art, Myth, and Ritual* — [[Chang 1983]] (printed = PDF − 13); Granet, *Fêtes et chansons anciennes de la Chine* (epub) — [[Granet 1919]] (cite by song number); Eberhard, *A Dictionary of Chinese Symbols* — [[Eberhard]] (cite the PDF page); 王小盾《中國早期思想與符號研究》 — [[Wang Xiaodun]] (second half, book pp.531-851: OCR in `srcmat/ocr/wangxiaodun`, printed page = file number + 530; the first half (上册, 552 pages) was added by the user 2026-12-09: OCR in `srcmat/ocr/wangxiaodun1` (printed page = file number − 9; running), used so far only for the bird totems (pp.288-295); chapter 3 also has the snake, turtle and tiger totems); 葉舒憲《詩經的文化闡釋》 — [[Ye Shuxian]] (OCR in `srcmat/ocr/yeshuxian`, in progress; no printed page numbers in the OCR, cite by chapter). Sarah Allan, *The Shape of the Turtle* — [[Allan 1991]] (printed = PDF − 14) and *The Way of Water and Sprouts of Virtue* — [[Allan 1997]] (`The way of water.pdf` has the text layer; `srcmat/symbols/allan.py T|W REGEX [PAGE]` searches both). Benebell Wen, *I Ching, The Oracle* (2023; `srcmat/I Ching - Benebell Wen.pdf`, 1192 pages, text layer, plain text in `srcmat/symbols/wen.txt`; added by the user 2026-12-09, who remembers very interesting references in it) — [[Benebell Wen]] (cite the PDF page): a practitioner's translation with cultural and historical notes on every line (e.g. Hex03L3 虞 as the forest officer, and a pun on the mythical 騶虞, PDF p.523); used so far on the 元亨利貞 page and for three symbols; to read line by line when translating. 聞一多《神話與詩》 (image-only; OCR in `srcmat/ocr/wenyiduo`, printed page = file number − 12) — [[Wen Yiduo]]: used 說魚, 姜嫄履大人跡考, 說舞 and 伏羲考 (the gourd); its 說魚 also says the 象 of the Yi and the 興 of the Shijing are the same hidden speech (隱), with Hex23L5 貫魚 as first example: worth reading when translating. Shaughnessy, *The Origin and Early Development of the Zhou Changes* (text layer; not read yet). Plain texts of Rutt, Chang, Granet in `srcmat/symbols/*.txt`.
* Symbol dictionaries (added by the user 2026-12-09), for `content/symbols`: `A Dictionary of Symbols … Cirlot ….epub` (Cirlot, NYRB 2020) — [[Cirlot]]; `The Penguin Dictionary of Symbols (Reprint Edition).epub` (Chevalier & Gheerbrant, 1996) — [[Chevalier Gheerbrant]]; `Dictionary of Symbols - Tom Chetwynd.pdf` (Paladin 1982; the "vol 2" PDF is another scan of the same book) — [[Chetwynd]]. `srcmat/tools/symdict.py WORD` prints an entry from the three.

Please note that I don't read Chinese, so please let me know if you find anything else that may be interesting in this material, and also these pages may be wrong. If so, please correct them.

## Books to look for
The user looks for these little by little (2026-12-08); most useful first. Put what is found in srcmat and note it above.
* A better scan of 韓自強《阜陽漢簡〈周易〉研究》 (our `srcmat/阜阳汉简《周易》研究.pdf` has about 25 px per character in the 釋文 and very small plates: the Fuyang doubts under "Pending review" cannot be settled with it). The user will look for it (asked 2026-12-09, for 2026-12-10).
* Better photos of the Mawangdui silk: our `mawangdui-hi.pdf` is a small grayscale halftone, too coarse for several -mw doubts (Hex27L4, Hex45L6, Hex47L1, Hex31L5, Hex49L3). 《長沙馬王堆漢墓簡帛集成》 volume 壹 has the colour plates of the silk (from memory, to check); we have only volume 參.
* Suggested 2026-12-09 (from memory, titles to confirm), for the 貞/悔 study and the divination background: 《包山楚簡》 (湖北省荊沙鐵路考古隊, 文物出版社, 1991), whose 卜筮祭禱 records use 貞 for "to divine" in the 4th c. BCE; 高亨《周易古經今注》 and 李鏡池《周易探源》, the classic readings of the Zhouyi as a divination text (貞 = 卜問); for Fuyang, 胡平生〈阜陽漢簡《周易》概述〉 (《簡帛研究》 3, 1998) and the first report 〈阜陽漢簡簡介〉 (《文物》 1983 n.2).
* 何琳儀〈帛書《周易》校記〉, 《周易研究》 2007 n.1: notes on the whole Mawangdui text; 丁四新 quotes it for several -mw characters.
* 侯乃峰《〈周易〉文字彙校集釋》 (台灣古籍, 2009), the full book (only the publisher's sample is in srcmat): every scholar's reading, character by character.
* 王輝〈馬王堆帛書《六十四卦》校讀札記〉, 《古文字研究》 14 (1986): the source of the 𡜓-mw identification.
* ~~韓自強《阜陽漢簡〈周易〉研究》 (上海古籍, 2004)~~: found (`srcmat/阜阳汉简《周易》研究.pdf`); `fu` rebuilt from its 釋文 (2026-12-09).
* 《清華大學藏戰國竹簡（肆）》 (中西書局, 2013): photos of the Tsinghua 別卦 (to check `tsi`). Still missing: `srcmat/清華大學藏戰國竹簡.pdf` is volume 柒 (7; 子犯子餘…, checked 2026-12-09), the 釋文 file is volume 貳 (繫年), and `清華大學藏戰國竹簡 貳.pdf` (added 2026-12-09) is another series: 《清華大學藏戰國竹簡校釋（貳）：〈說命〉諸篇》 (石小力, ed. 黃德寬 and 夏含夷; 商務印書館, 2024; text layer), with no 別卦 (searched). The 別卦 is in the report volume 肆 (with 筮法); the 校釋 series may have it in a later volume (not checked).
* 李學勤《周易溯源》 (巴蜀書社, 2006).
* ~~王貴元《馬王堆帛書漢字構形系統研究》 (廣西教育, 1999)~~: found (see srcmat).
* ~~何琳儀《戰國古文字典》 (中華書局, 1998)~~: found (`srcmat/何琳儀.pdf`, 1629 pages, image-only; checked by its preface, 2026-12-09).
* 趙建偉《出土簡帛〈周易〉疏證》 (萬卷樓, 2000); 廖名春《帛書〈周易〉論集》 (上海古籍, 2008); 劉大鈞《今、帛、竹書〈周易〉綜考》 (2005); 濮茅左《楚竹書〈周易〉研究》 (2006); 陳仁仁《戰國楚竹書〈周易〉研究》 (2010).
* 張涌泉 (ed.)《敦煌經部文獻合集》 (中華書局, 2008): the Dunhuang manuscripts of the classics, the 校釋's source for Dunhuang; and the photos of the manuscripts it cites (P.2530, P.2616, S.6162, P.2332, P.3640, P.2619, P.3872; list on `content/sources/Dunhuang.pt-br.md`), on the IDP / Gallica.
* 屈萬里《漢石經周易殘字集證》 (中研院史語所, 1961): the 校釋's main source for the Xiping fragments.
* 陳伯适 (陳睿宏)〈出土簡帛《周易》參校鄭玄與王弼異文〉, 《出土文獻研究視野與方法》 1 (2009), pp.1-52 (no longer online).
* Already on order: 馬衡《漢石經集存》 and 《周易卦爻辭校釋》 (see srcmat).

## Milestones

* Books for the literature pass. In srcmat (from the archive.org item shanghai-museum-bamboo-slips, found by the user, 2026-12-08): 《上海博物館藏戰國楚竹書(三)》讀本 (萬卷樓, 2005; root of srcmat, image-only, OCR in `srcmat/ocr/duben3`) and 《上海博物馆藏战国楚简集释》 vol. 3 (社會科學文獻出版社, 2020; `srcmat/books/jishi3.pdf`). Earlier notes:
    * 季旭昇 主編《上海博物館藏戰國楚竹書（三）讀本》 (2005): notes on every hard character of the Shanghai Zhouyi, with the views of several scholars.
    * 陳仁仁《戰國楚竹書〈周易〉研究》 (武漢大學出版社, 2010; title and publisher from memory, to be confirmed): probably contains his surveys of the readings.
* [x] Initial structure
* [x] Initial generator work + styling
* [ ] Source transcriptions
    * [x] Transcriptions of tsi, fu, ma, wj from edward-manuscripts.pdf (and of the Shanghai text, now kept as a list in `content/sources/Unearthing the Changes - Xangai.pt-br.md`)
    * [x] Transcriptions of sh2 and mw (Hex01-64, checked against Jicheng / 上博（三）; Hex01-03 and 09-13 are lost on the Shanghai strips (sh2 `…`). The sh2 of Hex01-17, first copied from Shaughnessy, was re-checked against the editors' print. Note: the editors print 利 and 丌 where Shaughnessy has 𥝢 and 其; and Shaughnessy writes many characters with Private Use Area glyphs that the terminal does not display — print values with PUA made visible before comparing)
* [x] Usage pages for the image-only pages: since Hex17 many uncommon characters got only an image page (`content/chinese/X.md` with `inline_img`, no usage page). For each: crop the photo, check the printed form against it (rename if the IDS name is wrong; e.g. ⿰犭萑 was really 獾), and write the usage page (Fatos / Interpretações). List them with `grep -l inline_img content/chinese/*.md`.
    * Done for every character used in sh2 and mw (each sh2/mw value now links to its `-sh`/`-mw` page).
    * [ ] Still pending (lower priority): the image pages used only in Shaughnessy's text (now on the page `Unearthing the Changes - Xangai`) (his own forms; the sh2 page of the same character should name them: 𠳨 Hex49, 𡠗 Hex07L5, 𣪠 Hex04L6/Hex13L5, 𨍱 Hex40L3, EA93 Hex38L3, 𰻇 Hex24 name) and those of the other sources (tsi 𰠄 Hex45, 𰻇 Hex24; wj/ma 𨔡 Hex33; ma 𩃟 Hex22; 𠧩 𠨧 𣷞 𤵸 𦯔 𨒌 in the Gui Cang / fu lines). These have no photo in srcmat: a page would quote Shaughnessy's footnotes. 𧚫 and 𣞣/𣞤 are referenced only from other pages.
* [x] Historical forms for the uncommon characters: for every usage page, look up how the character (and its components) is written in other manuscripts and inscriptions (oracle bones, bronzes, Chu bamboo slips, Qin/Han silk), e.g. on zi.tools, dong-chinese.com, 小學堂 (xiaoxue.iis.sinica.edu.tw), and add the forms found (with the source) under Fatos, and new visual readings under Interpretações. These may suggest other possibilities for what the drawing shows.
    * Method (started 2026-12-07; example: `content/chinese/usage/𢪻-mw.pt-br.md`). Use at least two references for every form (the user asked for this):
        * [[Zi Tools]] (zi.tools): the images (`srcmat/tools/zt.py`).
        * [[CUHK Lexis]] (漢語多功能字庫): the inscription references (合集 numbers, CHANT numbers, slip names) and its 形義通解 explanation, which names the scholars it follows (`srcmat/tools/cuhk.py`).
        * Add the 說文 where it is relevant.
        * When the two disagree, give both.
    * Where it goes on the page: a `### Formas antigas` subsection at the end of Fatos. One bullet per character (the manuscript's form and the received one, or their components). Sub-bullets give the period/script with its approximate dates (the user asked for them; e.g. "grupo 賓組, reinado de 武丁, c. 1250-1190 AEC", "睡虎地, túmulo de c. 217 AEC"), the image, the zi.tools id, and the CUHK reference for the same or a similar form. After those, a bullet that summarises the CUHK explanation, with the scholars it cites. New visual readings go under Interpretações, marked as ours. Remove any "a verificar" note that the forms now settle.
    * Images: `content/chinese/pict/hist/<char>-<zi.tools id>-wbg.png`. They are black on white (`-wbg`), height 64, saved with `zt.py --save`. When zi.tools has no good form, a CUHK image can be used (`cuhk.py --save CHAR N OUT`), named `<char>-cuhk-<ref>.png` (e.g. `禽-cuhk-hj79.png` for 合集 79). A rubbing that is white on black is saved as it is, without `-wbg` (the user: no need to invert it; without the suffix the dark theme leaves it alone). Pick a few forms that show how the drawing changed: oracle bones, bronze, Chu slips, Qin/Han. Don't copy every form.
    * Image alt text must not contain Chinese characters: the generator wraps them in `<span>` inside the `alt` attribute. Write `![ossos oraculares](...)`.
    * Done (2026-12-07): every usage page has the section (`grep -L 'Formas antigas' content/chinese/usage/*.pt-br.md` lists none). A new usage page should get one too.
    * Side findings that corrected the transcriptions while doing this: Hex25L2 sh2 (⿰井爭, not 掙), Hex52L5 mw (not 肞), Hex04L3 mw (Jicheng's ⿱穴⿰身巳), and 蔑-mw (Jicheng prints 蔕). Look-alike characters typed in sh2/mw by an earlier pass may still hide similar errors: worth a systematic check against the editors' print.
* [ ] Character-by-character pass (later, when every character is looked at, not only the disputed ones; the user, 2026-12-08): look for places where a manuscript changes the character that usually stands for a received one (as the only standing-person 視 of Hex27L4 sh, where every other place has the kneeling 見). Each such case gets a usage page, linked from that occurrence only. This fits the plan of one page per character (in the project's scope, the user, 2026-12-08): each character page will say how each manuscript writes it (e.g. "in Mawangdui this word is always written X"), and X's page will say the same in reverse, so these cases are easy to find.
* [ ] Han stone classics (熹平石經) and Dunhuang transcriptions: 《漢石經集存》 and 《周易卦爻辭校釋》 arrived 2026-12-09 (see srcmat above).
    * Done (2026-12-09): the generator has the sources `xp` (Xiping) and `dh` (Dunhuang). `xp` values are in every line with surviving stone text (173 values, and `name.sources.xp` where the name survives), made by `srcmat/xiping/align.py` from `srcmat/xiping/jicun.txt` (馬衡's 集存 print of fragments 227-240, one line per stone row; `{X}` = printed small, partly preserved; ` @HexNN` pins a short row) and `srcmat/xiping/shanghai.txt` (the Shanghai Museum stone, our reading of the douban photo: only the nine Zhouyi columns; the 彖 columns are not read). The script aligns each row with the received text (rows are 73 characters apart) and writes … for what is lost; `report.txt` lists the variants. Rerun it after a change to the received text (it aligns against `re`), then replace the `xp:` lines. Only fragment 234 was checked on its rubbing (plate 35, PDF index 175; the plates of the Yi are about PDF indexes 172-176); the rest follows the 集存 print. Source pages: [[Xiping]], [[Ma Heng Jicun]], [[Wang Huaping 2020]] (the 校釋).
    * Side finding: comparing our `re` with biroco found four errors in our received text, fixed: Hex28L5 (老婦得其士夫), Hex37L5 (勿恤，吉: we had 往吉), Hex41L6 (利有攸往), Hex57 (利有攸往). Three more were found while reading the 校釋 (whose base text, 阮元's, has them; biroco agrees), fixed 2026-12-09: Hex35L4 鼫鼠 (also in the 象; we had 碩鼠, the 集解 reading), Hex48L2 甕 (we had 瓮), Hex51L5 意无喪 (we had 億, the 唐石經 / 毛本 reading). A full comparison of `re` with biroco's received text then found seven more, each checked on the 校釋's printed line: Hex17L2, L3, L6 係 (we had 系), Hex21L3 腊 (臘), Hex25L2 穫 (獲), Hex36L4 于出門庭 (出于門庭), Hex48L5 洌 (冽); the 象 of the same lines was corrected too. The other differences are variant forms (爲/為, 牀/床…).
    * Done (2026-12-09): `dh` for P.2532 (Hex40L1-Hex42L6, 20 values, our reading of the photos; list in `srcmat/dunhuang/p2532.tsv`). Common calligraphic forms are written in the standard form; other characters are kept (無, 栂, 巳事, 剋, 珪, 恒, the missing 為 of Hex42L4): see [[Dunhuang]].
    * Variants (the user, 2026-12-09): every line gets the variants recorded by the 校釋 for sources we do not transcribe in full (唐石經, 南宋初刻本, 集解, the editions cited in the 釋文, 說文 quotes, the Mawangdui 易傳…). Format, decided by the user: no prose, like the source list, readable without translation. Front matter `variants:` is a list of `{s: source, e: edition or text inside it (optional, e.g. 荀), r: received, v: variant, p: reference (e.g. "[[Wang Huaping 2020]] p.287")}`. `s` is a `HexSource` (`generator/src/model/iching/sources.rs`; since 2026-12-09 the variant sources are in the same enum as the main sources, the user asked): tsi-sf 筮法, mw-ezw 二三子問, mw-xc 帛書繫辭, mw-zh 衷, mw-yao 要, mw-mh 繆和, mw-zl 昭力, sw 說文, jd 釋文, jj 集解, ts 唐石經, sn 南宋初刻本, jk 校勘記, yin = a quotation in another text, named in `e`. `HexSource::ALL` is in historical order (after re), and the variants are shown in that order. Each source's alias links to its page in `content/sources` (`HexSource::page()`; e.g. mw-* → [[Mawangdui Yizhuan]]). A hexagram-level variant of the name goes into `name.sources` under the source's alias (value = the variant, with the edition in parentheses: `jd: 幹（董遇）`), so all the names are side by side (the user asked); the rest is a "Variantes" section after the Zhouyi text, laid out like the source list: on the left the source aliases (grouped when several have the same reading) with `e` as written in the 校釋, on the right received → variant and the reference. `e` stays short (the user found the long glosses noisy); its gloss from `srcmat/variants/glossary.tsv` is the field `et`, a tooltip. The lists are made by `srcmat/variants/insert.py` from `srcmat/variants/variants.tsv` (one row per variant, read by us from the 校釋 page images; `doubts.txt` lists what could not be read); rerun it after editing the tsv (it rewrites what it wrote before). More context goes to a page of its own, not into the list. Variants already visible in our sources (mw, sh, xp, dh…) are not repeated. Done: Hex01-Hex64 (2026-12-09), read from the page crops (`srcmat/variants/crops.py`, montages in `mont/`). A bug in the heading regex of crops.py (text lines starting with 初六, 九二… were taken as headings) cut some sections short; part 2 (Hex31-64) was re-cropped before reading, part 1 (Hex01-30) is being re-cropped and the changed crops must be re-read. `doubts.txt` also lists candidate pages for interesting comments (CANDIDATE PAGE lines).
    * Next: the 校釋 variant lists for every line. Then:
    * Transcribe each stone fragment into a new source per line, using the stone photos where they exist (集存; the douban photo for the Shanghai Museum stone, which 集存 does not have) and Luo's 集錄 as the reference.
    * Do the same for the Dunhuang scrolls (P.2532 and others the 校釋 lists).
    * Most lines will have only a few characters on the stones: write the rest as …, as with the manuscripts.
    * The generator needs the new sources first (e.g. `xp` for 熹平石經, `dh` for Dunhuang). Each needs a variant in `HexSource` (`generator/src/model/iching/sources.rs`): serde alias, `ALL`, `alias()`, `to_string()`, `description()`. Each also needs `*_desc` strings in both languages in `generator/src/ctx.rs`, and a page in `content/sources`.
* [ ] Literature pass on difficult characters: for every `unk-*` and other usage page, search for philological papers and discussions (e.g. 簡帛網 / bsm.org.cn, 復旦古文字網, 何琳仪, 陳劍, 季旭昇, 廖名春, 濮茅左...) and add their views, with references, to the page. To be done after the sh2/mw transcriptions; may also be done along the way when a character is hard.
    * Started 2026-12-08. A page gets a `### Na literatura` subsection at the end of Fatos (author, title, venue, date, URL, and what it says), and the readings go to Interpretações with the scholar's name. Done: unk-衢-sh (侯乃峰 2006, 林志鵬 2007, then every reading in the 集釋), and 林志鵬 2007's views were added to nine more Shanghai pages. From the 集釋 (2026-12-08): 𰻔-sh (the former unk-失-sh: the editors say it is the usual Chu form of 失; U+30ED4) and unk-曳-sh (most read 逸, with the hare 兔 on top). For unk-吝-mw (now 𡜓-mw, identified from [[Ding Sixin 2011]]) only 廖名春's transcription (吅 over 女, as biroco's 𡜓) was found (2026-12-08). 廖名春's transcription was compared with every -mw usage page (2026-12-08): a `Na literatura` bullet on each says what he writes (see [[Liao Mingchun Mawangdui]]). 張政烺's handwritten 校勘記 was read for every -mw page (2026-12-08). Web searches for articles on the -mw characters (2026-12-08) found little beyond what Jicheng already gathers (it cites the literature up to about 2013): 陳伯适/陳睿宏〈出土簡帛《周易》參校鄭玄與王弼異文〉 (《出土文獻研究視野與方法》1, 2009, pp.1-52) is no longer online (nccu.edu.tw 404; to find in print); a douban note on 朵頤 (douban.com/note/810832483, says the silk has ⿰扌短?) is behind douban's check; 范常喜 2007 (簡帛網 boshu/4932) on 桒 in Hex43L4 is already covered by 𦶿-mw / ⿺尢乚-sh. Found and used: [[Wang Chen 2023]] (on 豫 and 介, Hex16; added to ⿸余彡-sh, ⿰矢介-sh, 豫-sh). Books that would help, to look for (丁四新's 校注 was found, see srcmat): 何琳儀〈帛書《周易》校記〉 (《周易研究》 2007 n.1, cited by 丁四新 for several -mw characters), 王輝〈馬王堆帛書《六十四卦》校讀札記〉 (《古文字研究》 14, 1986), 李學勤《周易溯源》 (2006), 韓自強《阜陽漢簡〈周易〉研究》 (2004; photos of Fuyang), 侯乃峰《〈周易〉文字彙校集釋》 (2009), 王貴元《馬王堆帛書漢字構形系統研究》 (1999), 趙建偉《出土簡帛〈周易〉疏證》 (2000), 于豪亮《帛書周易》 (reissued 2026).
    * Old-style pages (no `-sh`/`-mw` suffix, English "Used In" layout) still linked from the transcriptions (found 2026-12-08): `⿰扌虒` (Hex06L6 mw: replaced by the usage page 搋-mw on 2026-12-08) (`⿰玉弋`, Hex33L2 sh, was replaced by ⿰玉弋-sh on 2026-12-08). `unk-char-qian` (Hex15) was replaced by ⿸厂⿱兼土-sh. Characters with a noteworthy reading that still had no page: 备 and 箁 (Hex08, read 原筮; pages 备-sh and 箁-sh made 2026-12-08), 圠 (Hex05L3, read 泥; page 圠-sh made 2026-12-08), 毄 (Hex04L6, read 擊; page 毄-sh made 2026-12-08).
    * **Main source for the Shanghai pages: the 集釋** (`srcmat/books/jishi3.pdf`, OCR in `srcmat/ocr/jishi3/pNNN.txt`; book page = PDF page - 4). It quotes, for each phrase of each strip, every published reading in date order (原釋 = the editors, then 廖名春, 季旭昇, 徐在國, 何琳儀, 陳劍, 李零, 林志鵬, 丁四新...), and ends with the compilers' view (按). Read the page image to quote: the OCR is rough. Done (2026-12-08): every Shanghai usage page has its 集釋 readings and a composition (`grep -L 'Na literatura' content/chinese/usage/*-sh.pt-br.md` lists none). The pass also caught many look-alike errors in our sh transcription (see Pending review). The 讀本 (`srcmat/ocr/duben3`) pass is done too (2026-12-08): every page of its hand tracings (摹字, book pp.292-313, 頁一-頁二二) was compared with our sh text; tracings were added to the doubtful pages, with the 讀本's notes for them (decisions under Pending review). Its commentary (pp.1-174) was read only for those characters. Next: the Mawangdui (`-mw`) pages, for which there is no 集釋.
    * [ ] Full read of the Shanghai books (the user, 2026-12-08: possibly next). So far the 集釋, the 讀本 commentary and the editors' 考釋 were read only for the characters that have a usage page (132 of the 133 -sh pages cite the 集釋; no hexagram line page does). The 讀本 tracings were compared in full. Not done: reading every entry of the 集釋 / 讀本 / 考釋 phrase by phrase, which would bring the readings of common characters and of whole phrases (sentence division, word meanings) that may matter for translation. Decided (the user, 2026-12-08): do it after the Mawangdui pass, together with the character-by-character study. Only what is relevant and interesting: readings of a single character go to its page; readings of a whole line go to a support page for that line (not to the line page itself, to keep it clean).
    * Sources still to read: 陳仁仁〈上博易文字考釋述要〉 and 〈上海博物馆藏战国楚竹书《周易》研究综述〉, and 〈《上博三．周易》简23「何天之逵」说〉, all on www.jianbo.sdu.edu.cn, which is offline (2026-12-08: the hostname no longer resolves for the user; the Wayback Machine has only one capture under jianbo.sdu.edu.cn/info/1011/, checked by the user, and it is the site's own "page not found" message (系统提示…您访问的页面未找到); web.archive.org itself cannot be fetched from here. These texts are lost online). 陳仁仁's surveys may be in his book 《戰國楚竹書〈周易〉研究》 (武漢大學出版社, 2010; title and publisher from memory, to be confirmed); 徐在國's 釋文補正 (簡帛研究網 2004-04-24); 季旭昇 (ed.)《上海博物館藏戰國楚竹書（三）讀本》 (2005); the Lingnan article 〈疊詞訓釋與經籍句讀: 楚竹書《周易》釋文辨正〉 (commons.ln.edu.hk, 403 to automated fetches).
    * The article summaries were made by a web-reading agent: quote the articles word for word only after checking them.


## Notes for future sessions
Things learned while working that are not obvious from the files:
* Helper scripts live in `srcmat/tools/` (documented in `srcmat/tools/README.md`, which is git-ignored with the rest of srcmat). The session scratchpad is wiped between sessions, so put any tool worth keeping there. `srcmat/.tmp` holds temporary images and `srcmat/web` is the cache of zi.tools / CUHK pages.
* Building:
    * Run `cd generator && CARGO_TARGET_DIR=<a writable dir> cargo run`. It keeps watching for changes after `Done!`, so stop it once `Done!` appears, with `pkill -f '<target dir>/debu[g]'` (the brackets keep the pattern from matching, and killing, the shell that runs pkill).
    * Then grep the log for `invalid wikilink` and `Error:` (case-sensitive). The line `building path "../content/chinese/眚.md" for lang en title error (misfortune, ...)` is not an error: that page's English title starts with the word "error".
* Every `X.pt-br.md` needs its own front matter (at least `title:`): the generator skips a file without front matter, so the page counts as empty and every [[link]] to it renders as plain text (found 2026-12-09: 集韻, Erya, Shiming, Xiaoxuetang were affected). The `[[page|text]]` form does not work: the generator always shows the page title. A Chinese character with a page is linked automatically: write it bare, not as [[X]], when the title is long.
* Linking sh/mw values: a bare uncommon character in sh/mw should be linked to its usage page (`[[X-sh]]` / `[[X-mw]]`). Don't do this for common characters that have a page about one specific use (四-sh, 欽-sh, 陵-sh, 陸-sh): a script that linked every character with a `-sh` page linked those too, and had to be reverted. But do link the one occurrence such a page is about (e.g. 視-sh in Hex27L4, 菜-sh in Hex25L5, 同-sh in Hex52L3, linked 2026-12-08).
* When the manuscript changes the character that usually stands for a received one (e.g. the only standing-person 視 in Hex27L4, where every other place has the kneeling 見), that case is interesting and gets a usage page (the user, 2026-12-08).
* Conflicting identifications (the user, 2026-12-08): when scholars read a form differently, fetch historical images of the basic components each reading proposes (e.g. 勹 / 司 / 乳 / 夗 for ⿹勹子-sh), put them under Formas antigas, and compare them with the photo in a short note ("Comparação com a foto").
* Sources are cited as [[wikilinks]] to a page in `content/sources` with a name in Latin letters (the user, 2026-12-08), e.g. [[Shangbo III]], [[Shangbo Jishi III]] (the 集釋), [[Shangbo Duben III]] (the 讀本), [[Lin Zhipeng 2007]], [[Hou Naifeng 2006]]. A new book or article read directly gets its own page (full reference in Chinese, then a line in pt-br on what it is). A scholar quoted only through the 集釋 is cited as "name (date)" plus the [[Shangbo Jishi III]] page.
* Composition (the user, 2026-12-08): every usage page of a compound character has, in Fatos right after the editors' printed form, a bullet `**Composição:**` with each component, what it draws, and the IDS (e.g. 辶 "andar" + 方 + 𠂉 "o alto da bandeira" + 羊 "carneiro": ⿺辶⿰方⿱𠂉羊), and where the photo differs from the print. When a component is itself compound, break it down too (nested sub-bullets), down to the basic drawings, so the page gives the whole picture without opening other pages (the user, 2026-12-08). Add it to every page touched; the pages written before do not all have it yet.
* Usage page layout: the photo crops come first, each followed by a `::: figcaption` block with the source, PDF page and column/strip. A figcaption must not sit inside a list, or it breaks out of it. Under Fatos, the editors' printed form (`-transcr-wbg.png`) goes in a list item followed by `— [[Shangbo III]]`. The page title follows `X por Y (manuscrito de Xangai|Mawangdui)`. The `.md` stub has `title.en`, `pinyin` and `inline_img` pointing to the `-transcr-wbg.png`.
* Page titles ("X por Y (manuscrito …)") are placeholders: later they will be replaced by the meaning in our interpretation, because the title is shown as a tooltip over the character in the texts, which helps reading and translating a passage (the user, 2026-12-07).
* Shaughnessy's Private Use Area characters (`content/chinese/custom`): the svg images are much more legible in the text than png crops (the user). When a PUA glyph is the same form as an sh2 usage page, the `sh` value links the usage page, the usage page's `inline_img` is the PUA svg, and the PUA page only points to the usage page (done for 50 codepoints, 2026-12-07). Not merged, because the forms differ: EA45 (now merged with ⿱竺土-sh: the photo has 土 below), EA6F (⿱青示-sh: his 示 is on the right, the photo has it below), EA74 (⿺辶复), EB0B (⿲𠂤水𠂤), EB14 (⿱化止), EA87 (𫏡: the photo shows 豫). The PUAs whose sh2 is a Unicode character were not looked at.
* The image-only pages that are still used only in Shaughnessy's text (now on the page `Unearthing the Changes - Xangai`) or in the tsi/wj/ma/fu sources are listed under the "Usage pages" milestone above. The sh2 page of the same character usually already names Shaughnessy's form.
* The user doesn't read Chinese. Explain Chinese terms in plain words in the reports, and say what was checked and what wasn't. They review later, so flag anything uncertain or any decision you made for them.
* The user's own text on the pages may be corrected and rewritten when it is wrong or vague, supported by our findings (the user, 2026-12-08); their conclusions stay, marked as theirs.
* Character images in the texts: prefer svg. For a form that is not in Unicode, compose one from the site font with `srcmat/tools/compose_svg.py OUT.svg CHAR:x0,y0,x1,y1[:clip=a,b] ...` (needs fontTools: unzip its py3-none-any wheel and set FT_PATH). Done for ⿱宀躳-mw and ⿱𦣻九-sh. The user remembers some CSS/JS that composed IDS automatically; it was not found in content/assets or the generator (2026-12-08).
* The historical-form images are kept in the repository (decided by the user, 2026-12-07), so they survive if zi.tools goes offline. Always cite their source.

* Generator bug, for later (the user noticed, 2026-12-07): the characters 𢷺 and 𫅪 are not shown as their `inline_img` in the html, although their pages (`𢷺-mw.md`, `𫅪-mw.md`) define it.

## Open tasks (summary, 2026-12-09)
A short list of what is not done yet, with pointers to the details elsewhere in this file. Keep it current.
* Fuyang (`fu`): the editor's study (book p.87 on) not read (the 釋文's notes were read, 2026-12-09: they explain the divination texts; summary in `srcmat/fuyang/notes.txt`); the hexagram names were checked against the strips (Hex07 → 帀, Hex39 → EB33); pages 𠧩-fu and 卣-fu written (2026-12-09); pages for 倗 (朋), 嗔 (顛), 㬎 (顯) not written; the unplaced strips 222 on not used; doubts under "Pending review" (need a better scan, see "Books to look for").
* CUHK (漢語多功能字庫) was down on 2026-12-09: add its references and 形義通解 to the pages made while it was down (蠪-fu, ⿸厂瓜-fu, ⿹戈正-fu; 驙 亶 般 冓 構 亯 享 偵 斧; 壇 煩 非 閩 厚 亓 丌 㥁 㳄 亡 僮 卣 又 壞 宿 帀 既 繲 肫 茨 褱 之).
* 校釋 variants: the glyphs we could not read (`srcmat/variants/doubts.txt`, list under "To check on the printed books"); part 1 (Hex01-30) was being re-cropped after the crops.py heading bug, and whether every changed crop was re-read is not recorded: check before relying on Hex01-30.
* Xiping (`xp`): check every value on the rubbings of the 集存 (only fragment 234 was checked; 羅振玉's 集錄 was compared on 2026-12-09: three differences, listed under "To check on the printed books"); the 彖 columns of the Shanghai Museum stone not read; pages for the stone variants listed under "Pending review".
* Dunhuang (`dh`): only P.2532 is transcribed; the other scrolls the 校釋 cites need photos (see "Books to look for"); 傅斯年 188071 gives only line openings (Hex22).
* Literature: the -mw pages (no 集釋 for Mawangdui); books in srcmat not read yet: 王貴元 (Mawangdui character forms), 連劭名 (commentary), 侯乃峰's full 集釋, 李學勤《周易溯源》, 何琳儀《戰國古文字典》 (only checked), 趙建偉, Shaughnessy's *Origin*, the rest of 王小盾 and 葉舒憲.
* The full read of the Shanghai books (集釋, 讀本, 考釋) phrase by phrase, and the character-by-character pass (see Milestones).
* Pages for the image-only characters used only in Shaughnessy's text and in tsi/wj/ma (see Milestones).
* 元亨利貞: the user's own view is not written yet (the user asked to wait).
* Generator bug: 𢷺 and 𫅪 not shown as their `inline_img`.
* The "To check when translating" items, and the translations themselves.

## To check on the printed books
The user will have the printed books of 馬衡《漢石經集存》 and 王化平《〈周易〉卦爻辭校釋》 (on order) and can photograph any page at any quality (the user, 2026-12-09). Every doubt that comes from a poor scan of these books is listed here, with the page, so that a good photo can settle it. When one is settled, update the content and remove it.
* 《周易卦爻辭校釋》 (printed page numbers): glyphs we could not read in the 【異文】 sections, so those variants were not entered. The full list, with what each glyph looks like, is in `srcmat/variants/doubts.txt`; the pages are: p.40 (Hex05), p.54 (Hex06L6), p.88 (Hex11L1), p.99 (Hex12L4, Hex12L5), p.147 (Hex20), p.176 (Hex24L1), p.199 (Hex27L4), p.218 (Hex30L3), p.228 (Hex31L4, Hex31L5), p.260 (Hex36L4), pp.272-273 (Hex38L3), p.288 (Hex40L6), p.306 (Hex43L4), p.324 (Hex46L1), pp.332-333 (Hex47L5, Hex47L6), p.338 (Hex48L2), p.341 (Hex48L5), p.355 (Hex50L6), p.357 (Hex51), p.366 (Hex52L3), p.387 (Hex55L3), p.390 (Hex55L6), p.411 (Hex59L2), p.413 (Hex59L4), p.419 (Hex61), pp.422-423 (Hex61L2), p.435 (Hex63L4), p.440 (Hex64). Entered but to confirm: ⿱艹胃 (p.88), ⿱艹是 (p.176), 犇 (p.411), 腞 (p.419), 䋈 / 絮 (p.435).
* 《漢石經集存》:
    * Only fragment 234 was compared with its rubbing (plate 35, PDF index 175); every other `xp` value follows the 集存's printed 釋文 (book pp.25-27). Photos of the plates of the Yi (about PDF indexes 172-176) would let us check them all, and the characters printed small ({X} in `srcmat/xiping/jicun.txt`, read as partly preserved).
    * Hex48: 改 (our `xp`, from the 集存 print) or 攺 (the 校釋, p.335): in the print (book p.26, PDF index 65) the left part looks like 己 but is too small to tell from 巳. Check on the rubbing.
    * The placement of the short rows of fragments 227b, 231, 236 and 240 (decided by us, see Pending review).
    * Three places where 羅振玉's 集錄 (`srcmat/xiping/luo.txt`, compared with every `xp` value on 2026-12-09) differs from the 集存 print we followed: Hex47L6 劓刖 (集存) / 劓劊 (Luo, who says 京房's text had 劓劊); Hex51L2 齊 (集存) / 齊 with a damaged left part drawn as an outline (Luo, who reads 躋, received 躋于九陵: so our `…齊九陵` may be the right half of 躋); Hex39 蹇 (four times; Luo says the stone writes all of them with another form, which his print does not make clear). Check on the rubbings (集存 plates, about PDF indexes 172-176).

## To check when translating
Doubts about what the manuscript shows, left open until the line is translated (the user, 2026-12-08: "we will check these when the translations of the lines start"). Each one is also marked on its page with a line that starts with **A conferir**, so `grep -rl 'A conferir' content` lists them. When a line is translated, look at its items here, decide on the photo, update the page and remove the item.
* Hex05L2: ⿰土⿸尸少-sh: settled that the top is 尾 (the editors' own note says 从尾, 少聲; the page wrongly said 尸 until 2026-12-08). Compared with the old forms (2026-12-08): the short parallel strokes look like the hairs of 毛/尾, not like the Chu 少; whether a 少 is there too cannot be told at this size.
* Hex05L3: our 圠 (page 圠-sh; the photo looks like 𰉖 ⿰土匚, a box with a thick corner) vs Shaughnessy's EA6C (土 beside a box with a black square). 林志鵬 (2007) reads the slip's form as the old drawing of 匿 (a box with a dot in the corner), used for 泥: Shaughnessy's square may be that dot.
* Hex06: 懥-sh: on the photo there is no 心 beside 疐 (as the editors print); the bottom may be a Chu 心 (Shaughnessy's EA6D, 心 under 疐) or the 止 of 疐. The 讀本 tracing has no 心 beside either, and its text says the character has 心 (so they see it at the bottom).
* Hex08: ⿱穴𬐘-sh (穴 or 宀 on top).
* Hex16L4: ⿱啇土-sh (badly faded).
* Hex23L1, Hex23L2 (mw): 蔕-mw, 蔕 or ⿰苜戈. 廖名春 transcribes 戴 in Hex23L1 (十 over 異, with 戈; the received text has 蔑). [[Ding Sixin 2011]] (p.233) prints a form between 蔑 and 蔕 (艹 over 巾 and 戈) and, with 侯乃峰, reads it as a variant of 蔑.
* Hex16L6: 杲-sh: the photo's top is a half-black disc, not 日; the 讀本 and the 集釋 transcribe 榠 (木 + 冥). Decide whether to keep the editors' 杲 or write 榠, or compose an svg of the photo's form.
* Hex24L5: 𦎫-sh (one photo from the damaged top of the strip).
* Hex27L4 (mw): one damaged character (氵 visible) and a lost ＝; how to write it. 廖名春 (mawangdui apenas caracteres.pdf, p.4) reads 虎視沈沈, without brackets: 沈 fits the visible 氵. [[Ding Sixin 2011]] (p.253) also prints 沈沈 without brackets.
* Hex47L1 (mw): 𢷺-mw, the left part 扌 (Jicheng) or 彳 (廖名春 writes 彳; on the silk photo it also looks like 彳: two short slanting strokes and a vertical). If 彳, the form differs from the 𢷺 of Hex04. [[Ding Sixin 2011]] (p.408) prints 扌, as Jicheng.
* Hex14L1, Hex41 (mw): ⿱夂禸-mw: [[Ding Sixin 2011]] (pp.238-239) re-transcribes the top as 丰 (the old 害 of the 郭店 slips, after 劉釗), not 夂. On the photo the top is a slanting stroke crossed by two or three horizontals: fits both.
* Hex31L5 (mw): 股-mw: the editors (and 張政烺, 丁四新) read 股, but on the photo the right part has a closed hooked top (卩) over 又, like the right part of 服 (𠬝), not 殳; the certain 服 of Hex13L3 (服容, column 7上) on the same silk looks the same. 何琳儀 (via 丁四新) already said 股 is a corrupted 服 (read 脢). If the photo is accepted, the mw value becomes 服 (our transcription keeps 股 for now).
* Hex49L3 (mw): 廖名春 puts 厲 and 革 in brackets (restored: 貞[厲；革]言三), while Jicheng prints 𭙿 and 勒 as legible (our `…貞𭙿勒言三…復`). [[Ding Sixin 2011]] (p.413) brackets them too (貞〔厲。格〕言三). Check on the photo (column 63).
* Hex31L3, Hex07L5: 𡠦-sh, 女 or a deformed foot (止). The 讀本 transcribes Hex07L5 as 執 and its tracing has no separate 女 (the crossing at the bottom right is drawn as part of 丮); the strip-8 photo is now on the page.
* Hex38L3: 佊 vs Shaughnessy's EA93 (like 攸). The editors' print of the Hong Kong fragment (bambu-shanghai-2.pdf p.183, the line 據殘簡可補「牛…(掣)」) has 亻 and 攵 on the right, closer to EA93 than to our 佊; the fragment's photo is on the same page (small). The 集釋 transcribes 㪃 (掣).
* Hex25L5: 菜 (received 喜): 林志鵬 reads 瘥 ("to recover from illness"); 徐在國 says the received 喜 should follow the slip's 菜; 黃錫全 reads 治. Articles not read yet: 〈上博竹书（三）《周易》"亡忘又疾，勿药又菜"试析〉 (https://m.bsm.org.cn/?chujian%2F4634.html=) and 鄭玉姍 on 勿藥有菜 (jianbo.sdu.edu.cn/info/1011/1873.htm).
* Hex38L2: 衖 (the editors' print, 行 around 共): the 讀本 transcribes and traces it with 辶 below (⿺辶衖); on the photo (strip 32, piece 4) there is a horizontal stroke at the bottom that could be that 辶. No page yet.
* Hex38L3: 遏 (received 曳, Mawangdui 恝): 林志鵬 reads 敝.
* Hex45L1: 斛 = 握 and 芺 = 笑 (林志鵬, following 聞一多).
* Hex47L6: the damaged character after 㓷 (written �): 袁瑩 (2008, in the 集釋) reads it as 帶; check on the photo whether its traces fit. The 讀本 prints it in a box as restored (硊, after the received 卼), so it does not read the traces either.
* Hex56L2: our 㳄 (after 褱丌): the 集釋 compilers say the right side is unclear and that it may be the ⿰氵夃 of strip 9 (Hex08L1), read 盈; on the photo (strip 53, piece 4) only the water on the left is clear. The 讀本 transcribes 㳄 too, but its tracing's right part is not 欠 (no open-mouthed person): a horizontal, a vertical and a crossing stroke, like the right part of strip 9's ⿰氵夃 (both tracings are on ⿰氵夃-sh).
* Hex64L1: the damaged first character of strip 58 (our …閵): the editors read 閵 (Mawangdui's form), 陳劍, 李零 and the 集釋 compilers read 利 (the end of 无攸利). On the photo only some horizontal strokes and a curve survive; it could be the bottom of 隹 or of 利. Kept 閵. The 讀本 (p.171) also reads 閵: the slip's form is damaged, but its 隹 is "roughly close"; it gives no tracing for it.
* Hex04L6: 毄-sh: the 讀本 transcribes 墼 and its hand tracing has 土 under the left part; on the photo a vertical and a horizontal stroke there fit 土, but not clearly (kept 毄).
* Hex48 (xp): 改 or 攺: the 校釋 (p.335) says the Xiping stone has 攺 (the old form of 改), our `xp` (from the 集存 print) has 改; the print is too small to tell 己 from 巳. Check the rubbing (集存 plates).
* Hex64L2: unk-曳-sh, the 集釋 readings (逸, the hare on top and water below) to be checked on the photo.
* Hex52L2: 陵-sh, no photo crop yet. Hex52L3: 同-sh, the editors' 同 (supported by the 民之父母 form) vs 㕣 / 𠔉 / 合 (several scholars).
* Hex53L1: ⿲𠂤水𠂤-sh vs EB0B.
* Hex55L4: 斗 vs Shaughnessy's EB0E (something on the left). The 讀本 tracing also has a small form on the left of 斗 (no page for 斗). In the 集釋: 何琳儀 sees 主 written inside the dipper (an added sound element), 李零 compares it with the 斗 of the 曾侯乙 lacquer box (土 inside 斗), 曹錦炎 transcribes 抖. The 集釋 also marks a lost character between 日中 and 見; on the photo (strip 51, piece 3) the spacing of the characters is regular and no gap is visible (our check, 2026-12-08).
* Hex59L1: now ⿰升攵-sh (the photo shows 升 + 攵; the editors print only their reading 拯); Shaughnessy's EB12 (like 整) matches 李零's reading 敕 = 整. Whether there is a 止 under 升 (謝向榮) is not clear on the photo. 陳惠玲 (讀本 p.158) says the left part is like neither 丞 nor 升 (blurred; 存疑), and the 讀本 tracing draws it like 糸.
* Hex59L4: the 集釋 marks a lost character after the last 渙 of strip 54 (渙【54】☐丌丘); on the photo the rest of the strip after 渙 is blank with faint marks; the editors and the 讀本 print nothing. Not changed.
* Hex62L6: ⿱化止-sh vs EB14 (like 湯). The 讀本 transcription and tracing have 化 over 止, as the editors.
* Hex63L4: 䋈-sh vs EB15.

## Pending review by the user
Decisions and uncertain points that the user has not reviewed yet (newest first). Remove an item once the user has reviewed it.
* `fu` rebuilt from 韓自強's 釋文 (2026-12-09; see [[Fuyang]], `srcmat/fuyang/`): 181 line values, read by us from the PDF page images (about 25 px per character). Decisions: (1) the round ink dot before each line title is written ・ (the editor says every line title has one; the earlier note on 蠪-fu, which said we leave it out, was changed); (2) the hexagram figure at the top of a strip is written with the hexagram character (䷍…); (3) strips are joined with … and □ becomes �; (4) 〔X〕 (a character lost during cleaning, e.g. strip 134's 十) is written X; (5) the editor's placement is followed, including the ones he marks as guesses (strips 3, 12, 45, 46, 159, 166, 188, 194-196, 218): Hex31L5's 其父 moved to Hex31L6, Hex62L3's 弗過 to Hex62L4, Hex12L1's strip to Hex12L2; the `fu` of Hex12L1, Hex31L5, Hex62L3 was removed. Shaughnessy's text, which filled gaps from the received text and normalised forms, is no longer used for `fu`; his values are in git history. New pages ⿸厂瓜-fu (Hex30L3, 昃: our reading that the 瓜 is the Chu "sun with legs" under 厂) and ⿹戈正-fu (Hex49L6, 征 with 戈). Doubts, all from the small print and plates of the PDF (not one of the books on order): 迺/廼 (strip 9), 鄗/部 (34, 38), 堅 or 朢 (40, 211: the 釋文's font prints Mawangdui's 朢 the same way), the single-stroke ditto mark of strip 136 (written ＝), ⿸厂瓜 (155), ⿹戈正 (201), 卣 for the 函-like print (21, 106, 125, 138, 161, 188; checked on the strip-21 tracing only). Not read: the editor's study (book p.87 on). Hex04L3 is written with EA69 (⿰身宮; the editor's note ⑰ says the strips write 躳 with 宮). The hexagram names were checked against the strips: Hex07 帀 (Shaughnessy had the Tsinghua form), Hex39 EB33. Pages 𠧩-fu (悔 with 卜, "the divination"; our reading: for the Fuyang copyist 悔 was an oracle word, cf. 洪範 曰貞曰悔) and 卣-fu (the 函-like print, written 卣; correction: Mawangdui writes 攸, not 卣) written; 倗, 嗔, 㬎 not written. `srcmat/fuyang/apply.py` writes the values (and the links) into the hexagram files.
* Pages for interesting comments of the 校釋 (2026-12-09), in `content/history`: [[Hex39 - 蹇 e 謇]], [[Hex48 - 繘井]], [[月幾望]] (Hex09L6, Hex54L5, Hex61L4), [[Hex60L1 - 戶庭 e 戶牖]]. Linked from the variant lists of those lines through `srcmat/variants/pages.tsv` (insert.py appends the page to the reference). Summaries of the 校釋 are ours, read from the page images; the 道德經 47 quote and the received 繫辭 with 戶庭 are from memory (our 道德經 folder is empty). The interpretations marked as ours are new (e.g. the three drawings of 蹇: foot, walking, speech; 既望 as a calendar date; the 日月 of Hex54L5 as the couple facing each other).
* Character pages for the variant characters of the 貞 study lines (2026-12-09, the user asked): 驙 亶 般 冓 構 (Hex03L2), 亯 享 (亨), 偵 (Hex32L5), 斧 (Hex56L2). The `@ZHOUYI@` block now also lists where the character appears as a variant. Summaries of the 校釋's discussion (pp.25-26: 朱琦, 王筠, 馬宗霍, 王化平 on 邅/亶/驙; p.235 on 偵; p.393 on 斧) are ours, read from the page images. CUHK answered only for 般 and 享 (the others have no CUHK references yet). Not checked in the sources themselves: the 禮記 緇衣 quote (as the 校釋 gives it), the reading of 中冓 as "the inner rooms" (from memory). The interpretations marked as ours are new (e.g. 屯如亶如 as "with effort and sincerity", 偵 as a trace of 貞 = "to ask", 斧 and the go-between of 伐柯).
* Variants of the 校釋 for Hex30L5-Hex64 (2026-12-09), read by us from the page images like Hex01-30; the glyphs we could not read are in `srcmat/variants/doubts.txt` (not entered). Candidate pages for interesting comments are listed there (CANDIDATE PAGE), not written yet. The character pages of the 貞 study now list, under "No Zhouyi", every 校釋 variant whose received text contains the character (made by `charpage.py`, function `variants_block`), the user asked.
* Hex45L6 mw: our 洎 changed to ⿰氵旨 (new page ⿰氵旨-mw, 2026-12-09), following Jicheng (陳劍, after 劉洪濤 2007, as the 校釋 p.321 n.2 reports); 張政烺, 于豪亮 and 丁四新 print 洎. The photo (a small halftone) does not decide between 日 and 目 in the right part. The interpretation (⿰氵旨 as another way of writing 涕) is ours.
* Fuyang Hex02L6 (2026-12-09): the 校釋 says Fuyang writes 蠪 where our `fu` (copied from Shaughnessy) had 龍. In 韓自強's book (srcmat, the editor's photos, tracings and 釋文) the strip reads 事・上六蠪戰于野其: `fu` corrected to 上六[[蠪-fu]]戰于野其…玄黃 (蠪 fits the tracing and the small photo; 于 is clear; 野 is the editor's, the tracing looks like 田/日 + 予 over 土, a form close to the ⿰田予 the 衷 commentary has). New pages 蠪-fu and [[Fuyang]]. The whole `fu` (from Shaughnessy) should be checked against this book: it may differ elsewhere.
* Variant sources merged into HexSource (2026-12-09, the user asked): new source pages Mawangdui Yizhuan, Tsinghua Shifa, Zhouyi Jijie, Tang Stone Classics, Nan Song Chukeben, Ruan Yuan Jiaokanji, written from memory (dates and descriptions to check). The names moved to `name.sources` (14 hexagrams so far) lose the page reference of the 校釋 (the name field has no place for it; the page is in variants.tsv). The order of the enum (sh, tsi, tsi-sf, wj, mw, mw-*, fu, sw, xp, jd, dh, jj, ts, sn, jk, ma, yin) is our choice: mw (168 BCE) now comes before fu (c. 165 BCE).
* Character pages for the manuscript characters of the 貞 study lines (2026-12-09, the user noticed that 壇 煩 非 閩 厚 of Hex03L2 mw had no page): 壇 煩 非 閩 厚 亓 丌 㥁 㳄 亡 僮 卣 又 壞 宿 帀 既 繲 肫 茨 褱 之. Each says which received character it stands for in which manuscript (found with `srcmat/tools/msuse.py`, which aligns each manuscript value with `re`; its counts were checked by hand only for 閩 厚 既 非). The CUHK site was down (timeouts), so these pages have no CUHK references or 形義通解: to add when it is back. Facts marked "citado por memória: a conferir" are from memory (OBI formulas with 亡 and 又, 郭店 道恆亡名, 中庸 肫肫其仁, 繲 in the 廣韻). The 小學堂 entry 㥁 shows the forms of 惪 (德), so the page shows only those of 恆. 亓 and 丌 show the same 小學堂 forms. The interpretations marked as ours are new (e.g. Mawangdui's 壞亓茨 read as "ruins his thatched roof"; 既望 as the bronze-date moon phase). The old stubs 亡 (is_empty, "destruir") and 卣 (old "Used In" layout) were replaced.
* The `dh` source (P.2532, 2026-12-09): read by us from the photos; the choice of normalising the common Tang calligraphic forms (乗, 淂, 𦤺, the 寇 and 吝 of Hex40L3) while keeping 無, 栂, 巳, 剋, 珪, 恒 is ours.
* The `xp` source (Xiping stones, 2026-12-09): the values were made by a program from the 集存 transcription, not read character by character on the rubbings (only fragment 234 was compared with its plate: 威止, 轝, 簠 are on the stone). The placement of the short rows of fragments 227b (九見羣龍无首 / 无咎无譽六), 231, 236 and 240 was decided by us (the 集存 gives only the hexagrams; the program chains the rows 73 characters apart). The Shanghai Museum stone (巽 to 未濟) is our reading of one photo: notable, 濡首有孚 without 其 in Hex64L6, 喪其齊斧 (資) in Hex57L6, 机 in Hex59L2; two characters between 小亨 and 攸往 in Hex57 could not be read (written …). Variants on the stones worth a page later: 懫 (Hex06, 窒), 近望 (Hex09L6), 威止 (Hex21L1), 轝 (Hex22L1), 簠 (Hex23L4), 崩來 (Hex39L5), 劓刖 (Hex47L6), 辯 (Hex49L5-6), 剭 (Hex50L4), 齊九陵 (Hex51L2), 鳿 and 般 (Hex53L2), 昧 (Hex54), 顯巽 (Hex57L3), 憙 (Hex58L4), 孿 (Hex61L5).
* "Na China antiga" sections on the symbol pages (2026-12-09): bullets from Rutt, Chang, Granet, Eberhard, 王小盾, 葉舒憲, Sarah Allan, Benebell Wen and 聞一多, summarised by us (聞一多's Shijing, 左傳 and Hex23 quotes checked). The Shijing, Shangshu, Zuozhuan and Mencius quotes were checked in srcmat/texts; the 禮記 and 呂氏春秋 quotes (高禖, the bow and arrows) are as the authors cite them, not checked. 葉舒憲 was used only for the 采 ("gathering") songs, from the half already OCRed.
* Symbol pages (2026-12-09, the user asked; `content/symbols`, 42 symbols): the summaries of Cirlot, Chevalier & Gheerbrant and Chetwynd are ours, from the first part of each entry and its sentences on Jung and on China (not the whole entries). Chetwynd's PDF is a thematic dictionary with a poor OCR: only some symbols have a Chetwynd entry. The choice of which symbol each drawing shows follows the scholars' readings on the character pages; where the reading is disputed (吉 axe or jade, 不 flower or root, 南 bell, 冓 fish) the symbol page says so. China facts added from the texts: 生民 履帝武敏歆, 伐柯, 國語 籍 (checked in srcmat/texts); 后稷 as the dictionaries' "Hu-tsi", 建木, 羿, 土牛, 黃帝內經 (from memory, not checked). Cirlot's date for the 周禮 (12th c. BCE) is flagged as wrong.
* Character pages, second pass (2026-12-09, after the user's feedback): titles are now a description of the drawing + "(a interpretar)" (`srcmat/charmanual/titles.tsv`; only 十 人 女 馬 keep a meaning; 无 kept the user's title). The old-form images now come from 小學堂 (the source of dong-chinese.com, which is blocked by Cloudflare), chosen by eye from review sheets of all forms (`forms.yaml`): all distinct OBI variants, the traced Shang / Western Zhou bronzes, few late forms. Components got their own forms (非 昏 冓 亯 卿 巳 𠂤 疒). 子: 小學堂 files the "child with arms" OBI forms under 巳, so they are shown from there. Every page got the full 說文 entry, the 小學堂 相關解說 notes, and the 爾雅 / 釋名 glosses (texts in srcmat/texts).
* Character pages for the 貞 study (2026-12-09, about 60 pages: 屯 如 邅 乘 馬 班 匪 寇 婚 媾 女 子 貞 不 字 十 年 乃 疾 恆 死 旅 即 次 懷 其 資 得 童 僕 師 丈 人 吉 无 咎 德 婦 夫 凶 困 亨 大 有 言 信 膏 小 元 利 解 西 南 所 往 來 復 攸 夙). The CUHK explanations and inscription examples are summarised by us; the quotes from the classics were checked against `srcmat/texts` (except a few marked "citado de memória, a conferir": the 說文 on 无 (the wikisource 說文 has only "無：亡也。从亡無聲", without the 奇字 note), 離騷 for 邅, 孔穎達 on 邅, 子夏傳's 大人 for 丈人, the OBI formula 旬亡𡆥, 引吉). The historical images were picked automatically (OBI preferring 賓組, the earliest bronze, Chu, Qin) and checked by eye in a montage only. Old pages replaced: 元 (was a "test" stub), 往 (old English "Used In" layout; its Shanghai photo is kept on the new page), 十 (was is_empty); 无 kept the user's text and got the new sections; 無 untouched. Interpretations marked "interpretação nossa" are new (e.g. 膏 as the force of the soil in spring, after 國語 土膏其動; 茨 in Hex56L2 mw as the thatched roof). Also on 元亨利貞: 司空季子's reading (國語 晉語四, c. 637 AEC), now the oldest known.
* [[Ding Sixin 2011]], second part (2026-12-08): the whole book was OCRed (`srcmat/ocr/ding/pNNN.txt`, book pages; rare characters are misread; `srcmat/tools/dingfind.py HexNN mw|sh WORD` prints the matching paragraphs, `ding.py` renders pages). The Shanghai pages already have 丁四新 through the 集釋 (26 pages cite "丁四新 (2011-04)"), so only the -mw pages were done: notes added (our reading of the printed pages) to 蔕-mw (a form between 蔑 and 蔕, read 蔑, with 侯乃峰), 允-mw ("by the photo, 允, not 冘"), ⿱夂禸-mw (re-transcribed as the old 害, see To check), 哭-mw (何琳儀: 吅 gives the sound, ties it to Shanghai 芬), 苿-mw (昧 = the small star by the Dipper; 何琳儀 2007), ⿱萑冏-mw and 巂-mw (李學勤: the top of 巂 miswritten as 萑; read 纗 "to tie"), ⿰王豊-mw (read 胏 by sound; Ding rejects 張政烺's 體). Not used: the transcription comparison (done for Hex01-12, no new error; Ding normalises many forms: 泥, 野, 厲, 承, 告), and notes that only repeat Jicheng. Found on the way: Hex31L5 mw 股 (received 脢): new page 股-mw (2026-12-08, the user agreed), see To check. (用九 / 用六 are in Hex01_ALL / Hex02_ALL; their mw agrees with Ding.)
* [[Ding Sixin 2011]] (丁四新's 校注, 2026-12-08), first look: (1) unk-吝-mw identified and renamed 𡜓-mw: 丁四新, citing 王輝 (1986) and 何琳儀, explains it as 厸 (the old 鄰, "neighbour") with 文 added for the sound, read 吝; 何琳儀 says the silk 老子 B writes 鄰 the same way (not checked). The Jicheng print does show 厸 on top. (2) Our 𢭃-mw (Hex27L1) was a look-alike error: Jicheng and 丁四新 print 𢵦 (⿰扌短, with 矢), not 𢭃 (⿰扌豆); renamed 𢵦-mw and corrected in Hex27L1. Our reading of 張政烺's handwritten note 36 is now given with 丁四新's 𢵦. The 康熙字典 line (which was about 𢭃) was dropped. Not yet done: the whole book against the other -mw and -sh pages and the To check items.
* New page 股-mw (Hex31L5, 2026-12-08): the photo comparison with the 服 of Hex13L3 is ours; the transcription keeps 股 until the user decides (see To check).
* [[Wang Chen 2023]] (王晨, 豫卦「豫」「介」之義, 2023), read from the HKBU PDF (2026-12-08): its summary of the Hex16 name variants was added to ⿸余彡-sh, its list of eleven readings of 介 and its own reading (介 = 豫 = "arrogant", 石 = 妬) to ⿰矢介-sh, and its mention of 陳劍's use of strip 24 (豫 for 舍) to 豫-sh. The paraphrases are ours.
* 張政烺's handwritten 校勘記 (mawangdui-tudo.pdf, 2026-12-08), read for the -mw pages: the Jicheng notes mostly copy it, but not always. Added from it (our reading of his handwriting): 𢭃-mw (note 36: 京房's text had 揣, and the silk 老子 B writes 揣 as 𢭃), 𢷺-mw (note 34: a variant of 黷), 蔕-mw (note 29: he read 戴, as 廖名春), ⿰馬左-mw (note 108: the 經典釋文 records ⿰馬左 in another text), 𣐹-mw (= 椒), ⿱丗止-mw (= 迣), 𭭇-mw, ⿱肥足-mw, 𢍜-mw, ⿰⿱示土見-mw (he still wrote 親). New page 鼔-mw (Hex30L3, Hex61L3), now linked: note 122 says 鼔 (攴, "to beat the drum") and 鼓 (支, the drum) are different characters, the silk is right and the received text confuses them; the Hex61L3 photo shows 攴 (the old To check item was removed). Also (second part, pp.89-105): ⿺走耳-mw (note 158, a later addition in his hand: "perhaps a mistake for 雍"; not in Jicheng), ⿰王豊-mw (note 146: "in no dictionary"), 𢮎-mw and 𧲲-mw (he copies them as 𢮎 and 狐, no comment on the form). The whole 校勘記 has now been read for the -mw pages; no note was found for unk-吝, 𫅪, ⿰目小, ⿱羽羊, 墅, ⿱艹播, 剶, ⿱豕月, ⿱尹羊, 𨲎, ⿲彳帀亍, 𦶿.
* 廖名春's Mawangdui transcription ([[Liao Mingchun Mawangdui]], 2026-12-08) compared with all 59 -mw usage pages. His print is small (about 12 px per character at 150 dpi), so "same form" means "the same at that size"; the crops on the pages are low resolution. Findings worth a look: he skips Hex23L2 entirely; 竆 (穴) for ⿱宀躳-mw; 奠 for 𢍜-mw; 親 for ⿰⿱示土見-mw; 彳 for 𢷺-mw in Hex47L1 (the photo agrees; To check); 允 with a correction (冘 or 宂) in Hex16L4; 稷-like 禾 for ⿰衤畟-mw; 束 for 𭭇-mw; 豖 for 𣐹-mw; brackets on 厲 and 革 in Hex49L3 (To check).
* The 集釋 pass ([[Shangbo Jishi III]], from 2026-12-08), hexagram by hexagram; every page touched also gets its composition. Decisions taken so far:
    * Hex05: ⿰子而-sh renamed ⿹勹子-sh. The photo shows 子 with a hook (勹) around its top and right; the editors' ⿰子而 is their analysis ("子 with 而 abbreviated"), not the drawing. The 集釋 compilers propose the same 勹-over-子 transcription. Its inline image is our svg. Of the old forms, the Tsinghua 乳 (楚居 11) is the closest to the photo.
    * Hex05L2: the editors' note says 从尾 (the page had 尸 by mistake); compared with old forms, the short strokes look like the hairs of 尾/毛.
    * Hex06L6: our 繙 corrected to ⿰糸⿱半田 (new page ⿰糸⿱半田-sh): the editors print 半 over 田 and their note says 半聲; Shaughnessy's EA70 has the same form.
    * Hex06: new page 懥-sh. On the photo there is no 心 beside 疐 (as the editors print); the bottom may be a Chu 心 (as Shaughnessy draws) or the 止 of 疐; the transcription keeps 懥 for now.
    * Hex56L2, Hex56L3: our 宋 corrected to ⿱宀朿-sh (the editors print it, the 集釋 says the strip-7 character recurs on strip 53, and Shaughnessy has it too). Another look-alike error of an earlier pass. The two strip-53 crops (added 2026-12-08) show the same 宀-over-朿 form as strip 7.
    * Hex08L1: our 海 (the editors' print) changed to ⿰氵夃-sh after the photo: the right side has no 每 but a person over a crossed stroke (夃), as 季旭昇, 何琳儀, 侯乃峰, 趙平安 and the 集釋 read it, and as Shaughnessy draws it (EA75). Read 盈, as in Mawangdui.
    * Hex16L4 and Hex59L6: our 欲 (the editors' print) changed to 㰦-sh (去 beside 欠) after the photos: the left side has the crossbar of the Chu 去, not the two 八 of 谷. The 集釋 compilers, 陳偉, 何琳儀, 陳斯鵬 transcribe 㰦 too. The editors' note reads 欲 as 盍.
    * ⿸余彡-sh: the 集釋 compilers say the strokes under 余 are only decorative in Chu script and transcribe 余; the page name is kept.
    * Hex15: new usage page ⿸厂⿱兼土-sh for the hexagram name (謙), which had only the image page unk-char-qian; the sh values of Hex15 now link it. Its interpretation (the hand holding two sheaves as the fair measure of the 象) is ours.
    * New page 菜-sh (Hex25L5, received 喜), with photo and the 集釋 readings. Linked from Hex25L5 (2026-12-08).
    * Hex26L3: our 戏 corrected to ⿰爻戈-sh (new page): the editors print two crosses (爻) beside 戈, as the photo and Shaughnessy's EA84 show; 戏 (又 beside 戈) was a look-alike error. Read 衛; the 集釋 compilers suspect a deformed 歲.
    * Hex31L3: our 隓 (the editors' reading, not their form) changed to [[陵-sh]]: the photo (strip 26) looks like the 隨 character of Hex17. The editors print ⿰阝⿱左土 there (陵 in Hex17); a judgment by eye on small photos, worth a look.
    * Hex33: our 豚 (six times) corrected to 𬛊-sh: the editors print 𬛊 (月 beside 㒸, i.e. with 八 over 豕), which the 集釋 discusses as the sound of 遯; the photo has the 八 too, with the parts stacked as in Shaughnessy's EA4E (his svg is the inline image). New page ⿰玉弋-sh replaces the old-style page ⿰玉弋 (Hex33L2).
    * Hex40L2 and Hex52: our 蒦 corrected to ⿱隹𠬪-sh (the editors print the same bird-over-two-hands form as in Hex17L4, and the 集釋 says the form recurs on strips 37 and 48); a look-alike error.
    * Hex48L2: page ⿰豸丰-sh renamed ⿰豕丰-sh: the editors' print has 豕 ("pig", a flat stroke on top), not 豸, and 徐在國 and 夏含夷 (in the 集釋) read 豕; the photo is blurred on that side. The page's old interpretation (豸 as a legless creature) was dropped; 夏含夷's reading (an animal fallen into a pit-trap 阱, the fish 魚 of 鮒 added later) is on the page.
    * Hex48L3: the 集釋 writes 寋 where we have 㥶; the editors' print has 心 at the bottom (= 㥶), as Shaughnessy's EB03, so our transcription was kept. On the photo the bottom is unclear.
    * 𪚔-sh (Hex48): the scholars analyse the form very differently (龍 over 大 in the print; 李零: 采 月 / 隹 心 / 犬; 徐在國: 類 + 惟; 陳劍: the Chu 達 phonetic): the page lists all of them; not checked on the photo.
    * Hex49L3: our 敦 corrected to 𫿀-sh (U+2BFC0, 京 beside 攵): the editors print it, the photo has 京 (with 小 at the bottom, not the 子 of 享), and the 集釋 transcribes the same; another look-alike error. Per CUHK, the Chu 就 is 亯 over 京 sharing strokes, hence the 京. The interpretation on the page is ours.
    * Hex49: the 集釋 compilers say our 呣 is written top-bottom on the strip (每 over 口?). Checked on the photo (strip 47, piece 2) and the 讀本 tracing (2026-12-08): side by side, 每 with a small 口 at its lower right (the mirror of 呣's layout); 呣 kept, as the editors and the 讀本 transcribe. No page.
    * Hex52L3: our 衛 corrected to ⿲彳⿱幺月亍-sh (行 split around 幺 over 月, the middle of 胤): the editors print it, the photo shows the 幺 loops, Shaughnessy's EB08 is the same form (his svg is the inline image), and CUHK files this slip's form under 胤. A look-alike error.
    * Hex52L5: our 頰 corrected to ⿰父頁-sh (the same form as in Hex31L6; the editors print 父 beside 頁, and the photo matches the Hex31L6 one). A look-alike error.
    * Hex52L3: new page 同-sh (linked from Hex52L3, 2026-12-08): the form (two slanting strokes over 口) is read 同 by the editors and CUHK, 㕣 / 𠔉 / 合 by others; the old forms were compared with the photo (closest to the 同 of 民之父母 13). The interpretation 厲同心 = "danger joins the hearts" is ours.
    * Hex53L2: page 鑾-sh renamed ⿱傿䖵-sh (renamed again ⿱侃䖵-sh later, see the 讀本 list): our transcription and the page had 鑾 (䜌 over 金), which is not the editors' print (亻 with 焉 / 鳶, over two 虫). 陳偉, 李零 and Shaughnessy see 侃 on top; the photo is unclear, so the page follows the print and lists both. The old 鑾/sino interpretation was dropped.
    * Hex55L3: the second 芾 (日中見芾) changed to 茇-sh after the photo: the editors print 芾 twice, but on strip 51 the two characters differ (the first has 巿 below, the second a 犬-like form, as in 包山 6). 張新俊, 季旭昇, 何琳儀, 李零 read 茇. Our interpretation (two different words, not a repetition) is on the page.
    * Hex56L1: removed the ＝ after ⿳亡口⿲月角凡 (旅羸此): neither the photo nor the editors' print has it; 何琳儀 says the slip lacks it (the 集釋 adds it in brackets). It had probably been copied from the received 瑣瑣.
    * ⿰尢也-sh (Hex56L3) and ⿺尢乚-sh (Hex43L4, Hex48): the editors print the same glyph (亾), but the strip-44 photos have a 屮 on top and strip 53 does not; kept as two pages, cross-referenced.
    * Hex59L1: our 拯 (the editors' reading, not a form) changed to ⿰升攵-sh after the photo (升 beside 攵, as 徐在國, 陳斯鵬, 李守奎 transcribe). Inline image composed by us. EB12's pointer page updated.
    * Compositions for all 58 Mawangdui (-mw) usage pages (2026-12-08), written from the printed form and the standard explanations of each component, in one pass; not checked one by one against the silk photos.
    * Hex06L6 mw: the old-style page ⿰扌虒 was replaced by a usage page 搋-mw (U+640B), with the Jicheng print and 張政烺's note. The old page's black "transcribed" image has no recorded source; it is kept on the page as 搋-mw-old-wbg.png. Its interpretation (the hand that tears off the belt) is ours.
    * New page 毄-sh (Hex04L6). The 集釋 marks a lost character between 蒙 and 不 (擊蒙；☐不利為寇); on the photo the strip is broken there, but the spacing seems to leave no room for a whole character (our judgment, not changed). The interpretation is ours.
    * New page 圠-sh (Hex05L3), with the 集釋 readings (耳, 匸, 匿 abbreviated, 尼). On the photo the right part is a closed-on-the-left box (匚) with a thick top corner, not only 乚; 𰉖 (⿰土匚, U+30256) would draw it better. The transcription keeps the editors' 圠 for now (see To check, Hex05L3).
    * New pages 备-sh and 箁-sh (Hex08 judgement, read 原筮), now linked from the sh value. 备 is the old 邍 (the foot over the field, "plain"), not the modern simplified 備. The note that 尚秉和's 野筮 ("divining in the open field") fits the drawing best is ours; the bottom of 箁 on the photo is unclear.
    * The 讀本 ([[Shangbo Duben III]]) as a second source (from 2026-12-08): its 〈周易〉隸定及摹字 (季旭昇's hand tracings of every character, book pp.293-313) is used to check the doubtful forms. "陳惠玲 (2005-10, p.N)" in the 集釋 is page N of this book; all such mentions now link it. Decisions:
        * ⿰礻青-sh renamed ⿱青示-sh (Hex06L2, Hex25, Hex25L6, Hex62L6): both photos have 青 over 示, and so does the 讀本 tracing (its transcription keeps the editors' ⿰礻青). Inline image: our svg. Shaughnessy's EA6F (示 on the right) differs.
        * ⿰貝畐-sh renamed ⿱畐貝-sh (Hex15L5): the enlarged photo is one stacked form (畐 over the legs of 貝), and the 讀本 tracing stacks it too. Our svg.
        * New page 杲-sh (Hex16L6, read 冥), linked from the sh value: the photo has 木 with a half-black disc on top (not 日); the 讀本 and the 集釋 transcribe 榠. The transcription keeps the editors' 杲 (no Unicode for the photo's form; see To check). Its inline image is the 讀本 tracing.
        * ⿰土竺-sh renamed ⿱竺土-sh (Hex26 name): the photo is clearly stacked (竺 over 土), like the 讀本 tracing and Shaughnessy's EA45, whose svg is now the inline image.
        * Hex27L4: our 見 (the editors' print) changed to 視 after the photo: the person under the eye stands (two straight legs), while the certain 見 of Hex04L3 kneels (the leg ends in a long stroke to the right); the editors' own note says 見 or 視, and 徐在國 and the 讀本 read 視. New page 視-sh with the comparison (linked from Hex27L4 on 2026-12-08, as the user asked: the only standing-person form in the manuscript). The other 見 in sh (Hex04L3, Hex06, Hex38L1/L3/L6, Hex39, Hex39L6, Hex44L1, Hex45, Hex55L3/L4, Hex59) were checked on the 讀本 tracings: all have the kneeling form, so Hex27L4 is the only 視.
        * Hex33L2 ⿰玉弋-sh: settled as 弋 (not Shaughnessy's 戈): the photo and the 讀本 tracing lack the 戈 stroke, and 季旭昇 (讀本 p.80) says the character has 弋 (in Chu script the long stroke of 弋 goes left to right, that of 戈 right to left). The 讀本's notes added.
        * Hex52L3: our 瞙 (the editors' print) changed to ⿰目堇-sh (new page, our svg): the photo has 土 at the bottom, like the Chu 堇 (郭店) and unlike the Chu 莫; the 讀本 (陳惠玲, after 徐在國 and 何琳儀), the 集釋 compilers and Shaughnessy's EB06 have 堇 too. Read 限.
        * Hex38L2 衖: the 讀本 traces 辶 below; added to To check.
        * Hex49 呣: checked on the photo, side by side (see the 集釋 entry above).
        * Hex53L2: page ⿱傿䖵-sh renamed ⿱侃䖵-sh: 陳惠玲 (讀本 p.143) says the top is certainly 侃, not 傿; the tracing has 亻, a small 口 and three slanting strokes, as the photo (the 彡 of 侃; no bird body of 焉); 陳偉, 李零 and Shaughnessy's EB0D (now the inline image) agree. The two 虫 are still blurred on the photo.
        * Hex16L4 ⿱啇土-sh: the 讀本 reads 疌 (劉樂賢), with its own question mark; its notes added.
        * Hex06L4: the photo (strip 5, now on ⿺辶复-sh) has the editors' 复, not Shaughnessy's 幺 (EA74); the 讀本 agrees. Settled.
        * Hex04L6: the 讀本 transcribes 墼 (土 under the left part); kept 毄, added to To check.
    * Scholars quoted through the 集釋 are summarised by us from its pages (read as images; some small glyphs could not be read and are marked).
* sh and sh2 merged (2026-12-08, the user agreed): `sh` is now our transcription, and the generator no longer has `sh2` ("Shanghai (2)"). Shaughnessy's 217 values are on `content/sources/Unearthing the Changes - Xangai.pt-br.md`, each with ours and an automatic list of differences (150 lines differ; a private-use glyph counts as equal when its page says it is the same form as our usage page). The source descriptions of sh and mw now say "our own transcription". Not done: Shaughnessy's readings were not added one by one to the usage pages; most of those pages already name his form.
* Shaughnessy's private-use characters in `sh` where sh2 is a Unicode character (2026-12-08). Every such glyph was compared with the editors' print (or, where marked on the page, only with the sh2 Unicode character), at small size:
    * Two sh2 errors found and corrected: Hex16L2 紒→⿰矢介 (矢 beside 介; the editors' note and CUHK, following 季旭昇, both say so) and Hex53L2 陘→𡋴 (阪 over 土, "slope"; the editors say it is 阪; Mawangdui has 坂). New usage pages ⿰矢介-sh and 𡋴-sh; their inline images are Shaughnessy's svgs (same form). The 鑾-sh page named the wrong codepoint (EB0C instead of EB0D) and was corrected.
    * Same form, so `sh` now links the usage page: EA9D 欽-sh (Hex44L5), EB0F ⿱來土-sh (Hex48) and 莝-sh (Hex55L5), EA4C 陵-sh (Hex52L2, the 隨 of 不拯其隨; sh2 also linked now, and the 陵-sh page mentions it, without a photo crop yet).
    * Every one of these codepoints now has a pointer page in pt-br saying what the editors print and whether Shaughnessy's form is the same. Where it differs, the photo has not been checked yet; these are listed under "To check when translating" and marked on the pages: EB12 (Hex59L1, his glyph looks like 整, the editors print 拯), EB06 (Hex52L3; now ⿰目堇-sh, the photo agrees with Shaughnessy), EB0E (Hex55L4, 斗 with something on the left / 斗), EA93 (Hex38L3, like 攸 / 佊), EB0D (now ⿱侃䖵-sh), EB15 (䋈), EA74 in Hex06L4 (his 𨒥 form; the editors print ⿺辶复, and a first look at the photo agrees with them). Slight layout differences only: EA4E (now 𬛊-sh, the same form as the photo), EA6D (懥; not only layout after all: on the photo the 心 is not beside, see 懥-sh), EA8F (⿰玉弋), EA70 (now ⿰糸⿱半田-sh: our 繙 was a look-alike error, corrected 2026-12-08; Shaughnessy's form is the editors').
    * Hex07L5: our transcription had 𧗿 (Mawangdui's form); the editors print 𰳭 (U+30CED: 行 around 幺 over 止), which the photo shows, so it was corrected, with a new usage page 𰳭-sh (our svg). zi.tools files 𰳭 as the Chu form of 𧗿; CUHK (entry 䢦) explains the 行 and 止 added to 率.
    * EA6A (Hex05L2) and EA6C (Hex05L3) had no image: both were extracted as svg from Shaughnessy's PDF (p.98, with pymupdf: crop box on the glyph, `get_svg_image(text_as_path=True)`). EA6A is the same form as ⿰土⿸尸少-sh, which now uses it as its inline image; EA6C has a black square, probably his mark for an unread part. The `[[⿰玉弋]]` link in Hex33L2 sh2 points to an old-style page without the `-sh` suffix.
* Systematic check of every sh2 value against the 上博 editors' print (2026-12-08, Hex18-64; Hex04-17 had been re-checked before). No transcription errors were found, but nine sh2 values still held Shaughnessy's Private Use Area characters, which the terminal does not show. They now link new usage pages, with photo, editors' print, the editors' note, Formas antigas, and an svg (ours, or Shaughnessy's when the form is the same):
    * ⿱穴𬐘-sh (寧, Hex08) and 𨒥-sh (後, Hex08 and Hex18). U+EA74 is 𨒥 (辶 + 幺 + 夂, the 說文 古文 of 後), not 逡: the photos show the 幺 clearly.
    * ⿱冬心-sh (終, Hex15). Unicode has 㤏 (心 beside 冬), not this form.
    * ⿱艹貨-sh (撝, Hex15L4). Shaughnessy's glyph looks like 蕢 at small size; the editors' note says 艸 + 貨.
    * ⿰貝畐-sh (富; renamed ⿱畐貝-sh on 2026-12-08) and 𱟜-sh (侵), both in Hex15L5.
    * 𰉼-sh (朋) and ⿱啇土-sh (簪; the editors read 適), both in Hex16L4.
    * ⿰木𠦝-sh (幹, Hex18L1-L3).
    * Doubts noted on the pages: on the photo, the top of ⿱穴𬐘 (穴 or 宀) and the layout of ⿰貝畐 (it may be 畐 over 貝) cannot be decided; ⿱啇土 is badly faded. In each case the editors' form is kept.
    * The `sh` values link the same pages, and the PUA pages point to them. The interpretations marked as ours are new.
    * Some sh values still hold PUA characters where sh2 has a Unicode character (e.g. Hex08L1 U+EA75 for 海): that is the next task.
* Systematic check of every mw value against the Jicheng print (2026-12-08, all 64 hexagrams; the Jicheng sheets were compared by eye, zooming into the PDF for every doubt). Corrected: Hex24L6 兇→凶 (國君凶); Hex45L1 and Hex56L6 芙→芺 (as in Hex13L5 and Hex51); Hex49L3 (Jicheng restores 无咎。九三，正凶: the bottom of column 63下 is blank on the photo; now `…貞𭙿勒言三…復`); Hex64L2 貞�→貞 (Jicheng 〖吉〗 marks a character the scribe left out, not a lost one, as in Hex58L2); Hex62L6 兹→茲; 為→爲 as Jicheng prints (Hex42L1, Hex42L4, Hex43L1, Hex48L3); Hex30L3 垢→𭎘 (土 beside 缶, checked on the photo; new usage page 𭎘-mw with our svg). Checked and kept (biroco differs, Jicheng agrees with us): 掾 (Hex33, not 椽), 涼 and 茞 (Hex48), 淵 (Hex01L4), 沱 (Hex08L1), 真 (Hex10), 夢 (Hex43L2), 栥 (Hex45L6), 絰 (Hex30L3), 使 (Hex49L5/L6), 光亨 (Hex05). Still open: Hex27L4 虎視�� — Jicheng prints a partly visible character (氵 and a lost part) followed by a restored ditto mark (【＝】), so the silk has one damaged character and a lost ＝, not two lost characters; how to write that is the user's call. Hex30L3/Hex61L3 鼔: Jicheng prints the silk character and the reading 鼓 with glyphs that look alike in its font; we keep 鼔.
* Changed to follow the photo (the user asked for it, 2026-12-07; each usage page keeps the editors' reading): Hex27L1 sh2 豫 (page 𫏡-sh → 豫-sh); Hex43L3 sh2 ⿱𦣻九 (page 𩑋-sh → ⿱𦣻九-sh; its inline image is composed by us from a font: the head of 頁 over 九); Hex32L4 mw ⿶凵⿴口乂 (page ⿱今⿶凵⿴口乂-mw renamed; its inline image is Jicheng's print with the 今 cut off).
* ⿱宀躳-mw (Hex04L3, Hex51L6, Hex52L4, Hex59L3): merged from ⿱穴⿰身巳-mw and the user's ⿰身宮-mw (agreed, 2026-12-07). The user's Identificação was rewritten (2026-12-08, as they asked): the Jicheng note had been mistranslated (the original transcription was ⿰身宮, not 躻; the form is a corrupted 竆, not 窀), and the section now presents the silk comparison. Inline image: our svg of 宀 over 躳.
* The svg merge of Shaughnessy's PUA characters (see "Usage page layout" in the notes): 50 codepoints judged the same form by eye, at small size.
* ⿰土⿸尸少-sh (Hex05L2): CUHK (entry 沙) says Chu slips write 長沙 with 尾 over 少; the editors' printed 尸 may be that 尾. Checked on the photo (2026-12-07): the parallel strokes on the right look like the hairs of the Chu 尾, but the photo is too small to decide; the editors' form is kept.
* Left open on purpose (the user, 2026-12-07: keep conflicting information explicit; the choice will become clear when translating Hex31L3): 𡠦-sh (Hex31L3, Hex07L5): CUHK says the 女 under 埶/執 is, on bronzes, a deformed foot (止); the page keeps our older "woman" interpretation but now says this weakens it. 𠈇-sh: CUHK says the 說文's 古文 夙 (𠈇) is really an old 宿 (person on a mat), which fits Mawangdui's 宿.
* 𢭃-mw (Hex27L1) had only a "TBD" stub: it was rewritten (title, column 18上, the 康熙字典 readings duǎn/dòu, and our note that Fuyang's 端 may be the same word). On the silk photo the right part does not clearly look like 豆; the transcriptions agree on 𢭃.
* ⿱夂禸-mw: our hypothesis that the silk's 夂-over-禸 may be the "foot over snake" of 蚩 (Jicheng points to 裘錫圭《釋蚩》, which we have not read; a web search did not find it). To check in the literature pass.
* ⿰𠤕子-mw: other Mawangdui texts write 疑 with 子 and 乙; Jicheng prints only 𠤕 and 子, and only the left half survives on the silk.
* ⿱丗止-mw: the page said that bronzes sometimes write 世 with 止 below; the sources show 立 there, and this was corrected.
* 𦎫-sh: one of the two photos (Hex24L5, strip 19) comes from the damaged top of the strip, so the character is only partly visible.
* Every usage page written since the user's review of Hex01-05 has not been reviewed, and neither have the mw/sh2 values of Hex06-64. Commits are one per hexagram, to make this easier.
* The usage pages for the nine image-only Shanghai characters (commit 7588dc2: 𢘓 𨒈 𩓎 𥎦 𪺞 𥍋 𭞈 𢻹 𪊬) and for 𢼸 and 𦎫. In each one, the paraphrase of the editors' note is ours.
* unk-失-sh renamed 𰻔-sh (2026-12-08; the editors' print matches the Unicode character 𰻔, and the 集釋 quotes the editors: the usual Chu form of 失). Its earlier "遊" interpretation was rewritten. The unidentified characters still named `unk-*` (unk-曳-sh, unk-衢-sh; unk-吝-mw became 𡜓-mw on 2026-12-08, from 丁四新) are waiting for the literature pass and the user's eye.
* The Xiping stones and Dunhuang: 《漢石經集存》 and 《周易卦爻辭校釋》 have arrived (2026-12-09); the work has not started. New `HexSource` keys need to be chosen (`xp` and `dh` are proposed).
* The image-only pages used only by Shaughnessy's text and by the tsi/wj/ma/fu sources have no usage page yet. This is low priority, since there are no photos of them in srcmat.

## Current work
Started 2026-12-09 (the user asked): `content/history/元亨利貞.pt-br.md`, a working page gathering every view of 元, 亨, 利, 貞 (facts first, with pre-Confucian uses; then the readings, ancient to modern and non-academic). The user wants many points of view, not only academic ones, preferably the oldest words used for them; to be explored together.

Character pages for testing the reading of 貞 as "pôr em prática" (the user, 2026-12-09, overnight): every word of the hard 貞 cases (Hex03L2, Hex03L5, Hex07, Hex16L5, Hex32L5, Hex47, Hex56L2), of the Hex40 judgement (the answer the user got when asking the Yi about this reading) and 元亨利 have a page `content/chinese/X.pt-br.md` (O desenho, Formas antigas, Usos antigos with OBI/bronze/Chu uses and quotes from the early texts, No Zhouyi with the manuscript variants, Interpretações). Built with `srcmat/tools/charpage.py` from hand-written templates in `srcmat/charmanual/` (keep them to rebuild). The user will refine the layout with us; the user's own view of 元亨利貞 is not written yet (they asked to wait). Titles describe the drawing, not a meaning (the user, 2026-12-09); the old forms come from 小學堂 and show every distinct early drawing; each page quotes the 說文 and other early dictionaries.

The sh and mw transcriptions are finished (Hex01-64), and every uncommon character in them has a usage page. The historical-forms pass is done (2026-12-07). Next: the literature pass (see Milestones; next step: 丁四新's 校注 against every -mw and -sh usage page and the To check items), and the user's review of the items below. The two books for the Xiping stone and Dunhuang sources (《漢石經集存》, 《周易卦爻辭校釋》) arrived 2026-12-09 (see srcmat); not started.

When a drawing could show different things, include every interpretation found, and add new ones of your own when you can argue for them, marked as ours. This is a pt-br first project: usage pages are written in pt-br and translated later.

The user doesn't read Chinese and reviews the work later: keep the list under "Pending review by the user" current, and say in each report what was checked and what was not. The user cares only about what is true: correct anything in this file or in the content that turns out to be wrong, including the user's own text.
