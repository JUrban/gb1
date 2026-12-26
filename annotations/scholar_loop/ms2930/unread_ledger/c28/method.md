# Method

`tools/logic.py` cannot bind formula variables, which is what these pages are about. I wrote `checks/so.py`: quantifiers over things, truth values and predicates in finite domains, schematic German letters as arbitrary properties of these, exact substitution, and comparison up to bound letters. In it a quantifier takes only the next unit, and "or" binds closer than "and". `checks/make_ledger.py` wrote the ledger and the changes files; PASS and FAIL come from `run_all.py`.

Exact: all substitution, binding and detachment steps, and r20 of page 118. All other PASS lines are evidence from domains of at most 2 to 4 things. L10 for predicate variables was run over one thing only.

Not checkable: two remarks about the calculus as a whole, and a lemma that is named but not stated.

Unread formulas: I fixed the candidates and the conditions on them before I opened the rows of page 118. For three the calculation left one formula (for two of these up to the names of letters), for r02.5 two. The ink showed one of the passing candidates each time. The candidate pools were small and chosen by me, so the counts say little beyond that.

Two script errors were corrected after a first run: bracketing in L39, and in L58–L59 the schematic letter was bound too and the two sorts of variables were not kept apart.

Seen in the ink but not entered, since no claim fails: page 118 r08 writes the consequent with y (text: x); the last letter of r17.1 looks like b (text: e).

A next reader could write out formal derivations for page 116 r17 and page 117 r17–r18, which the page only announces.

The folder has no `first/`, `lecture/` or `asked/`; the words of the M rows were not checked.
