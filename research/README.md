# research

Our working material, kept in git because it may be published: nothing here is under someone else's copyright
(or, for the images, each folder's SOURCES.txt gives the licence; `ids/` is the CJKVI IDS database, under the GPL). The copyrighted books, their OCR and page crops,
the web caches and the museum photos stay in `srcmat/` (git-ignored, local only). Neither folder is mentioned in
the site content: the pages cite the source pages in `content/sources`.

- `tools/`: our helper scripts (see `tools/README.md`). They read the books from `srcmat/` and write to `content/`.
- `index.yaml`: for every hexagram, its page in each source PDF (made by `tools/build_index.py`).
- `texts/`: classical texts downloaded from zh.wikisource (public domain; `tools/wsget.py`).
  `texts/金文`: the inscriptions of famous bronze vessels (毛公鼎, 大盂鼎, 史牆盤…), one file each, from Wikisource (2026-12-20; list and kind of text in its README.md; book `金文` in `periods.yaml`).
  The commentary editions (`wsget.py --notes`; the commentary in （ ） or 〈 〉,
  not in `periods.yaml`, so `ancientuses.py` skips them; `quotes/find.py` and `quotes/yiyue.py` skip them by name): `毛詩正義` (毛傳, 鄭箋, 孔穎達; whole),
  `周易正義` (王弼, 孔穎達; whole), `周易集解` (李鼎祚; whole, 17 卷, from 周易集解 (李鼎祚); machine-converted from simplified characters: its slips are corrected, see below; 于 is still written 於 and 遯 遁), `經典釋文` (卷第二 only, the 周易音義, 四部叢刊 ed.), and chapters only: `周禮注疏` (阮元 ed., 卷二, 卷六, 卷三十六),
  `春秋左傳正義` (卷03, 卷33), `禮記正義` (08-11, 檀弓上), `論語注疏` (阮元 ed., 卷十五), `儀禮注疏`
  (阮元 ed., 卷四, 士昏禮), `山海經` (大荒東經, without 郭璞's notes), `楚辭章句` (卷03 天問: the Wikisource
  page is incomplete).
  Fixes of 2026-12-10 (`wsget.py`): pages that include another page (`{{:PAGE}}`) are now inlined (左傳 襄公 25 and
  莊公 18 were empty; 尚書 厚父 too), and the templates that wrap words of the text (`{{專|…}}` names, `{{書|…}}`
  titles, `{{ProperNoun|…}}`, `{{另|…}}`, `{{僻字|…}}`) keep their text instead of being dropped (the 史記 and the
  尚書 had lost their proper names); the 漢書's book titles in `<…>` (`<易>曰`) are kept as 《…》 (they were dropped as
  html tags, so its 易曰 had become 曰); coloured or quoted passages (`{{blue|…}}`, `{{quote|…}}`…) are kept; and the
  commentary that leaked into the plain texts (nested `{{*|…}}` notes of the 史記 三家注 and the 漢書 顏師古) is gone.
  Downloaded again with these fixes: 春秋左氏傳 (except 全覽, the index), 國語, 尚書, 禮記, 詩經, 韓詩外傳, 史記, 漢書.
  Second pass, same day: every other book downloaded again (後漢書, 說苑, 新序, 淮南子, 管子, 墨子, 荀子, 孟子, 莊子,
  韓非子, 呂氏春秋, 列子, 晏子春秋, 周禮, 儀禮, 公羊傳, 穀梁傳, 論語, 爾雅, 說文解字, 法言, 鹽鐵論, 白虎通, 論衡,
  潛夫論, 春秋繁露 (維基文庫點校本), 孔子家語, 戰國策 (士禮居叢書本), 釋名 (維基文庫點校本)); the commentary editions
  were kept. Found and fixed: the 公羊傳 and 穀梁傳 had only the 春秋 entries, without the 傳 (Wikisource puts each 傳
  in `{{*|…}}`: now `wsget.py --star`); 呂氏春秋 卷一 and 卷二 were redirects (now followed: 孟春紀, 仲春紀); 爾雅
  is one page (now saved as it is); 潛夫論's links have a space (/ 卷一); 韓非子 08, 17, 20 were empty index pages
  (the chapters are complete; the 卷 pages 01-20, which repeat them, are not kept); `{{PUA|…}}` characters are kept;
  the 後漢書 had the notes of 李賢 and 劉昭 in its text (`{{*|…}}`, and `注[N]` paragraphs in 卷19-96: removed, with
  the [N] markers); the 論語 lost its audio-link boxes and the "六之二六" section numbers (they counted as text).
  Not kept: the 全覽 pages (the whole book again on one page) and the 潛夫論 附錄 (later biographies and prefaces).
  The 論語 page shows three conjectural readings as its text (`{{另|德|直}}` …, from modern papers): we put back the
  received 吾黨有直躬者, 以直報怨 and 詩、書、執禮. `wsget.py` now lists the `{{另}}` templates it meets.
  Corrected 2026-12-11 (`tools/textfix.py`, rules in `tools/textfix_rules.tsv`, rerun after a new download): the
  slips of the simplified-to-traditional conversion (雲 for 云 "to say", 幹 for 干/乾, 後 for 后, 鬥 for 斗, 兇 for 凶,
  誌 for 志, 鹹 for 咸, 余 for 餘, 系 for 係/繫, 屍 for 尸, 臘 for 腊, 禦 for 御…) and the 巳/已/己 confusions,
  judged by sense, only where the reading is clear. Every change is logged in `texts/CORRECTIONS.tsv` (file, line,
  was, now, reason). Left as they are: genuine textual variants, the 革 巳日 cases, the 說文 entry 巳 (巳，巳也…), the
  uncertain cases listed in notes/review.md, 爾雅 大陵詓阿 (for 曰), 經典釋文 辯則曰訟 (for 財), the simplified
  characters inside 後漢書 and 儀禮; 已/己 in the other 注疏 texts were fixed only where a pattern was clear.
  Fix of 2026-12-16 (`wsget.py`): the conversion markup `-{zh-hans:余; zh-hant:餘;}-` with a space before `zh-hant`
  had given the simplified form (found by the Wikisource upstream check, `texts/wikisource-upstream`). Of our books,
  24 pages have such markup (searched on Wikisource and read again, 2026-12-16): 25 places corrected with `textfix.py`
  (reason `wsget conv fix`): 史記 卷048 (庸, 閒, 弟, 餘 ×6), 詩經 關雎 (統, 貳, 靜, 隱, 宮, 內, 詠, 粵 ×3), 漢書 卷056 and
  毛詩正義 序 and 周易正義 01乾 (markup left raw), 孟子 公孫丑下 (a hidden title rule written as a line). Where the page's
  zh-hant is itself wrong (后夫人, 至于王道衰, 之迹, 王于興師, 始并, 史記 閒令 where the page has 彊), our text keeps the
  text's character, and a `keep` rule puts it back after a new download.
  Checks: `tools/textcheck.py` (short files, leftover markup); `tools/quotecheck.py` (the Chinese quotations of the
  content pages against these texts, output `quotes/quotecheck.tsv`).
- `texts/歸藏/`: the transmitted 歸藏 (Guicang), from zh.wikisource (2026-12-17, `wsget.py --notes 歸藏 research/texts/歸藏 --pages 輯校 啟筮篇`; not in `periods.yaml`): `輯校.txt` is the page 傳本《歸藏》輯校, the collections of 馬國翰 and 嚴可均 put together with their notes on the sources in （ ） (and a few notes of the Wikisource editor); `啟筮篇.txt` is a page with the quotations (no sources) and, at its end, a transcription of the Wangjiatai slips (simplified characters, numbered entries, by the Wikisource user 知北遊, after 王明欽).
- `guicang/`: `make.py` holds our table of the 歸藏 for each hexagram (Wangjiatai names and texts as printed in Shaughnessy, *Unearthing the Changes*, ch. 5, read on the page images; the 西溪易說 names; the quotations with their first source; the doubts) and writes `guicang.tsv` and, with `--write [--skip FILE]`, the section "No Guicang (歸藏)" / "In the Guicang (歸藏)" of the context pages `HexNN+`.
- `texts/道德經/`: the received 老子 (道德經), chapters 01-81, from the Wikisource page 道德經 (王弼本) (the 王弼 edition, without his notes; the page marks its quality as 75%: not checked against a printed edition). Written by `tools/laozi.py fetch` (2026-12-13), which also writes `excavated/老子帛書/`.
- `excavated/`: transcriptions of excavated manuscripts from zh.wikisource (郭店, 清華, 戰國縱橫家書…), to search for Zhouyi quotations; see its README.
- `oldcomm/`: `zh.py`, which checks and inserts the commentators' own words in the "Comentários antigos" sections of the context pages (`content/yijing/context`, the source since 2026-12-12; the old drafts and their `apply.py` are in `tools/old/oldcomm`); `tools/oldcomm.py NN` prints the 集解, 王弼/孔穎達 and 釋文 for each line, to write them.
- `variants/`: our reading of the variant lists of 王化平《周易卦爻辭校釋》 (`variants.tsv`, `dates.tsv`,
  `glossary.tsv`, `pages.tsv`, `doubts.txt`) and `insert.py`, which writes them into the hexagram files.
  The page crops of the book (`crops/`, `mont/`, `tags/`) stay in `srcmat/variants/`.
- `dunhuang/`: our readings of the Dunhuang manuscripts (`p*.tsv`) and `notes.py` (the `source_notes`).
- `fuyang/`: our reading of 韓自強's 釋文 (`hzq.txt`), notes, and the build/apply scripts for `fu`; `divinations.tsv`, the divination texts (卜辭) after each line, with the counts and topics at its top (data for us, not shown on the site).
- `xiping/`: our transcriptions of the Xiping stones (from 馬衡's 集存, Luo, the Shanghai Museum photo) and `align.py`.
- `quotes/`: the search for quotations of the Yi in `texts/` (scripts and their tsv output).
- `chardata/`: what the old-form blocks (@FORMS@) of the character pages show, for the generator: `forms.json` (written by `tools/chardata.py` from our caches of the sites) and `forms.yaml` (which forms each page shows). The templates of research/charmanual became the content pages on 2026-12-12 (charpage.py and the rest in `tools/old`).
- `symbols/`: `pages.py` (our summaries; writes `content/symbols`), `china.py`, `list.tsv`, and two search
  helpers (`kw.py`, `allan.py`) that read the plain texts of the books in `srcmat/symbols/`.
- `mawangdui/commentaries.tsv`: every passage of the Mawangdui silk commentaries (二三子問, 繫辭, 衷, 要, 繆和,
  昭力) that quotes or discusses a line, a judgment or a hexagram: commentary, column, hexagram/line, the passage as printed in
  Jicheng III, PDF page; coverage in `mawangdui/README.md`.
- `tsinghua/`: scripts and our texts (`data.py`) for the -tsi usage pages (and some Mawangdui photo-matching scripts).
- `ids/`: the CJKVI IDS database (`ids.txt`, unchanged; GPL v2 or later, as its source CHISE IDS: this folder alone; see its `README.md`). The generator reads it for the @COMPONENTS@ lines of the component pages; `tools/audit_content.py` too.
- `images/`: public-domain or freely licensed images, each folder with its `SOURCES.txt`:
  - `dunhuang/`: BnF Pelliot chinois photos (Gallica IIIF; rightsstatements.org NoC-NC: no copyright,
    non-commercial reuse, attribution "Source gallica.bnf.fr / BnF").
  - `xiping-commons/`: Xiping stone rubbings and photos from Wikimedia Commons (public domain or CC BY-SA).
  - `luo-xiping/`: 羅振玉《漢熹平石經殘字集錄》, scans from ctext.org (public-domain book).
