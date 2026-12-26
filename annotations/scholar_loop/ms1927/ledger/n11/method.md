# Method

**Checked.** The alternatives over 1 to 100, for all properties (101 cases); the arithmetic, with numerals as rows of strokes; the negation laws, classically up to 5 things; and the refusals ("cannot be inferred").

**The checker fell short** at the refusals: `tools/logic.py` is classical, and there every refused formula is valid. I wrote `checks/kripke.py`: Kripke models up to 3 worlds and 3 things, Heyting algebras of orders up to 4 points, and a translation for the stipulated negations. A countermodel there is a refutation in intuitionistic logic. That this logic stands for his finite standpoint is my assumption.

**Not checked.** The physics comparison, existence as allusion, the function example, the sense of denying a theorem, the label in page 063 r15.

**FAIL.** Two, both about double negation on page 065. L29: r15 against the stipulated negations; the wording is plain in the ink, so there is no repair. L30: a formula he struck himself. No repair is shown in the ink, so there are no `changes.tsv` files.

**Weak lines.** L01, L02 are nearly definitions; L07 is a tautology as formalised; L18 tests only brackets; L34 is a page count.

**Ink.** I looked at the formula rows and at page 065 r15, r19–r20, not at every row. The word decisions of the first reader were not reviewed.

**Next reader.** Compute the nested quantifiers of page 066 and the step from "not all" to "there is one not" on page 070 with the same models. Compare page 065 r15 with any later passage on double negation.

**Folder.** `lecture/lecture.md` marks r15 as probably left over; see `proofs.md`, 8. The gallery has no cuttings of "doppelten", "verneinung", "ausgeschlossenen". `tools/compare.py` prints a deprecation warning. No `NOTE.md`, no `asked/`.

`checks/run_all.py` prints the 32 computed lines; `checks/write_ledger.py` writes `ledger.tsv`.
