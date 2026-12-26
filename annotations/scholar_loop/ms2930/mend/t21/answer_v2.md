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
* **D1, but not D2W.** Atoms ordered like the rationals, order-preserving permutations. "<" gives D1. In a D2W model let L₀ = E and Lₙ₊₁ = the J-successors of Lₙ. These are infinitely many non-empty, pairwise disjoint sets (by 2). Each is a union of some of the 2|F|+1 points and stretches determined by F: impossible.
* **D2W, but not D2.** Atoms in pairs P₀, P₁, …; exchanges within pairs. Joining each member of Pₙ to both of Pₙ₊₁ gives D2W. For a one-one f, let F consist of whole pairs. Then f maps F into, so onto, F, and each other pair onto itself: every thing is a value.

So W really weakens the demand.

## 6. Structures given by rules
Domain: the numbers 0, 1, 2, …. Each clause named here is also decided by a complete decision procedure for the numbers with + (K07–K09); the four counterexamples are recomputed in K15.

* **Y(x,y) :↔ x<y: D1, not W.** Irreflexive, transitive, x<x+1. W fails for x=1, y=0, u=2, v=0: 1<2, 0<2 and 0<1, but not 0<0.
* **y=x+1 and y=2x: D2 and D2W, not transitive.** Every x has exactly one successor, different x have different ones, and 0 is no x+1, 1 is no 2x: this is D2, and D2W by section 1. Transitivity fails for x+1 at 0, 1, 2 (2 is not 0+1) and for 2x at 1, 2, 4 (2=2·1, 4=2·2, but 4 is not 2·1).
* **The pairs {2n, 2n+1}, each member joined to both members of the next pair: D2W, not Umkeind.** Every x has a successor, and 0 is no value. If x and y have a common successor, they lie in the same pair, so they have the same predecessors: this is W. Umkeind fails: 0 and 1 are both joined to 2.

K10 and K11 test the order of section 2 on the pairs and on "even x → x+2, odd x fixed", written as rules; K16 compares these rules with the construction on the numbers below 40.

## Status
R277, R278: unchanged.
R279: **stated, proof supplied by a reader**. The ink has W correctly on both pages, so the paper needs no repair, and neither page gives a proof.

**Resting on argument alone:** section 4 and the general part of section 5. The unfolding of K and N and the predicates put for Z are written out in `checks/derivation.py`.
**Open:** nothing in the item. The words 124 r19, r21 are unread; nothing here depends on them.
