# Haihun 《易占》

The 《易占》 ("divination by the Yi") of the bamboo slips from the tomb of the marquis of 海昏 (Haihun; the tomb was closed in 59 BCE, Western Han): 65 slips, one per hexagram (歸妹 has two, 54-1 and 54-2), in the received order, each with the figure, the two trigrams (with their own names: 晨 = 震, 根 = 艮, 巛 = 坤, 建 = 乾, 說 = 兌, 麗 = 離, 臽 = 坎, 巽; 屯 = 純 for a doubled trigram), the hexagram name with a ditto mark, a gloss "X者，Y也", then 象 with directions and numbers, 干支 days, the number in 上經 / 下經, a season and an animal 吉, and the 凶 times.

Source: 李零〈海昏竹書《易占》初釋〉, chapter 13 of 朱鳳瀚 (ed.)《海昏簡牘初論》 (北京：北京大學出版社, 2021), pp.232-244. The full publication of the slips is not out yet. Li Ling prints photos of five slips only (圖一三·1-5: hexagrams 24, 36, 51, 57, 62).

`yizhan.tsv`, one row per slip (65), columns:

* `n`: the number as Li Ling prints it (54-1, 54-2); `hex`: the received hexagram number
* `figura`: `sim`, or `perdida` when Li Ling restores the figure
* `cabeca`: the slip from the trigrams to the gloss (before 象), in our transcription
* `nome`: the hexagram name as written (the character, not the reading; □ per lost character)
* `glosa`: the gloss, in our transcription
* `jing`: the 上經 / 下經 number as written
* `resto`: the rest of the slip (from 象), in our transcription
* `leituras_li_ling`: Li Ling's readings, `X→Y` (from his `X(Y)` and from his expansions of the ditto marks `(XX—Y。Y)`)
* `impresso_li_ling`: the entry exactly as printed (his punctuation, `[ ]`, `( )`, `〈 〉`, `{ }`), with the figure as a Unicode hexagram
* `an_li_ling`: his note (案), as printed
* `notas`: our notes (Portuguese): what is unclear on our page images, what the five photos show

Our transcription (the same rules as for `mw` / `sh`): no editorial punctuation; X of Li Ling's `X(Y)` is kept and Y goes to `leituras_li_ling`; his restorations `[X]` become □ (one character) or … (more); his `〈Y〉` (a correction) is dropped and noted; his `{X}` (a character he marks as superfluous) is kept, since it is on the slip; the ditto mark is ＝; characters not in Unicode are written as IDS (⿰彳有, ⿰亻晉, ⿰舟几). A `?` after a character (only in `impresso_li_ling`, `an_li_ling`, `resto`) means our page images do not show it clearly. Made from Li Ling's printed transcription (the doubtful characters checked again on larger screenshots, 2026-12-18; see `notas`); checked against the photos only for the five slips shown (see `notas`).

On the site: the source key `hh` (the name in `name.sources`, the 上經 / 下經 number in `source_notes`, the gloss in `source_tips`), and the page `content/sources/Haihun Yizhan`.
