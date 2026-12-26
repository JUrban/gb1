# Referee's report on R061 (page 24, r05–r11)

**Verdict: stands, with a gap.** The result is right; step 3 (d), on which it rests, does not follow from its reason. I can close it.

## The statement

It is the page's. Page 24 r05–r08 and r11 say that adding II, III, IV makes no further formulas built with → alone derivable than those from I. `answer.md` proves this for substitution and detachment, the rules of the notes. The axioms are those of page 22. I looked at the photographs: r12 ends in A∼B, and the fourth line of I is (B→C)→((A→B)→(A→C)). Both corrections are in the ink.

## The gap: step 3 (d)

To get z from X∨Y, X→Z, Y→Z, the text takes d_p = (T(X)⇒p)→((T(Y)⇒p)→p) "and so, with z put for the variable p, also (T(X)⇒z)→((T(Y)⇒z)→z)". This fails twice.

1. *The substitution does not give that formula.* P contains all variables of the derivation, so p may occur in T(X) or T(Y), and is then replaced there too. Take X = A, Y = B, Z = A→B, P = {A,B}. Putting z for A in d_A gives (z→z)→((B→z)→z); putting z for B in d_B gives (A→z)→((z→z)→z). Neither is the formula wanted (J05).
2. *The substitution is not allowed.* In (d), as used for III 3, X∨Y is a premise, to be removed by the deduction theorem. One may not substitute in a premise. In the same example, with A true and B false, d_A and d_B are true and the substituted d_A is false (J05). A variable foreign to X and Y does not help: d_C does not yield d_B for X = A, Y = B (J06).

Without (d), derivations that use III 3 are not covered.

**Closing it.** Step 2 already has what is needed: z has the form c₁,…,cₖ ⇒ q with q in P. Use d_q itself, without substitution. Take c₁,…,cₖ as further premises.

* From the premises T(X), the member T(X)⇒z of T(X→Z) gives z, and with the c's gives q. By the deduction theorem we have T(X)⇒q.
* Likewise T(Y)⇒q.
* Detach both from d_q: this gives q.
* Remove c₁,…,cₖ: this gives z. ∎

The rest of the proof uses only the statement of (d) and goes through unchanged. The variable must be the last one of z: with the other variable the derivation fails in 890 of 10648 small cases (J08); with the right one it never fails there (J07).

## The other steps

* **0.** The distribution formula does follow from I 2, I 3, I 4. Sound.
* **1, 2.** Sound. P is finite and contains every variable of the instances used.
* **3 (a), (b), (c), 4, 5.** Sound, except that III 3 in step 4 rests on (d).
* **Sharper than the page.** The result of the item does not rest on it. It is mended with (d).

## The first reader's programs

All 11 checks pass (33 s). I found none that tests less than `answer.md` says: the judge accepts only axiom instances, detachments and declared premises, and the bounds are stated.

One discrepancy matters. The program does not carry out (d) as written. `cases()` in `conserv.py` picks d_q for the last variable q of z and abstracts c₁,…,cₖ, which is the mended argument. So K03, K05, K06 and K08 support the result, and do not support the reason printed in the text.

## My own checks

Ten checks, all passing, without the first reader's code.

* J02, J03: every →-formula in A, B up to 5 arrows and in A, B, C up to 4 arrows is either derivable from I (by a separate decision procedure) or fails in an ordered model of up to 4 points in which I–IV hold (J01).
* J04: 3507 members of T(axiom instance) are derivable from I.
* J05–J08: step (d), as written and mended.
* J09: three rounds of detachment on 1790 axiom instances; all members of T of the 681 new formulas are derivable from I.
* J10: with A∼C in r12 the statement would be false.

These tests are bounded; the general statement rests on the mended proof.
