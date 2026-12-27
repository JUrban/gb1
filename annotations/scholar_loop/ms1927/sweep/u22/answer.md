# R216 (page 93, rows r12-r16): nested descriptions

**Item.** To introduce eps_a A(a, eps_b B(a,b)) it is enough to prove Sol_b B(a,b) and then Sol_a A(a, eps_b B(a,b)); Sol_a A(a,c) for arbitrary c is not needed.

**Outcome: proved.** R216 should read *stated, proof supplied by a reader*.

## What is to be shown

Rule (r02-r06): from Sol C, that is (Ea)C(a) and (a)(c)(C(a)&C(c) -> a=c), the term eps_a C(a) may be introduced with the starting formula C(eps_a C(a)). C may contain an eps whose Sol was proved earlier (r07-r08) and a parameter (r12).

Write t(a) for eps_b B(a,b), C(a) for A(a,t(a)), e for eps_a C(a). Sufficiency means that the two proofs license both terms by this rule, and that e then satisfies what the nested description says.

## Derivation (checked step by step by a small natural-deduction kernel, K01-K06)

1. Sol_b B(p,b), p a free parameter. The rule introduces t, with B(u,t(u)) for every term u.
2. Now C is a formula. Sol_a C(a) is proved; the rule introduces e, with A(e,t(e)).
3. B(e,t(e)) & A(e,t(e)); hence (Ea)(Eb)(B(a,b) & A(a,b)).
4. Let B(x,y) & A(x,y). Uniqueness in step 1 gives y = t(x); so A(x,t(x)). Uniqueness in Sol_a C gives x = e, and then y = t(e). So the pair (e,t(e)) is the only one.
5. A(x,t(x)) is equivalent to (Eb)(B(x,b) & A(x,b)) (one direction by B(x,t(x)), the other by uniqueness of b). So the second proof obligation can be stated without eps.

The kernel refuses e before t: the order of r14-r15 is forced, since the second formula contains the first eps.

**Semantic side (my argument, not needed for the claim).** In any model in which the two Sol statements hold, t and e can be interpreted in exactly one way that makes the starting formulas true. So the two starting formulas make no eps-free statement true that was not already true in all models of the premises. All models on 1 to 3 things agree (K07; that part is a sample).

## "Not needed" (r15-r16)

Two things 0, 1; B(a,b) is a=b; A(a,c) is a=c & a=0. Both premises hold, Sol_a A(a,1) fails (K08).

An observation beyond the page: the general condition would not suffice either. With A(a,c) as a=c, Sol_a A(a,c) holds for every c, but A(a,t(a)) holds of both things (K09). The page does not claim otherwise.

## Ink

Rows r12-r16 were looked at on the row sheet; the formulas agree with the text as read, the struck formula at the end of r13 is replaced by r14. No reading is at stake, so there is no changes.tsv.

## Remaining open

Nothing for R216. The removal of nested eps from a proof belongs to later pages and is not part of this item. The example of r17-r19 is R217, not treated here.
