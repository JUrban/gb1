Checked: every formula of the four pages, the struck ones included, and all formula changes of the first reader. `tools/logic.py` has no function terms (a', δ(a), κ), so I wrote `checks/fol.py`: a parser, evaluation in a given structure, and a prover (Skolem form, ground instances, congruence closure). PASS with "proved" is a proof relative to that small prover; induction is applied as separate base and step. "No countermodel up to n" and windows of the numbers are evidence only, and the notes say which it is. False formulas were tried as controls and not proved.

Not checkable: the remark on the range of substitution, the later superfluity of the recursion schema, the sentence on several parameters. The formula with a function quantifier (83 r05) was computed on initial segments only.

The formalisation of 85 r13-r15 was corrected once (L52, L53): the order needs a < a'. L10 is a consequence I expected of the system with Z, not a sentence of the page.

Most repairs confirm the first reader; I looked at the ink knowing them. New from calculation: the hatted letter cannot be that of 83 r12 (empty predicate); Za & Zb in the equality axiom loses injectivity; the least-number principle needs a < a' besides the predecessor formula. The letter in 83 r01, and früher/vorher (82 r08.2, 85 r13.10), wurde, dies are not decided by calculation, so I give no lines for the words.

A next reader should compute pages 97, 98 and 116 in full (every lemma on δ(a,b)), and ask whether page 98 supplies a < a' without induction.

Folder: `done.txt` and `ledger.tsv` are written by `checks/make_ledger.py` (run it after `run_all.py`). No NOTE.md, no asked/. The page number of page 85 has no token; I used the key r00.0+. `tools/compare.py` prints a harmless deprecation warning.
