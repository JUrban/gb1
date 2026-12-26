# Proofs of pages 9-12

Notation: ¬ for the bar, ∨, &, →; *identical* = true under every assignment. [rec] marks what the page does not write. There is no calculus on these pages; "proof" means calculation with truth values.

## 1. Test for "always true" (p. 9 r01-r02; L01)
Statement: there is a method for finding out whether an expression *always* has the value true.
The page only announces it. [rec] Bring the expression into conjunctive form; it is identical iff every member contains a letter together with its negation (otherwise make all terms of one member false).
**Complete with the change of L01** ("immer", in the ink); the method is a reconstruction.

## 2. Sufficient connectives (p. 9 r03-r13)
1. r04: &, ∨, ¬ suffice (L02); by the disjunctive form of p. 8.
2. r05-r07: A∨B = ¬(¬A&¬B); A&B = ¬(¬A∨¬B); A∨B = ¬A→B (L03, L04, L05).
3. r08: hence each of {∨,¬}, {&,¬}, {→,¬} suffices (L06). For the third, step 2 gives ∨, then &.
4. r10-r11 left: definitions A|B := ¬A∨¬B, A∘B := ¬A&¬B.
5. r10-r13 right: ¬A = A|A; A&B = (A|B)|(A|B); A∨B = (A|A)|(B|B); A→B = A|(B|B) (L07-L10). In the last three only the bracketing shown by the long stroke is right.
**Complete as read.** That the stroke alone suffices is not said, but follows from 1 and 5.

## 3. Distinguished forms and decision of equality (p. 9 r14-r17)
1. r14: (A∨¬A)&(B∨¬B)&(C∨¬C), multiplied out, is the disjunction of the eight fields (L11).
2. r15-r17: two expressions give the same function iff their distinguished forms, written with the same variables, have the same members (L12). [rec] A field is a member iff the function is true there; dually for the conjunctive form.
**Gap:** the text names the forms and the task, not the argument; step 2 fills it.

## 4. Exercise (p. 10 r02-r05; L13)
(A→B)&(B→C)&(C→A) = (B→A)&(C→B)&(A→C). Set as an exercise. [rec] Both are true exactly when A, B, C have equal values; or: both have the same six full members (L18).
**Statement true as read; the proof is left to the hearer.**

## 5. Three identical formulas (p. 10 r06-r09)
1. r06: A→B = ¬B→¬A (L14).
2. r07: A&B→A is identical (L15).
3. r08: contraposition of 2 gives ¬A→¬(A&B), De Morgan ¬A→¬A∨¬B (L16).
4. r09: ¬A, ¬B for A, B in 3, double negations removed: A→A∨B (L17).
**Complete with the formula of L17**, which the transcription leaves out.

## 6. Making the distinguished conjunctive form (p. 10 r10-r13)
Example (¬A∨B)&(¬B∨C)&(¬C∨A), the first formula of section 4 (L18).
1. r12: ¬A∨B = ¬A∨B∨(C&¬C), a false member being added with ∨ (L19, L20).
2. r13: = (¬A∨B∨C)&(¬A∨B∨¬C) by distribution (L20, L21).
3. [rec] The other two members likewise; six members in all (L18).
**Complete with the change of L20.** With (C∨¬C) joined by & step 1 remains true and step 2 is no distribution. Step 3 is left to the hearer.

## 7. Negation by the missing members (p. 10 r14 - p. 11 r04)
Statement: for a distinguished form, the form of the members that do not occur is the negation (L22). [rec] Under each assignment exactly one full conjunction is true; it belongs either to the given or to the missing members. So exactly one of the two disjunctions is true. Dually, exactly one full disjunction is false.
1. r16: ¬(A→B) is the negation of ¬A∨B (L23).
2. r17: so it is (A∨B)&(A∨¬B)&(¬A∨¬B) (L24).
3. r18: = A&(¬A∨¬B) (L25).
4. r19: = (A&¬A)∨(A&¬B) = A&¬B (L26).
5. p. 11 r02-r03: ¬A∨B = (¬A&B)∨(¬A&¬B)∨(A&B) (L27).
6. r04: the one missing member is A&¬B, in agreement with 4 (L28).
**Complete with the bracket of L24**; the reason for the general statement is a reconstruction.

## 8. Implication and dependence (p. 11 r08-r11; L29)
1. r08-r09: if S and T being true makes U true, then S&T→U has the value true: if S and T are true so is U, otherwise the implication is true by definition.
2. r10-r11: conversely, if the implication is true, U is true whenever S and T are. A real dependence is not needed (L36, informal).
**Complete as read.** U or A for the third letter makes no difference (L30-L32); nor does the comma or "und" between S and T (L33).

## 9. Inference and identical formula (p. 11 r12 - p. 12 r21)
Let 𝔄, 𝔅, …, 𝔎 be given relations of 𝔖₁,…,𝔖ₙ (L34; example L35).
Statement: 𝔖₁ follows whatever the sentences are iff 𝔄(A₁…Aₙ)&…&𝔎(A₁…Aₙ)→A₁ is identical.
1. r02-r06: if it follows, the implication with 𝔖₁,…,𝔖ₙ is true whichever sentences are taken (section 8; L37).
2. r06-r08: so the formula with variables is identical (L38, L37). Small gap: every distribution of values must be realised by sentences; [rec] take 0=0 or 0=1 for each letter.
3. r09-r12: conversely let the formula be identical. If 𝔖₁ false were compatible with the relations, there would be a combination of values
4. r13-r15: with 𝔖₁ = false, 𝔖₂ …, 𝔖ₙ = …, that makes 𝔄,…,𝔎 true (L39). Only the first value is prescribed (L40, L41).
5. r15-r16: this makes the formula false, against the assumption (L39). So 𝔖₁ is true.
6. r17-r20: [rec] the same with any relation as consequent: every principle of inference about whole sentences is represented by an identical formula (L42).
7. r21: and to every identical formula belongs a principle (L43): from antecedent to consequent, or, if it is no implication, one without premises.
**Complete with the changes of L34 and L40**, apart from the small gap in step 2, which one sentence fills. Generality: the program ran through 2 or 3 sentences only; the argument above holds for every n.

## Against the lecture account
Nothing computed contradicts `lecture/lecture.md`, section B. It leaves the letter of p. 11 r08-r11 open; the calculation cannot decide it.
