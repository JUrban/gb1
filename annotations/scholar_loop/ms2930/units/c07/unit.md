# Pages 26 to 29: interchange of the negation axioms, the uniqueness of "or", independence of contraction
Notation: -A is A with a bar; axioms I to V as in `outline.md`. MP is his "Schlussschema". "rec." marks my reconstruction; all else stands on the page.

## 1. V 2 and A->--A are interchangeable (pp. 26, 27)
Assumed throughout: I and V 1, contraposition (A->B)->(-B->-A).

**1a. (A->-A)->-A gives A->--A** (p. 26 r01-r14)
1. B->(A->B), I 1 (r05)
2. (A->B)->(-B->-A), V 1 (r07)
3. B->(-B->-A), chain (r09)
4. A->(-A->--A), substitution (r10)
5. (-A->--A)->--A, V 2 with -A (r12)
6. A->--A, chain (r14)

The rule used, from A->B and B->C to A->C, is set beside the proof under the heading "remark on derived rules" (r03-r07): one of the first derived rules of the lecture, collected later on pp. 53-54.

**1b. A->--A gives (A->-A)->-A** (p. 27; a forked arrow on p. 26 inserts it after 1a)
1. -A->(A->-B) (r03). rec.: -A->(B->-A), I 1; (B->-A)->(--A->-B), V 1; then A->--A before the inner antecedent.
2. (A->-A)->(A->(A->-B)), I 4 (r04)
3. (A->(A->-B))->(A->-B), I 2 (r05; written without the outer bracket and without the first bar over B, a slip)
4. (A->-A)->(A->-B), chain (r06)
5. (A->-B)->(--B->-A), V 1 (r08)
6. (A->-A)->(--B->-A), chain (r09)
7. --B->((A->-A)->-A), I 3 and MP (r15, r16)
8. B->--B, the assumption (r17); B->((A->-A)->-A), chain (r19)
9. for B the provable A->--A (r20); rec.: MP gives (A->-A)->-A.

Rows 10 to 14 are a longer route by way of (A->-A)->((B->--B)->(B->-A)) and (A->-A)->(B->-A). It is correct, but he crossed it out with a large X and led a line to r15.

Step 3 uses I 2, and that cannot be avoided: in the valuation of section 4 with -A = 1-A, all of I except I 2, and also V 1, A->--A and --A->A, always have the value 0, while (A->-A)->-A gets 1/2 at A = 1/2 (rec.; calculated).

## 2. One axiom for negation (p. 26 r15-r33)
Assumed: I and (*) (-A->-B)->(B->A).
1. -B->(B->A) (r17), from I 1 and (*)
2. --A->(-A->---A), substitution (r19); (-A->---A)->(--A->A), (*) (r20); --A->(--A->A), chain (r22)
3. --A->A, I 2 and MP (r23, r25); this is V 3
4. ---A->-A (r26); (---A->-A)->(A->--A), (*) (r27); A->--A (r29)
5. (A->B)->(--A->--B) "with the help of I 4)" (r30). rec.: I 4 prefixes; the suffixing needed for --A->A also takes I 3.
6. (--A->--B)->(-B->-A), (*) (r31); (A->B)->(-B->-A), chain (r33); this is V 1.

With 1b, V 2 follows as well, so I with (*) gives all of V. This redeems the remark on p. 16 that three formulas can be replaced by the one, and is system S III of p. 21 seen from the grouped system. The page does not draw this last conclusion.

## 3. Remarks on II and III (p. 27 r21, p. 28)
- p. 27 r21 announces importation and exportation from I and II; no proof is given.
- II 3 may be replaced by A->(B->A&B) (r03: the ink has "&", the transcription "v"). Then I 1 is dispensable: chain A->(B->A&B) with the prefixed II 1. The duality of II 3 and III 3 would be lost.
- Put -A for A in III and read -AvB as A->B: III becomes -A->(A->B), B->(A->B), (-A->C)->[(B->C)->((A->B)->C)] (r08-r10). The first two give, by suffixing, ((A->B)->C)->(-A->C) and ((A->B)->C)->(B->C) (r11, r12). The last three formulas are the system **S I** of p. 21, and r06 names it: the unread sign is "S I.".
- **Uniqueness of "or"** (r14-r22). Let o satisfy A->AoB, B->AoB, (A->C)->((B->C)->(AoB->C)). III 3 with C := AoB gives AvB->AoB; exchanging the roles gives AoB->AvB. Hence from Ao(A->B) one gets Av(A->B). But Av(A->B) is not derivable from I to IV (p. 24). So one cannot place beside the disjunction of the positive calculus a stronger one obeying the same axioms: the two collapse.
- The closing sentence says that two "or"-connectives satisfying our formulas are [...] to each other, "presupposed, however," the [union] "of both connectives in one calculus!". The end stands in a box beside the formulas and is tied to the last line by his reference mark, a stroke with two bars (also on p. 62). The proviso is essential: C must range over formulas of the joint language. The point is that axioms of this kind determine a connective up to equivalence, an observation usually credited to much later authors.

## 4. Independence of I 2 (p. 29)
Values in the closed interval from 0 to 1, distinguished value 0; A->B = Max(B-A, 0) (ink; the transcription has B for 0), A&B = Max(A,B), AvB = Min(A,B), A~B = |A-B|.
1. rec.: substitution and MP preserve "always 0".
2. I 1: Max{(A-B)-A, 0-A, 0} = 0 (r13-r17).
3. III 3, always 0 (r18; claimed). The transcription prints the chain formula here; the ink has (A->C)->((B->C)->(AvB->C)). rec.: (AvB->C) = Max(A->C, B->C), at most the sum of the two.
4. The chain formula is always 0 (r22-r26, a remark in brackets): (B->C)->(A->C) is B-A, or 0, or C-A when B >= C >= A, never more than A->B.
5. rec.: the rest of I, II, III, IV likewise (page029/argument.md, S10; checked by calculation on multiples of 1/12).
6. I 2 at A = 1/2, B = 1: (1-1/2)-((1-1/2)-1/2) = 1/2, not 0 (r19-r21). So I 2 is independent of the rest of I to IV.

This is Lukasiewicz's infinite-valued implication turned round (0 for true), I 2 being the law of contraction that fails there. It agrees with p. 22, where I 2 is said to be provable from "the others" of the whole system: the proof must use V 2, the negation axiom that fails here. Page 30 notes that 0, 1/2, 1 would do.

## Slips of the writer
p. 27 r05 (bracket and bar); p. 28 r16 (inner bracket missing after a cancelled sign).

## Doubts about the transcription
p. 26 r02, r12 (brackets); p. 28 r03 (& for v); p. 29 r05 ("durch eine" missing), r06 ("im" missing), r09 (0 for B), r15 (shortened calculation), r18 (other formula).

## Open
- p. 28 r21.9, the predicate ("equivalent"?), and r22.2, the noun before "beider Verknuepfungen"; the left half of the last line is cut by the edge. A photograph showing the lower edge would settle the line; a cutting of the same outline elsewhere the word.
- p. 28 r17.2 "beider" against "oder"; p. 29 r07.1 "Intervall" has no cutting to compare.
- p. 26 r01.5 sofern or sooft: the outline allows both, the sense wants "sofern".
