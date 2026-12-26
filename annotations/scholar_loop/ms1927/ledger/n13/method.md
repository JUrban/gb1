# Method

Pages 70-73 are almost wholly prose: a handful of formulas of which something is asserted, all on page 70. I read text, first reader and photographs, wrote each claim as a function in `checks/run_all.py`, and generated `ledger.tsv` with `checks/write_ledger.py`, which takes the verdicts from the run.

**Checked:** the two displayed formulas and the step between them (small domains, and every condition on 18 domain-relation pairs), the refused transition classically and in Kripke models, each bar on the page, the number axioms on 1 to 4 things, the counts and cross-references.

**Not checked:** the general statements on finite proof, formalisability and enumerability; the Kant comparison makes no computable claim.

**Limits.** `tools/logic.py` has no second-order quantifiers; (Ind)(R) were read as first-order quantifiers over arbitrary objects, enough for a duality. It has no intuitionistic check; I wrote one for a single three-point frame. Intuitionistic logic only stands in for the finite standpoint. L19 and L20 use a calculus I chose, not one of the lecture. One formalisation (L12) was corrected once; the script says how.

**Weight.** Most lines are light: the formulas are elementary, and the only FAIL is a surplus bracket the first reader had already removed. I knew that proposal before computing.

**Next reader:** repeat L20 with the calculus of pages 86-87. The unread verb at page 70 r06.2 is no formula claim; calculation cannot help.

**In the folder:** the own page numbers 71 and 72 are visible on pages 72 and 73 but have no token. The brief names pages only through the folders. There is no `asked/` and no `NOTE.md`.
