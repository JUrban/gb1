# Referee's report: page 037 r12-r13, every finite number has a next one

**Verdict: stands.**

## The statement

I read r00-r05 and r10-r15 of page 037 and r01-r02, r10-r24 of page 036 in the photographs. The page says: if Phi(0,n), then the number a of the things m with Phi(m,n) stands to n in the relation F(n,a). That is E3, with the same hypothesis, the same conclusion and the same order of letters. The definitions of number, 0, F and Phi agree with the page. In r02 there is bare paper between P and the next stroke, so leaving out the minus of the older reading is right.

The page names no calculus. The answer uses second-order logic and one principle, Ext, for the predicates "equinumerous with P". The page uses it silently when it takes the number to be an extension; the answer says so.

## The steps

* **A1-A4.** Follow. A4 uses Ext.
* **A5.** The relation "R(a,b), or R(a,x') and R(x,b)" is right also when R(x,x'): then no other a has R(a,x'), and the second part is empty. Two partners of one a cannot arise, since b is not x'.
* **A6.** Follows: x is not in P, x' not in P'.
* **B1-B3.** Follow from A4 with A6, with A5, and with emptiness.
* **C1-C3.** Follow. C3 also uses C1 and C2, which the text does not name.
* **D1.** The text argues only from left to right. The converse is C2 (for Phi(m,a)) and C1 (for m = b). Not a gap.
* **D2.** Follows.
* **D3.** Both cases are treated and both contradict the property for a: with p = a in the first, p = q in the second.
* **E2.** The text says "by D1 and D3, N(a) is N(b) without b". The needed fact is not Phi(b,a). It comes from D3 for b, which may be used since Phi(0,b) has just been shown. Correct.
* **E1, E3, G1.** Follow. G1 is the sentence of r17-r18.

I found no step that fails and no case left out. The remarks on what is used silently are correct: numbers as things, induction on properties containing Phi, Ext. The model named for Ext is sound.

## The first reader's programs

All 26 pass. I read `kernel.py` rule by rule: variable conditions in allI and exE, types, substitution, and unfolding of definitions are correct. Theorems come only from the rules; the search program can only fail to find one. K20 and K21 compare the full statement and the axiom, not a sample.

Two checks test less than their lines say. Neither carries the proof.

* **K25** types in the relation F of the infinite number and a chain cut off after 7; it does not compute F from predicates.
* **K26** types in F as the successor on 0..40 and counts. The "so F(n,a) and not F(a,n)" is not tested.

## My own programs (10 checks, all pass)

* **J01-J04.** A second kernel, written by me with another method of normalising, recomputes all 6369 recorded rule steps. The result equals the statement of r12-r13 as I typed it from the page. The only axiom used is Ext, also typed by me.
* **J05-J07.** C1-C3, D1-D3 and the set step of E2, for F as an arbitrary relation and Phi computed through all predicates: all relations on 1..3 things, and on 4 things all one-one ones (for C1-C3 and D2 also an eighth of the others). Without B2, D1 fails for some F; without B3, D3 does.
* **J08.** A5 and A6 with the two named relations, for every R on 3 x 3 things.
* **J09.** The statement itself in 5040 countable models of Ext, in which the numbers are assigned to sizes in arbitrary one-one ways: true for all 45360 finite n tried. The converse F(a,n) is always false, and the statement fails for the infinite number.
* **J10.** On finite domains, where Ext cannot hold, the statement fails for many numberings from 2 things on (4 of 8 on 2 things). So Ext is needed; this is no counterexample.

I found no counterexample.
