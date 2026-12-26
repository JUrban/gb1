# Method

Checked: 43 claims. One-place formulas were run through all sets of value distributions, and one-letter formulas with identity through all numbers up to three of each kind; both are proofs for every domain. The remark on ∃x∀y was run through all 65536 normal forms with one letter for 4 things; for two letters the countermodels were built.

Evidence only: L08, L14, L18, L19, L22-L24, L28 (samples or random models); the general reasons are in `proofs.md`. L30 skips part of the four-type cycles. Not checkable: the choice of the correlation (L09) and a reference to p. 97 (L26).

One failure, L21: the word identisch in 99 r21. The ink shows it plainly, so no change was entered. The three doubts in the changes files are formulas missing from the transcription; they were already on record in `first/`, and I had seen that reading before looking, so my look is no independent evidence.

L38 was formulated too strongly at first (it asked that a single B in 101 r11 fail). Corrected once, noted in the ledger: the calculation requires only that not both letters are B.

Checker: `tools/logic.py` was sufficient; for large domains and all normal forms `checks/claims.py` has its own loops (numpy).

Next reader: compute the remark for one letter and 5 things; look on p. 102 for the purpose of 101 r17; compare L28 with the test on p. 94.

Brief and folder: page 98 also belongs to the folder. `TASK.md` asks for changes files for repairs already recorded elsewhere without saying whether to repeat them; I repeated them. By mistake one of my shell commands waited for input until it was stopped; nothing was lost.

Run `python -I -B checks/run_all.py`; with the word `ledger` it rewrites `ledger.tsv`.
