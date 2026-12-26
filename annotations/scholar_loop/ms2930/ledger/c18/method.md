# Method

`checks/calc.py` reads the formulas out of `text.md` by token, so each claim is the page as read. A formula row passes only if (a) it follows from the rows named by the rule named and (b) no countermodel exists. With one-place letters only, domains up to 2^k elements decide; with two-place letters I looked up to 2 elements and rely on the checked derivation.

To see whether the check can catch a misreading, `run_all.py ledger` changes each formula in one sign (quantifier, connective, bar): of 884 variants the steps accept 35, none of them with a countermodel up to 2 elements. Not varied: letters, arguments and brackets.

`tools/logic.py` was used for parsing plain formulas, tables and domains. It lacks a reader for quantified LaTeX, a checker for the schemata and a dual; these are in `calc.py`.

Three FAILs, one cause: r25 and r26 of p. 72 and r23 of p. 74 have no bracket after the first arrow. The ink shows none. The rows themselves pass when grouped to the right. One formalisation was corrected (L89, label (1a)).

Not checkable: the general remark of p. 72 r01. Not listed: definitions, headings, the exercise mark. Word readings (Besondere, dualisierbar) are not decided by calculation; L66 only shows that the second would be true.

Formula rows the first reader marked "keep" are covered by their claim line; only sensitive ones have a `reading` line.

For a next reader: the same step checker would serve pp. 66-71 and 76-79 (normal form).

Folder: nothing wrong. My own fault: one command contained a stray `cat` that waited for input for two minutes and was stopped; no file was affected.
