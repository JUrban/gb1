# Method

Computed: every formula by truth table; completeness of the five systems through derivations of Kalmár's lemmas; independence by finite tables found by search; the three-valued table; proper implication formulas by building and recomputing their derivations.

`tools/logic.py` has no way to check a derivation with substitution. `checks/prover.py` adds this: a derivation is a term of axiom names and detachments, and its most general result is recomputed. `checks/finder.py` searches for tables; `checks/ind.py` is the search that wrote `matrices.json`. `run_all.py` only verifies and needs a few seconds.

A truth table does not see everything: the misread fourth formula of group I (page 22) is an identity. It fails only against the claim of independence.

L53 and L54 are not checkable and have no line in `run_all.py`. Samples, not proofs: L32, L37, L48. The general steps of the completeness proofs are argued, not computed. L49–L52 test the repaired readings.

No first formalisation had to be corrected. The first run failed at L04 because my derivation was miscopied; the claim was not changed.

Not computed: whether I.1 and I.3 stay independent of all the rest when A→¬¬A replaces the second formula of V (searches up to four values were inconclusive); whether II–IV add nothing for implication in general; the unread second item at the foot of page 23.

The folder: no `first/`, `lecture/`, `asked/` or `sheet` files, so no `reading` lines. Rows marked M on pages 21 and 22 repeat single lines of bracketed T rows; on page 22 the M reading of r06 is right where T (r05) is wrong. The transcription of page 23 r16 lacks the opening bracket before the first letter.

One shell command of mine contained a bare `cat`, against the brief; it waited two minutes, moved to the background and was stopped.
