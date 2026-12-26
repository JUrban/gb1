# Method

Every formula of pages 59–62 of which something is asserted was put into `checks/run_all.py`: tautologies, substitutions, renamings and detachments exactly, validity over domains of 1 to 3 elements. A rule is checked as "premise true for all values of its free variables, then conclusion true"; `tools/logic.py` has neither this nor substitution for individual variables nor renaming with a collision test, so these are written in `run_all.py`.

**Order of work on the unread formulas.** The note asks for the candidates before the ink. I opened the page overviews first, for orientation, and the four formulas are legible there. The candidates were therefore computed by someone who already knew the ink: their number is a computed fact given the family I chose, but the choice of the family (stated in L06, L07, L09, L41) is not independent evidence.

One candidate: r03.1 and r08.1 of page 60. Two: page 62 r15.9. Four: page 60 r05.2, where the calculation does not choose.

One check was corrected once (L06: a programming fault). `checks/make_ledger.py` writes `ledger.tsv`; `checks/zoom.py` made the two enlargements beside it.

Not checked: the words of the machine-read rows; the remark at the foot of page 59.

For a next reader: L29 and L30 could be decided outright on 8 elements; a formal derivation of page 61 r20 and r21 in his calculus is missing; page 60 r17.1 looks like *a*, not *c* (both pass, so it is only in the ledger).

The folder has no `first/`, `lecture/`, `asked/`; those steps fell away. Nothing else wrong.
