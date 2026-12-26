**Checked.** The axioms were written with one relation "m follows n" and evaluated in all relations up to 3 elements and all functions up to 5; the models of page 6 one by one; recursion by counting all solutions; the laws of calculation by a small equational prover (`checks/numbers_.py`), which gives real induction proofs.

**One FAIL (L21).** Row 12 of page 6 derives recursion from induction and 3) alone; a cycle of two numbers refutes this. Axiom 2) is needed too. The ink has only 3). It is an unnamed premise, not a misreading, so there is no `changes.tsv`: no page has a repair.

**Not checked.** The infinite case directly (L53; proof in `proofs.md`) and the remark on geometry (L52). The open words of page 4 (r23.9-10) and page 5 (r07.12) are no formulas.

**How much the reading lines are worth.** The first reader changed no formula on these pages; he only kept them. L34-L51 set each kept formula against rivals I chose. "Required" means that these rivals fail, no more. L01-L03 only confirm the numbering as read.

**The checker.** `logic.py` has no function signs, no induction and no equations; hence my own code. My first drafts of the prover (matching too narrow), of the side examples in L13 and L26, and of L40 (it repeated L21 by leaving out 2)) were wrong and were corrected; no formula as read was altered.

**Next reader.** Carry the need for 2) to page 8 (series from 0) and pages 82-83, where 2) and 3) return as formulas and recursion becomes a schema. The order proofs of page 7 suit the same prover.

**Folder.** `asked/` and `NOTE.md` are absent. `text.md` does not contain the first reader's two added words (page 5 r13, page 6 r23).
`checks/make_ledger.py` writes `ledger.tsv` from the program's verdicts.
