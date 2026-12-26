**Checked.** Every formula claim on the four pages. One-place formulas (98) are decided for all domains by running through the sets of kinds. The two-place formulas (101) are run over all tables for 1 to 3 things, Ackermann's theorem over all 65536 matrices in one predicate for 4 things. The naming procedure (98–100) is checked by counts and random finite models: evidence, not proof.

**Not checked.** The derivability remark (100 r13–r15), which rests on an earlier page; 101 r17, where nothing is asserted.

**The checker.** `tools/logic.py` sufficed for small domains. For two binary predicates on three things, and for matrices as wholes, I wrote loops of my own. `&` binds before `v` there; his row break in 101 r10–r11 means the opposite (L36 shows the claim does not depend on it).

**Control lines.** L06, L09 and L20 check repairs; L31, L33 pass when the alternative reading is refuted; L10, L13, L26, L28 and L34–L36 are supporting computations. They are not separate assertions of the page.

**Next.** Ackermann's theorem with two predicates and 5 things by program; compute what 101 r17 was for, with page 102.

**In the folder.**
* No `first/`, `lecture/`, `asked/`.
* The formulas in 98 r09, 101 r09 and 101 r13 stand only in notes, not in the rows; I checked them in the ink and they should be entered. So should the verdict at the end of 101 r09 (identical with two things).
* 101 r10 lacks a closing bracket because the formula runs on into r11.
* A struck-out row at the foot of page 99, below r22, is not in `text.md`.
* 99 r21: the ink has "identisch", the argument needs "erfüllbar"; the text should stay, with an editor's note.
* `looks/` holds my enlargements and the script that wrote the ledger.
