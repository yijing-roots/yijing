# research

Our working material, kept in git because it may be published: nothing here is under someone else's copyright
(or, for the images, each folder's SOURCES.txt gives the licence). The copyrighted books, their OCR and page crops,
the web caches and the museum photos stay in `srcmat/` (git-ignored, local only). Neither folder is mentioned in
the site content: the pages cite the source pages in `content/sources`.

- `tools/`: our helper scripts (see `tools/README.md`). They read the books from `srcmat/` and write to `content/`.
- `index.yaml`: for every hexagram, its page in each source PDF (made by `tools/build_index.py`).
- `texts/`: classical texts downloaded from zh.wikisource (public domain; `tools/wsget.py`).
  The commentary editions (`wsget.py --notes`; the commentary in （ ） or 〈 〉,
  not in `periods.yaml`, so `ancientuses.py` skips them; `quotes/find.py` and `quotes/yiyue.py` skip them by name): `毛詩正義` (毛傳, 鄭箋, 孔穎達; whole),
  `周易正義` (王弼, 孔穎達; whole), `周易集解` (李鼎祚; whole, 17 卷, from 周易集解 (李鼎祚); the Wikisource text has conversion slips: 幹寶 = 干寶, 雲 = 云), `經典釋文` (卷第二 only, the 周易音義, 四部叢刊 ed.), and chapters only: `周禮注疏` (阮元 ed., 卷二, 卷六, 卷三十六),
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
  The other books were not downloaded again and may have the same losses.
- `oldcomm/`: our drafts of the "Comentários antigos" sections of the context pages (one file per hexagram, blocks `@HexNNLk`) and `apply.py`, which writes them into `content/yijing/contexto`; `tools/oldcomm.py NN` prints the 集解, 王弼/孔穎達 and 釋文 for each line, to write them.
- `variants/`: our reading of the variant lists of 王化平《周易卦爻辭校釋》 (`variants.tsv`, `dates.tsv`,
  `glossary.tsv`, `pages.tsv`, `doubts.txt`) and `insert.py`, which writes them into the hexagram files.
  The page crops of the book (`crops/`, `mont/`, `tags/`) stay in `srcmat/variants/`.
- `dunhuang/`: our readings of the Dunhuang manuscripts (`p*.tsv`) and `notes.py` (the `source_notes`).
- `fuyang/`: our reading of 韓自強's 釋文 (`hzq.txt`), notes, and the build/apply scripts for `fu`.
- `xiping/`: our transcriptions of the Xiping stones (from 馬衡's 集存, Luo, the Shanghai Museum photo) and `align.py`.
- `quotes/`: the search for quotations of the Yi in `texts/` (scripts and their tsv output).
- `charmanual/`: the hand-written templates of the character pages (`tools/charpage.py`), `forms.yaml`, `titles.tsv`.
- `symbols/`: `pages.py` (our summaries; writes `content/symbols`), `china.py`, `list.tsv`, and two search
  helpers (`kw.py`, `allan.py`) that read the plain texts of the books in `srcmat/symbols/`.
- `mawangdui/commentaries.tsv`: every passage of the Mawangdui silk commentaries (二三子問, 繫辭, 衷, 要, 繆和,
  昭力) that quotes a line or a judgment: commentary, column, hexagram/line, the passage as printed in Jicheng III, PDF page.
- `tsinghua/`: scripts and our texts (`data.py`) for the -tsi usage pages (and some Mawangdui photo-matching scripts).
- `images/`: public-domain or freely licensed images, each folder with its `SOURCES.txt`:
  - `dunhuang/`: BnF Pelliot chinois photos (Gallica IIIF; rightsstatements.org NoC-NC: no copyright,
    non-commercial reuse, attribution "Source gallica.bnf.fr / BnF").
  - `xiping-commons/`: Xiping stone rubbings and photos from Wikimedia Commons (public domain or CC BY-SA).
  - `luo-xiping/`: 羅振玉《漢熹平石經殘字集錄》, scans from ctext.org (public-domain book).
