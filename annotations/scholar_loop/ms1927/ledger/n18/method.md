# Method

**Checked.** All formulas of the four pages: propositional ones by truth tables, detachments and substitutions sign for sign, quantifier formulas in all domains up to 3-6 things, the divisor example for numbers up to 120, the expansion of quantifiers into finite conjunctions and disjunctions for up to three terms, the thread length on random proof trees. Lines S01-S06 of `run_all.py` are repairs tried by the program, not claims of the pages. `checks/make_ledger.py` writes `ledger.tsv` from the results.

**Not checked.** The informal steps (tree, removal of variables, reduction of functionals) and the rule on the order of the eps. Validity in small domains is evidence, no proof.

**Failures.** Four, none a misreading: the gap in the removal of quantifiers (L11, now with an explicit example), an index n for k (L15), the exception a=1 (L22), one letter used for two things (L25). The only formula nobody had read (page 92 r04.4) is plain in the ink. Open words (91 r18.13, 92 r19.1, 92 r20.8, 93 r19.5, 93 r21.14) are not touched by any calculation.

**Checker.** `logic.py` has no substitution for predicate variables and no terms; I wrote both (`pinst`, `ren_free`, `expand`). The toy proof of L11 is evaluated as Python functions; its inferences were not run through a proof checker.

**Next reader.** Compute induction and the quantifier rules under the replacement by (Ea)(Aa & Ba) (page 95) and with parameters (page 96). Write the whole procedure of pages 87-92 as a program on proof trees, to see for which proofs it ends with right formulas.

**Folder.** `asked/` is missing, as the task allows. Rows of the folder are not in reading order (91 r15-r17, 92 r23-r24, 94 r08-r10).
