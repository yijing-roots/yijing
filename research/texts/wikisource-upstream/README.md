# Wikisource upstream check

What this is: the project downloaded classical texts from zh.wikisource (research/texts, `research/tools/wsget.py`) and
corrected 2,311 slips locally (`research/texts/CORRECTIONS.tsv`; most from a simplified-to-traditional machine
conversion: 雲 for 云 "to say", 兇 for 凶, 誌 for 志, 余 for 餘, 幹 for 干, 後 for 后, 鹹 for 咸, 系 for 繫/係…, and
巳/已/己 confusions judged by sense). This folder checks which of those slips are still on Wikisource today, so that
they can be fixed there, page by page, by a human, as a thank-you. Nothing was edited on Wikisource.

How it was checked (2026-12-16): for each local file, the Wikisource page it came from (the book page that
`wsget.py` read, e.g. `周易集解 (李鼎祚)/卷一`, `後漢書 (維基文庫點校本)/卷93`, `周禮注疏 (阮元校刻本)/卷二`; redirects
followed) was read with the MediaWiki API (`action=query&prop=revisions&rvprop=content|ids`), read-only, anonymous,
one request at a time, at least 2.5 s apart (4 s after a few HTTP 429 answers), batches of 10-25 titles, a generic
User-Agent. Pages that only transclude scans (`<pages index=…>`) were read through their `Page:` pages, and `{{:PAGE}}`
inclusions were read too. The wikitext was reduced to its Chinese characters (templates' names, links' targets, tags,
punctuation dropped; `-{…}-` conversion markup read as its zh-hant form), with a map back to the wikitext, and each
correction's `was` context was searched in it, by the surrounding text, not by line number. Characters that are
themselves corrected elsewhere were folded together, since a later row's context already carries an earlier fix.
When the whole context was not found (our text dropped the notes and the [N] markers), a window of 5-8 characters
around the changed character was used (`partial match` in the note). The status then comes from the character
actually on the page at that place:

- STILL_LIVE: the page still has the slip (`was`).
- ALREADY_FIXED: the page has the right form (`now`).
- CANNOT_LOCATE: the place was not found, or a deliberate variant (`{{另}}` etc.; none met).

Counts: STILL_LIVE 2310, ALREADY_FIXED 1, CANNOT_LOCATE 0
(2 were found only by hand, because the page has a note between the words; marked in the note). Of the live ones: 1870 conversion slips, 440 巳/已/己 by sense.

The one ALREADY_FIXED (史記 卷048 七百餘里) was never wrong on Wikisource: the page writes
`-{zh-hans:余; zh-hant:餘;}-`, and `wsget.py` did not strip the space before `zh-hant`, so it took the simplified form.
That was a bug of our tool, fixed on 2026-12-16 (the other slips it gave in research/texts are corrected: see
research/README.md, "Fix of 2026-12-16"). Some of the page markup is itself wrong: 史記 卷048 `-{zh-hans:间; zh-hant:彊;}-`
(閒令), 詩經 關雎 `zh-hant:後` for 后夫人, `zh-hant:於` for 至于 and (無衣, 秦風) 王于興師, `zh-hant:跡` for 迹, 無衣 (唐風)
`zh-hant:並` for 并 "to annex": worth a fix there too.

Live fixes by book: 周易集解 925, 後漢書 484, 周易正義 374, 毛詩正義 136, 潛夫論 62, 釋名 39, 新序 34, 孔子家語 28, 漢書 26, 論衡 24, 儀禮注疏 21, 淮南子 21, 鹽鐵論 18, 春秋左氏傳 17, 史記 15, 白虎通 14, 周禮注疏 12, 晏子春秋 11, 周禮 11, 儀禮 9, 說文解字 7, 論語注疏 5, 禮記 4, 經典釋文 3, 春秋公羊傳 3, 春秋穀梁傳 3, 列子 2, 孟子 1, 楚辭章句 1.

Live fixes by page (top 25):
- 後漢書 (維基文庫點校本)/卷93: 102
- 周易集解 (李鼎祚)/卷五: 96
- 後漢書 (維基文庫點校本)/卷87: 90
- 周易集解 (李鼎祚)/卷三: 84
- 周易集解 (李鼎祚)/卷六: 68
- 周易集解 (李鼎祚)/卷九: 63
- 周易集解 (李鼎祚)/卷十四: 62
- 周易集解 (李鼎祚)/卷十: 61
- 周易集解 (李鼎祚)/卷十六: 61
- 周易集解 (李鼎祚)/卷四: 59
- 周易集解 (李鼎祚)/卷二: 57
- 周易集解 (李鼎祚)/卷十二: 56
- 周易集解 (李鼎祚)/卷八: 55
- 周易集解 (李鼎祚)/卷一: 43
- 周易集解 (李鼎祚)/卷十五: 43
- 周易集解 (李鼎祚)/卷十七: 40
- 周易正義/03隨: 39
- 周易集解 (李鼎祚)/卷十一: 34
- 周易集解 (李鼎祚)/卷十三: 32
- 毛詩正義/序: 25
- 釋名 (維基文庫點校本)/卷三: 20
- 周易正義/01乾: 17
- 周易正義/04遯: 16
- 後漢書 (維基文庫點校本)/卷81: 16
- 毛詩正義/卷十四: 15

Cautions, in the notes of `status.tsv`:
- `scan-backed transcription` (41, 周禮注疏, 儀禮注疏, 論語注疏 of the 阮元 edition and the
  四部叢刊 經典釋文, almost all 巳/已/己): these pages are proofread against a scan; the print itself may have 巳 for 已.
  Look at the scan before any edit; probably most should be left as they are.
- `simplified characters` (80): some 後漢書 passages are still in simplified characters on
  Wikisource; changing one character there makes no sense, the whole passage needs converting. The detection is by a
  short list of simplified characters and misses some: 後漢書 卷87 (西羌傳, 86 rows of 十余 for 十餘) is largely
  unconverted (晋灭骊戎, 首虏), so the whole page wants a conversion rather than 90 single fixes.
- `inside a -{…}- conversion markup`: someone protected the wrong character from conversion (e.g. `-{雲}-`); fix inside.
- `snippet occurs N times`: the best of several places was taken; the `before` context in by-page.md shows which.
- The 後漢書 卷93 (律曆志) 大余/小余 (102 rows): the 點校本 writes 大餘/小餘; the page has 余
  throughout, so it is one consistent search-and-replace on that page, still to be confirmed against the printed 點校本.
- The 周易集解 (李鼎祚) pages (17 卷, 925 fixes) are a machine conversion from a simplified text: the clearest and
  most numerous fixes (幹寶 → 干寶, 兇 → 凶, 雲 → 云, 誌 → 志…).

Files: `status.tsv` (every correction: file, line, was, now, reason, page_title, revid, status, note); `by-page.md` (the
live ones grouped by page, the wikitext before → after, for a reviewed edit page by page). The revids are those read
on 2026-12-16: if a page has a newer revision when it is edited, check again.
