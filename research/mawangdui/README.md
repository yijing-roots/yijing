# Mawangdui silk commentaries

`commentaries.tsv`: every passage of the six Mawangdui silk commentaries (二三子問, 繫辭, 衷, 要, 繆和, 昭力)
that quotes or discusses a line, a judgement or a hexagram. Columns: commentary, silk column, hexagram/line
(`;` when one passage names several), the passage as printed in [[Jicheng III]] (with the editors' readings in
( ), corrections in 〈 〉, restorations in 【 】, scribal omissions in 〖 〗), PDF page of [[Jicheng III]].
Read on the page images (the OCR is unusable): `research/tools/jcmain.py`.

## Coverage (2026-12-17)

198 rows: 衷 95, 二三子問 37, 繫辭 28, 繆和 25, 昭力 7, 要 6. They point to 135 context pages (`HexNN+`,
`HexNNLk+`, `HexNN_ALL+`); 130 of them have a section "Nos comentários de Mawangdui" / "In the Mawangdui
commentaries" with one bullet per passage.

Checked against [[Jicheng III]] (PDF pp.43-155) on 2026-12-17:
* 衷 cols 3上-10上: the list that gives each hexagram a short phrase (乾 得之陽, 无妄 有罪而死，无功而賞…) was
  one row; now one row per hexagram and column (48 rows; the first names follow the received order, 乾 to 否).
  Col. 12上 (中孚, its words lost) added to the 11下-12下 row.
* 繫辭 cols 32下-37上: the inventions (蓋取諸…), one row per hexagram (13 rows; the silk has 大有 where the
  received 繫辭下 has 夬, and 以族〈挨〉旅客 for 以待暴客; the whole passage is on PDF p.78; study: research/readings/繫辭 inventions.md), and the 自天右之 of col. 34上-34下 (Hex14L6).
* Read again with no new passage: 繫辭 cols 43下-47 (end), 衷 cols 9-21 and 40-51 (end), 要 cols 1-24
  (the 子貢 conversation quotes no line). 繫辭 cols 1-12 and 17-25 and the 二三子問, 繆和, 昭力 were checked
  only against the continuity of the rows and the received 繫辭 (no line is quoted there in the received text).
  The numbered fragments of the 二三子問 (p.61) are not indexed.

Pages updated on 2026-12-17 (pt-br and en): Hex01, 02, 05, 06, 08, 09, 10, 11, 12, 14, 15, 16, 17, 19, 20,
21, 23, 24, 25, 26, 29, 30, 32, 34, 35, 37, 38, 41, 42, 43, 44, 46, 48, 52, 54, 58, 59, 62 (the hexagram pages),
Hex01L1, Hex01L6, Hex02L5, Hex14L6. Not updated (pages in open PRs at the time): Hex03 (衷 3上), Hex07 (衷 3上,
10上), Hex28 (衷 8上; 繫辭 36下), Hex61 (衷 12上), Hex63 (衷 9下), Hex64 (衷 7下).
