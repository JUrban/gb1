# Method

Exact arithmetic with fractions and numbers a + b√d; 338 sample reals (fractions, whole numbers, quadratic irrationals); L06 and L10-L13 use a part of them. Every formula of the three pages that asserts something was computed, and for the strict and non-strict signs also the neighbouring sign.

**Checkable:** the whole decimal and binary algorithm, the step from normal sets to sequences, the corollary to axiom 7, the role of 1 as first number. **Not checkable:** the possibility of the axiom system, its reduction to magnitudes, the remark on independence of the introduction.

The two FAILs are formalisations that were too narrow (L05, L26), kept as asked, with their corrections L04 and L24. No formula fails on the paper and no repair is shown in the ink.

**Limits:** a sample is not a proof; the general proofs are in `proofs.md`, done by hand. `tools/logic.py` was of no use here: there is no propositional or quantified formula on these pages. L08 counts the text as read, not the ink. I looked only at the ink of page 16 r01, r13, r14, r19, r24, r25.

**For the next reader:** the prime of M in r19 and r24 needs comparison with b and its prime on page 18, which is not in this folder.

**Folder:** no `asked/`, no `NOTE.md`. Page 15 r01-r11 has photographs but is missing from its `text.md` (it is an insertion for page 12, says the first reader); its formula and claims were not listed. In page 14 `text.md` r15 stands before r14.

Run: `python -I -B checks/run_all.py` (about 20 seconds); `checks/build_ledger.py` rewrites `ledger.tsv`.
