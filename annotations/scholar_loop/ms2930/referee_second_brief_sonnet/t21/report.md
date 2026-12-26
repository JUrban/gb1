# Referee report: the two definitions of infinity (pp. 120, 124)

**Verdict: stands.** One side remark is too wide and two program checks test a little less than the text says. Neither carries any step of the proof.

## The statement

It is the page's. I compared with the photographs: p. 120 r10-r12 and p. 124 r10 give D1; p. 124 r12-r13 gives D2; p. 120 r14-r15 (W, one thing that is no value, totality) and p. 124 r17 give D2W. `Umkeind` is not spelled out in the answer; p. 123 (as read by the ledger reader) makes it one-oneness in both directions. Section 1 uses one direction only, and the models of sections 4 and 5 use functions, so either reading is served. The chain D2 -> D2W -> D1 -> not finite, the converse under countable choice, and the three countermodels answer how the definitions hang together. Section 6 treats rule-given structures by examples.

## Doubtful steps

* **2.5**: the case K(u,w) with w equivalent to x needs K to respect equivalence in its second place. The answer does not say so. It follows from step 3 and J(x,u) respecting equivalence in u, and `derivation.py` proves it (K5). No gap.
* **2, remark "for a one-one Y this is the passage of the footnote"**: too wide. All things without predecessor are equivalent, so with two of them J differs from Y. For x -> x+2 the constructed order has 0<3, while Dedekind's chain order does not (J04). It agrees with the footnote when exactly one thing is no value. The order is still a D1 order.
* **5, D1 but not D2W**: disjointness of the layers "by 2" also needs each layer closed under equivalence. This holds (E by definition, later layers by invariance of J).
* **5, other two models**: checked by hand. In the first, a last thing of F exists because F cannot be empty. In the third, the image of F is F and each other pair goes onto itself. Jech-Sochor is cited for the transfer; these statements are of the kind it covers.
* **3, 4**: correct as written.

## The first reader's programs

All 14 checks pass. K01-K03 are real derivations by a ground-instance prover, with the second-order introductions and eliminations written by hand; I read them and found them legitimate. I did not audit the prover or the Cooper procedure for soundness beyond reading them. K04 is a weak control ("not shown" is no disproof). K05, K06, K12-K14 test what they say.

* **K08** reports "transitivity does not [hold]" for x+1 and 2x but tests it for x+1 only. The claim is true (1, 2, 4).
* **K10** says "the constructed order" satisfies D1, but the order is written by hand and not derived from the chain. It is the right one (J05, on a cut of 20).

## My own checks (`checks/run_all.py`, 6 of 6 pass)

* J01: all relations on 1-4 things: no D2W and no D1 model.
* J02: the claims of steps 2.1-2.6 and disjointness of the layers, with K and N as literal intersections over all subsets, on all 1374 W-relations on 1-4 things and 3000 random ones on 5-9.
* J03: the lemma of section 3 on 1-5 things.
* J04, J05: the two points above.
* J06: the first countermodel with three fixed atoms (the first reader had two).

Finite tests cannot test the infinite statement itself (D2W -> D1 has an empty hypothesis there); for that the verdict rests on reading the proof and on the lemmas in J02.
