# Method

Checked: the inferences with + and - by running through all sets of kinds of things (a decision for every domain, not a sample);
identities over integers; substitutions sign for sign; the derived rules by formal derivations from the axioms of p. 22, each
line re-checked. Not checked: word readings, remarks on notation, and the claim that relations cannot be expressed without naming
the subject. Many formulas in L35-L50 are supplied, since the pages only name the rules; those passes support the sense of the
text, not the reading of a formula.

Six typed "negation bars" on p. 51 are inference lines. The first reader said so in its notes but kept the typed bars.
All repairs were already visible to the first reader; the calculation adds that they are required. I had read its notes
before looking at the ink, so my look is not independent.

`tools/logic.py` breaks off with an error if one letter occurs with 0 and with 1 place (rows p. 53 r01, r03); I used a truth table
over the different prime formulas instead. `from_tex` turns `\frA` into the name `fA`.

`run_all.py` prints the 51 computed claims; L52-L57 are not checkable and stand only in the ledger. `checks/build.py`
rebuilds `ledger.tsv` from the results.

Next: look at p. 22 in the ink, I 4) and IV 3) (L34, L44); the page is not in this folder. Derive the negation of & and v
and the replacement of p. 54 r08 from the axioms, here checked only by truth table. Read the four unread formula rows of p. 55 for L51.

Folder: no `asked/`; otherwise nothing wrong.
