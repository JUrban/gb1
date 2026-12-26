# Method

**Checked.** Every formula and step of pages 26 to 29. The derivations are checked sign for sign: each step is reduced to substitution, detachment and the formulas of group I (`checks/lib.py`), not merely tested as a tautology. Page 29 is computed on the values k/12 and, for the example, in exact fractions.

**How to read PASS on page 29.** L50 to L59 are computed with the 0 of r09 (L49). With r09 as transcribed, L52 and others fail; this is counted once, as L49. The same holds for the steps after the lost bracket (L02, L07), for L36 and for L43.

**Not in the ledger.** Page 27 r21 and the first words of page 28 r05, r21 and r22 name topics or are read too doubtfully to compute.

**Not entered as a doubt.** Page 29 r18: the ink plainly shows III 3, (A→C)→((B→C)→(AvB→C)), not the transcribed formula. Both always have the value 0 (L54), so no calculation requires the change, and NOTE.md asks for both. The transcription should be corrected there.

**Limits of the checker.** It knows no derivations, only single steps; `lib.py` adds the chain rule, exchange and prefixing. `from_tex` was not used; formulas were typed by hand.

**Next reader.** Page 22: the fourth formula of group I is damaged in the transcription. Page 27 r10 is a direct instance of (B→C)→((A→B)→(A→C)), which the machine row there has. IV 3 on page 22 ends in A ~ C; page 29 needs A ~ B. Compare the claim of a single dependency with `proofs.md`, last section.

**Folder.** `first/`, `lecture/` and `asked/` are missing, so column 11 is empty throughout. TASK.md mentions `sheet` images; there are none.

Run `python -I -B checks/run_all.py` for the results; `checks/write_ledger.py` rebuilds `ledger.tsv`.
