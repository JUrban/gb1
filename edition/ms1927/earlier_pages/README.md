# The 1927 notebook: the eighteen pages read while the chain was developed and tested

The writer's pages 1 to 16, 20 and 21 of Bernays's notebook of 1927 (`photos/PB-Vorl1927`).  The [main folder](../README.md)
has the other 92 pages.  **These are machine readings.  Nobody has checked them against the manuscript.**

These eighteen pages are the ones that have a working transcription.  Pages 1 to 10 were the development pages:
the readers' instructions and the second pass were written and tried out with them in view.  Pages 11 to 16, 20
and 21 were test pages: nothing was developed on them, and the transcribed blocks on them were used once, in
aggregate, to measure the chain.  Their readings lay in the run folders; on 26 December 2026 they were written
out as they stand ([`scripts/ms1927/earlier_pages.py`](../../../scripts/ms1927/earlier_pages.py)), so that the
whole notebook can be read in one place: [`text.md`](text.md) has the running text of the eighteen pages, and
[`../notebook.md`](../notebook.md) that of all 110 in the writer's order.

**They are kept apart from the 92 pages on purpose.**  They went through the same chain (recogniser A1c, which
has seen nothing of this notebook; layout, text and image readers and the editor and collator `claude-opus-5-6`)
but not in one frozen run: the second pass of pages 2 to 10 and of 14, 15 and 21 was made with the first form of
the collator's packet, that of 12, 13, 16 and 20 with the later form (v2), and pages 1, 5 and 11 got their second
pass only on 26 December (v2).  No second reading of the formulas and no third look at single letters was made on
any of them, so a formula here is one reader's typing and carries no doubt mark from a second.  The page files
have the collator's list and the running text, not the row-by-row listing with alternatives that the 92 pages
have.  They are not part of the comparison with the second worker's independent reading, whose roster is the 92.
Nothing of the transcription went into them: every reader worked from the photograph and the chain's own
reading, and the pages with held-back blocks were collated without anyone on this side looking at them.

## How far to trust them

Counted against the working transcription (words only; `reports/ms1927.md`):

| pages | words of the transcription | differ after the second pass | formulas symbol for symbol |
|---|---|---|---|
| development pages 2, 3, 4, 6, 7, 8, 9, 10 | 1,978 | 255 = 12.9 % | 120 of 129 |
| development page 1 | 229 | 27 = 11.8 % | none on the page |
| test pages 12 to 21 (six blocks) | 1,110 | 158 = 14.2 % | 80 of 93 |

A difference is not an error of the reading: the transcription is a working draft, and where a judge was shown
the outline alone with labelled outlines of both words (a sample of 100 differences on the held-back blocks of
this notebook), it chose this reading's word 76 times and the draft's 13 times, and 35 to 3 where it was sure.
That is one model's observed preference and not a measure of what is right; a person who reads the script can
settle it on thirty places (`reports/human_check/`).  The figures of the development pages are not a test: the
instructions were written with those pages in view.  The formulas of the test pages were 71 of 84 until page 11
was collated on 26 December; nine formulas of the transcription stand on its rows, and all nine came out symbol
for symbol.

## The pages

18 pages, 3575 words, 285 formulas typed, 2 formula marks left unread,
477 changes applied by the collators, 37 doubts listed and not applied.

| page | photograph | run | read as | second pass | words | formulas typed | formula marks left | changes applied | doubts listed |
|---|---|---|---|---|---|---|---|---|---|
| [1](p001.md) | IMG_1090.jpeg, single leaf | LAY | development page | v2, 26 Dec | 231 | 0 | 1 | 5 | 5 |
| [2](p002.md) | IMG_1091.jpeg, left | LAY | development page | first form | 218 | 0 | 0 | 4 | 4 |
| [3](p003.md) | IMG_1091.jpeg, right | LAY | development page | first form | 233 | 0 | 0 | 10 | 3 |
| [4](p004.md) | IMG_1092.jpeg, left | LAY | development page | first form | 169 | 0 | 0 | 16 | 2 |
| [5](p005.md) | IMG_1092.jpeg, right | LAY | development page | v2, 26 Dec | 269 | 6 | 0 | 11 | 1 |
| [6](p006.md) | IMG_1093.jpeg, left | LAY | development page | first form | 169 | 26 | 0 | 29 | 0 |
| [7](p007.md) | IMG_1093.jpeg, right | LAY | development page | first form | 224 | 47 | 0 | 59 | 1 |
| [8](p008.md) | IMG_1094.jpeg, left | LAY | development page | first form | 164 | 18 | 0 | 26 | 2 |
| [9](p009.md) | IMG_1094.jpeg, right | LAY | development page | first form | 296 | 23 | 0 | 28 | 1 |
| [10](p010.md) | IMG_1095.jpeg, left | LAY | development page | first form | 212 | 20 | 0 | 21 | 0 |
| [11](p011.md) | IMG_1095.jpeg, right | C10_TL2 | test page | v2, 26 Dec | 54 | 11 | 0 | 39 | 0 |
| [12](p012.md) | IMG_1096.jpeg, left | C10_TL2 | test page | v2 | 419 | 39 | 0 | 50 | 1 |
| [13](p013.md) | IMG_1096.jpeg, right | C10_TL2 | test page | v2 | 180 | 48 | 0 | 59 | 3 |
| [14](p014.md) | IMG_1097.jpeg, left | C10_TL2 | test page | first form | 102 | 9 | 0 | 32 | 4 |
| [15](p015.md) | IMG_1097.jpeg, right | C10_TL2 | test page | first form | 67 | 2 | 0 | 20 | 2 |
| [16](p016.md) | IMG_1098.jpeg, left | C10_TL2 | test page | v2 | 162 | 34 | 0 | 46 | 2 |
| [20](p020.md) | IMG_1100.jpeg, left | C10_TL2 | test page | v2 | 189 | 0 | 0 | 10 | 2 |
| [21](p021.md) | IMG_1100.jpeg, right | C10_TL2 | test page | first form | 217 | 2 | 1 | 12 | 4 |

Pipeline and cost of every step: [`PROVENANCE.json`](PROVENANCE.json).
