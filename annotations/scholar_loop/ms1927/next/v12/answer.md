# Page 037 r12-r13: every finite number has a next one

**Item.** Derive, from the definitions of pages 035-037, the theorem which the page only says can be proved: if Phi(0,n), and a is the number of the things m with Phi(m,n), then F(n,a).

**Outcome.** Proved. The whole derivation is checked by a proof kernel, rule by rule (natural deduction, second-order logic). No step rests on small domains or on my word alone.

## What is shown

Definitions (x, y, m, n, a, b are things; P, Q predicates of things; R a relation):

* Eq(P,Q): some R pairs the P one-one with the Q (p. 035 r10-r13).
* Num(P): the extension of "equinumerous with P", a thing (p. 036 r01-r02). 0 = Num of a predicate that applies to nothing (r10-r12).
* F(m,n): for some P, Q: m = Num(P), n = Num(Q), and there is x with Q(x) and, for all y, P(y) iff y ≠ x and Q(y) (r16-r21).
* Phi(m,n): for every P: if P(m), and P(a), F(a,b) always give P(b), then P(n) (p. 037 r00-r05, without the minus of r02.2, as the ledger has it).

**Theorem.** (n)(a)[Phi(0,n) & a = Num({m : Phi(m,n)}) → F(n,a)].

**The only assumption beyond logic (Ext).** Num(P) = Num(Q) iff "equinumerous with P" and "equinumerous with Q" apply to the same predicates. This is the extension principle for these predicates only.

## The proof (names as in `checks/derivation.py`)

A. *Equinumerosity.* A1-A3: it is reflexive, symmetric, transitive. A4: hence, by Ext, Num(P) = Num(Q) iff Eq(P,Q). Let Q, Q' have the members x, x', and let P, P' be Q without x and Q' without x'.
* A5: Eq(Q,Q') by R gives Eq(P,P') by the relation "R(a,b), or R(a,x') and R(x,b)".
* A6: Eq(P,P') by R gives Eq(Q,Q') by "a = x and b = x', or P(a), P'(b) and R(a,b)".

B. *F.* B1: F(a,b), F(a,c) → b = c (A4, A6). B2: F(a,c), F(b,c) → a = b (A4, A5). B3: never F(a,0), since nothing falls under a predicate of number 0.

C. *Phi.* C1: Phi(m,m). C2: Phi(m,a), F(a,b) → Phi(m,b). C3: Phi(m,n) → m = n, or for some p F(p,n) and Phi(m,p); put this property of n for P in the definition of Phi.

D. *The series grows by one thing.*
* D1: F(a,b) → [Phi(m,b) iff Phi(m,a) or m = b]. From left to right: C3 gives m = b or a p with F(p,b), Phi(m,p), and p = a by B2.
* D2: F(a,b), Phi(b,c) → Phi(a,c).
* D3: Phi(0,n) → no p has F(p,n) and Phi(n,p). Induction. For 0: B3. From a to b, with F(a,b): suppose F(p,b), Phi(b,p). Then p = a (B2), so Phi(b,a). By C3 b = a, or F(q,a) and Phi(b,q) for some q. In the first case F(a,a), Phi(a,a); in the second Phi(a,q) by D2. Both contradict the property for a.

E. *The theorem.* Write N(n) for {m : Phi(m,n)}. Induction on "Phi(0,x) and F(x, Num N(x))".
* E1: Phi(m,0) iff m = 0 (C3, B3), so F(0, Num N(0)).
* E2: suppose it for a, and F(a,b). Then Phi(0,b) by C2, and b = Num N(a) by B1. By D1 and D3, N(a) is N(b) without b. So F(b, Num N(b)).
* E3: the theorem.

G1 (r17-r18). If Phi(0,n), there is an a with F(n,a). It is the only one, it is finite, and not Phi(a,n), so it is new.

## What the proof uses silently

1. Numbers are things that can fall under predicates (E2 counts b among the things).
2. Induction is applied to a property that itself contains Phi, so "every predicate" in the definition of Phi must include predicates defined through Phi (impredicative).
3. Ext. It has a model: countably many things, namely the finite numbers and one infinite number. So the theorem does not need the unrestricted principle for extensions, the one that leads to contradiction.

Both premises are needed. If non-equinumerous predicates may share a number, the theorem fails with 2 things (K24). If Phi(0,n) is dropped, it fails for the infinite number (K25).

## The checks

K01-K19 derive the lemmas. K20 writes the theorem out a second time, without abbreviations, and finds it the same as the one proved. K21 does so for Ext and confirms that nothing else is assumed. K22: the rules refuse nine wrong steps. K23: a separate evaluator confirms A1-A3, A5, A6 on small domains. K24-K26: need of the premises, order of the letters. The search program (`auto.py`) is not trusted: only the rules in `kernel.py` can make a theorem.

By hand, and not part of the proof: that Ext has the model named above, and that the definitions render the words of the pages.

## Ink and status

I looked at r12-r13: Phi(0,n), the inserted a, Phi(m,n) and F(n,a) are plain. No reading is at stake.

R079 keeps its status, `stated, proof supplied by a reader`; its note may now say that the derivation is complete and checked. Nothing remains open in this item.
