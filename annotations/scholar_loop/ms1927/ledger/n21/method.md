# Method

Formulas were taken from `text.md` by token and checked as they stand. Truth tables settle the axioms and the steps of pages 111 and 112. The statements about systems of axioms (completeness, one formula dispensable, two alternative pairs, need of the replacement rule) were settled by derivations and by small tables. `checks/hilbert.py` makes theorems only by substitution and detachment; `checks/deriv.py` holds the derivations. `checks/search.py` found the independence tables. `checks/make_ledger.py` writes `ledger.tsv`. Arithmetic is in exact fractions.

Two claims fail, both by slips on the paper: the second pair b, b' on page 108, and the outer bracket on page 112. No formula was found misread. The three lines in `page112/changes.tsv` are the first reader's words. The calculation agrees with them but does not strictly require them; I looked at the ink again beside the gallery.

Formalisation: L30 and L31 give the two groupings of r19.1, since the row does not fix one. L02 and L03 likewise. No formalisation was changed after a failure.

Not checkable: categoricity, Skolem's theorem, remarks on method. L01 and L04 are finite evidence only. In L22 the induction from the lemmas to completeness is by hand.

The checker has no derivations and cannot show unprovability except by tables given to it; both were added here.

A next reader could check the whole of page 60 (general k), and whether the axioms for & and v on page 76, added to the arrow formulas, are complete for the positive formulas.

Folder: `text.md` lacks the last word of the marginal note on page 112 and the sign between the negation pairs; the framed insertion of page 110 (r14-r18) is missing in its text without a mark. The brief has "asked/", which is not here. `compare.py` prints a deprecation warning.
