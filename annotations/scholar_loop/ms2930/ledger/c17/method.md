# Method

`checks/rules.py` states the starting formulas, chain inference, the two schemata, generalisation and the rule for binding on both sides as exact tests on formulas; every step was tested sign for sign, not only for validity. Validity over small domains is a cross-check or a refutation. Underivability is shown by a countermodel and rests on p. 84. `checks/table.py` holds the claims, `checks/claims.py` the functions.

One formalisation was corrected once: the schema test first forbade the new bound letter anywhere in the premise; p. 63 asks this of the letter a only (L12, L27-L29, L38, L39).

Fraktur letters were treated as predicates with the arguments shown. That is exact for the steps, since the rules are uniform; the condition of p. 69 r26 was tested apart by examples (L41).

Not checked: provability of all identical formulas (L52, p. 24); the cut row below p. 69 r26 (L70); the struck words in p. 71 r09; the induction on the structure of S beyond two layers of connectives.

Where the checker fell short: it has no rules for quantifiers, no substitution into predicates, and `valid_upto` is too slow for two three-place predicates on two things (done by hand in L49).

A next reader could compute the replacement theorem for S with quantifiers, including a replaced part that contains a bound variable.

The calculation asks for one addition: the premise in p. 69 r20, which the ink shows. Three failures are the writer's (L04, L54, L67). The readings `und` / `aus` in p. 71 r26 cannot be decided by calculation.

In the folder: nothing wrong. The brief says "transcribed rows are never changed", so the premise is entered as a doubt.
