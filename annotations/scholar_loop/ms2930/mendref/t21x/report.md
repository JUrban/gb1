# Referee's report: the two definitions of infinity (p. 120 r09-r15, p. 124 r09-r23)

**Verdict: stands.** I found no step that fails to follow from what it cites.

## The statement

I read both pages in the photographs. D1 is 120 r10-r12 and 124 r10; D2 is 124 r12-r13; W stands in the ink at 120 r14-r15 and 124 r17 as in the answer (the transcription of 120 r14 has transitivity, the ink does not). Umkeind is defined on p. 123 r16 as unique in both directions, and the answer uses it so.

The pages state definitions, the weakening and, in the footnote, the passage from the second definition to the first. The answer proves these relations (D2 -> D2W -> D1) in every domain. That the ways back need choice is an addition that answers the item, not a sentence of the page.

## The steps that needed care

* **2.5.** The case K(u,w), w≡x gives K(x,w), and then K(x,x) only if K(x,·) is closed under ≡. The text does not say this, but 2.2 and 2.3 give it: some t has J(t,w) and t≡x or K(x,t); then J(t,x), hence K(x,x). It is step K5 of the program. Not a gap.
* **2.6.** Transitivity also needs K transitive (2.3), available.
* **4.** The first n sequences supply at least n different things.
* **5, first model.** F must not be empty to have a last thing. It is not: successors of outside things lie in it.
* **5, second model.** I looked hardest here. Disjointness is proved for every n > m at once, so the hypothesis for (m, n-1) is available, and m < n-1 holds. w≡w' needs W (through 2.2), and w' in L_m needs the closure of L_m; both are named. That no level is empty is proved. The count of 2|F|+1 is right.
* **5, third model.** Short but sufficient. A thing of F has its value in F, since any outside thing is moved by an exchange that fixes F; F is finite and f one-one, so f maps F onto F. A thing of an outside pair has its value outside F, and not in another pair, since exchanging that pair would move the value and not the argument.
* **Jech-Sochor** is cited, not proved; it applies.

## Small inaccuracies, none in a step of the proof

* 2.3 says "the chain (as on p. 125)". The chain of p. 125 r06 starts with a itself; K starts with the J-successors of x, as it must. Only N is formed as on p. 125.
* "The case the footnote leaves out" is said of a footnote in which r19 and r21 are unread. The mathematics does not depend on it.
* `verdict.tsv` gives 14 checks; the program prints 17.

## The programs

`proof/checks/run_all.py` prints 17 lines, all PASS. K01-K03 and K15 are real derivations: the goal is negated, ground instances are formed, and no assignment remains. The premises are the named earlier lines. The finite checks (K05, K06, K12-K14, K16) say how far they go, and the answer says that section 4 and the general part of section 5 rest on argument.

One check tests less than claimed: section 6 says that x+1 *and* 2x are not transitive, and K08 prints this for both, but tests it only for x+1. It is true for 2x (1, 2, 4).

## My own program

`checks/run_all.py` uses none of the first reader's code: 11 checks, all PASS.

* None of D1, D2, D2W has a model among all 50978 total relations on 1-4 things.
* Section 2: statements 2-6 hold in all 1374 relations with W on 1-4 things; without W statement 5 fails. Order and levels hold up on 60 random windows of infinite D2W models.
* Section 3: all strict orders on 1-4 things.
* Section 5: relations fixed by the permutations outside 0-2 atoms; the bound on disjoint levels for |F| = 0-2; symmetric one-one maps on three pairs.
* Section 6: 2x. Section 4: random sequences.

These are finite tests; the infinite statements I checked by reading the argument. No counterexample was found.
