# Method

Formulas are read by program from `text.md` (`checks/page.py`; quantifier and bar bind the next unit). `checks/kernel.py` is a small proof checker for his calculus, so "derived" is a proof in all domains; `logic.py` supplied the countermodels. `checks/selftest.py` tests the checker: theorems it made are searched for countermodels, and forbidden steps are tried. `checks/make_ledger.py` writes the ledger. All formalisations are first versions; none was corrected after a failure.

**Checked:** every formula and step. Nothing failed, so nothing went to the ink except the one formula without a token (p. 76 r06).

**How much a PASS says about the reading:** where a formula stands alone, the ledger note counts the one-sign changes that would be refuted (one or two things). In all 482 of 554 are, fewer for the implications of pp. 77-78. The surviving changes are readings the calculation cannot exclude (often weaker true formulas).

**Not checkable:** p. 77 r05 (struck, unread); Bildung or Bindung (p. 79 r16). Other choices of words, such as Ausführbarkeit or Überführbarkeit (r11), are not decided either. The rules of p. 79 were computed in the wording of `first/`, whose ink I did not look at again; "separate variables", "like signs" and the pairing in rule 5 are each needed for truth.

**Limits:** p. 79 r17 is a general theorem; the program tried 200 formulas, the induction is in `proofs.md`. German letters were treated as predicate letters with the arguments shown.

**Next:** apply the kernel to pp. 66-75, where these rules are proved, and to the list on p. 115.

**Folder:** `TASK.md` speaks of `asked/`; there is none (allowed for). `logic.py` cannot read his quantifiers from LaTeX and its quantifier scope runs far right; both had to be written anew. The brief does not name the pages; I took the four page folders, 76-79.
