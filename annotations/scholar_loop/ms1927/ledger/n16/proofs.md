# The proofs of pages 82-85, with their ledger lines

Notation: P(A) = ∀a(Aa → Aa'); least_A(a) = Aa ∧ ∀c(c<a → ¬Ac) (his German A a); K_A(a) = (∃b Ab → least_A(a)) ∧ (¬∃b Ab → a=0); κ_A = the a with K_A(a). "Supplied" marks steps that are not on these pages. "Proved" in the ledger means: the negation is refuted by finitely many ground instances (Herbrand), with induction applied as separate base and step.

## 1. a' = b' → a = b (82 r08-r11)
1. δ(a') = a stands for the third axiom (r08-r10; L03, L04).
2. Equality axiom with δ(a') = δ(c) for Ac: a'=b' → δ(a')=δ(b'); replace by a and b (supplied; L05).

Verdict: *complete with the change of L04* (the ordinal in r08); the instances are supplied.

**With the predicate Z (r16-r21).** The changed axioms are right for numbers among other things (L07, L08), and the weak premise of induction costs nothing (L09). But if the equality axiom has the premise Za ∧ Zb (r21), then a'=b' → a=b is no longer derivable even for numbers: δ(a') is not known to be a number (L10, four-element countermodel). Page 115, where this premise is struck and a=a gets the premise Za, repairs it; so would Za → Zδ(a) (L11). The page does not claim the lost formula expressly. Verdict: *fails* if it is expected; *complete* with page 115.

## 2. Recursion (82 r21-r25, 83 r00-r09)
1. The equations fix at most one function: induction on n (L12, L13). For a given numeral the value is computed (83 r00-r02; L14, L15).
2. The existence of the function as one formula (83 r03-r05) is checked on initial segments only (L16); r06 postpones it (L63).
3. δ0 = 0, δ(a') = a is an instance, with 0 and b(u,n) = n (r07-r09; L17).

Verdict: *complete as read* for 1 and 3; 2 is an announcement, not a proof.

## 3. The least number (83 r10-r18)
1. δ(a,b) and a<b by recursion (r10; L18, definition on page 116).
2. a ≠ b → a<b ∨ b<a (r16): inductions for δ(0,c)=0, δ(a',b')=δ(a,b), then on b (supplied from page 116; L19).
3. Ab → ∃a least_A(a) (r14): induction on a bound, page 97. Needed besides: c<b' → c≤b, and c≤b' → c≤b ∨ c=b' (supplied; L20).
4. least_A(a) ∧ least_A(b) → a=b from 2 (r17; L21).
5. ∃b Ab → ∃a least_A(a) from 3 (r18; L22).

Verdict: *complete as read* as a list of theorems; the proofs of 2 and 3 are on pages 116 and 97, and the calculation confirms them from the recursion equations, a' ≠ 0 and induction.

**Struck end (r20-r22).** Ab → Sol(least_A) is true (L23), but it does not license the description, since Sol fails for empty A (L24). *Fails*; struck by the writer.

## 4. κ is a choice function (84 r02-r20)
1. ∃a(∃b Ab → least_A(a)) (r04; L26).
2. ∃a K_A(a), by the two cases (r06, r07; L28). The struck draft r05 is provable too, but does not make a unique (L27).
3. K_A(a) ∧ K_A(b) → a=b (supplied; page 97), so Sol K_A (r10; L29, L31). With the least-number formula itself, which the text as read suggests, Sol is false for empty A (L30).
4. κ_A is introduced by rule 2)), K_A(κ_A) (r11-r14; L32).
5. ∃b Ab → least_A(κ_A) (r16; L33); Ab → A(κ_A) (r18; L34).
6. ∀a(Aa ↔ Ba) → K_A(κ_B) (r15; L35, L36), hence κ_A = κ_B (r17; L37).
7. So the axioms 3)) are dispensable for numbers (r19-r20; L38).

Verdict: *complete with the changes of L30, L31, L32, L35*; the uniqueness in step 3 is not written here.

## 5. The schema gives the axiom of induction (84 r21 - 85 r03)
1. It is enough to prove F(b) = P(A) → (A0 → Ab) (84 r23-r24; L40, L44).
2. F(0): propositional (85 r01; L41). 3. P(A) → (Ab → Ab') (r02-r03; L42). 4. F(b) → F(b') (r02; L43).
5. Schema: F(b); joining premises gives 82 r13 (supplied; L45). Soundness of the rule: L39.

Verdict: *complete with the change of L44*.

## 6. Induction from 1 (85 r04-r11)
1. Aa := K(a'); then A0 and Aa → Aa', so K(a') (r07-r08; L47).
2. a ≠ 0 → a = (δa)' by induction (r09; L48).
3. a ≠ 0 → (K((δa)') → Ka); premises exchanged (r10, r11; L49).
4. K(a') with δa for a gives a ≠ 0 → Ka (r06; last step supplied; L50, L46).

Verdict: *complete as read*.

## 7. The least-number principle in place of induction (85 r12-r15)
1. The principle was proved by induction (r12-r13; L51).
2. Conversely, with a ≠ 0 → a = (δa)' as an axiom (supplied: least e with ¬Ae; e ≠ 0; e = (δe)'; δe < e; so Aδe, so Ae). The formula is indispensable (L61, L53), but not sufficient alone: the last steps use a < a'. Add to the numbers one thing w above all, with w' = w and δw = w: least-number principle, comparability, the recursion equations, a' ≠ 0 and the predecessor formula hold, induction fails (L52). With a < a' the proof goes through (L53).

Verdict: *gap at step 2*: a < a' has to be available without induction. It is among the order axioms of page 8, to which the row probably refers; there the proof is complete. On page 116 the order facts are got by induction, which may not be used here. The first reader's remark that the predecessor formula is what excludes other well-orders is therefore only half of it.

## 8. The weaker assumption (85 r16-r22)
1. ¬Ab → ¬A0 ∨ ∃a(Aa ∧ ¬Aa') (r18; L54). 2. ¬A for A: Ab → A0 ∨ ∃a(¬Aa ∧ Aa') (r19; L55).
3. Provable from Ab → Aε, ε=b' → ¬Ab and the predecessor formula (r20-r22): take Aε; if ε=0, A0; otherwise ε=(δε)', so ¬A(δε) and A((δε)') (cases supplied; L56). All three conditions are needed (L57).
4. Back to induction by exchanging A and ¬A (supplied; L58).
5. Weaker than the least number, stronger than the choice axiom (r16, r22; L59).

Verdict: *complete as read*. This way needs no order at all, so the gap of section 7 does not arise.

**Against the lecture account.** `lecture/lecture.md`, section 7, says that induction is obtained from an ε "whose value is the least number" (page 085, S7-S11). The second property asks only that the predecessor of the chosen number lack A; for A = {0, 2} the value 2 is admitted (L59). The least-number ε belongs to page 98.
