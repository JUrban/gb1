# Proofs on pages 34-37

U, V, W, Γ: finite sets of elements. Syllogism: from U_i → r_i (minors) and {r_1..r_m} ∪ Z → v (major) infer ∪U_i ∪ Z → v; Z accessory. Trivial: U → v with v ∈ U. [R]: supplied, not on the page.

## 1. Common antecedent for all minors (p. 34 r01–r21)
Statement: a syllogism can be replaced by syllogisms whose minors all have the antecedent of the conclusion.
1. Original: ab→r, bcd→s; rs→w ⊢ abcd→w (r01–r05; L01, L60).
2. abcd→a, abcd→b trivial; ab→r ⊢ abcd→r (r07–r11; L02, L03).
3. abcd→b, c, d trivial; bcd→s ⊢ abcd→s (r12–r17; L04, L05).
4. abcd→r, abcd→s; rs→w ⊢ abcd→w (r17–r21; L06). Same premises, same end (L07).

[R] General: with U the antecedent of the conclusion, do step 2 for every minor (U_i ⊆ U), take U→z trivial for z ∈ Z, then the major. L14 finds no exception.
**Complete as read** for the example, which is all the page gives.

## 2. Syllogism = collecting + chain inference (p. 34 r22–r34)
1. abcd→a, abcd→b trivial, collected: abcd→ab (L08, L09); with ab→r: abcd→r (L10).
2. "Likewise" abcd→s: via abcd→bcd [R] and bcd→s (L11).
3. Collected: abcd→rs (L12); with rs→w: abcd→w (L13).

**Complete as read**; general case as in 1 (L14).

## 3. The syllogism as a proper implication formula (p. 35)
Statement: P1→(P2→(P3→(P4→K))) is of the form P1→(…→(P_k→E)), E derivable from the premises by detachment alone (p. 23).
1. Example abef→t, bcd→s, ab→r; rstu→v ⊢ abcdefu→v (r05–r10; L15).
2. Translation into P1–P4 and K (r11–r14; L16–L20); P5–P11 = A, B, C, D, E, F, U (r15–r16; L21).
3. T from P1, P5, P6, P9, P10 (r19; L22).
4. S from P2, P7, P8, P9 (r20; L23): **false as written**. S needs B, C, D, that is P2, P6, P7, P8; P9 is E. Slip of the pen, the ink has 7, 8, 9.
5. R from P3, P5, P6 (r21; L24). 6. V from P4, R, S, T, P11 (r22; L25). So V from P1–P11 by detachment (L26).
7. Hence the formula of r23 is proper (L27); it is literally the formula of r24 (L28).

[R] General: detach the elements of each U_i to get r_i, then the r_i and Z from the major. L29 finds no exception.
**Complete after correcting the slip of L23**; nothing else depends on that line's indices. The struck formula at the foot lacks K and is not identical (L30).

## 4. Elimination of derived majors (p. 36)
Given ab→r, bcd→s, cd→t, rs→u, st→v, uv→w.
1. Original: rs→u, st→v; uv→w ⊢ rst→w (L31); then ab→r, bcd→s, cd→t; rst→w ⊢ abcd→w (L32). The second major is derived.
2. Left column: abcd→u (L33), bcd→v (L34), abcd→w (L35).
3. Right column, trivial sentences L36: abcd→r (L37), →s (L38), →t (L39), →v (L40), →u (L41), →w (L42).
4. In both columns every major is a given sentence (L43).

[R] General: if W→w is derivable and every Γ→x, x ∈ W, has a derivation with axioms as majors only, so has Γ→w. Induction on the derivation of W→w: trivial and axiom are clear; for a syllogism apply the hypothesis to the minors, then to the major. Take Γ = W to start. L44 finds no exception.
**Complete as read** for the example; the general claim is not proved on the page.

## 5. The other normal form (p. 37 r01–r12)
1. The right column of p. 36 has only axioms as majors, trivial or derived minors (L46; not true of the left column, whose minors include axioms).
2. Here all minors are axioms (L47); it is the original arrangement of p. 36 (L48).
3. rs→u, st→v; uv→w ⊢ rst→w (L49); this is the next major (L51), and ab→r, bcd→s, cd→t give abcd→w (L50).

[R] General: order the elements derived from Γ by the step at which they are reached; start with the axiom for the last, replace the latest derived element by the antecedent of its axiom, and so on until the antecedent lies in Γ. Accessory elements are needed. L52 finds no exception.
**Complete with the change of L50** (the end formula is missing in the transcription).

## 6. Abundant sentences (p. 37 r13–r19)
1. The two forms of the definition agree in a closed system (L53).
2. An independent inabundant axiom system exists (L54). **Gap: no proof, and the hypothesis "finitely many elements" is missing**; p. 38 shows that it is needed. [R] Finite case: shrink each antecedent as far as possible; the non-trivial sentences left give all others by the immediate inference; strike dependent ones one by one.
3. Abundant sentences are avoidable in proofs of inabundant ones (L55). **Gap: no proof.** [R] Finite case: let Γ→w be inabundant, p_1..p_m→w the axiom used last. For p_i outside Γ take a minimal Δ_i ⊆ Γ with Δ_i→p_i in the system; by induction on |Γ|, then on the step at which the consequent is reached, these have proofs of the required kind; one syllogism, with the p_i in Γ accessory, gives Γ'→w with Γ' ⊆ Γ, and Γ' = Γ because Γ→w is inabundant. An abundant axiom may be indispensable: a→b, ab→w ⊢ a→w.

## 7. Independence got trivially (p. 37 r20–r24)
Statement, with the change of L57: if A is derivable from B, replace A, B by A, A→B.
1. The two pairs are equivalent (L56).
2. As transcribed (A and B derivable) the new pair is never independent (L57).
3. With "A from B" it is independent if A does not follow from the other axioms G, nor B from G and A (L58): G, A→B ⊢ A would give G ⊢ A by Peirce's law; G, A ⊢ A→B would give G, A ⊢ B.
4. A→B is abundant because B is in the system (L59).

**Complete with the change of L57**; the two provisos are not on the page. The lecture account (section D, Abundance) says that *any* such dependent system can be made independent this way. That is too strong: if A and B are equivalent, A→B follows from the other axioms with A, and the new system is dependent again (L58: 434 of 2401 cases without the provisos, 434 of 434 with them).
