# The proofs of pages 21–24

Notation: → his arrow, ¬ his bar. K = A→(B→A); W = (A→(A→B))→(A→B); C = (A→(B→C))→(B→(A→C)); B = (B→C)→((A→B)→(A→C)).
"Replayed" means that a proof term was run through substitution and detachment from the stated axioms and gave the formula.

## 1. Three systems for → and ¬ (page 21, r01–r15)

Statement: each of S I, S II, S III is enough to derive every identical formula in → and ¬.

1. S I (r02–r04), S II (r06–r08), S III (r13–r15) consist of identical formulas: L01, L03, L05.
2. S I yields S III: L02. S II yields S III: L04. S III yields S II: L06.
3. S III is complete: a standard theorem, used and not computed. The page itself says that this is not obvious (r09–r11) and gives no proof.

Verdict: complete as read, given the standard theorem on S III.

## 2. A system for → alone (page 21, r16–r19)

Statement: K, the syllogism (A→B)→((B→C)→(A→C)) and the formula of r19 yield every identical formula in → alone.

1. All three are identical: L07. The formula of r19 was unread; it is ((A→B)→A)→A (L08).
2. They yield W, C, B and Frege's formula, and every identical formula with at most 5 letters: L09.

Verdict: complete with the change of L08 (statement only; the page gives no proof; general case by the standard theorem).

## 3. The system by groups and its dependences (page 22)

Statement: groups I–V; no axiom follows from the rest of its group and the groups before; in the whole there is only one dependence: the second formula of I follows from the others.

1. The formulas are identical: L11 (I, with r05 = C, L10), L12 (II, III), L13 (IV, with the last letter of r12 = B), L14 (V).
2. Independence inside the order of groups: L15 (I), L16 (II–IV), L17 (V).
3. The second formula from the others, L19. With X = A→B: from A→X by contraposition ¬X→¬A; from V, K, B alone ¬A→(A→B), that is ¬A→X; so ¬X→X; and (¬X→X)→X. Hence X.
4. "Only one dependence" (r20): fails, L20. The same argument with X = B→(A→C) gives the third formula. From A→(B→C) follows A→X (B applied to K gives (B→C)→X, and B applied to that the step); by contraposition ¬X→¬A; from ¬A→(A→C) and K follows ¬A→X; so ¬X→X, hence X. Neither argument uses W or C, so both formulas can be dropped together. What remains of I (K and B) and the three formulas of V are independent: L17, L18.
   The auxiliary ¬A→(A→B) without W and C: A→(¬A→B) gives ¬A→(¬¬A→B), then by B ¬A→((A→¬¬A)→(A→B)); a derived antecedent T may be removed, since (T→X)→(¬X→¬T), and T gives ¬T→X, so ¬X→X.
5. The alternative of r14 (A→¬¬A for (A→¬A)→¬A): each follows from the other with the rest, L21. With the alternative the second formula of I no longer follows; the remark of r20–r21 is about the first form.

Verdict: complete with the changes of L10 and L13, except step 4, which fails on the paper: there are two dependences, not one.

## 4. Proper implication formulas (page 23; page 24, r02–r04)

Definition (r05–r14): premises are variables or implications bracketed to the right; E comes from P₁,…,P_k by repetition and detachment; then P₁→(P₂→…→(P_k→E)) is a proper implication formula.
Statement: the formulas derivable from I are the least range closed under the rules that contains all proper implication formulas.

1. The four formulas of I are proper: L22. So the least closed range contains everything derivable from I.
2. Conversely each proper formula is derivable from I. Beginning (E is a premise): P₁→(…→(P_k→P_h)), L24, resting on P_h→(P_k→P_h), L25. As transcribed (P_t→P_k) the formula is not derivable when k > t: L23; the ink has the indices k and h.
3. Detachment step (P₁→…→(F→G) and P₁→…→F give P₁→…→G): the page does not write it out. It follows from Frege's formula, which I yields; checked on 7081 proper formulas, L27.
4. More formulas are derivable: arbitrary premises (r22), L26; the second kind stands on a cut-off line (r23).

Verdict: complete with the change of L23, with a gap at step 3 (the detachment step is not on the page).

## 5. What II–V add (page 24, r05–r18)

1. II, III, IV add no formula in → alone: L28 (all formulas with at most 5 letters). The page gives no proof.
2. V adds some: L29. An example is ((A→B)→A)→A (r17), identical (L31), not derivable from I (L32).
3. I–V yield all identical formulas in →, &, ∨, ∼, ¬: L30.

Verdict: complete with the change of L13; steps 1 and 3 are stated without proof on the page.

## 6. The three-valued table (page 24, r19–r28)

1. The equations of r20–r22 define → for w, f, u without conflict: L33.
2. & and ∨: r23, r25 (L34) and r24, unread, which is A&w = A∨f = A (L35). Together they fix both tables, and II, III allow no others.
3. ∼ is announced (r26), not written out; IV leaves exactly one table: L37.
4. All formulas derivable from I–IV have the value w: L36.
5. ((u→f)→u)→u = u: L38. So the formula of r17 is not derivable from I–IV.
6. A∨(A→B) is identical and not derivable from I–IV: L39; the unread end of r28 is the computation u∨(u→f) = u∨f = u, L40.

Verdict: complete with the changes of L35 and L40.
