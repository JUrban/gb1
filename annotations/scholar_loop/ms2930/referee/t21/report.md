# Referee's report: the two definitions of infinity (pp. 120, 124; R277-R279)

**Verdict: stands.** Certainty 95.

## The statement
I compared D1, D2, D2W with the photographs. 120 r10-r12 and 124 r10 are D1; 124 r12-r13 is D2; 120 r14-r15 and 124 r17 both show W with four quantifiers and three premises. Umkeind is one-one in both directions (c30 `proofs.md`, page 123). So the definitions are the page's.

The page only defines, and hints at D2 -> D1 in the footnote of p. 124. The comparison in infinite domains is what the item asks for, not a sentence of Bernays. The answer says so, and its new status for R279 is right.

## The steps
* **Section 1.** Correct.
* **Section 2, steps 1-4.** Correct.
* **Step 5.** "Either way K(x,x)" is short. It needs that K(x,w) and w≡x give K(x,x). This follows from 3 and 2, and is K5 in `derivation.py`. If w≡u, then u≡x and J(x,x). If K(u,w), then K(x,u), K(u,w), so K(x,w), so K(x,x). No gap.
* **Step 6.** Irreflexive, transitive and without last thing in all cases: x in N; x outside, y in N; y outside N is below nothing outside. E is not empty by the third clause.
* "The chain as on p. 125": there the chain contains its starting thing; K(x,.) starts with the successors. Wording only.
* **Section 3.** Correct for a non-empty domain.
* **Section 4.** Correct. One countable choice is enough. The lecture account's "needs dependent choice" (part on p. 121) should therefore be weakened.
* **Section 5, first model.** Correct. If F is empty, the contradiction comes at once.
* **Second model.** Correct; the disjointness, given only as "by 2", I closed: each layer is closed under ≡. If u lies in L_n and L_m, 0<n<m, its J-predecessors in L_(n-1) and L_(m-1) are ≡, so these two layers meet; going down, a thing of E would have a J-predecessor, hence a Y-predecessor. Layers are not empty by totality, and fixed by every permutation that fixes F and preserves the order.
* **Third model.** Correct, but compressed. For a in F, f(a)=b outside F: exchanging b's pair gives a second value. So F goes into F, and onto it, being finite. For a outside F the value is then not in F, and a value in another pair is excluded by the same exchange. A pair mapped one-one into itself is mapped onto itself. It holds even if Y may have several values (J09).
* The transfer to set theory without atoms (Jech-Sochor) is a standard theorem and applies: only relations on one set are concerned.
* **Section 6.** True.

## The programs
As handed in, `proof/checks/run_all.py` **does not start** in my folder: it looks for `proof/tools/logic.py`, which was not copied. With the given `tools/` put on the path (no file changed) all 14 checks pass, in 17 seconds.

* K01-K03 are real derivations: ground instances and a search for a truth assignment, no equality built in. The second-order moves (Z put in for K, N) are written by hand in the program, correctly, and the answer says so.
* **K08 tests less than it says**: "transitivity does not [hold]" is printed for y=x+1 and y=2x, but the program looks only at y=x+1. The claim is true (1,2,4; J07).
* K12-K14 treat at most two, one and one fixed things; the answer calls them "finite parts" and rests the general case on argument.

## My own attempt to break it
`checks/run_all.py`, 9 checks, all my own code:

* no model of D1 or D2W among all 66066 relations on 1-4 things;
* steps 2, 3, 5, 6 and the disjoint layers on all 1374 relations with W on 1-4 things and on 3000 random ones on 5-9 things; without W they fail;
* the order for 108 one-one maps n -> n+d(n mod m) of the numbers in a window, 56 of them with things outside the chain;
* the key steps of the first and third model on all invariant relations of small samples.

No counterexample. The second model's general argument, section 4 and the transfer theorem I checked by hand only.
