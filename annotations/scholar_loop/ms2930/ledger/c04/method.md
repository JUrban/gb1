# Method

Formulas were read by program from `text.md`; `checks/run_all.py` runs in under a second. All but four listed claims were decided. Most checks are complete: truth tables, all 256 functions of three arguments, derivations rebuilt step by step, tables for independence. Evidence only: L01, L02 (series) and L09, L10 (grid triangles; the general reason is stated in the note).

**Not checkable:** two transcribed words that make no claim (L53, L54), one punctuation mark, one problem.

**Where the checker fell short.** It binds & before ∨; he binds ∨ closer (14 r05, 15 r08), so I wrote a second parser. It has no stroke of incompatibility and does not search bracketings, and cannot join a formula over two rows.

**How strong the evidence is.** Nicod's row: 1 of 20 bracketings passes, strong. Long formula: 40 of 112 single-letter changes also pass; weak for letters, good for the bars. A missing bracket can be put in several places; the ink chose.

**Same eye.** The repairs repeat those of `first/`; the calculation is new evidence for r14.1, r19.7+, r11.2+, r10.1 and r13.1 of their pages. For "Reziproken" and "letzten" it shows only that the word gives a true statement. No new misreading was found.

**Next.** Derive Frege's 1, 2 and the formula of 16 r11 from Łukasiewicz's three, and both from the long formula and from Nicod's; derive the associative law from the four formulas of 16 r18–r21.

**In the folder.** `lecture/lecture.md` says that the inference by cases fails with the two transcribed cases; it does not (L11). `ledger.tsv` and the `changes.tsv` files are written by `mk.py`, which compares every verdict with the program's.
