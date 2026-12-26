# Induction from the axioms of page 098, with recursions free of ε

**Item.** Do the three axioms for ε, the added axiom a ≠ 0 → a = (δa)′ and the recursion schema of page 082 (r21–r25) give induction (page 098, r19), if no recursion clause contains ε or a predicate?

**Outcome: yes, proved.** The derivation has 167 lines, and a program checks each one (`checks/proof.txt`; readable in `checks/derivation.txt`).

## What is shown

From A0 and Ae₀ → A(e₀′), where e₀ = δ(ε_a Āa), follows Ab. This is induction, and the hypothesis Aa → Aa′ is used for one number only.

Used:

* equality, a′ ≠ 0, and the added axiom;
* axiom (I), Ab → Aε, and axiom (II), Ab → ε ≤ b, where a ≤ b stands for δ(a,b) = 0. Axiom (III) is not needed;
* substitution and detachment;
* five recursions. The first two are his (pages 083, 116), and φ is a simpler form of his case function (page 101); t and f are mine:
  * δ0 = 0, δ(n′) = n
  * δ(a,0) = a, δ(a,n′) = δδ(a,n)
  * φ(0,x,y) = y, φ(n′,x,y) = x
  * t(0) = 1, t(n′) = φ(t(n), φ(δ(n″,n′),1,0), 0)
  * f(0) = 0, f(n′) = φ(t(f(n)′), f(n)′, 0)

Call n *good* if t(n) ≠ 0. This says that k′ ≤ k fails for n and for all numbers passed on the way to n. The function f counts along with n, but starts again at 0 as soon as the next number would not be good.

## The proof

**Preliminaries.** By the added axiom every number is 0 or some n′. So, from the recursions:

* T1: t(n′) ≠ 0 → t(n) ≠ 0.
* T3: t(n) ≠ 0 and δ(n″,n′) ≠ 0 → t(n′) ≠ 0.
* T6: t(n) ≠ 0 → δ(n′,n) ≠ 0.

**Lemma 1.** t(x) ≠ 0 → t(x′) ≠ 0.

1. Suppose t(x) ≠ 0 and t(x′) = 0. By T3, δ(x″,x′) = 0. Put u = x′.
2. Let P(b) be: δ(u,b) ≠ 0, and δ(u′,b) ≠ δ(u,b)′, and t(b) ≠ 0.
3. P(x) holds. The first part is T6. If the second failed, δ(u′,x′) = δ(δ(u,x)′) = δ(u,x) ≠ 0, against 1.
4. Put e = ε_b P(b). By (I), P(e).
5. e ≠ 0, for δ(u′,0) = u′ = δ(u,0)′. So e = c′ with c = δe.
6. P(c) holds. δ(u,c) ≠ 0, otherwise δ(u,c′) = δ0 = 0. If δ(u′,c) = δ(u,c)′, then δ(u′,c′) = δ(u,c) = (δδ(u,c))′ = δ(u,c′)′, against P(e). t(c) ≠ 0 by T1.
7. By (II), e ≤ c, that is δ(c′,c) = 0. This contradicts T6 for c.

**f.** t(f(n)) ≠ 0 for every n, by the two cases n = 0 and n = k′; no induction is needed, since each value is 0 or was tested. With Lemma 1 the restart never happens: f(n′) = f(n)′.

**Lemma 2.** t(b) ≠ 0 for every b.

1. Suppose t(b) = 0. Let R(y) be: y = f(c) for some c with t(c) = 0. "For some c" is written with ε itself, so that no quantifier axiom is used. R(f(b)) holds.
2. Put m = ε_y R(y). By (I), m = f(c) with t(c) = 0.
3. c ≠ 0, since t(0) = 1. So c = q′ with q = δc, and t(q) = 0 by Lemma 1. Hence R(f(q)).
4. By (II), m ≤ f(q). But m = f(q′) = f(q)′, so δ(f(q)′,f(q)) = 0. This contradicts T6, since t(f(q)) ≠ 0.

**Row r27.** From Lemma 2 and T6: δ(b′,b) ≠ 0, so for a ≠ 0 not a ≤ δa. From here the page's own rows r20–r30 finish the proof.

## What this means for the page

* The claim of r19 is right in his system once the recursion schema is admitted. The proof on the page still has its gap at r25, whose second equation rests on a law he proves by induction on page 116. The proof above replaces r25–r26.
* δ and the difference alone do not suffice (L89, L90). In that model, the numbers with one element w, the recursions of δ, δ(a,b), φ and t can all be satisfied there, and every set that is not empty has a least element. The recursion of f has no solution at w. So f does the decisive work.
* In X33 the words "if functionals with ε are admitted in the schema" can be dropped.

## What rests on what

The derivation is complete by program. Only its reading as the item's statement rests on me: the ε-axioms are applied to formulas that contain t and f, and in Lemma 2 to one with an inner ε. The recursion clauses contain none. For the model, the program tests the least-element property on sets from 0–6 and w. In general: a set containing a number has its least number below everything, w included, and {w} has w ≤ w.

**Open.** Whether induction follows with f and t replaced by functions that the lecture itself introduces was not examined. No reading is at stake.

**Status.** The folder cites R228 for this claim but does not show its line or present status. The claim of r19 should stand as `stated, proof supplied by a reader`; the page's own argument for r25 remains faulty (S39).
