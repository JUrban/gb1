# Proofs on pages 30 to 33

Sentences `ab -> c` are Hertz's: from all of a, b follows c; the left side is a set.

## 1. Three values are enough (30 r01-r02)
Statement: with A->B = max(B-A, 0), & = max, v = min, ~ = |A-B| and best value 0, the values 0, 1/2, 1 already show that
(A->(A->B))->(A->B) does not follow from the rest of I to IV.
- The set is closed, the other axioms are always 0, detachment keeps 0, the formula takes 1/2 (L01).
- With 0 and 1 kept, 1/2 is the only third value (L02).

Verdict: complete with the change of L01.

## 2. No finite valuation for I-IV or I-III (30 r03-r05)
The page states it without proof. For n values take the disjunction of p_i ~ p_j over n+1 letters: every fitting n-valued
valuation accepts it, a chain of n+1 values refutes it (L03, run for n = 2 to 4; the argument is general).

Verdict: gap at the statement (no proof on the page); the claim holds.

## 3. Adding a non-derivable formula F makes everything derivable (30 r06-r18)
1. N a conjunctive normal form of F; F ~ N identical, hence derivable (r08-r11): L45, not checkable here.
2. F -> N, so N (r12-r13): L05.
3. Every member of the conjunction is derivable (r13): fails for F as written (L06), holds for N (L07).
4. One member has no opposite terms (r13-r14): L04.
5. Example A v ~B v C v E (r15): L08. Substitution ~A for B, A for C and E (r16-r17): L09, L44.
6. Hence A (r17): L10. Hence every formula (r17-r18): L11.

Verdict: complete with the change of L09, after correcting the slip of the pen in step 3 (F for N, L06).

## 4. Chain rule, cycles (31 r04-r16)
- Chain rule: L12, complete as read.
- "Different axiom systems if and only if there is a cycle": necessity holds (L14); sufficiency fails for a lone pair a->b,
  b->a (L13), and holds for cycles of three or more (L15). Exact condition: L16. All up to 4 elements, with "axiom system"
  taken as an independent generating subset, which the page does not say.

Verdict: fails as stated, by an exception he does not mention.

## 5. Trivial sentences, direct inference, syllogism (31 r19-r29)
- Trivial sentences: L17. Direct inference ab->c / abd->c: L19; as transcribed (abc->c) it would be idle (L18).
- The syllogism r24-r29: L20.

Verdict: complete with the change of L18.

## 6. Accessory element, the sharper conclusion (32 r01-r16)
- u accessory: L21. b counted once: L22. Generalises the chain rule: L23.
- ab->r, ref->t give abef->t: L24. With bcd->s, ab->r, rstu->v: abcdefu->v: L25, L27.
- Sharper, r gone from the left: L26.

Verdict: complete with the change of L27.

## 7. Direct inferences eliminated (32 r19-r27)
ab->c / abd->c is replaced by abd->a, abd->b, ab->c, giving abd->c: L28, L29. In general: L30.

Verdict: complete with the change of L28.

## 8. Accessory elements avoided (32 r28, 33 r02-r13)
ab->u, cd->v, pquv->w give abcdpq->w (L31, L33); with pq->p, pq->q added, no element is accessory (L32, L35).
The heading as transcribed says the opposite of the example (L34).

Verdict: complete with the changes of L33 and L34.

## 9. Trivial upper sentences avoided (33 r14-r28)
1. ab->r, bc->s, rs->r give abc->r: L36.
2. Instead abc->a, abc->b, ab->r give abc->r: L37; the trivial upper sentence is gone: L38. Heading as transcribed: L39.
3. If ab->r is itself trivial, so is abc->r: L42; as transcribed (ab->r twice) empty: L41.
4. In general: L40 with L30.

Verdict: complete with the changes of L39 and L41.

## 10. Normal form (33 r29-r30)
With one left side X in all lower sentences: X->R, R->w give X->w (L43). Carried out on page 34; the last word of r30 is uncertain.

Verdict: gap at the general statement (not proved on these pages).
