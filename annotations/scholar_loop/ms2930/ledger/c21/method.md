# Method

Checked: the transform of quantifiers into conjunctions and disjunctions on random formulas and on the examples; every clause and every step of the proof on pages 86–87 with a small clause solver, for all r < k ≤ 6; the theorem itself by full tables to k = 4 and by the solver to k = 7; the number statements on initial segments. Two traps were met. Comparing two identical formulas as wholes proves nothing, so premise and conclusion are compared apart. The supposition of 86 r14 is contradictory, so anything follows from it; each step is therefore computed from the few suppositions it uses, and these are tested free of contradiction.

Not checkable: soundness in the infinite domain, the presupposition about the number series, a name (L48–L50; these have no line in the output of `run_all.py`). Evidence only: L01, L07, L39, L41, L46.

Where the checker falls short: `tools/logic.py` lets & bind closer than ∨. The unbracketed rows of this manuscript (pages 10, 14, 84, 86) come out right only the other way round. `from_tex` therefore misreads such rows without warning. `checks/scan_mixed.py` lists places where both signs stand on one level.

The five repairs had all been seen by the first reader; the calculation makes them required. Two judgements of that reader are contradicted: the brackets missing at 84 r15 and 86 r09 are no slips, and the induction needs only its written hypothesis.

A next reader should compute the formula of page 85 against L17 when that page is released, and the rows of p. 15 under both ways of binding.

Folder: nothing missing. The last line of page 86 has no row of its own.
