# Method

**Checked.** Pages 38–40: sentences as pairs (left members, right member), derivability by closure, independence by closure and by explicit models. Pages 40–41: truth tables; the five-valued table built from the rows alone, watching for gaps and conflicts; derivations as proof objects (`checks/hilbert.py`), abstraction by group I only, every step re-checked with `instance_of` and `mp`.

**Limits.** Infinite systems were computed for indices up to 12 and denominators up to 32; the general models are in `proofs.md`. L02 and L23 rest on arcs I counted by eye. L09 is a check of form, slight as a calculation. The open question of p. 40 (L41) cannot be checked. Struck-out formulas (p. 40 r15–r17, r22; p. 39 r13) are not claims.

**Order.** I looked at the page overviews before running the checks, so I had seen the six repairs before the program refuted the transcription. All six failures were still computed from the transcribed text.

**Checker.** `logic.py` has no derivations and no rules other than detachment; I added them. `matrix_taut` sufficed for the table.

**Next reader.** p. 42: the table without c, and the claim that V makes II 3) derivable (V 1) fails in the table, which fits). p. 22: the fourth formula of I, as transcribed, is only an instance of I 1; the machine row beside it is the composition formula that the derivations need. Look at that ink.

**Folder.** `first/`, `lecture/`, `asked/` are absent, so there are no lines of kind `reading`. The formula right of p. 38 r06 is only in a row note. The interpreter's rule on scripts was kept; row pictures I made for viewing were deleted again.

Run: `python -I -B checks/run_all.py`; `checks/write_ledger.py` writes the ledger. X1, X2 are side calculations, not claims.
