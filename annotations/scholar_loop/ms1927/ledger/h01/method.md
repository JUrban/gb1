# Method

**Checked.** Page 11 completely: repeated addition for small numbers, and identities on a grid larger than their degree, which proves them. For the remark on induction I built two structures with non-standard numbers. For pages 12 and 13 exact arithmetic in Q(√2), with 9 values as magnitudes or reals. Combined sets of pairs were checked both literally and up to equal pairs, with explicit witnesses. These are samples, not proofs, except where a line says so.

**One-letter changes.** For most identities every letter was replaced by each other letter of the formula. None of these changes holds, so the arithmetic confirms these readings and not only allows them.

**Not checkable.** Punctuation, the open word r20.5 and the page reference on page 12. 6**) is an axiom: I tested what it says, not whether it is true.

**Checker.** `tools/logic.py` served for the propositional steps only. It has no arithmetic and no infinite domains; `checks/common.py` supplies them.

**FAIL lines.** L08, L32 and L35 are inexactnesses of the paper; their corrected formalisations are L09, L33 and L36. L59 refutes a candidate of the first reader. No FAIL led to a new reading. The two repairs were already proposed by the first reader and rest on counting brackets.

**Next.** Prove C and D for arbitrary normal sets in a proof assistant. Check page 14, properties 6) and 7), in the same way. Check whether page 50, in signs, gives closure under equal pairs.

**Folder.** `text.md` of page 12 prints the insertions without token numbers, so places there are given by page and row. `checks/make_ledger.py` writes `ledger.tsv` from the results of `run_all.py`.
