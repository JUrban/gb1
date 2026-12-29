# What two typings of a formula differ in, named more finely (H112, 29 Dec 2026)

A count with no reader.  `kinds.py LISTS…` on the page lists of a build (for the 1927 notebook the folders
`v79` and `v20` of `scripts/ms1927/rebuild_edition.sh`; for the untranscribed rows of 1929/30 the chain's two
list folders); `sums.txt` is its output on the lists as they stand after H111.  Sums only.

`formulas.differ_in` calls a difference "ends" whenever one sign sequence is a run inside the other.  That
covers a line under the whole formula (`\underline{…}` typed by one reader), a single bracket or brace at an
end, and more formula at an end.  This count separates them, and it counts, among formulas that the
comparison takes as read alike, those whose two typings have another number of commas inside brackets
(`formulas.fnorm` drops commas, so `f(a,b)` and `f(ab)` are the same signs to it).

| formulas typed differently, before the later stages | 1927 | gap rows of 1929/30 |
|---|---:|---:|
| all | 146 | 91 |
| a line under the whole formula, or under a part | 1 | 7 |
| brackets or a brace at an end, nothing else | 4 | 4 |
| more formula at an end: 1 sign / 2 or 3 / 4 or more | 4 / 2 / 11 | 3 / 3 / 4 |
| otherwise different | 124 | 70 |

Read alike, with another number of commas inside round or square brackets: none in the 1927 notebook, one in
the gap rows (page 55 row 5, found by the other worker by eye, `advice/adviser/130-occurrences/page55.md`).
The page's notes on the second reading now list such a place with both typings
(`collate.commas_differ`; nothing printed changes).
