# Research tools

Helper scripts for transcribing the manuscripts. Run from the repository root with
`python3 -I research/tools/<script>`. Page numbers are PDF page numbers; region
coordinates are page fractions (0..1). Python deps: pymupdf, Pillow, numpy, scipy,
opencv, PyYAML; OCR: tesseract with chi_tra / chi_tra_vert.

## The site
- `live.py [--once] [--no-prs | --only N...] [--port 8017] [--dist DIR] [--no-serve] [--no-fonts] [--no-fetch]`:
  the published site plus your own unpublished work, while you write. In a temporary worktree outside the
  repository it merges origin/main + the open PRs labelled `live` (from `gh`, in number order, no forks;
  `--only N...`: these PRs instead, labelled or not; `--no-prs`: none) + a snapshot of your working tree
  (made with a temporary index: untracked files in, ignored ones out; your tree and index are never touched).
  A PR that conflicts is left out; when your tree conflicts, the files are listed and the last good state
  stays. It writes the WIP file (the pages the PRs change say "Em andamento: PR #N"), runs the generator watch
  mode on the worktree and serves the site at http://localhost:8017/pt-br/index.html (`--no-serve`: it says how
  to serve it). Every ~2 s it looks at your tree and, when it changed, merges again (the generator rebuilds).
  `--once`: build once with `--check` and exit. Ctrl-C stops everything and removes the worktree; the site
  stays in DIST (default a temporary folder). Uses `CARGO_TARGET_DIR` if set, else generator/target. The PR
  heads are fetched into `refs/live/N`. A change to the generator itself needs a restart. Network: git and gh only.

## Translation
- `transsync.py LANG [--diff] [--all] [FOLDER...]` (LANG = `en` or `pt-br`, the target): the pages to translate since the marker `LANG: <commit>` in `notes/translation.yaml`, grouped by folder: "changed" (the source-language file changed since the marker; `--diff` prints `git diff MARKER -- FILE`) and "new" (no `X.LANG.md` yet). It walks `content/` (not `content/assets`, not the hexagram files `content/yijing/hex`, whose translations live in their front matter) by stub (the character pages too: they are their own source since 2026-12-12; for a marker older than that, a character page is compared with the template it had in research/charmanual, its sources named as srcnames.py does). Pages in `person_pages` (the person's own text) and `hold` (in an open PR) are skipped unless `--all`. `transsync.py LANG --mark` sets the marker to HEAD (after a batch is translated and committed). `transsync.py --person` recomputes `person_pages` from `git blame -w -M -C` (authors Caue Joffe / Cauê Waneck; title-only stubs, images and `content/assets/translate` are ignored) and prints the list with the count of the person's lines; it takes a few minutes.

## Indexes
- `build_index.py` -> `research/index.yaml`: for each hexagram (King Wen), its Mawangdui
  number, names, and its page in every PDF (biroco, Jicheng, Shaughnessy 1996,
  Unearthing strip page + strip numbers, Shanghai photo pages).
- `parse_biroco.py` -> `srcmat/biroco.yaml` (`trad` / `bo` = 帛 / `zhu` = 竹 per statement,
  keys J, L1..L7) + `srcmat/biroco_img/pNN_n.png` for characters biroco shows as images
  (marked ⟨pNN_n⟩ in the text). biroco: `[ ]` = filled from received text, `<X>` =
  correction, `□` = missing.
- `srcmat/ocr/jicheng/pNN.txt`, `srcmat/ocr/shanghai/pNNN.txt`: tesseract OCR, ~85%
  accurate, good for searching only.

## Reading
- `jcmain.py A B OUT [28] [half]`: for the Mawangdui silk commentaries (二三子問 to 昭力,
  [[Jicheng III]] PDF pp.43-155, printed sideways): renders the pages upright, keeps only the
  main-text lines (drops the notes) and stacks them into readable sheets (`half` splits them
  in two). The tesseract OCR is unusable on these pages; this is the way we read them.
- `jcread.py MW_SEQ out.png [--notes] [--save L.N:file.png] [--height 64]`: a numbered
  glyph sheet of Jicheng's text for one hexagram (or its notes). Start every hexagram
  here. The segmenter can miss thin marks (＝, 三), so confirm a stretch with
  `glyph.py ... --notrim` when in doubt. Indices change with --dpi.
- `silk.py COL 上|下 [y0 y1] [--wide N] [--out f.png]`: crops a Mawangdui silk column
  (mawangdui-hi), centred on the column's mid-height x (`mwhn_cols.json`): confirm by content.
- `segment.py PDF PAGE X0 Y0 X1 Y1 sheet.png [--dpi] [--gap] [--thr] [--ink] [--save N:f.png]`:
  splits a vertical strip into glyphs, numbered top to bottom; --save prints the glyph's
  page-fraction y. For the colour bamboo scan use `--thr 160 --ink 165`; for the silk
  `--ink 120`. Find positions at ~120 dpi, then crop at native resolution with glyph.py.
- `glyph.py PDF PAGE X0 Y0 X1 Y1 out.png [--dpi] [--notrim] [--ink] [--gray] [--height]`:
  crops a region (colour by default; `--gray` for printed text) and trims to the ink.
- `hexdet.py` / `jicheng.py`: hexagram-glyph positions in Jicheng (`jicheng_glyphs.json`).

## Writing
- `rename.py OLD NEW [--no-redirect] [-n|--dry-run]`: renames a page of the site (OLD: a name as in
  [[OLD]] or a content path; NEW: a name, or `folder/Name` to move it): `git mv` of its own files (OLD.md,
  OLD.pt-br.md, OLD.en.md; it says when the companions OLD+ / OLD~ exist), a redirect stub OLD.md (`title`
  kept, `redirect: NEW`: the generator writes a page that sends the reader to NEW, keeping the #fragment),
  every [[OLD]] / [[OLD|…]] link rewritten in content/ and research/ (chardata, oldcomm,
  scripts…), with the list of the files changed and of the lines to check by hand (file names, 'OLD' as a
  string in a script, e.g. srcnames.py). `--no-redirect` leaves nothing at the old name. Then run the check:
  an [[OLD]] left anywhere is a warning naming the new page.
- `setsrc.py FILE KEY VALUE [--section zhouyi|name]`: sets one source key in a hexagram
  file (`-` deletes it); values starting with `[[` are written as `|` blocks, and the file
  is not written if its front matter would not parse.
- `compose_svg.py [--stroke=W] OUT.svg CHAR:x0,y0,x1,y1[:clip=...] ...`: composes a character
  svg (`X-wbg.svg`, black, inverted by the dark theme) from glyphs of the site font, each part
  placed in a box of a 1000x1000 em; `--stroke=W` thickens the strokes of shrunk parts (18 for
  ⿰古夜-tsi). Needs fontTools (unzip its py3-none-any wheel, set FT_PATH).
- `check_chars.py [HexNN]`: characters that no font (site font + OS fallbacks) renders and
  that have no page, plus wikilinks to missing pages.
- `audit_sh.py`: compares `sh` fields with Unearthing the Changes.
- `audit_content.py [--only 1,3] [--hex HexNN ...]`: lists gaps and small errors, changes
  nothing. 1: IDS / private-use / rare characters (no glyph in the site or common OS fonts) in
  `sources:` values with no page (NEEDPAGE) or with only an `X-<src>` page that is not linked
  (LINKPAGE), and in the variants' `v:` (VARIANT); an IDS that is an encoded character is shown
  with it ("= U+XXXX c"); 2: broken [[links]] in the hexagram files, usage pages no hexagram links (ORPHAN,
  or USEDBARE when the bare character uses its inline_img); 3: usage pages without `## Fatos`,
  compound ones without **Composição:**, rare ones without `inline_img`/`inline_text`,
  figcaptions inside lists; 4: `…` where the received text has exactly one character between the
  same neighbours (GAP1: only a candidate for □, check the photo), punctuation in mw/sh, `[ ]`,
  ASCII `?`; 5: chinese pt-br pages without a title, pt-br pages without their `.md`, missing
  images, image alt text with Chinese characters. Set FT_PATH to an unzipped fonttools wheel
  (otherwise pymupdf reads the fonts); compound characters are found with `research/ids/ids.txt`.

## Lessons
- Native resolutions: mawangdui-hi ~300 dpi grayscale; bambu-shanghai-2 ~390 dpi colour;
  Jicheng ~380 dpi grayscale. Cropping above that adds nothing.
- Count from an anchor character (九, 六, 四, column ends) before saving any crop.
- Jicheng's column marker (e.g. `27上`) comes at the END of that column's text.
- The Jicheng pages are printed sideways; Shaughnessy 1996's Chinese text layer is useless.

## Shanghai strips (bambu-shanghai-2.pdf)
- `shtool.py sheet PAGE OUT` : numbered glyph sheet of every strip piece on a photo page
  (pieces numbered from the right, starting at 1; glyphs from 0, top to bottom).
  `shtool.py crop PAGE PIECE GLYPH OUT` saves that glyph in colour (the `-sh-original.png`).
  Pieces with damage can split or merge glyphs: always check the sheet first.
- `edcols.py PDF PAGE` : x-ranges of the editors' printed (gray) columns beside the strips;
  keep the narrow ones (`awk '$2-$1<0.045'`). `edsheet.sh PAGE OUT` segments them all.
- `zz.sh PDF PAGE X0 X1 Y1 N OUT [DPI]` : the N-th printed glyph of an editors' column,
  re-cropped at high dpi (for checking a printed form closely).
- Strip N is on about p.16+N; the editors' notes on strip N are on about p.140+1.3*N.
  `srcmat/ocr/shanghai/pNNN.txt` is good for finding the note page (search a nearby word).

## Mawangdui
- `silkseg.sh PAGE X0PX X1PX OUT [segment args]` : segment a silk column by the pixel
  x-range that `silk.py` prints.

## Reading and writing the hexagram files
- `shmarks.py [--write PAGE]` : the coloured marks of the Shanghai manuscript, read from the
  `sh` values (after the name in the judgement, after the last line in L6): prints the table and
  the runs of equal marks; `--write "content/studies/Shanghai marks.pt-br.md"` updates that page
  (`--write "content/studies/Shanghai marks.en.md"` the English one: the language comes from the file name).
- `showsh.py HexNN [HexNN...]` : prints sh, sh2 and the name for each line, with Private Use
  Area characters made visible as <EAxx>. ALWAYS use this before comparing with
  Shaughnessy's `sh`: the terminal shows PUA glyphs as nothing, and they look "omitted".
- `setsh2.py FILE.json` (`{"Hex16L3": "value"}`) and `setmw.py FILE.json`
  (`{"Hex16L3": ["mw", "sh2"]}`) : set the values in the zhouyi section.

## Historical forms (two references for every form)
- `zt.py CHAR...` : forms from zi.tools (its JSON API, `https://zi.tools/api/zi/<char>`,
  key `yi.tubrief`): oracle bones (jiaguwen), bronzes (jinwen), Chu/Qin/Han slips,
  seal and transmitted forms, with period and group/site. Writes `srcmat/web/<char>-sheet.png`.
  `zt.py --save CHAR ID OUT.png` saves one form (black on white, height 64) as
  `content/chinese/pict/hist/<char>-<id>-wbg.png`.
- `addforms.py`: adds the second reference to a Formas antigas section: `addforms.py zt C [ID...] [--as S]` / `xxt C [jg:N ...]` save the forms (default: one per script, oracle bones 賓組 first, the oldest bronze, a Chu and a Qin slip) and print the sub-bullets; `merge PAGE C SRC` (stdin) puts them into the bullet `* C:` ordered by script; `fill PAGE...` does the whole thing for a usage page with only 小學堂 (zi.tools forms of the scripts not yet shown); `charfill C...` / `compfill C X...` do it for the character pages (the @FORMS@ / @FORMS:X@ blocks; X = a component shown as "(forma de X)"): the chosen forms are saved in `research/chardata/forms.yaml` (`zt`, `comp: {X: {zt}}`) and C's entry of `research/chardata/forms.json` is rewritten (chardata.py), so the generator shows them; `sheet OUT.png FILES` to check the images by eye (a dark, rubbing-like zi.tools image is better swapped for another form).
- `cuhk.py CHAR...` : the CUHK 漢語多功能字庫 page: forms with their references
  (合集 numbers for oracle bones, CHANT numbers for bronzes, slip names), and the
  形義通解 explanation. Writes `srcmat/web/<char>-cuhk-sheet.png`. Its images need a
  Referer header (the script sends it).
- Pages are cached in `srcmat/web/`. Nothing about the project is sent to these sites,
  only the character being looked up.
- `silk.py` uses the same map (`mwhn_cols.json`, since 2026-12-10; the old label-based
  `silk_columns.json` is kept in `mwcols/silk_columns_old.json`). Before that it could be off by
  one column (on p.19 `silk.py 42 下` returned 43下). The printed label at the bottom of a crop
  is not proof: Zhang's labels drift against the silk on some pages.

NOTE (2026-12-08): sh and sh2 were merged. `sh` in the hexagram files is now OUR transcription (the old sh2);
Shaughnessy's values are only in content/sources/Unearthing the Changes - Xangai.pt-br.md (and in
scratchpad dumps). showsh.py / setsh2.py / setmw.py still use the old key names: pass "sh" where they say "sh2".

## Books (OCR)
- `ocrbook.py PDF OUTDIR DPI [LANG] [FIRST LAST]`: tesseract OCR of an image-only book, one `pNNN.txt` per PDF page (skips pages already done).
- `srcmat/ocr/duben3/` (讀本 三, 300 dpi) and `srcmat/ocr/jishi3/` (集釋 vol. 3, 450 dpi; book page = PDF page - 4). OCR is rough: use it to find the page, then read the image.
- `srcmat/ocr/jishi3/strips.txt`: strip N -> PDF page of the 集釋 where the hexagram holding strip N is listed (its readings follow).
- `xangai_page.py > 'content/sources/Unearthing the Changes - Xangai.pt-br.md'`: regenerates the comparison of Shaughnessy's Shanghai text (`srcmat/sh_shaughnessy.json`) with ours (`--en > '….Xangai.en.md'` the English page). Run it after changing any `sh` value or a PUA pointer page. Note (2026-12-12): the json still has `[[unk-char-shi]]` for the name of Hex07 (that page was removed: Shaughnessy prints 帀 as an image); both pages were fixed by hand there ("帀 (impresso como imagem)" / "(printed as an image)"), so redo that after a rerun, or fix the json.
- `duben.py`: the 讀本 (printed page = PDF page - 8). `duben.py moz YE OUT` renders 頁YE of the 〈周易〉隸定及摹字 (季旭昇's hand tracings of every character, with the transcription beside; 頁一 = PDF p.321, read backwards; strip N on about 頁 N/2.8). `duben.py crop BOOKPAGE x0 y0 x1 y1 OUT` crops a page by fractions.
- `wsget.py BOOK`: downloads a zh.wikisource book (raw wikitext, following `[[/sub]]` links; descends into a page only if it has fewer than 40 CJK characters) into `research/texts/BOOK/*.txt`. Inlines `{{:PAGE}}` transclusions; keeps the text of the templates that wrap words (`{{專|…}}`, `{{書|…}}`, `{{ProperNoun|…}}`, `{{另|…}}`, `{{blue|…}}`…) and the 漢書's `<書名>` as 《…》; prints the other template names it dropped. For a book whose main page lists editions, pass the edition's page (e.g. `wsget.py "史記 (維基文庫點校本)" research/texts/史記`). `wsget.py --notes BOOK [OUTDIR] [--pages SUB...]`: for the commentary editions (毛詩正義, 周禮注疏 (阮元校刻本)…): unwraps the templates that hold the text and the notes ({{yw|…}}, {{*|…}} → （…）) instead of dropping them; pages transcluded from the scans (`<pages index=…>`) are read from the rendered html (notes in 〈 〉); `--pages` fetches only those sub-pages.
- `zhouyi_ngrams.py ROOT N FILE...`: every N-character sequence of the received Zhouyi lines (`re` of `content/yijing/hex`) found in the given texts (loan readings in （ ） removed); used on `research/excavated/` (2026-12-10). Only proposals.
- `wsget.py --star BOOK`: for the 公羊傳 and 穀梁傳, whose 傳 is in `{{*|…}}` on Wikisource (kept as text). A `#REDIRECT` page is followed; a book on one page (爾雅) is saved as BOOK.txt; a page of editions stops with a hint.
  The conversion markup `-{zh-hans:余; zh-hant:餘;}-` gives the traditional form (zh-hant, else zh-tw, zh-hk, zh-mo, zh), for any spacing, order or full-width ；; `-{X}-` gives X; `-{H|…}-` / `-{T|…}-` give nothing. Until 2026-12-16 a space before `zh-hant` made it keep the simplified form (fixed, and the slips corrected by `textfix.py`, reason `wsget conv fix`). `wsget.py --selftest` checks this reading.
- `laozi.py fetch [--from DIR] | page | grep CHARS`: the 老子 (道德經): downloads the received text (王弼 ed., Wikisource) into `research/texts/道德經/NN.txt` and the two Mawangdui silk copies into `research/excavated/老子帛書/`; `page` writes the index `content/daodejing/Daodejing.{pt-br,en}.md` and one page per chapter, `content/daodejing/Daodejing NN.md` (two digits: cite `[[Daodejing 05]]`, `[[Daodejing 42]]`; the single page was too slow to open, 2026-12-14; the Daodejing is a section of its own since 2026-12-14, the old names `Daodejing 5` in content/studies/Daodejing are redirects); since 2026-12-14 the chapter's front matter has the texts of the sources as on the hexagram pages (`text.sources`: `re`, `mw-a`, `mw-b`; `text.source_notes`: the columns and the order of the silk, from `research/excavated/老子帛書/rows.tsv`, which `fetch` writes; `text.translations`: empty); the silk marks are written as on our Zhouyi pages (﹦ → ＝, ‧ → ・, ∠ ∟ → 乚; see the docstring and [[Mawangdui Laozi]]); `check` compares each silk chapter with the received one (share of characters; whether its first and last characters fit a neighbour chapter better: none did, 2026-12-14); `grep` lists the chapters with any of the given characters.
- `textcheck.py [-n MIN] [DIR...]`: files of research/texts with fewer than MIN Chinese characters, leftover wiki markup (including raw conversion variants `zh-hant:…`) or many □/□.
- `textfix.py [--dry]`: corrects the slips of research/texts (simplified-to-traditional conversion, 巳/已/己 by sense) with the rules of `textfix_rules.tsv` (BOOK or BOOK/FILE.txt or `.`, `lit` or `re`, OLD, NEW, reason; `re` rules may use `\1`); writes the files and logs each change in research/texts/CORRECTIONS.tsv. Idempotent: rerun after a new `wsget.py` download. Only clear slips, never textual variants.
- `quotecheck.py [-v] [FILE...]`: every Chinese quotation of the content pages (chinese, yijing/context, tradition, history, studies) that is tied to a [[Source]] of a book we have (or to a book named in plain text: "Shijing: …", "segundo o 爾雅: …") is searched in that book and chapter: OK, VARIANT (only after normalising 爲/為, 內/内…; the pairs are listed), CHAPTER (another chapter), COMMENTARY (only in the commentary edition), OTHERBOOK, NOTFOUND (with the closest passage: often one character missing or changed). 說文 quotes are also checked in the 小學堂 pages we have cached. Writes `research/quotes/quotecheck.tsv`. `NOTQUOTE` in the script lists phrases that are not quotations.
- `oldcomm.py NN [--full]`: for hexagram NN, the judgement and each line in the 周易集解, the 周易正義 (王弼's notes; 孔穎達's 疏 reduced to the sentences that quote someone, unless --full) and the 經典釋文 entries (pronunciation-only notes dropped), to write the "Comentários antigos" sections (`research/oldcomm/`).
- `../oldcomm/zh.py`: the commentators' own words in the "Comentários antigos" sections of the context pages (`content/yijing/context/HexNNLk+.pt-br.md`, the source since 2026-12-12; the drafts research/oldcomm/HexNN.md and their apply.py are in `old/oldcomm`; each bullet is `**NAME** (source): PASSAGE — summary`). `--show NN` lists the bullets of hexagram NN and the sources of the commentators they name (and the full 釋文); `--put FILE...` writes passages into the pages from tsv blocks (`@HexNNLk`, then `KEY<TAB>PASSAGE[<TAB>-PREFIX]`: KEY is a name, NAME#2, 釋文 or a bullet number; -PREFIX is cut from the start of the summary), verifying them first; `--check [NN...]` verifies every passage: its pieces (split on ……) must be exact text of the hexagram's 集解 / 正義 (full 疏) / 釋文, else of another file in research/texts (reported). The English pages (`+.en.md`) are kept in step by hand.
- Character pages (since 2026-12-12, one place to edit): `content/chinese/C.pt-br.md` and `C.en.md` are written by hand, with marker lines that the generator fills at build time (`generator/src/charblocks`): `@FORMS@` (the forms chosen in `research/chardata/forms.yaml`, images in `content/chinese/pict/hist/C-xxt-{jg,jw,ch,qi}N[-wbg].png` (rubbings without -wbg) and `C-ID-wbg.png` (zi.tools), + the CUHK references), `@FORMS:X@` (the forms of the component X; `comp: {X: ...}` in C's entry when C's page shows other forms of X than X's own page), `@ZHOUYI@` (occurrences in the received text, and the variants of the hexagram files whose received text contains C, or that have C instead) and `@TEXTS@` (counts per period in `research/texts`); a marker whose block is empty disappears with its line. The phrases are in both languages in `charblocks/phrases.rs`; the variant notes written in Portuguese in the hexagram files (`p:`) stay in Portuguese on the English pages. `cargo run -- --expand DIR` writes the pages with the blocks filled. charpage.py, charpage_en.py, pagesync.py (the old two-stage generation from research/charmanual) are in `old/`.
- `chardata.py [--no-save] [C...]` / `--check`: the data step of the @FORMS@ blocks, run only when fetching (it reads the caches in srcmat: `srcmat/web/xxt` (`xxt.py`), `srcmat/.tmp/chars/C.cuhk` (`cuhk.py C`, minutes per character), zi.tools through `zt.py`): writes, for every page with a marker (or the ones named), what the block shows into `research/chardata/forms.json` (references, labels in pt-br and en, image names; never the sites' prose) and saves the images not yet in `content/chinese/pict/hist`. A new character page: write it with its markers, `zt.py C`, `cuhk.py C`, then `chardata.py C`; without an entry the build warns. `--check` lists pages with a marker and no entry, and missing images.
- `research/uses/lines.py HexNN | HexNNLk ... [--max N]`: candidates for the context pages (`content/yijing/context/`): every piece of 1-4 characters of a line's `re` text (oracle formulas and common single characters skipped) searched in `research/texts` with the period table, with counts per period and the oldest examples; "YI" marks a hit with 易 just before (a probable explicit quotation). Only proposals: read each passage in context (`ancientuses.py --ctx / --grep`) before quoting it. `research/tools/ancientuses.py` and `research/uses/apply.py` do the same for the character pages.
- `duanzhu.py [--full] C...`: 段玉裁's 說文解字注 for each character, from zdic.net (Wikisource has no 段注); only the character is sent; pages cached in `srcmat/web/zdic` (slow: 5-20 s a page). The same cached page gives the Old Chinese initial and rhyme group (上古音: 黃侃 and 王力 systems) and quotes the 說文新附. Read the passage before quoting.
- `dictlook.py C...`: the entries of C in the old dictionaries we have: 說文 (from the 小學堂 cache), every 爾雅 line with C (and its chapter), the 釋名 entries for C, and a count of the zi.tools forms by kind and period (from `srcmat/.tmp/chars/C.zt`), for the "O desenho" bullets and the second reference of the forms. Only proposals: read the lines before quoting. The chosen examples are written by hand into the page's "### Usos antigos" section (check them with `research/uses/check.py C`).
- `research/chardata/forms.yaml` (until 2026-12-12 research/charmanual/forms.yaml): for each character, which 小學堂 forms to show (index lists per database, or `all`; a character not listed gets the default selection), chosen by eye from the review sheets; also `zt` (the zi.tools forms added by `addforms.py charfill`, as `[ID, label]` per script; chardata.py writes the English label) and `comp` (a page's own selection for a component). One line per key: a key written twice is a merge accident (YAML silently takes the last line). Rerun `chardata.py C` after editing it.
- `xxt.py C`: the 小學堂 (xiaoxue.iis.sinica.edu.tw) forms of C in the four databases (jiaguwen, jinwen, chuwenzi, qinwenzi), its 說文 and 相關解說; pages cached in `srcmat/web/xxt`. `xxt.py --save C DB N OUT.png` saves one form (black on white, height 64). In Python: `forms(c, db)`, `info(c)`, `img(code, font)`, `rubbing(code, font)`. dong-chinese.com shows the same forms but is behind Cloudflare.
- `bronze_nextqueues.py` (2026-12-21): measures the next Western Zhou bronze queues after queue.txt and writes `research/bronzes/queue2-manuscripts.txt` (manuscript characters not done, with status bullet/searched/mentioned/left, Big5, re/ms) and `queue3-components.txt` (IDS components of the queue characters that are characters themselves); run from the repository root with `python3 -I`.
- `srcnames.py [--list] FILE...`: a source named only by its Chinese title in the prose (說文, 彖傳, 左傳, 爾雅…) becomes the link to its page in Latin letters ([[Shuowen Jiezi]], [[Tuanzhuan]]…); the table is `NAMES` in the script. Only where the name stands in prose (not next to a Chinese character or Chinese punctuation, not in a link, url, {quotation @BOOK} or 「」), so quotations stay. `--list` previews. The generator (the blocks of the character pages, with a copy of the table in `generator/src/charblocks/srcnames.rs`), research/symbols/pages.py and research/tsinghua/{mkpages,pointers}.py pass their output through `srcnames.convert`. Ambiguous names (釋文, 正義, 集解, 春秋, 周書) are not in the table.
- `old/compuse.py` (retired 2026-12-12): wrote the lines of the component pages as static text. They are now the `@COMPONENTS@` marker, filled by the generator at each build (`generator/src/charblocks/components.rs`, the same method): line 1, "Nos nossos caracteres, X aparece em: …; nos manuscritos: [[…]]", is what our pages say (X in a **Composição** bullet with its sub-bullets and prose, or in the IDS of a usage page's title or name; when X is in no Composição, the IDS quoted on other pages, the Zhouyi blocks included: "aparece só em formas citadas: ⿱仕肉 (em 胏)"); line 2, "Pela forma de hoje (sem olhar as formas antigas), X está também em: …", is our other single-character pages whose character contains X in the CJKVI/CHISE IDS (`research/ids/ids.txt`, GPL, every variant, recursively): modern shapes only, so the part may come from another drawing (艹 in 萬). Lists cut at 60/12/40. Both languages (the English page has the marker too). The lists update by themselves; they are only as good as the Composição lines. compuse.py `--missing` (the characters in the IDS of our pages that have no page) was not ported: the script in `old/` would need its paths fixed (it reads `srcmat/ids.txt`, now `research/ids/ids.txt`).
- `xxtreview.py C...`: writes `srcmat/web/xxt/C-review.png`, every form with its index (jg/jw/ch/qi + N, R = rubbing), to choose the forms for `forms.yaml`.
- `symdict.py WORD [N]`: the entry WORD in Eberhard's *A Dictionary of Chinese Symbols* (from the PDF), with the page (until 2026-12-18 also the three symbol dictionaries Cirlot, Chevalier & Gheerbrant and Chetwynd, removed from the site by Cauê's decision). `research/symbols/pages.py` writes `content/symbols/*` (our notes on the drawings are in it; "Na China antiga" in `china.py`, the English in `en.py`).
* iiif_get.py MANIFEST_URL OUTDIR [--half] [--canvases 1,2] : download a IIIF v3 manifest's images at native size (stitches BnF tiles; use openapi.bnf.fr manifests, gallica.bnf.fr is behind Cloudflare)

## Mawangdui: the Hunan Museum photos (srcmat/web-found/mawangdui-hnmuseum)
- `mwhn.py COL 上|下 [N] [--wide K] [--out F] [--sheet S]`: the column from the museum's 2009
  colour photo (4080×5440, ~100-130 px a character), straightened, with a rough numbered glyph
  sheet; with N, glyph N of the sheet. Without --out/--sheet the files (hn_*.png) are written to
  srcmat/.tmp (before 2026-12-10 they went to the current folder, often the repository root). Column map: `mwhn_cols.json`, `{"37u": [page, x at
  mid-height, slope dx/dy]}` (page fractions of mawangdui-hi.pdf; a 4th item "no text found"
  marks a half-column with no ink on Zhang's photo, its x interpolated). Rebuilt 2026-12-10: the
  old map (from the printed labels, snapped to the darkest nearby column) sent two keys to one
  column in 61 places (6/7上, 37/38上, 36-46下, 49-64下, 81-94下…), so crops near them were of
  the neighbouring column. The new one tracks each text column down the page
  (`mwcols/seedtrack.py`), numbers them right to left, and on the lower halves (where whole
  half-columns are lost or empty) fixes the numbering by content: a hexagram that ends in the
  upper half leaves its lower half empty, and characters of known lines (the usage-page crops,
  e.g. Hex45L3 䦈 in 59下, Hex07L3 in 50上, Hex36L1 in 51上, Hex21L5 in 79下) sit in the right
  column (`mwcols/build.py` holds the numbering; `mwcols/hexcheck.py` checks every -mw crop
  against the hexagram order; bent columns: on p.20 (47-64上) the silk of
  59-64上 was mounted curved, the columns bend left by up to half a column below mid-height,
  so a straight line put the 64上 strip on 63上's 于貳掾 and 61-63上 between two columns at
  the bottom; since 2026-12-11 these keys carry a 4th item, knots `[[y, x], ...]` (measured by
  hand on the museum photo and Zhang's, kept in `mwcols/knots.json`, appended by `build.py`),
  and `mwhn.py` / `silk.py` / `hexcheck.py` follow them; 64上 has no silk below about y 0.72).
  Also given knots (ws/photos11): 63下 (text only at its top; it crossed 62下), 36下 (it ran onto 35下),
  56下, 74上, 78上 (slope 0 in the old map: now midway between their neighbours). Also given knots (ws/photos10): 19上 and 28下
  (slope 0, they converged with 20上 / 27下 at the bottom; now midway between their neighbours; checked by the text: 19上 has only 涉大川, 28下 only 汲血連如, the rest empty silk). `research/tools/mwcols/knots.json` holds them all. The printed labels under the columns are not reliable for this:
  on several pages they are shifted by up to one column. Still confirm a crop by its text.
- `mwhn.py --side FILE X Y R`: the museum photo around X,Y beside the same region of
  mawangdui-hi.pdf warped onto it (they line up to a few px): the quickest way to find and count.
- `mwhn.py --find OLDCROP.png COL上|下`: finds an old mawangdui-hi crop (e.g. a usage page's
  X-mw-original-wbg.png) in the museum photo and saves the same character. Check the match
  score: below ~0.85 it is often the wrong character.
- `mwhn.py --at FILE X Y SIZE --out F`: a square crop (trimmed to the ink) of a museum photo.
- Which photo shows which columns: SOURCES.txt in that folder. Homographies: mwhn_hom.json.
- Usage-page crops: `content/chinese/pict/<page>-hn.png`, `-hn-2.png`… (colour, no -wbg).
- `ctxcheck.py [-v] [FILES]`: checks the context pages (`content/yijing/context`, `HexNNLk+`): no hand-written `[[line]]` link first (the generator adds "← line"), the section headings and their order, empty or repeated sections, '-' bullets, Chinese strings of 5+ characters repeated across sections, and forbidden words (srcmat, research/, tools/…); prints the counts (`-v`: every problem).
- `../uses/check.py [C...]`: verifies the quotations of the "Usos antigos" sections of the character pages, written `PHRASE ([[Page]], CHAPTER)`: the phrase must be in that book and chapter of research/texts, contain C (or a character of `WRITTEN_AS`, written another way on purpose: 妄/望, 巳/已, 床/牀, 常/裳, 木/株…, or the section has a note line that explains it), and be of the period of its bullet. (Until 2026-12-12 these sections were written from research/uses/curated.md by research/uses/apply.py, both now in `old/`; the pages are the source.)
- `merge_shared.py`: a section-aware three-way merge for the shared files: `notes/review.md` by `## X` section (diff3 inside each section, so new lines stay under their own heading; an edit on one side replaces the old line), `research/chardata/forms.yaml` by key (an entry changed on both sides is merged field by field: zt, comp, the index lists); it also merges `.tsv` files by first column. Conflicts (both sides changed the same lines or field) are printed as `CONFLICT`: ours is kept (and, in markdown, theirs added after it). As a git merge driver (`.gitattributes` in the repository names the files; enable it once per clone, the worktrees share it):
  `git config merge.sections.name "section-aware merge"` and `git config merge.sections.driver "python3 research/tools/merge_shared.py %O %A %B %P"`.
  Without the driver: after a conflicted `git merge`, `python3 research/tools/merge_shared.py --file notes/review.md ...` rebuilds each file from the three versions git keeps in the index, then `git add` it. In both cases run the build afterwards (and `chardata.py` for the characters whose forms.yaml entry changed).
- `union_merge.py FILE...`: the older way (superseded by merge_shared.py): resolves conflict blocks by keeping both sides (ours, then the new lines of theirs); when one block spans several `## X` sections, theirs' new lines can land under the wrong heading, and an edited line is kept twice.
- `contra/` (2026-12-11, the contradictions pass; only candidates, read each one): `chk_ms.py` writes `srcmat/.tmp/contra/hex.json` (every source value of the line files, links removed) and lists the "Mawangdui / Xangai / Fuyang / Dunhuang / Xiping escreve X" sentences of the pages whose X is in no value of that source (run it first); `chk_jd.py` checks every 釋文 variant of `variants.tsv` against `research/texts/經典釋文` (not found under the lemma, or found without the person named: ATTR?); `chk_q.py` and `chk_q2.py` list the Chinese quotations that appear on two pages with one character of difference (whole phrases; 11-character windows outside the Zhouyi text).

* `cuhkslow.py LIST [--gap S] [--max N]`: fetches the CUHK Lexis html pages one at a time (no images), `--gap` seconds apart (default 30; 45 was used on 2026-12-11), and writes `srcmat/.tmp/chars/C.cuhk` (via `cuhk.py --text C`) for chardata.py. It waits an hour after a failure and stops after a second one. The site blocked us for two days after ~1,500 requests in three hours (2026-12-09): never fetch it in parallel, never fetch the images in bulk.
* `variantfont.py IANSUI.ttf content/assets/IansuiVariants-Regular.ttf`: the helper font for the variant pairs that LXGW draws alike (為/爲…), cut from Iansui; prints the css unicode-range to paste into main.css (two @font-face, weights 400 and 500). Needs FT_PATH.
* `fontcompare.py FONT_A FONT_B [OUT.png]`: coverage of two fonts on the CJK characters of our content, and the code points FONT_A draws with one glyph that FONT_B tells apart (為/爲…); OUT.png draws them in both. Needs FT_PATH (fontTools) and Pillow. Used 2026-12-12 to test Iansui (芫荽) against LXGW WenKai TC.
- `sitefonts.py DIST` / `sitepages.py DIST` (2026-12-12, site audit): on a site built with fonts into DIST (`cargo run -- --check --dist DIST`), the characters missing from the subset woff2 fonts or from the site font (needs `fc-query`); the pages that show only a title, broken links, missing images and dead hrefs. Glyphs shared by two code points in the site font: `fontTools` `getBestCmap()`, group code points by glyph name (see notes/conventions.md, "Characters the font lacks").

## Backup of our conversations (2026-12-20)
* `backup_conversas.sh [DEST]`: copies the Claude Code transcripts and memory of this project to /home/machina/backup-conversas (hourly, from 元's session), and runs `talk_extract.py`.
* `talk_extract.py [DEST]`: our conversation only (Cauê's words and 元's replies, no tool outputs, agent reports or automated prompts), one markdown file per day.
* The weekly copy to the encrypted USB drive is a script outside the repository, run by Cauê with sudo.

## senses.py
The senses in pencil: `where C` lists every place that already translates C (names, lines, readings, drafts); `set C PT EN --from "HexNNLk"` makes a sense the title of the character page (the drawing goes to `drawing_title`) and writes it in `research/senses.yaml` with its origin; `unset C` puts the drawing back; `check` compares the register with the titles and with the translations the senses come from.
