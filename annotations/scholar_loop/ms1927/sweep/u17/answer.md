# R164, R168: is there anything to prove?

**Item.** Carry out the proofs of R164 (six formulas for & and ∨, page 076, r00-r04) and R168 (axioms and rules for (a), (Ea), page 076 r19-r28 and page 077 r00-r04), or show that they fail, or say that they are laid down.

## Outcome

Both are **laid down**: they are the starting formulas and rules of the calculus. The page sets them down without derivation, and there is nothing to derive them from: the signs & ∨ (a) (Ea) are what these formulas and rules govern. So each line of `lines.tsv` says `nothing to prove`. What can be shown about them is that they are correct, and that is done below. No reading is at stake.

## R164

A&B→A; A&B→B; A→(B→A&B); A→A∨B; B→A∨B; (A→C)→((B→C)→(A∨B→C)).

Each is true under all 8 assignments to A, B, C (K01-K06). This is complete for two-valued logic. Detachment and substitution keep truth under all assignments, so everything derived from them is a tautology.

## R168

(a)A(a)→A(b); A(b)→(Ea)A(a); from 𝔄→𝔅(a) to 𝔄→(a)𝔅(a); from 𝔅(a)→𝔄 to (Ea)𝔅(a)→𝔄; in both rules a is not free in 𝔄.

**Soundness, every non-empty domain, finite or infinite (hand proof).** "Valid" means true for every interpretation of the predicates and every assignment s of things to the free variables. s[a:=d] is s with a given the value d.

Two standard facts, each by induction on the build of a formula, taken on that argument and not checked by program:
- (i) if a is not free in F, then F has the same value under s and under s[a:=d];
- (ii) if b is not caught by an operator when put for a, then A(b) under s has the value of A(a) under s[a:=s(b)].

1. First axiom. Let (a)A(a) be true under s. Then A(a) is true under s[a:=d] for every d, so for d = s(b). By (ii), A(b) is true under s.
2. Second axiom. Let A(b) be true under s. By (ii), A(a) is true under s[a:=s(b)], so (Ea)A(a) is true under s.
3. Rule for (a). Let 𝔄→𝔅(a) be valid and 𝔄 true under s. For any d, 𝔄 is true under s[a:=d] by (i), so 𝔅(a) is true there. Hence (a)𝔅(a) is true under s.
4. Rule for (Ea). Let 𝔅(a)→𝔄 be valid and (Ea)𝔅(a) true under s. Take d with 𝔅(a) true under s[a:=d]. Then 𝔄 is true there, and by (i) under s.

The program confirms the two axioms and the preservation by the two rules in all structures with 1, 2, 3 things, one parameter (K07-K10). These are cases; the general claim rests on steps 1-4.

## The conditions are needed

- The free-variable condition (on the page, 076 r23-r25 and r28): with two things and P true of one only, P(a)→P(a) is valid, but P(a)→(a)P(a) and (Ea)P(a)→P(a) are not (K11, K12).
- The proviso in (ii): with A(a) = (Eb) a≠b and two things, (a)A(a) is true and (Eb) b≠b is false (K13). The axiom is meant with the usual care that bound variables are renamed; page 076 r22 speaks of renaming. This is a remark on the convention, not a fault claimed against the page.

## Status in the table

No change proposed. The table's statuses have none for an axiom. If the editor wants the correctness proof recorded, R168 could read "stated, proof supplied by a reader", since steps 1-4 replace "tested only" for its two formulas. That is a choice of bookkeeping: the page asks for no proof.
