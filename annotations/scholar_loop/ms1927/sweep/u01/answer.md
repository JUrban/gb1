# Item: R002 (unit d02, page 5)

**The item in one sentence:** carry out whatever proof R002 (the four axioms for the numbers) needs, or say that there is none to carry out.

## Outcome

R002 is an axiom system (rows r12-r22). The four axioms are assumed, so there is **nothing to prove** in them. The page adds remarks about their form, which the ledger had tested on finite domains (L06-L10). These are now proved for all domains. No reading is at stake and no status of the results table needs to change. The list of statuses has no entry for an axiom.

## The axioms

F(n,m): m follows n.

1. For every n there is one and only one m with F(n,m); it is named n' (r16).
2. There is one and only one number that follows none; it is named 1 (r17).
3. Numbers that follow different numbers are different (r18).
4. If a predicate holds of 1 and passes from n to n', it holds of all numbers (r19-r20); the same with sets (r21-r22).

The names n' and 1 are justified by 1) and 2) themselves (existence and uniqueness), so the wording of 4) is in order.

## The remarks, proved

Method for K01-K06: the denial is put into clauses with Skolem functions; instances over terms of bounded depth, with equality axioms, are shown unsatisfiable by exhaustive search. By Herbrand's theorem this proves validity in every non-empty domain. The search produces no written derivation.

- **1) is existence plus uniqueness** (r23-r24): both directions, K01, K02.
- **2) is existence plus uniqueness** (r23-r24): both directions, K03, K04. "m follows none" is treated as one property Q(m); the equivalence holds for every Q, hence for this one.
- **3) as worded says that the operation is one-to-one** (r18): both directions, K05.
- **With a basic function instead of the relation, uniqueness is self-evident** (r10-r15): for s(n)=m, both existence and uniqueness of m are logical truths (K06). This covers 1) only. The uniqueness in 2) keeps its content: for the constant function 1 on {1,2,3}, both 2 and 3 follow none (K07).
- **Predicate form and set form of 4)** (r19-r22), by hand. Assumption: every admitted predicate P of numbers has a set {x : P(x)}, and every set S of numbers gives the predicate "x belongs to S".
  - Predicates to sets: given S with 1 in it and closed under ', apply the predicate form to "x in S"; so every number is in S.
  - Sets to predicates: given P with P(1) and P(n) -> P(n'), take S = {x : P(x)}. Then 1 is in S and S is closed under ', so S holds every number, hence P does.
  Which predicates are admitted is not settled by this argument; it is part of the assumption.

K08 is a control: the same method does not prove two false formulas at the same depth.

## Not part of this item, and open

That some system satisfies 1)-4) is not proved here: pointing to the numbers themselves would assume them. That only 1 follows no number is R003, and the need for each axiom belongs to page 6; neither is treated here.
