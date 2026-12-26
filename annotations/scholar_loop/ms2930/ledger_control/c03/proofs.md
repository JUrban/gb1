# Proofs of pages 9 to 12

Bars are written ¬; X/Y is Sheffer's stroke. "L.." are lines of `ledger.tsv`.

## 1. Which connectives can be spared (page 9, r03–r08)

Statement: every truth function is expressible by ∨,¬ alone, by &,¬ alone, and by →,¬ alone.

1. &, ∨, ¬ suffice (r04; L01). The reason is the canonical normal form of page 8.
2. A∨B = ¬(¬A & ¬B), so ∨ can be spared (r05; L02).
3. A&B = ¬(¬A ∨ ¬B), so & can be spared (r06; L03).
4. A∨B = ¬A→B, so → can take the place of ∨ (r07; L04).
5. Hence the three pairs (r08; L05). For →,¬: spare & by step 3, then ∨ by step 4.

Verdict: **complete as read**.

## 2. Sheffer's stroke (page 9, r09–r13)

Definitions (left column): A/B := ¬A ∨ ¬B; A∘B := ¬A & ¬B.
Statement: the stroke alone suffices.

1. ¬A = A/A (r10; L06).
2. A&B = (A/B)/(A/B) (r11; L07).
3. A∨B = (A/A)/(B/B) (r12; L08).
4. A→B = A/(B/B) (r13; L09).

With ∘ in place of the stroke steps 2 to 4 fail: the right column belongs to the stroke only.
Verdict: **complete as read**. The conclusion that the stroke suffices is not written out; it follows from 1 and 2 with section 1.

## 3. Canonical normal forms as a test of agreement (page 9, r14–r17)

1. (A∨¬A)&(B∨¬B)&(C∨¬C), multiplied out, gives the eight full conjunctions of page 8 (r14; L10).
2. Every expression has a canonical disjunctive and a canonical conjunctive form (r15, r16).
3. Two expressions represent the same truth function exactly if these forms agree (r16–r17; L11).

Verdict: **complete with the change of L10** (step 1 fails with two bars in the last bracket). Step 3 is stated without proof on the page.

## 4. Exercise: the cycle (page 10, r02–r05)

Statement: (A→B)&(B→C)&(C→A) and (B→A)&(C→B)&(A→C) are the same truth function (L12).
The page gives no proof, only the task. Both are true exactly when A, B, C have one value.
Verdict: the claim is **correct as read**; the proof is left to the hearer.

## 5. Contraposition and its use (page 10, r06–r09)

1. A→B = ¬B→¬A (r06; L13).
2. A&B→A is identical (r07; L14).
3. By 1 and section 1, step 3: ¬A→¬A∨¬B is identical (r08; L15).
4. With ¬A, ¬B put for A, B, and double negation removed: A→A∨B is identical (r09; L16).

Verdict: **complete as read**; the formula of step 4 stands in the ink and in the note to r09, not in the transcription.

## 6. Making the canonical conjunctive form (page 10, r10–r13)

Example: (¬A∨B)&(¬B∨C)&(¬C∨A), which is the cycle of section 4 (r11; L17).

1. ¬A∨B = ¬A∨B∨(C&¬C), since C&¬C is always false (r12; L18, L19).
2. By the distributive law this is (¬A∨B∨C)&(¬A∨B∨¬C) (r13; L19, L20).
3. The other two members are treated alike; six members result (L21; not carried out on the page).

Verdict: **complete with the change of L19**. As transcribed, step 1 is true but step 2 does not come from it by the distributive law.

## 7. The negation from the complementary members (page 10, r14–r19; page 11, r02–r04)

Statement: the members missing from a canonical form make up the canonical form of the negation (r14–r15; L22, all functions of up to four letters).

Conjunctive example:
1. ¬(A→B) is the negation of ¬A∨B (r16; L23).
2. The missing members give (A∨B)&(A∨¬B)&(¬A∨¬B) (r17; L24).
3. The first two combine to A: A&(¬A∨¬B) (r18; L25).
4. Multiplied out: (A&¬A)∨(A&¬B) (r19; L26).
5. The first member is always false: A&¬B (r19; L27).

Disjunctive example:
6. ¬A∨B = (¬A&B)∨(¬A&¬B)∨(A&B) (p. 11 r02–r03; L28).
7. The one missing member is A&¬B (r04; L29), in agreement with step 5.

Verdict: **complete as read**; the general statement is given without proof.

## 8. What this means for inference (page 11, r06–r20; page 12)

1. If 𝔄 holds when 𝔖, 𝔗 hold, then 𝔖&𝔗→𝔄 has the value true (p. 11 r08–r09; L30).
2. Conversely, if it is true, then 𝔄 is true whenever 𝔖, 𝔗 are (r10–r11; L31); a real dependence is not needed (r11; L32).
3. Given relations 𝔄(𝔖₁…𝔖ₙ), 𝔅(…), …, 𝔎(…) (r14–r16): does 𝔖₁ follow by logic alone (r18–p. 12 r02)?
4. If so, 𝔄(𝔖₁…)&…&𝔎(𝔖₁…)→𝔖₁ is true whatever sentences are taken, so 𝔄(A₁…)&…&𝔎(A₁…)→A₁ is identical (p. 12 r03–r08; L33).
5. Conversely let it be identical. If 𝔖₁ false were compatible with the relations, there would be values with 𝔖₁ false that make all of 𝔄, …, 𝔎 true (r10–r15). The formula would be false for them, against the assumption (r15–r16; L34).
6. So every principle of inference on whole sentences is represented by an identical formula, and conversely (r18–r21; L35, L36, L37).

Verdict: **complete as read** for steps 1 to 5. Step 4 uses silently that for every row of values there are sentences with those values. Step 6 is a **gap in form only**: "principle of inference" is not defined, so only its truth-functional part was computed.
