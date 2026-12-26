# Proofs of pages 074–077

Notation: ¬ for his bar, ∀a, ∃a for (a), (Ea), ⊢ for "provable". "Supplied" marks what is not on the page.
The formulas for the arrow and for negation are those of page 112 (ms 76), outside this folder's pages:
(K) A→(B→A); (W) (A→(A→B))→(A→B); (C) (A→(B→C))→(B→(A→C)); (B) (B→C)→((A→B)→(A→C));
(V) A→(¬A→B) with (Cl) (¬A→A)→A; or (R) (A→B)→((A→¬B)→¬A) with ¬¬A→A.

## 1. Chain formula with parameters (074 r01–r04)
(R(a,b)→S(a,c)) ∧ (S(a,c)→T(a,b,c)) → (R(a,b)→T(a,b,c)).
1. Instance of ((A→B)∧(B→C))→(A→C), a tautology (r03–r04; L01).
2. Hence true for all values of a, b, c (r01; L02).
3. Detaching the premisses gives the inference (r07–r09; L03, steps supplied; L51 informal).
*Complete as read.*

## 2. Truth values, replaceability, normal forms (075)
1. Tables (r06–r11; L04–L06).
2. Replacement laws (r19–r21, r15–r16; L07–L14).
3. Each combination has a conjunctive normal form (r22–r23; L15). Supplied: remove ⇄ and →, drive the bar inwards, cancel double bars, distribute ∨ over ∧; induction on the formula.
4. Validity is read off: every member has a letter with and without bar (r24; L16). Satisfiability from the disjunctive form (r25; L17). Criteria supplied. Reason: a member without such a letter is made false (dually true) by one assignment.
*Statements complete as read; the proof is not on the page.* Step 3 needs ¬¬A = A, which is not among the laws listed, and L50 shows that it does not follow from them. It holds by the table of r08.

## 3. Any statement from two opposed ones (076 r00–r01)
From A, ¬A and (V): detach twice (L18). *Complete as read* (with the formula of page 112).

## 4. Six formulas for ∧ and ∨ (076 r01–r04)
All tautologies (L19–L24). *Complete as read.*

## 5. Two exercises (076 r05–r08); proofs supplied
**A→¬¬A** (L25). With (R): from A get ¬A→A by (K); ¬A→¬A by (K), (W); (R) with ¬A for A gives ¬¬A. With (V), (Cl): first ¬¬B→B, by (V) and (Cl); so ¬¬¬A→¬A; from A, (V) gives ¬A→¬¬A; together ¬¬¬A→¬¬A; (Cl) gives ¬¬A.
**(A→B)→(¬B→¬A)** (L26). With (R): from ¬B get A→¬B by (K); (R) gives ¬A. With (V), (Cl): from ¬¬A get A, so B, and with ¬B anything, so ¬A; (Cl) gives ¬A.
The hypotheses are removed with (K), (W), (C), (B) only; the program checks the finished detachment proofs.
**By normal form** (L27, L28): each member has a letter with and without bar.
*Complete (set as exercises, nothing missing in the statements).*

## 6. Replaceability and the two arrows (076 r07–r09)
𝔄, 𝔅 always agree in value iff 𝔄→𝔅 and 𝔅→𝔄 are both valid (L29; reason: L06). *Complete as read.*

## 7. From 𝔘→𝔙 and 𝔘→𝔚 to 𝔘→𝔙∧𝔚 (076 r10–r11)
Supplied: chain 𝔘→𝔙 with 𝔙→(𝔚→𝔙∧𝔚) (r04.1), apply (C), chain with 𝔘→𝔚, contract by (W) (L30). *Complete as read.*

## 8. Axioms and rules for the quantifiers (076 r19 – 077 r07)
1. ∀a Aa→Ab (r19; L31); Ab→∃a Aa (r27; L34).
2. Renaming (r22; L32): derivable, by axiom and rule.
3. ⊢𝔄→𝔅(a) gives ⊢𝔄→∀a 𝔅(a) (r23–r26; L33); ⊢𝔅(a)→𝔄 gives ⊢∃a 𝔅(a)→𝔄 (r28, 077 r00–r04; L35); a not free in 𝔄. Without the condition both fail on 2 things.
4. Parameters and inner operators are allowed (077 r05, r07; L37, L38).
**Uniqueness** (077 r01–r03; L36), proof supplied: let ∀′ obey the same axiom and rule. ∀a Aa→Ab; rule for ∀′ on b: ∀a Aa→∀′b Ab. The converse is the same with the roles exchanged; dually for ∃.
*Statements complete as read; the proof of uniqueness is not on the page.*

## 9. From ⊢𝔄(a) to ⊢∀a 𝔄a (077 r08–r15)
1. 𝔄(a) (r09). 2. 𝔄a→(¬A∨A→𝔄(a)), by (K) (r10; L39). 3. ¬A∨A→𝔄a, detachment (r12; L40). 4. ¬A∨A→∀a 𝔄a, rule (r13; L41). 5. ¬A∨A (r14; L42). 6. ∀a 𝔄a, detachment (r15; L42). Step 2 uses r16 (L43).
*Complete as read.* It is a rule for provable 𝔄(a); 𝔄(a)→∀a 𝔄a as a formula fails on 2 things.

## 10. Generalisation behind two premisses (077 r17–r20)
1. 𝔅→(ℭ→𝔄(a)) (r17). 2. 𝔅∧ℭ→𝔄a (r18; L44). 3. 𝔅∧ℭ→∀a 𝔄a (r19; L45). 4. 𝔅→(ℭ→∀a 𝔄a) (r20; L46).
*Complete as read*, under the condition of 076 r25, which is not repeated here: a free in neither 𝔅 nor ℭ. Without it step 3 fails (L45).

## 11. From ⊢𝔄a→𝔅a to ⊢∀a 𝔄a→∀b 𝔅b (077 r21–r25)
1. 𝔄a→𝔅a (r21). 2. ∀a 𝔄a→𝔄b (r23; L47). 3. 𝔄b→𝔅b (r25; L47). 4. ∀a 𝔄a→𝔅b (r24.1; L48). 5. ∀a 𝔄a→∀b 𝔅b (r24.2; L49).
*Complete as read.*

## Against the lecture account
No contradiction. Its inference that either pair of negation formulas serves for the exercises of 076 is confirmed (L25, L26).
