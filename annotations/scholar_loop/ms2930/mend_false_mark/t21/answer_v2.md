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

## 3. D1 → not finite (K03, K15, K16)
Induction over finite sets S, for Y irreflexive and transitive: S is empty or has an m with Y(m,z) for no z in S. Add a thing a.
* S was empty: take a. The only z in the enlarged set is a, and Y(a,a) is false because Y is irreflexive.
* Y(m,a): take a. For z in the old S, Y(a,z) would with Y(m,a) give Y(m,z) by transitivity, against the choice of m. For z = a, Y(a,a) is false because Y is irreflexive.
* Not Y(m,a): keep m. For z in the old S, Y(m,z) is false by the choice of m; for z = a by the case.

If the whole domain were finite, take it for S. It is not empty (the calculus presupposes at least one thing: lecture account, p. 068), so it has a last thing m, which contradicts ∀x∃y Y(x,y). By 1 and 2, D2 and D2W have no finite model either.

## 4. Not finite → D2, with countable choice (by hand)
For every n there is a one-one sequence of n things. Choose one for each n, write them one after another and drop repetitions: this gives x₀, x₁, … all different. Let Y lead from xₙ to xₙ₊₁ and from every other thing to itself. This is one-one and total, and x₀ is no value (pattern: K11). Dependent choice (lecture account) is more than is needed.

## 5. Without choice no arrow reverses (by hand; finite parts K12–K14)
Permutation models with atoms as the domain; every relation is unchanged by the permutations that fix a finite set F of atoms. Passage to set theory without atoms: Jech–Sochor (cited).

* **Not finite, but not D1.** All permutations. If a, b lie outside F and Y(a,b), exchanging them gives Y(b,a), hence Y(a,a). So successors of things outside F lie in F. F has a last thing m (section 3); its successor a is outside F, a successor of a is in F, and it follows m: contradiction.
* **D1, but not D2W.** Atoms ordered like the rationals, order-preserving permutations. "<" gives D1. In a D2W model let L₀ = E and Lₙ₊₁ = the J-successors of Lₙ. These are infinitely many non-empty, pairwise disjoint sets (by 2). Each is a union of some of the 2|F|+1 points and stretches determined by F: impossible.
* **D2W, but not D2.** Atoms in pairs P₀, P₁, …; exchanges within pairs. Joining each member of Pₙ to both of Pₙ₊₁ gives D2W. For a one-one f, let F consist of whole pairs. Then f maps F into, so onto, F, and each other pair onto itself: every thing is a value.

So W really weakens the demand.

## 6. Structures given by rules
A complete decision procedure for the numbers with + (from 0 on) confirms: x<y (D1, not W: K07); x+1 and 2x (D2, D2W, neither transitive: K08, K17); the pairs (D2W, not Umkeind: K09). Transitivity fails by hand too: x+1 leads from 0 to 1 and from 1 to 2, but not from 0 to 2; 2x leads from 1 to 2 and from 2 to 4, but not from 1 to 4. K10 and K11 decide that the orders written there for the pairs and for the example of section 2 satisfy D1.

## Status
R277, R278: unchanged.
R279: **stated, proof supplied by a reader**. The ink has W correctly on both pages, so the paper needs no repair, and neither page gives a proof.

**Resting on argument alone:** section 4 and the general part of section 5. The unfolding of K and N and the predicates put for Z are written out in `checks/derivation.py`.
**Open:** nothing in the item. The words 124 r19, r21 are unread; nothing here depends on them.
