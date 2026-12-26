# Proofs on pages 26 to 29

I 1 to I 4 are the formulas of group I on page 22; n marks negation. "Chain" is the rule of page 26 r05-r07 (right half): from X → Y and Y → Z follows X → Z (L03).

## 1. A → nnA from contraposition and (A → nA) → nA (page 26, r01-r14)

1. B → (A → B), (A → B) → (nB → nA); chain gives B → (nB → nA): r05-r09, L04.
2. Substitution: A → (nA → nnA): r10, L05.
3. (nA → nnA) → nnA, instance of (A → nA) → nA: r12, L06.
4. Chain: A → nnA: r14, L07.

Verdict: *complete with the changes of L01 and L06* (a bracket lost in typing, present on the paper). Whole: L02. Besides the two formulas named, I 1 and I 4 are used.

## 2. nnA → A, A → nnA and contraposition from (nA → nB) → (B → A) (page 26, r15-r33)

1. nB → (B → A), from I 1 and the starting formula: r16-r17, L08, L09.
2. Substitution, instance of the starting formula, chain: nnA → (nnA → A): r19-r22, L10-L12.
3. Contraction (I 2) and detachment: nnA → A: r23-r25, L13, L14.
4. Substitution nnnA → nA, starting formula, detachment: A → nnA: r26-r29, L15-L17.
5. (A → B) → (nnA → nnB) with I 4: r30, L18. The page gives only the reference; the program supplies the steps.
6. Instance of the starting formula and chain: (A → B) → (nB → nA): r31-r33, L19, L20.

Verdict: *complete as read*.

## 3. (A → nA) → nA from A → nnA (page 27)

1. nA → (A → nB): r03, L22; with A prefixed: r04, L23.
2. Contraction for nB: r05, L24. The paper has B without bar in the premiss; nB is needed.
3. Chain: (A → nA) → (A → nB): r06, L25.
4. Contraposition, chain: (A → nA) → (nnB → nA): r08, r09, L26, L27.
5. Crossed-out way: r10-r14, L28-L30; it is correct too.
6. I 3: nnB → ((A → nA) → nA): r15, r16, L31.
7. B → nnB, chain: B → ((A → nA) → nA): r17-r19, L32.
8. For B the provable A → nnA; detachment: r20, L33.

Verdict: *fails at step 2 as written* (pen slip); with nB there it is complete (L21).

## 4. Remark on the third formula of II (page 28, r01-r05)

Statement: A → (B → A & B) may replace (A → B) → ((A → C) → (A → B & C)), and then A → (B → A) is dispensable.

1. The replacement is possible: derivation with I 2, I 3, I 4 in L34. With "or" for "&", as transcribed, it is impossible: a table with A & B always false satisfies everything except the replaced formula.
2. Dispensable: from A & B → A follows (B → A & B) → (B → A); chain with the new formula gives A → (B → A): r04, L35, L36.
3. The duality of II and III is lost: r05, L37.

Verdict: *complete with the changes of L34 and L35*; the page states the result without the steps.

## 5. III with A → B for nA v B (page 28, r06-r12)

III 1, 2, 3 become r08, r09, r10 (L38-L40). r11, r12 and r10 are the three formulas of S I, page 21 (L41-L43); r11 and r12 come from r08 and r09 by I 4, and r08, r09 from r11, r12 with A → B for C.

Verdict: *complete with the changes of L38 and L40*.

## 6. The formulas III determine "or" (page 28, r14-r22)

1. If o satisfies the three formulas, put A o B for C in III 3: A v B → A o B: r18, L45.
2. Put A v B for C in r16: A o B → A v B: r19, L46.
3. So A o (A → B) would give A v (A → B): r20, L47. Page 24 shows that this is not derivable from I to IV.
4. Two such connectives are equivalent: r21, r22, L48 (some words doubtful).

In two-valued logic only the table of "or" satisfies the three formulas (L44). Verdict: *complete as read*.

## 7. Contraction is independent of the other formulas of I to IV (page 29)

Values in [0,1], distinguished value 0, A → B = Max(B - A, 0) (L49), & = Max, v = Min, A ~ B = |A - B|.

1. Detachment keeps the value 0: r08, L51.
2. The other formulas have the value 0: L50 (values k/12). On the page: I 1 (r13-r17, L52, L53), r18 (L54), and I 4 in brackets (r22-r26, L57-L59).
3. Contraction has the value 1/2 at A = 1/2, B = 1: r19-r21, L55, L56.

The page proves only examples of step 2. For all values in [0,1] (by hand, not by program): write x⁺ for Max(x, 0). A → B = 0 means B ≤ A, and X → (Y → Z) = (Z - X - Y)⁺.

* I 1: (A - B)⁺ ≤ A. I 3: (C - A - B)⁺ is symmetric in A and B.
* I 4: (C - A)⁺ ≤ (B - A)⁺ + (C - B)⁺.
* II 1, 2 and III 1, 2: Max is at least, Min at most, each argument.
* II 3: (Max(B,C) - A)⁺ is the larger of (B - A)⁺ and (C - A)⁺, so at most their sum. III 3: likewise (A - Min(B,C))⁺.
* IV: |A - B| is at least (A - B)⁺ and (B - A)⁺ and equals their sum.

Verdict: *complete with the change of L49*; without it (B for 0) already I 1 fails. The page leaves the remaining formulas of step 2 to the hearer.

## Against page 22

There is no lecture account in this folder. Page 22 says that in the whole system there is only one dependency. With A → nnA as the second formula of V (the variant page 22 allows), A → (B → A) also follows from I 3, I 4, II 1, III 2, III 3 and V: `k_from_later_groups` in `checks/claims.py` checks the derivation. This does not touch independence within a group and from the groups before it.
