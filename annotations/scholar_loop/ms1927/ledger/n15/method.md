# Method

**Checked.** The program reads the formulas from `text.md` itself (`checks/kernel.py`), so "as read" is literal. Three kinds of check:
- steps, by a small proof kernel with exactly the axioms and rules of pages 76/77;
- validity of formulas with one-place predicates and equality, decided for all domains by counting kinds of things. On 150 random formulas it agreed with `valid_upto`;
- formulas with A(a,b), β and the unconditioned ε, in domains up to 3 or 4. This is evidence only; the laws for A(a,b) also have derivations.

**Not checked.** Two remarks on page 81 (what ε and β are functions of; the demand that the term depend on the extent). Word decisions of the first reader touch no formula.

**Where the checker fell short.** `logic.py` has no terms with ε, no renaming and no quantifier rules, and `from_tex` stops at quantifiers; `kernel.py` supplies these. A calculation cannot decide 78 r24.1 (extent of a bar) or 80 r04.1 (the overwritten letter): all readings pass.

**Limits of the results.** Derivations marked "mine" show that a stated formula is provable, not how he proved it. The three variants behind 78 r20 are written out by me. The premisses from pages 76, 77 and 113 were taken from `whole.md`, not from the ink.

**Next reader.** Derive the variants of 78 r20 and the claim of 80 r02-r03 by the rules; both are only decided here. Compute with page 114, where the quantifiers are defined by ε: the present kernel can check those steps.

**Folder.** There is no `NOTE.md` and no `asked/`. Some rows stand on two lines of `text.md` (78 r02, 79 r21, 80 r03 and r08); a program must join them. `first/page079/argument.md` calls the struck formulas misplaced; all are valid (L39).
