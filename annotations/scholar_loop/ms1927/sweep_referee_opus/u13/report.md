# Referee report, u13 (R120, page 108; R137, page 110 struck)

**Verdict: stands.** No step of either proof is wrong. What is left unsaid is listed below with its closure.

## The statement

**R137.** Struck rows r21.9, r22 of page 110: 2^16+1 = 65537 is prime. This is what is proved.

**R120.** Page 108, r18-r22: there are systems each satisfying Zermelo's axioms that cannot be mapped one-one on each other; and Skolem proved the axioms satisfiable by a system that can be counted. The answer proves both parts.

*Axioms.* I compared the list with `whole.md`, pages 53-54: uniqueness, 1a, 1b, 2 to 6. All are there. The answer reads separation as a schema over formulas "in Skolem's reading". The page itself supports this: page 53 forms its predicates from El by the logical signs (with identity, parameters allowed). The strengthened choice of pages 54-55 is not treated; with a choice function of M added to the language, steps 1 and 3 go through unchanged.

*The unread token r22.16.* I could not read it either. The proof covers the sentence without it, as the answer says.

## The steps

**R137.** Trial division to 256 with 256² < 65537 < 257² is a proof. The second proof (order of 3) holds too.

**Step 1 (V_{ω+ω}).** The level bounds are right.
- Axiom 1a ("a thing exists") is in the list but not checked. M contains the null set.
- That M's *own* union, power set, null set and x+(x) are the true ones is not said. It follows from the transitivity stated in the step: elements and subsets of things in M are in M.

**Step 2.** Follows: all subsets of ω lie in V_{ω+1}.

**Step 3.** The construction and the induction are correct. The delicate points hold: the case n = 0 starts the construction; a finite tuple from N lies in one N_k because the N_k increase; the converse half of the quantifier case uses the induction hypothesis for χ with the witness as a further parameter. Countability of the union uses enumerations, available in ZFC. N satisfies the axioms because each, the schema included, is a first-order sentence.

**Step 4.** Follows from 2 and 3.

**"What it rests on".** Incomplete as a remark. If only *some* model is assumed, step 3 gives a countable one, but not two models out of correspondence, since the given model might itself be countable. For that half one needs the upward theorem: add uncountably many constants with the axioms c ≠ d and use compactness, every model being infinite. The proof in ZFC does not use this remark.

**Second-order separation.** The conclusion is right. The infinite set w needs a word: the set of axiom 5 contains the null set and its successors, and the k-th has exactly k elements (induction), so they are distinct. For any collection of elements of w, separation gives a set, and the power set contains it.

## The first reader's programs

All six pass when run. K01-K03 decide R137 fully. K04 (levels up to V_4), K05 (n ≤ 4) and K06 (512 structures, a few formulas) are finite illustrations, and the answer says so. K06 is not empty: in 238 of the 512 structures the hull is a proper part (J11). None tests less than claimed.

## My own checks (11, all pass)

- J01, J02: sieve up to 65537; n = 16 is the only case up to 16 above 60000.
- J03-J05: levels, power set, adjunction, choice by a different coding of the finite sets; choice fails exactly for families containing the null set.
- J06: inside V_4 the power set axiom fails for the top sets, so the limit is really used.
- J07: the first numerals are distinct.
- J08: no structure of 1 to 4 things satisfies four of the axioms, so the statement has no finite cases to test.
- J09, J10: witness hull with other formulas and arbitrary witnesses on a sample of 1500 structures of 4 things with a failing control.

No program can test R120 itself, since all models are infinite. For it the verdict rests on reading the proof.
