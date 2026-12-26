# Replacement of parts, contexts of any depth (R150, R168)

**Item.** If 𝔄 is transformable into 𝔅 (𝔄 ~ 𝔅 provable) and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄, then 𝔖 is transformable into 𝔗, for every 𝔖 (p. 65 I; p. 71 r05-r14).

**Outcome.** Proved for contexts of any depth, with quantifiers, under two conditions which p. 71 does not write out. The induction is a hand proof. Its calculations are checked by program, and the derivations it yields were checked line by line for about 5,000 contexts.

## Statement

A context K is a formula with a place-holder H, or H(t₁,…,tₙ), at one or more places. K[𝔄] has 𝔄(t₁,…,tₙ) at each of them. The displayed letters a₁,…,aₙ include every free letter of 𝔄, 𝔅 that K binds. Free and bound letters are distinct.

**Theorem.** If 𝔄 ~ 𝔅 is derivable, and K[𝔄] and K[𝔅] are formulas in the sense of p. 63 r17-r21, then K[𝔄] ~ K[𝔅] is derivable by the rules of p. 63.

The replacement may be made at all places ("überall") or only at some: the places left alone simply belong to K.

## Proof (induction on the number of logical signs of K)

Write F, G for K[𝔄], K[𝔅]. The only identical formulas used are the 13 listed in `checks/calculus.py` (K01).

0. *No H in K.* F and G are the same formula; F ~ F.
1. *K is H.* F ~ G is the premise. If K is H(t₁,…,tₙ) with free letters t, put them for a₁,…,aₙ in the premise (p. 63 r13). This is allowed because the premise is a derived formula.
2. *K = ¬K₁.* From F₁ ~ G₁, by (A~B)→(¬A~¬B) (r11) and detachment.
3. *K = K₁ & K₂.* From F₁ ~ G₁, by r09, F₁&F₂ ~ G₁&F₂. Then G₁&F₂ ~ F₂&G₁ (commutativity), F₂&G₁ ~ G₂&G₁ (r09), G₂&G₁ ~ G₁&G₂. Transitivity joins the four.
4. *K = K₁ ∨ K₂.* The same with r10.
5. *K = K₁ → K₂.* F₁→F₂ ~ ¬F₁∨F₂ (p. 65 r11), then cases 2 and 4, then back.
6. *K = K₁ ~ K₂.* By p. 65 r13 this is (K₁→K₂)&(K₂→K₁); cases 5 and 3.
7. *K = (x)K₁(x).* Take a free letter a that occurs nowhere in K, 𝔄, 𝔅. K₁(a) has one sign fewer, and K₁(a)[𝔄], K₁(a)[𝔅] are again formulas, so F₁(a) ~ G₁(a) is derivable. Hence F₁(a)→G₁(a); with (x)F₁(x)→F₁(a) the chain gives (x)F₁(x)→G₁(a). The letter a is not in the front member and x is not in G₁(a), because a was put for x throughout K₁(x). The schema gives (x)F₁(x)→(x)G₁(x). The converse is got likewise from G₁(a) ~ F₁(a), and the two are joined.
8. *K = (Ex)K₁(x).* The same with G₁(a)→(Ex)G₁(x) and the second schema. ∎

Rests on my argument alone: that these cases exhaust the formulas (p. 63 r17-r21), and that a new letter can always be found.

**The propositional calculus alone (p. 65)** needs no derivation. For each of the 16 two-place truth functions, equal values put in give equal values out (K02, complete). So by the same induction (𝔄~𝔅)→(K[𝔄]~K[𝔅]) is an identical formula, here even as an implication. K03 says the same in another way: for fixed other letters K is one of four functions of the value put in, and these four are closed under all connectives.

## What the program did

`calculus.py` holds a checker for the rules of p. 63 and, apart from it, a builder that carries out cases 0-8.

* Propositional: all 1,471 contexts in H, C up to depth 2; 99 with further letters; 150 random ones of depth 5 to 7 (K04-K06).
* With quantifiers: 3,286 contexts up to depth 3, and 150 random ones of depth 5 to 7 with a two-place H; every case occurs (K07-K11).
* Spoiled derivations are refused (K12).

These runs are a test of the proof, not a substitute for it.

## The conditions

1. **𝔄 transformable into 𝔅.** Without it the sentence is false: 𝔖 = 𝔄, 𝔗 = 𝔅 (K13). I looked at r05-r09. The sentence begins "kommt 𝔄 an einer oder mehreren Stellen in 𝔖 vor"; the insertion above it says only "als Bestandteil im Sinne des Aussagenkalküls". No condition is written. The struck passage before r09.1 I cannot read. The reading stands and the omission is the paper's.
2. **𝔗 must be a formula (r13-r14: x not in 𝔅(a)).** (Ey)R(y,a) ~ (Ex)R(x,a) holds, but behind (x) it would give (x)(Ey)R(y,x) ~ (x)(Ex)R(x,x), which two things refute (K14). The condition is written on p. 69 r26 and p. 70 r02, not on p. 71. If it fails, rename the bound letter first (p. 66; K15).
3. Behind a quantifier this is a rule for *provable* equivalences. (𝔄(a)~𝔅(a))→((x)𝔄(x)~(x)𝔅(x)) is refuted by two things (K16).

## Status

* R150: `stated, proof supplied by a reader`.
* R168: stays `proved on the page with a repair`. The page has the cases &, ∨, ¬ and (x). Supplied are condition 1, the second member, → and ~, (Ex), and the induction; condition 2 should be added to the note.

Page 65 has only the heading "Ersetzungsregeln" and "ersetzbar durch"; `lecture_v3.md`, line 167, says that it has the condition, which is true only in the sense of "ersetzbar".

**Open:** nothing in the mathematics; the struck passage in r09 is unread.
