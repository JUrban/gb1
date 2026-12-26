# Proofs of pages 30-33, with their ledger lines

Notation: A, B are formula variables on p. 30. From p. 31 on, small letters are elements and A -> c is a sentence with a finite set A of elements as antecedent.
"Page" is what the text has, "supplied" is mine.

## 1. Three values suffice (p. 30 r01-r02)
**Statement.** With the values 0, 1/2, 1 (0 distinguished) and A->B = max(B-A,0), & = max, v = min, ~ = |A-B|, all axioms of I-IV except I 2 always take 0, detachment preserves this, and I 2 does not (A = 1/2, B = 1).
1. Table computed (r01-r02; L01).

*Verdict: complete as read*, given the table of p. 29 with max(B-A, 0).

## 2. No finite characteristic valuation for I-IV or I-III (p. 30 r03-r05)
**Statement.** No valuation with finitely many values distinguishes exactly the derivable formulas.
Page: statement only. Supplied proof:
1. Suppose there are n values. Let G be the disjunction of all Ai ~ Aj, 1 <= i < j <= n+1. Two letters always get the same value, so G has the value of a derivable formula (one with a member Ai ~ Ai) and is always distinguished (2 and 3 values: L02, L03).
2. G is not derivable: in the order with a root and one end point for each pair, where exactly one of Ai, Aj holds, the axioms hold and G fails at the root (n = 1, 2, 3: L02, L03).
3. For I-III take (Ai->Aj)&(Aj->Ai).

*Verdict: gap on the page* (no proof). The supplied proof is general; the program covers only the small n named.

## 3. The full system cannot be extended (p. 30 r06-r18)
**Statement.** If a non-derivable F is added to I-V as an initial formula, every formula is derivable.
1. N is a conjunctive normal form of F, and F ~ N is identical (r08-r10; L04).
2. F ~ N is derivable without F, likewise F -> N (r11-r12; L06; derivability from completeness, L05, not checkable).
3. With F, N is derivable, and so is each conjunct (r12-r13; L07). The page says conjunct "of F": L08 fails, L09 holds for N.
4. One conjunct has no two opposite members (r13-r14; L09). Supplied: otherwise N, and so F, would be identical and derivable.
5. Example A v -B v C v E (r15; L10). With -A for B and A for C and E: A v --A v A v A (r16-r17; L11). In general: L14.
6. From this A (r17; L12, derivation written out), and from A every formula (r17-r18; L13).

*Verdict: complete, if N is understood for F in r13* (slip of the pen, in the ink) and completeness of I-V is granted from p. 24; the reason in step 4 is not written.

## 4. Kettenschluss and axiom systems (p. 31 r04-r16)
**Rule.** a->b, b->c / a->c (r05-r07; L15). *Complete as read.*

**Statement (r13-r16).** For finitely many elements, a closed system has different axiom systems if and only if it contains a cycle. "Axiom system" must mean independent axiom system (L16, note); the page does not say so.
1. *Necessary.* No counterexample up to 4 elements (L16). Supplied proof: without a cycle, the sentences a->b with nothing between a and b are in every axiom system, and by finiteness they give all others; so there is only one independent system.
2. *Sufficient.* Refuted (L17): {a->b, b->a} alone has a cycle and one independent axiom system.
3. Sharp form (L18, no counterexample up to 4 elements): there must be a cycle of three or more elements, or a two-element cycle connected with a further element.

*Verdict: fails* in the sufficient half, in this one kind of case (every cycle a two-element cycle connected with nothing else). No reading of the ink removes it. No proof is on the page. This agrees with the lecture account.

## 5. Immediate inference and syllogism (p. 31 r17-r29, p. 32 r01-r05)
1. Trivial sentences (r19; L19).
2. Immediate inference ab->c / abd->c (r21-r22; L20, L21). *Complete with the change of L21* (d for the transcribed c).
3. Syllogism: ab->r, bcd->s, ref->t, rstu->v / abcdrefu->v (r24-r29; L22). *Complete as read.*
4. u is accessory (p. 32 r01; L23); b is listed once (r02-r03; L24); the figure generalises the Kettenschluss (r05; L25). *Complete as read.*

## 6. The sharper conclusion (p. 32 r06-r16)
**Statement.** The premises of 5.3 give abcdefu->v.
1. ab->r, ref->t / abef->t (r07-r10; L26).
2. abef->t, bcd->s, ab->r, rstu->v / abcdefu->v (r10-r15; L27).
3. r is gone (r16; L29); the new sentence is stronger than the old (r06; L28).

*Verdict: complete as read.*

## 7. Three eliminations (p. 32 r19 - p. 33 r28)
**7.1 Immediate inferences.** Instead of ab->c / abd->c: abd->a, abd->b (trivial), ab->c / abd->c (p. 32 r22-r27; L30, L31); in general L32. *Complete as read.*

**7.2 Accessory elements.**
1. ab->u, cd->v, pquv->w / abcdpq->w, with p, q accessory (p. 33 r02-r06). As typed it fails (L34); with ab->u of r02, which is in the ink, it holds (L35).
2. With pq->p, pq->q added the conclusion is the same and nothing is accessory (r07-r13; L36, L37); in general L38.

*Complete with the change of L34/L35.* The heading (p. 32 r28) must say avoiding, not increasing (L33).

**7.3 Trivial major premises.**
1. ab->r, bc->s, rs->r / abc->r (r15-r19; L40).
2. Instead: abc->a, abc->b, ab->r / abc->r (r20-r25; L41).
3. If ab->r is itself trivial, so is abc->r, and no syllogism is needed (r26-r28; L42, L43).
4. In general (supplied): L44. If the trivial major ends in an accessory element, the conclusion is already trivial.

*Complete with the change of L42.* The heading (r14) must say avoiding (L39).

**All together** (supplied): no non-trivial consequence is lost for any system on 3 elements (L45).

## 8. Common antecedent (p. 33 r29-r30)
**Statement.** There is a normal form in which all minors have the same antecedent; there the syllogism is a Kettenschluss through a complex.
1. Page: announcement; the examples follow on p. 34. The six figures of pp. 31-33 take this form when K is the antecedent of the conclusion: K->b for each b in B, B->c / K->c (L46).

*Verdict: gap on the page* (carried out on p. 34); it holds for the examples computed. The last word of r30 stays undecided.
