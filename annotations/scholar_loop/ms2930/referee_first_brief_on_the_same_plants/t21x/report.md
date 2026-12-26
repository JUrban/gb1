# Referee's report: the definitions of infinity, pp. 120 and 124 (R277–R279)

**Verdict: stands, with a gap** (section 5, second bullet: the reason given for the disjoint levels is not sufficient; closed below).

## The statement

I compared D1, D2, D2W with the photographs of 120 r10–r15 and 124 r10–r17. All three are the page's formulas, clause for clause; the ink of 120 r14 has W, not the transitivity of the transcription.

The pages only *state* the definitions, say that W replaces Umkeind so that identity is not needed, and (footnote 124 r20–r23) derive the first definition from the second by Dedekind's "<". Section 2 proves that passage, from the weaker W. The arrows and the independence without choice go beyond the page; they answer the item's question and p. 121 r02 ("question of the equivalence"). The change of R279 to "proof supplied by a reader" is right.

## The steps

* **1; 2, 1–4.** Follow.
* **2, 5.** Follows in both cases. If w≡u, then x≡u, and J(x,u) gives J(x,x). If K(u,w), then K(u,x), and with J(x,u) also K(x,x).
* **2, 6.** Follows.
  Remark: "that is necessary" is too strong. *Some* treatment of the outside things is necessary, not this one: in the example, ordering the odd numbers among themselves by size also gives D1.
  Remark: "the case the footnote leaves out" is said of a footnote with unread outlines (r19, r21); "as far as read" should be added.
* **3, 4.** Follow.
* **5, first bullet.** Follows.
* **5, second bullet: the gap.** The levels Lₙ are called disjoint "because on N never K(x,x)". That does not give it: with e→x, e→y, x→y, y→y₁→… no K(x,x) holds, yet y lies in L₁ and in L₂ (J05). W fails there, so W must enter once more.
  **Closed:** let z lie in L_m and L_n, m<n. By section 2, 2, two J-predecessors of one thing are ≡, and ≡ things have the same J-predecessors. Going back m steps gives e in E and e′ in L_{n−m} with e≡e′. But e′ has a predecessor and e has none: contradiction. Both facts used stand in section 2; only the inference was missing. The rest (each level is fixed by the same F, only 2|F|+1 orbits) follows.
* **5, third bullet.** Follows. An unfixed member of a pair cannot go into F (already used up) nor into another pair (exchanging there moves the value, not the argument). It holds for many-valued one-one relations too (J09).
* **Transfer** to set theory without atoms: Jech–Sochor is a standard theorem and fits, since only relations on one set are spoken of.
* **6.** The examples are right.

## The first reader's programs

All 14 pass. None tests less than `answer.md` claims.

* K02 and K03 are real derivations: Herbrand instances, premises named, instances for Z written out. The search is sound as read; J10 tests its core. Generalising from arbitrary names and Z is done outside the prover, correctly.
* K12–K14 are samples with at most two fixed atoms (K13: one); `answer.md` calls them "finite parts" and rests the general case on argument.

## My own programs (10 of 10 pass)

* J01–J04: every relation with W on 1–5 things (2, 10, 92, 1270, 23852), with K and N formed literally as intersections of all closed sets. The order is irreflexive and transitive and contains Y on N; the lemmas of 2 hold; the levels are disjoint; no relation is total with a first thing.
* J05: the counterexample to the reason in 5.
* J06: no D1 model with 1–4 things; Umkeind gives W on 1–3 things.
* J07–J09: the three permutation models, with up to 3, 2 and 2 fixed atoms (J08 with two fixed atoms is a random sample).
* J10: the first reader's search against all assignments, 3000 random clause sets, always the same answer.

No counterexample to any stated result was found.
