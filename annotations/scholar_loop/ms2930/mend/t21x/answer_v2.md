# The two definitions of infinity in infinite domains (p. 120 r09–r15, p. 124 r09–r23; R277–R279)

**Item.** What do the definitions do in infinite domains, and how do they hang together?

* **D1** (120 r10–r12, 124 r10): some Y is irreflexive, transitive, and ∀x∃y Y(x,y).
* **D2** (124 r12–r13): some Y is Umkeind, ∀x∃y Y(x,y), ∃y∀x ¬Y(x,y).
* **D2W** (120 r14–r15, 124 r17): D2 with W in place of Umkeind; W: Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y).

I looked at both pages: 120 r14–r15 and 124 r17 show W, and 120 r12 has one round bracket before the square one. No new reading is at stake.

**Outcome.** D2 → D2W → D1 → "not finite" holds in every domain, without choice. With countable choice all four say the same. Without choice no arrow can be reversed.

## 1. D2 → D2W (K01)
If Y(x,u) and Y(y,u), then x = y, so Y(v,x) gives Y(v,y).

## 2. D2W → D1 (K02: 27 steps, each checked by program)
No numbers, no identity and no choice are used, only predicates definable on the second stage.

1. x≡y: x and y have the same Y-predecessors. By W, any two predecessors of one thing are ≡.
2. J(x,u): some w≡x has Y(w,u). So Y → J. J does not change when x or u is replaced by an ≡ thing. J(x,u) & J(y,u) → x≡y.
3. K(x,v), the chain (as on p. 125): v has every property Z that belongs to all u with J(x,u) and passes along J. K is transitive (put K(x,·) for Z). If K(x,v), then J(w,v) for some w with w≡x or K(x,w).
4. E: the things without predecessor. N: the chain that starts from E, E included.
5. On N never K(x,x), by induction. Nothing in E is in any chain. Let J(x,u) and K(u,u). By 3 some w has J(w,u) and w≡u or K(u,w); by 2, w≡x. Either way K(x,x).
6. Put **x<y :↔ (N(x) & K(x,y)) or (¬N(x) & N(y))**. This is irreflexive (5) and transitive (N is closed under K). It has no last thing: for x in N take a Y-successor, for x outside N anything in E. On N, Y(x,y) → x<y.

For a one-one Y this is the passage of the footnote on p. 124, Dedekind's "<", with the case the footnote leaves out: the things outside the chain are put below it. That is necessary: for "even x → x+2, odd x fixed" the bare chain order is not irreflexive (K11).

## 3. D1 → not finite (K03)
Induction over finite sets S, for Y irreflexive and transitive: S is empty or has an m with Y(m,z) for no z in S. Add a. If S was empty, take a. If Y(m,a), take a, since Y(a,z) would give Y(m,z). Otherwise keep m. For S = the whole domain this contradicts ∀x∃y Y(x,y). By 1 and 2, D2 and D2W have no finite model either.

## 4. Not finite → D2, with countable choice (by hand)
For every n there is a one-one sequence of n things. Choose one for each n, write them one after another and drop repetitions: this gives x₀, x₁, … all different. Let Y lead from xₙ to xₙ₊₁ and from every other thing to itself. This is one-one and total, and x₀ is no value (pattern: K11). Dependent choice (lecture account) is more than is needed.

## 5. Without choice no arrow reverses (by hand; finite parts K12–K14)
Permutation models with atoms as the domain; every relation is unchanged by the permutations that fix a finite set F of atoms. Passage to set theory without atoms: Jech–Sochor (cited).

* **Not finite, but not D1.** All permutations. If a, b lie outside F and Y(a,b), exchanging them gives Y(b,a), hence Y(a,a). So successors of things outside F lie in F. F has a last thing m (section 3); its successor a is outside F, a successor of a is in F, and it follows m: contradiction.
* **D1, but not D2W.** Atoms ordered like the rationals, order-preserving permutations. "<" gives D1. Suppose some Y satisfies D2W, and let F belong to Y. With ≡, J and E as in section 2, let L₀ = E and Lₙ₊₁ = the J-successors of Lₙ (each step: K15; the disjointness on small relations: K16).
  * *No Lₙ is empty.* E is not, by the third clause of D2W; and a Y-successor, which exists by the second clause, is a J-successor (section 2, 2).
  * *Each Lₙ is closed under ≡.* L₀: a thing with the same predecessors as one that has none has none. Lₙ₊₁: J(x,u) and u≡v give J(x,v) (section 2, 2).
  * *Lₘ and Lₙ have no thing in common for m < n*, by induction on m. m = 0: a thing of Lₙ has a J-predecessor, hence by the definition of J a Y-predecessor, so it is not in E. From m to m+1: let u be in Lₘ₊₁ and in Lₙ, m+1 < n. Then J(w,u) for some w in Lₘ and J(w′,u) for some w′ in Lₙ₋₁. By section 2, 2 (J(x,u) & J(y,u) → x≡y, which rests on W) w≡w′, so w′ too is in Lₘ. But m < n−1, and Lₘ and Lₙ₋₁ have nothing in common: contradiction. (Without W this fails: for n → n+1, n+2 on the numbers L₁ = {1,2} and L₂ = {2,3,4}, K17.)
  * *Contradiction.* Each Lₙ is defined from Y alone, so it is unchanged by the order-preserving permutations that fix F, and is a union of some of the 2|F|+1 points and stretches determined by F. Of non-empty, pairwise disjoint unions of these there are at most 2|F|+1, but there is an Lₙ for every n.
* **D2W, but not D2.** Atoms in pairs P₀, P₁, …; exchanges within pairs. Joining each member of Pₙ to both of Pₙ₊₁ gives D2W. For a one-one f, let F consist of whole pairs. Then f maps F into, so onto, F, and each other pair onto itself: every thing is a value.

So W really weakens the demand.

## 6. Structures given by rules
A complete decision procedure for the numbers with + confirms (K07–K11): x<y (D1, not W); x+1 and 2x (D2, D2W, not transitive); the pairs (D2W, not Umkeind).

## Status
R277, R278: unchanged.
R279: **stated, proof supplied by a reader**. The ink has W correctly on both pages, so the paper needs no repair, and neither page gives a proof.

**Resting on argument alone:** section 4 and the general part of section 5. The unfolding of K and N and the predicates put for Z are written out in `checks/derivation.py`.
**Open:** nothing in the item. The words 124 r19, r21 are unread; nothing here depends on them.
