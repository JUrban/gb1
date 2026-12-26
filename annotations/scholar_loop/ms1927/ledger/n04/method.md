# Method

The pages are almost wholly prose; there is no propositional formula, normal form or table. I turned the assertions about relations, numerals, arrangements and maps into finite checks: exhaustive over all relations on up to 4 things, all maps on up to 6, all orders of up to 7, all predicates on 12 numerals. These are evidence, not proofs.

One claim failed (L02), on the cancelled sheet of page 030. I looked at the ink: the failing letter is plainly there, and the struck first version explains the slip. No reading was changed, so there is no changes.tsv.


The most useful check was L22: each letter and figure of the exchange procedure was replaced by its rivals. All but two single changes break the procedure, so the calculation confirms the indices. The other two I checked in the photographs.

Limits. `tools/logic.py` has no functions and no counting, so most checks are plain Python; for a two-place predicate it is slow beyond 3 elements. L28-L30 and L32 test definitions and wording rather than claims in the strict sense. I did not re-read the struck words of page 030; L03-L12 rest on the machine reading.

A next reader should take L02 to page 029, the neighbouring draft, and see whether the two properties of r12 are named there. Page 029 is mostly unread in whole.md.

Folder. The text files give rows out of order and repeat row numbers (page 030 has two r18 and two r19), so places there are ambiguous. Rows 11-26 of page 032 and 1-3 of page 033 have no tokens and were not checked. The struck phrase with x_0 in r05 of page 030 is missing from text.md. `asked/` and `NOTE.md` do not exist.

`checks/make_ledger.py` writes ledger.tsv, with the verdicts taken from run_all.py.
