# Formulas of the 1927 notebook that two readers typed alike: how many, and can the page pictures place them? (H110)

A count with no reader, made for the other worker's note `advice/adviser/128-long-formulas` (their reply
to H109).  `agreed_long.py BUILD` on a build of `scripts/ms1927/rebuild_edition.sh`; `sums.txt` is its
output on the edition as published on 29 Dec 2026.  Sums only: no text, no coordinate, no file name.

| the 92 pages of the edition's lists | pages in held-back blocks (31) | other pages (61) |
|---|---:|---:|
| formulas typed | 573 | 747 |
| typed alike by both readers | 443 | 428 |
| of them, four or more signs | **284** | **248** |
| … 4 to 6 signs / 7 or more | 85 / 199 | 68 / 180 |
| … first reader's certainty 80 or more | 266 | 244 |
| … the only formula typed on its row | 173 | 150 |
| … the only formula on its row and 7 or more signs | 142 | 122 |
| placed by the row's frame | 284 (none lost) | 248 (none lost) |
| stretch between the neighbouring typed words: under half the row / half or more / the whole row | 99 / 68 / 117 | 107 / 49 / 92 |
| rows that hold them | 248 | 221 |

* **Nothing is lost to the frames**: every one of the 532 stands on a row that the page picture places.
  A horizontal stretch exists for each (`third.stretch`: from the typed word before to the typed word
  after, where the recogniser's frames place those words; otherwise the row's edge).  It is narrower
  than half the row at 206 and the whole row at 209.
* **What the draft reaches is far less** (`keyed.py`, H109): on the held-back blocks it pairs with 48 agreed
  formulas of four or more signs, 26 on these pages and 22 on the eighteen earlier pages, which are another
  run whose rows I have not wired to frames.  37 of the 48 are the draft's formula and 11 are not.
* The geometry (rows and stretches) is in the pixel grid of the page pictures that `scripts/edge_audit.py`
  and `marks.wide_page` build from the photographs.  Coordinates, texts and the crosswalk to the draft stay
  on the host.
