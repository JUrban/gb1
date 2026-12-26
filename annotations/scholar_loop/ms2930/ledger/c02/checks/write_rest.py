import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def w(n, t): open(os.path.join(R, n), "w", encoding="utf8").write(t)
def rows(n, rs): w(n, "".join("\t".join(r) + "\n" for r in rs))
rows("page006/changes.tsv", [
 ("r12.1", "doubt", r"$(A\,\&\,B)\lor C$", "97", "one opening bracket before A, one closing after B, then v and C; after C blank paper up to the next word", "L11"),
 ("r15.5", "doubt", r"$(A\,\&\,C) \lor (B \,\&\,C)$", "98", "opening bracket, A with its cross stroke, &, C with top loop, closing bracket, v, bracket, B, &, C, bracket: all signs separate and clear", "L15")])
rows("page007/changes.tsv", [
 ("r07.4", "doubt", r"$B\,\&\,C\,\&\,(A \lor D)$", "98", "B & C & then a tall opening bracket, A, v, D, closing bracket", "L30")])
rows("page008/changes.tsv", [
 ("r19.1", "doubt", "8", "96", "a closed figure 8 of two loops at the head of the row, as in the page number", "L53"),
 ("r19.2", "doubt", "felder", "85", "the outline of Feld with an additional hooked, heavier end, then a full stop", "L53")])
w("proofs.md", """# Proofs of pages 5-8

1 = wahr, 0 = falsch, ¬ for the bar. L-numbers: `ledger.tsv`. [R] = supplied by the reader, not on the page.

## 1. The arrow (p. 5 r22 - p. 6 r09)
**Definition.** → is a truth function such that A and A→B are both 1 only if B is 1.
1. Hence 1→0 = 0 (p. 5 r23-r24). L01, L02, L03. Eight functions meet the demand.
2. In the other cases the value is 1 (p. 5 r24, p. 6 r01). L02, L04. A stipulation, not a consequence of the demand.
3. Two implications with a false premise are true, whatever the conclusion (r07-r09). L05, L06, L07.

Verdict: *complete as read*.

## 2. Laws of & and ∨ (p. 6 r10-r19, p. 7 r00-r01, r05-r06)
1. Associative and commutative laws (r10-r11). L08, L09, L10.
2. **(A&B)∨C = (A∨C)&(B∨C)** (r12). L11, L12. Proof: C = 1 makes both sides 1 (r13, L13); C = 0 makes both sides A&B (r14, L14). The proof uses exactly the rules of step 4, which stand later. *Complete with the change of L11.*
3. **(A∨B)&C = (A&C)∨(B&C)** (r15). L15, L16. Stated without proof. [R] C = 1: both sides A∨B; C = 0: both 0. *Statement holds with the change of L15; no proof on the page* (a gap only in the text; it also follows from 2 by section 6).
4. A&1 = A, A&0 = 0, A∨0 = A, A∨1 = 1 (r16-r17). L17-L20. *As read.*
5. Two laws, hence a double analogy to +, · (r19). L21; the wording is L62.
6. A&A = A, A∨A = A (p. 7 r00-r01). L22, L23. (A∨B)&B = B, (A&B)∨B = B (r05-r06). L27, L28. *Stated, hold as read, not proved.* [R] (A∨B)&(0∨B) = (A&0)∨B = B.

## 3. Worked example (p. 7 r02-r07)
**(A&B&C)∨(B&C&D) = B&C&(A∨D).**
1. Multiply out by law 2: nine products, eight different after A∨A = A and commutation (r02-r04). L24, L25; division into rows L26.
2. The five underlined members are absorbed by B or C (r03-r06). L27, L29.
3. B, C and D∨A remain (r07). L30, L31. None of them can be spared (L29).

Verdict: *complete with the change of L30*.

## 4. Production of the normal forms (p. 7 r08-r18)
Aids: A&¬A = 0, A∨¬A = 1 (r09). L32, L33.
Steps: remove →, ~; move the negation to the letters; apply the laws for &, ∨ (r10-r12). L34 (evidence, not proof); wording L63.
[R] Why it ends: step 1 removes signs; step 2 shortens what stands under a bar; step 3 lifts one connective above the other. Not said on the page: A→B = ¬A∨B, double negation, and (only on p. 8) the laws for a bar over & and ∨.

**Example A~B.**
1. (A→B)&(B→A) (r14). L35.
2. (¬A∨B)&(¬B∨A), conjunctive form (r15). L36, L37.
3. (¬A&¬B)∨(B&¬B)∨(¬A&A)∨(B&A) (r16). L38.
4. Members 2 and 3 are 0 (r17). L39.
5. (A&B)∨(¬A&¬B): both 1 or both 0 (r18). L40, L41.

Verdict: example *complete as read*; for the procedure in general a *gap*: termination and the three unstated laws.

## 5. Every truth function has a disjunctive normal form (p. 8 r01-r20)
**Two variables.**
1. Four fields, one for each pair of values (r01-r02). L42.
2. Each of the four conjunctions is 1 in its own field (r04-r07), and only there, which the page does not say. L43-L47.
3. For a given function take the conjunctions of the fields where it is 1 (r10-r14). L49. In a given field the disjunction is 1 exactly if the conjunction of that field was taken. Hence the theorem (r08-r10). L48.
4. The always false function alone gets no member; it is also A&¬A (r03-r05). L50, L51.

Verdict: *complete as read*, the word "only" in step 2 being understood; the wording of r13 is L65.

**Three variables.** Eight conjunctions (r16-r18), L52; "8 Felder" (r19), L53, L54; theorem and name (r19-r20), L55, L56. *Complete with the change of L53.*

## 6. Negation and duality (p. 8 r21-r26)
1. ¬(A&B&C) = ¬(A&B)∨¬C = ¬A∨¬B∨¬C (r21-r23). L57. ¬(A∨B∨C) = ¬(A∨B)&¬C = ¬A&¬B&¬C (r24). L58. *Complete as read*, given the law for two members, which is used twice and not stated.
2. One law from the other (r25): only announced, *gap*. [R] Put ¬A, ¬B, ¬C in law 2 of section 2, negate both sides, move the bars in: law 3 comes out sign for sign, and conversely. L59. The laws of r23 and r24 stand in the same relation; that the distributive laws are meant rests on the word, not on the calculation (L64).
3. From the disjunctive to the conjunctive form (r26): only announced, *gap*. [R] Multiply out by law 2, or negate the disjunction of the conjunctions not taken. L60.

## The lecture account
`lecture/lecture.md`, section B, agrees with the calculation: the proof of section 5 is complete, including the empty disjunction. Its "apply the distributive laws" for step 3 is more than the transcribed row says, but right in substance (L34).
""")
w("method.md", """# Method

Every formula was fetched by the script from `text.md` by token number, so the reading itself was tested. All claims are propositional; full tables or full enumeration (16 and 256 functions) decide them. Only L34 (the procedure for normal forms) is a sample: 1500 random formulas, evidence and no proof. Steps were also compared sign for sign where possible (L36, L38, L57-L59), which tests more than equivalence.

Four claims fail as read, all on transcribed rows; all four are damage already noted by the first reader, and the ink shows the repair. Nothing new was found. The calculation did not choose alone in L15: eight fillings of the damaged formula pass, and the smallest repair is not the one in the ink.

Not checkable: readings of words. The word in page 8 r25 stays a matter of its shape: two pairs of laws on these pages fit the sentence (L59, L64).

One helper was corrected: the side remark of L59 on r23/r24 first compared badly formed sides and printed "False"; the verdict of the claim was not affected. The first reader's "keep" decisions on formulas are covered by the claims themselves, not listed twice, except where the calculation is sensitive. The struck drafts of page 6 (r02, r03, r06) were not examined.

Checker: `from_tex` returns None for `\\underline`, for lists with commas and for damaged formulas; the script removes underlining and splits lists. It cannot say where a formula is damaged.

A next reader could compute: termination of the three steps.

Folder: page 7 r03.1 holds two members that stand in the ink in r04, so they appear twice. The word "falsch" of r17 is split between r16.2 and r17.1.

`checks/make_ledger.py` and `checks/write_rest.py` write the ledger and the texts.
""")
w("done.txt", "claims listed 65, PASS 56, FAIL 4, not checkable 5, repairs shown in the ink 4\n")
