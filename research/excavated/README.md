# research/excavated

Transcriptions of excavated manuscripts, downloaded to look for quotations and echoes of the Zhouyi
(2026-12-10, for the "Nos manuscritos" notes on `content/tradition/Early quotations.pt-br.md`).

From zh.wikisource (downloaded with `research/tools/wsget.py BOOK research/excavated/BOOK`; Wikisource texts,
CC BY-SA / public domain; **the pages do not say which edition they transcribe**, so use them only to search, and
check the book before quoting):

* `郭店楚墓竹簡/`: a partial transcription in simplified characters. Its 緇衣 interleaves the slips (【简】) with the
  禮記 text (【记】): the 易曰 quotation there is only in the 【记】 part. Checked against the book 《郭店楚墓竹簡》 (1998).
* `清華大學藏戰國竹簡/`: 65 texts of the Tsinghua slips (金縢, 皇門, 祭公, 繫年, 保訓, 芮良夫毖…), mostly in
  normalised characters.
* `安徽大學藏戰國竹簡/`: only 仲尼曰 (vol. 2); the 申徒狄見周公 page failed.
* `戰國縱橫家書/`: the 27 chapters of the Mawangdui 戰國縱橫家書, with loan readings in （ ）.
* `老子帛書/`: the two Mawangdui silk copies of the 老子 (`甲本.txt`, `乙本.txt`), as the Wikisource pages 老子 (帛書甲本) / (帛書乙本) transcribe them (their note: the text after 老子 (帛書本), the line numbers after 《長沙馬王堆漢墓簡帛集成》), in the silk's chapter order (德經 first), `## N` = chapter N of the received text; □ a lost character, ﹦ the ditto mark, ∠ the silk's mark. Read from the rendered pages (the text is transcluded from the scans) by `research/tools/laozi.py fetch` (2026-12-13). `rows.tsv` (2026-12-14): for each copy and chapter, in the silk's order, the first and last column, as the pages number them (甲本 1, 2…; 乙本 1上, 1下…: the upper and lower half); the chapter pages of content/daodejing show them in their notes. Not checked against the book or the plates. The Guodian 老子 is not on Wikisource (no page 老子 (郭店楚簡本), 2026-12-13).
* `馬王堆簡帛/`: the Mawangdui medical and sexual-cultivation texts (十問, 養生方…): not relevant, kept as downloaded.

Searched with `research/tools/zhouyi_ngrams.py . 4 research/excavated/*/*.txt` and for 易: the only Yi passages
are 郭店 語叢一 36-37 and 六德 24-25 (mentions of the 易 as a book), and the 禮記 part of the 緇衣.

Not here (copyrighted transcriptions, kept in `srcmat/excavated/`, git-ignored): the ctext.org transcription of the
定州 論語 (子路 and 述而 chapters, from 《定州漢墓竹簡論語》, 1997) and a 簡帛網 forum transcription of the 釋文 of the
安大簡 詩經 (《安徽大學藏戰國竹簡（一）》, 2019). Each file starts with its URL.
