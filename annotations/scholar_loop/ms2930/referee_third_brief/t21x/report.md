# Referee report: the two definitions of infinity (R277–R279)

**Verdict: stands, with a gap.** The gap is in section 5, second bullet. I can close it from the proof's own step 2.2.

## The statement
I compared the photographs of p. 120 r09–r16 and p. 124 r09–r23. D1, D2 and D2W are the page's formulas. W stands in the ink on both pages, and 120 r12 has no surplus round bracket. Umkeind means one-one in both directions (p. 123 r16), so in D2 Y is a function, as section 5 assumes. The pages give the definitions and say that the passage D2 → D1 is Dedekind's "<". The rest is the reader's answer to the open question, not a claim of the pages.

## The steps
**Section 1** follows.

**Section 2** follows throughout. In step 5 the case K(u,w) needs that K(x,·) does not change under ≡; 2.2 and 2.3, both cited, give it.

**Section 3** follows; the case z = a uses irreflexivity, a hypothesis there. **Section 4** follows.

**Section 5, first bullet** follows. F is not empty, since things outside F have their successors in it.

**Section 5, second bullet: the reason does not give the claim.** The levels L₀ = E, Lₙ₊₁ = J-successors of Lₙ are called pairwise disjoint "because on N never K(x,x)". Irreflexivity does not give this:

* Three things, a→b, a→c, b→c: K is irreflexive, yet c lies in L₁ and in L₂ (J05).
* It fails inside the ordered model itself. Fix one atom f; let every x ≤ f lead to all atoms above f, and every x > f to all greater atoms. This is symmetric, total, irreflexive, transitive and has first things, but L₁ = L₂ = … = all atoms above f (J06). So here the cited reason holds and there are only two different levels, hence no contradiction.

What is missing is W, through step 2.2: J(x,u) & J(y,u) → x≡y.

*Closing it.* Every level is closed under ≡: E by definition, the others because J does not change when u is replaced by an equivalent thing. Suppose u is in Lₘ and Lₙ with m < n. If m = 0, u has no Y-predecessor, hence no J-predecessor, against n > 0. If m > 0, u has J-predecessors p in Lₘ₋₁ and q in Lₙ₋₁. By 2.2 p≡q, so p is in Lₙ₋₁ too. Descend to m = 0. So the levels are disjoint. The bullet's counting argument then goes through.

*Does the result rest on it?* "Without choice no arrow can be reversed" is one of the three sentences of the Outcome and stands in `verdict.tsv`. This bullet is the only proof given for the arrow D2W → D1. I therefore count it as carrying. The item's wording leaves room for doubt here: if one takes the result to be only the implications, the role of choice and the rule-given examples, the bullet is a supplement and the verdict would be "stands". Even the non-reversal between the page's D1 and D2 survives without it, since the third bullet's model has D1 (by section 2) and not D2.

**Section 5, third bullet** follows.

**Section 6** is right.

## The programs
All 14 checks pass. The 27 steps of K02 are real derivation checks from named premises. K12–K14 are finite parts and are called so. One check tests less than its line says: K08 announces that transitivity fails for x+1 and for 2x, but the program looks only at x+1. The claim is true (1, 2, 4). No program tests the disjointness of the levels: K13 only finds no D2W among relations with at most one fixed atom.

## My own programs
`checks/run_all.py` uses none of the reader's code; 10 of 10 checks pass. It tests:

* D1, D2, D2W on all 66066 relations on 1–4 things: no model.
* Section 2 on all 1374 relations with W there, and on 3000 random ones on 5–9 things.
* Disjointness of the levels with W, and its failure without.
* The first and third model in small windows, and the rule-given examples below 12.

I found no counterexample to any result. The infinite models rest on argument.
