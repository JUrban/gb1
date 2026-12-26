# Method

**Checked.** Pages 7–10 have almost no formal logic, so `tools/logic.py` served only for small domains (orders, the ternary relation α+β=γ). For page 7 I wrote a search for chains of replacements (`checks/lib.py`): it proves base and step of every law from the recursion equations and the earlier laws, for all numbers. Magnitudes were tested in the positive rationals, the positive integers, the dyadic fractions and lexicographic pairs; inequalities by Fourier–Motzkin.

**Limits.** Tests in a model are samples, not proofs. Not computed: everything about 6b) (all extensions of an infinite system), that 6a) with 6b) gives 6), that 6b) divides into two axioms.

**Result.** One failure, L44 (page 8, r11). The ink plainly has the failing word; it has the same outline as "unendlich" on page 10, r02. No repair is in the ink, so there is no `changes.tsv`. One formalisation was corrected (L68, empty class of a cut). Kept formulas of the first reader have no second reading; I tested one-sign rivals instead: on page 7 none survives. "allowed" there means only that the reading passes. "None found" in L10 is a bounded search.

**A next reader should compute.** With page 12: whether 6\*), 6\*\*) and 6a) give 6). The rest of the open places are words (page 8 r01.13 and r23.2, page 9 r02.10); no calculation touches them, and I did not look at them again.

**The folder.** No `NOTE.md`, no `asked/`. `tools/logic.py` has no function signs, so arithmetic needs a prover of one's own. The rows of page 7 stand out of order in `text.md` (r28 before r25). The brief does not say what "required/allowed" means for a formula the first reader kept.

Run: `python -I -B checks/run_all.py` (`ledger` as argument rewrites `ledger.tsv`).
