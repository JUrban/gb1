Checked: all arithmetic of pages 058-060, in plain Python with exact fractions, numerals as strings of 1s where the
page speaks of figures. Steps said to follow from associativity or commutativity were also run on words in two
letters, where commutativity fails, so that a true equation could not hide an empty step.

`tools/logic.py` was not used: the pages have no logical formulas.

All general statements are checked over finite ranges (given in each output line); L20, L23, L25, L30 and the proofs
have general reasons in `proofs.md`. The composed sums were run for k = 1, 2, the harmonic sum up to k = 3.

L15, L21, L33, L34 are not assertions of the page (repair search, bracketing, struck version, doubtful word); they are
counted among the claims. L42 repeats the failure of L13 and L14 as a reading, so the three FAIL lines are one place.
The formula lines of `first/` all say "keep"; with no second reading to compare, I computed near misreadings instead
and entered "allowed" where the standing one passes. The neighbours were chosen by me, not by the ink.

Not checkable: L54, L55 (theses about finite reasoning); they have no line in `run_all.py`.

No `pageNNN/changes.tsv`: the only failure is a slip that the ink plainly shows, and no repair is in the ink. The
unread word on page 059 after r27.19 and the doubtful r04.7, r06.5 touch no calculation.

In r22 of page 059 a small low sign stands between r and "<"; the reading omits it. Unidentified.

For a next reader: rows 10-27 in the photographs of page 058 belong to page 057 and are not in its text.md; their
laws (associativity, a(b+c), a(bc)) were used here but not listed as claims. No `NOTE.md` and no `asked/` in the folder.
