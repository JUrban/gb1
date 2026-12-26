# Method

**Checked.** The set theory was computed in three ways: in the hereditarily finite sets (16 sets of rank up to 3, 65536 of rank up to 4), over all relations on two or three things, and by `tools/logic.py` for formulas with ε, A and defined identity (domains up to 3). The rules of p. 114 were tested by meaning, over all truth functions with X running through 2 or 4 values; the derivations r13–r16 were tested sign for sign.

**Not checked.** The existence axioms III 2)–6) and 8) as such: with pairs of pairs, only infinite universes satisfy the system. Remarks on grammar, struck beginnings and single words are also not computable.

**How to read PASS.** In L14 and L15 the page says that something must be demanded, so PASS means that a countermodel was found. L01, L18, L20 and L32 check constructions the page only claims or that I supply; they do not show that he had these in mind.

**Limits of the checker.** `logic.py` has one sort and one kind of variable. Classes were represented by a predicate M for one fixed class; quantified formula variables and the rules needed my own code. I corrected no formalisation after a FAIL.

**Ink.** I opened only p. 114 r04 and r07 and p. 111 r11, r13 and r14. I had seen the first reader's proposals beforehand, so the two readings on p. 114 are not independent of them.

**For the next reader.** Compute whether separation follows from replacement (claimed by the first reader, p. 111 S7), and whether the list without 7) and 8) and without re-bracketing is really weaker. Look for a clause on second members on p. 109.

**Folder.** Nothing missing. `checks/mk.py` wrote `ledger.tsv`, `done.txt` and the changes file from the results. `run_all.py` takes about 35 seconds.
