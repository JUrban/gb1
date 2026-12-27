# Item 24: R233 and R234 (page 100)

**Item.** For R233 and R234: prove, refute, or say that there is nothing to prove.

**Done.** Read the rows and the ledger lines L12-L20, looked at the overview and rows r16, r23, proved R234 for sets of any size by hand, and ran `checks/run_all.py` (K01-K08, all pass). No reading is at stake.

## R233 (rows r01-r03): nothing to prove

A g -> A(eps_f A f), and (g)(A g <-> B g) -> (a)((eps_f A f)(a) = (eps_f B f)(a)). The page puts both down as axioms. A choice function on the extensions of predicates satisfies both (K01, 3 numbers, values 0, 1). The remark of r04, that for numbers the second is dispensable, is not part of this line.

## R234 (rows r07-r25): definitions; what they claim is true

M is a set of numbers, and f(a,b) is 0 if a or b is outside M, 1 if a = b in M, 2 if a precedes b, 3 if a follows b. So 2 and 3 are converse to each other, and two different members get one of them (K02).

**(1) Segments** (r15-r17). A(h,f) says: h has values 0, 1; h(a) = 1 only for a in M; and if a is in h and b precedes a (f(a,b) = 3), then b is in h. So A(h,f) says exactly that h is a downward closed subset of M (K03).

**(2) The matrix** (r23, r24). "b outside h and f(b,b) = 1" means b in M\h. "f(a,b) = 1 or 2" means that a is in M and a = b or a precedes b. Let h be a segment with M\h non-empty (r20). If the matrix holds for a, a member b of M\h shows that a is in M; putting b = a shows that a is in M\h; then M\h = {b : a = b or a precedes b}, so a is the first element of M\h. Conversely let a be first in M\h. If b is in M\h, then a = b or a precedes b. If a = b or a precedes b, then b is in M and not in h, since h is closed downwards. So r19-r24 says: **every proper segment has a first element outside it** (K04).

**(3) This is well-ordering.** Claim: the formula holds iff the relation is transitive and every non-empty subset of M has a first element. Transitivity need not be presupposed; only the converse property of 2 and 3 and comparability are used.

(a) If M is well-ordered and h is a proper segment, M\h is non-empty and has a first element; apply (2).

(b) Suppose the formula holds. Call a segment *good* if the relation on it is transitive and each of its non-empty subsets has a first element.
- Of two good segments one contains the other. Otherwise take x in the first only and y in the second only. One precedes the other, and downward closure puts it into the other segment.
- So the union W of all good segments is a segment on which the relation is transitive (three elements lie in one member of the chain). W is good: let S be a non-empty subset, s in S, H a good segment containing s, and m the first element of S∩H. An element t of S outside H does not precede s (H is closed downwards), so s precedes t; t does not precede m, for the same reason, so m precedes t. Hence m is first in S.
- If W is not all of M, the formula and (2) give a first element a of M\W. Every u in W precedes a, since a preceding u would put a into W. Then W with a added is closed downwards (what precedes a lies in W), transitive, and each of its non-empty subsets has a first element (that of its part in W, or a if that part is empty). So it is good and lies in W, contradicting a outside W.
- Hence W = M.

K05 confirms the claim on all 1589 total asymmetric relations on subsets of 0..4; K06 checks the steps of (b) there; K07 shows a three-cycle rejected.

**(4) The clause r20** is needed when M is the set of all numbers: with h = M no a satisfies the matrix. If some number is outside M, that number satisfies it (K08; this agrees with L19). r25 says in words "every segment" and leaves "proper" to the formula.

## What rests on argument alone, and what remains

(1)-(3) for infinite M rest on the proofs above; the programs check finite cases. (h) is taken to range over all functions with values 0, 1, so that every segment is such an h. The usual form with subsets follows from (3b) directly, and no derivation in the formal calculus of the pages was made.

**Status.** R234 should read *stated, proof supplied by a reader*. R233 is a pair of axioms with nothing to prove; the list of statuses has no word for that, so no change is proposed.
