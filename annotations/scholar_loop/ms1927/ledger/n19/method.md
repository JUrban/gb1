# Method

**Checked.** Every formula and step of the four pages: propositional steps by truth table; steps with quantifiers over all structures
of up to 2–4 elements; claims on least numbers over all sets of numbers below 7, with every value of ε that the axioms allow.
Replacements of formulas with ε were tested by equivalence, under Sol, to the statement about the thing described. That test found
the short form (L06) and the missing bracket (L45).

**Not checkable.** The script of one letter (L35, L36); `run_all.py` prints "not checkable" for them. The inductions were
checked on initial segments only.

**Formalisation.** L45 is kept as written, L46 has the bracket supplied. L15 only counts brackets. Some PASS lines say that
a countermodel *exists* (L02, L24, L25, L97): their notes say so. L12 is a control for a rejected reading, not a claim of the page.

**The checker** has no function signs. A parameter was fixed (D(a,u) as a one-place predicate), or plain Python was used.
Rows r26–r28 of page 96 were checked on 2 elements only.

**New.** The page's claim that induction is dispensable has a gap (L89, L90): a small model with one extra element.
It does not satisfy the general recursion schema (L91).

**Next reader.** Decide whether the three axioms with the general recursion schema and a≠0→a=(δa)' prove induction.
Look at page 96 r27.6 in a better photograph: the calculation requires v.

**Folder.** Nothing wrong found. `ledger.tsv` is written by `checks/run_all.py ledger`; without the argument the script only prints.
The typed text still has the readings from before the first reader's changes.
