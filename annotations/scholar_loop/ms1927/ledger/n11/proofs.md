# Proofs of pages 062–065

Signs: ∀, ∃, ¬ modern. "Refused" means: a Kripke model refutes the formula, so it has no intuitionistic proof. That is our stand-in for the finite standpoint; the page itself argues in words.

## 1. Quantifiers over 1, …, 100 (page 062, r02–r11)
Statement: ∀x E(x) ∨ ∃x ¬E(x), and ∃x E(x) ∨ ∀x ¬E(x), for x in 1, …, 100.
1. ∀x E(x) is E(1) & … & E(100): r05–r06, L01.
2. ∃x E(x) is E(1) ∨ … ∨ E(100): r07–r08, L02.
3. The two alternatives: r09–r11, L03, L04. Go through the numbers in order: either a number without E turns up, or all have it; likewise with E.
4. So both standpoints agree over a finite totality: r02–r03, L05.

Verdict: complete as read, with one tacit premise: each E(n) is decided. Without it the alternative is refused even over a fixed finite domain (L35).

## 2. Struck list of permitted inferences (page 062, r16–r20)
1. ∃x E → ¬¬∃x E (L06). 2. ¬∃x E → ¬∃x E (L07, empty as formalised). 3. ∀x E → ¬∃x ¬E (L08).

Verdict: complete as read (struck). None needs excluded middle.

## 3. Findings and hypothetical judgements (page 063, r01–r12)
1. 2 < 3: r03, L09. 2. a < 2a for every numeral: r05–r06, L10. Proof: 2a is a followed by a, and a has at least one stroke, so a is a proper beginning of 2a. 3. A finding is decided, so its negation is clear: r07, L11. 4. Struck: a < b → a < b+1: r10, L12.

Verdict: complete as read (numerals begin with 1).

## 4. The negation laws (page 063, r13–r18)
Statement: ¬∀x P ↔ ∃x ¬P and ¬∃x P ↔ ∀x ¬P.
1. ¬∀x P → ∃x ¬P: r16, L13, from the first alternative of 1. 2. ¬∃x P → ∀x ¬P: r18, L14. 3. Converses: r16.2–4, L15. The placing of the bars is confirmed by L16.

Verdict: complete as read for a finite domain and decided P. Only step 1 uses this; steps 2 and 3 hold everywhere: from ¬∃x P and P(a) follows ∃x P, a contradiction; the converses are as short.

## 5. No counterexample from the denial of a general judgement (page 063 r20 – page 064 r01)
1. The denial says only that a theorem cannot be set up: L22, not checkable. 2. ∃x ¬P may not be inferred: L17.

Model: now one thing, with P; later possibly a second, without P. ∀x P is excluded now, but there is no counterexample yet.

Verdict: complete as read; step 1 is informal.

## 6. The stipulated opposite of ∀x P (page 064, r09–r12)
1. Let the opposite be ∃x ¬P: L20; it implies ¬∀x P, not conversely (L17). 2. The two exclude each other, but neither need hold: L21, same model.

Verdict: complete as read. The page gives no reason for step 2; the model supplies it.

## 7. The stipulated opposite of ∃x P (page 065, r05–r09)
1. Let the opposite be ∀x ¬P: L24; here it is equivalent to ¬∃x P. 2. The two exclude each other, but neither need hold: L25. Model: now one thing without P, later possibly one with P.

Verdict: complete as read.

## 8. Excluded middle and double negation (page 065, r10–r17)
1. ¬∀x P ∨ ∀x P cannot be inferred: r10–r11, L26. 2. ¬∃x P ∨ ∃x P cannot be inferred: r13–r14, L27. 3. "That means double negation no longer holds": r15.
   * As general laws the two stand and fall together: L28, and the struck r19–r20 says so (L33). Proof: ¬¬(A ∨ ¬A) always holds, so double negation gives A ∨ ¬A; and A ∨ ¬A with ¬¬A gives A, since a contradiction implies anything.
   * For the negations just stipulated it is false: ¬¬∀x P becomes ∃x ¬P negated, ∀x ¬¬P, that is ∀x P for decided P; likewise for ∃: L29.
4. Brouwer: excluded middle is not inferable, yet no instance is refutable: r16–r17, L32.

Verdict: steps 1, 2 and 4 complete as read. Step 3 fails if it speaks of the stipulated negations and holds if it speaks of the laws in general. The ink does have "doppelten verneinung".

The struck formulas in r11 and r14 are ¬¬∀x P → ∀x P and ¬¬∃x P → ∃x P. With ordinary negation and decided P, only the second is refused (L31); the first holds (L30): from ¬¬∀x P follows ∀x ¬¬P, hence ∀x P. The disjunctions that replaced them are both refused. This would be a good reason for the replacement; the page gives none.

## Against earlier accounts
* `first/page065` calls r15 a conflict and `lecture/lecture.md` calls it a probable leftover. L28 shows that it can also stand as a remark about the laws; the calculation does not decide which was meant.
* `first/page065` (closing remark) says that under both stipulations double negation is trivially valid for decided P: confirmed by L29.
* Nothing else in the lecture account is contradicted.
