# research/excavated

Transcriptions of excavated manuscripts, downloaded to look for quotations and echoes of the Zhouyi
(2026-12-10, for the "Nos manuscritos" notes on `content/tradition/Citações antigas do Zhouyi.pt-br.md`).

From zh.wikisource (downloaded with `research/tools/wsget.py BOOK research/excavated/BOOK`; Wikisource texts,
CC BY-SA / public domain; **the pages do not say which edition they transcribe**, so use them only to search, and
check the book before quoting):

* `郭店楚墓竹簡/`: a partial transcription in simplified characters. Its 緇衣 interleaves the slips (【简】) with the
  禮記 text (【记】): the 易曰 quotation there is only in the 【记】 part. Checked against the book 《郭店楚墓竹簡》 (1998).
* `清華大學藏戰國竹簡/`: 65 texts of the Tsinghua slips (金縢, 皇門, 祭公, 繫年, 保訓, 芮良夫毖…), mostly in
  normalised characters.
* `安徽大學藏戰國竹簡/`: only 仲尼曰 (vol. 2); the 申徒狄見周公 page failed.
* `戰國縱橫家書/`: the 27 chapters of the Mawangdui 戰國縱橫家書, with loan readings in （ ）.
* `馬王堆簡帛/`: the Mawangdui medical and sexual-cultivation texts (十問, 養生方…): not relevant, kept as downloaded.

Searched with `research/tools/zhouyi_ngrams.py . 4 research/excavated/*/*.txt` and for 易: the only Yi passages
are 郭店 語叢一 36-37 and 六德 24-25 (mentions of the 易 as a book), and the 禮記 part of the 緇衣.

Not here (copyrighted transcriptions, kept in `srcmat/excavated/`, git-ignored): the ctext.org transcription of the
定州 論語 (子路 and 述而 chapters, from 《定州漢墓竹簡論語》, 1997) and a 簡帛網 forum transcription of the 釋文 of the
安大簡 詩經 (《安徽大學藏戰國竹簡（一）》, 2019). Each file starts with its URL.
