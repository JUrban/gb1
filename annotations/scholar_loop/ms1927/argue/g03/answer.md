# V outside the relations formed, and the enumeration against reducibility (R101, R103)

## 1. The claims

K is the class of admitted relations: those got from Seq and = by &, v, ->, negation, (x), (Ex), with a+b, a·b and the like added (note at page 050). V(x,y) is (ER)(P(R) & S(R) & R(x,y)) (050 r20).

**C1** (050 r22 – 051 r04). V does not belong at all to the relations we had formed, however we drew the boundary; the formalism is in any case extended. Two senses:

- **C1a (form).** The expression V is not one of the forming expressions: it binds a relation variable whose individuals are the admitted relations.
- **C1b (extent).** No admitted relation is equivalent to V.

**C2** (051 r11-r12). With definite basic relations the axiom of reducibility is not at all to be expected to be right. "(Countability.)"

**C3** (051 r13-r15). As a demand on the basic relations, the axiom puts into their domain the manifold to be got from logic.

## 2. The page's own argument

For C1: V contains (ER); R ranges over the admitted relations; so the formalism is extended (051 r01-r04). This proves C1a for every boundary. It does not prove C1b, and the page does not separate the two. C2 has one word of reason, C3 none.

Page 028 already has the fitting caution: an inadmissible definition may have an admissible equivalent, but no general procedure supplies it. So C1a is what he argues; but the "difficulty" of r05 is real only if C1b holds for some P.

## 3. What is true

**C1b is false as a statement about every P and every K.** If P holds of one real only, V is equivalent to it. If K contains all relations, V is always in K. There is even a *countable* such K: by Löwenheim–Skolem take a countable K, containing the arithmetical relations, such that formulas about members of K keep their truth when the relation quantifiers are restricted to K. Every such formula is then equivalent to a member of K. So V is always in K, and reducibility holds although K is countable. **Countability alone therefore does not refute the axiom**; C2 needs that the *enumeration* can be expressed.

**Theorem.** Let K consist of the relations formed from finitely many basic relations B1,…,Bm, among them Seq, =, +, ·, by the logical operations with number quantifiers. Then

1. there is an expression A(x), with one bound relation variable over K and only x free, equivalent to no predicate in K;
2. there is a condition P(R), formed like S(R) with number quantifiers only, such that V is a real and is equivalent to no relation in K.

The lecture's K is of this kind: functions given by elementary recursion are definable from + and · (Gödel 1931, from memory).

*Proof.*

(a) *Numbering.* Number the formulas and the finite sequences of numbers, so that "e is a formula with at most n logical signs", "the part of e", "s with z put at place i" are expressible in K.

(b) *Satisfaction by steps.* Let Tr(X,n) say: X(e,s) holds only if e is a formula with at most n signs and s a sequence for it; for atomic e, X(e,s) holds iff e is true of s; X(not-e,s) iff not X(e,s); likewise for &, v, ->; X((x_i)e, s) iff for all z X(e, s with z at i); likewise for (Ex_i). Tr has number quantifiers only.

- For each n at most one X satisfies Tr(X,n): induction on the number of signs.
- That X, call it Sat_n, **is in K**: Sat_0 is a finite case distinction over + , · and the B's; Sat_{n+1} is explicitly defined from Sat_n by the clauses. (The formula grows with n.)

(c) *The enumeration.* D(e,x): (EX)(En)(Tr(X,n) & X(e,⟨x⟩)), X ranging over K. By (b), D(e,x) holds iff e is a formula true of x. So D runs through all predicates of K, by the same means as V: one quantifier over *admitted* relations.

(d) *Diagonal.* A(x): not D(x,x). If A were equivalent to a P in K with formula e, then at x = e: D(e,e) iff not D(e,e). This is 1. It is an A as 051 r09-r10 admit; so the axiom is **false** for these basic relations.

(e) *A real from it.* Put the pair (e,s) into one number p ≥ 1. T_n is the set of p with Sat_n; T is the union of the T_n. Let c_n be the sum of 3^-p over T_n, and R_n(x,y): x/y < c_n. R_n is in K, since x/y < c_n iff some partial sum exceeds x/y. S(R_n) holds: T_n is not empty and c_n ≤ 1/2.

(f) *The set is recovered from the real.* For w a set of numbers below p let σ(w) be its sum. Then p belongs to the set iff (Ew)(σ(w)+3^-p ≤ c ≤ σ(w)+(3/2)3^-p). (Different beginnings give disjoint intervals.) Comparisons with c are expressed by R. Call the set so recovered X_R.

(g) *The condition.* P(R): (En)Tr(X_R,n), and R is the cut of the sum belonging to X_R. For R in K: P(R) & S(R) iff R is one of the R_n.

(h) *V.* The c_n increase, so V(x,y) iff x/y < c, where c is the sum over T; and V is a real, below 1. If V were in K, X_V = T would be in K by (f), hence D, against (d). ∎

**"However the boundary is drawn."** Admitting all formulas with quantifiers over K gives just the class formed from B1,…,Bm, D, since quantifying over K becomes quantifying over the index e. This is again a finite list: each such widening leaves a new V outside. For an infinite stock without expressible enumeration C1b can fail.

**C3.** By (d), if the axiom holds, the basic relations cannot be a finite list as above. The stock must be brought in ready-made: the page's thought. K need not contain *all* relations: the countable K above satisfies the axiom. (K09.) "The whole manifold" (R103, n08:L23) needs A to be any predicate, not merely any expression.

## 4. What it needs that the page does not name

| needed | in the lecture | in 1927 (from memory) |
|---|---|---|
| diagonal argument | page 041 | Cantor 1891 |
| "satisfies the clauses up to n" in place of a recursion | only later, page 102 | yes |
| numbering of formulas inside arithmetic | no | Gödel 1930/31, Tarski |
| countable K with reducibility | Skolem only on page 108 | Löwenheim–Skolem 1915–1922 |

The one essential supplement is **the expressibility of the satisfaction relation by formulas of bounded length**. In 1927 countability was plain, (a) was not to be had; "not to be expected" is worded accordingly.

## 5. Rounds between argument and ink

1. *050 r22.6-7: "no longer" or "not at all"?* Ink: a figure like z with a thick downstroke, then the long rising stroke. The gallery has the figure for "mehr" and in "sogar"; in "nicht mehr" the stroke comes first. Here it comes second, as in 051 r01.1-2. So "gar nicht": a stronger assertion, no argument.
2. *051 r12.7: claimed false or only not expected?* Ink: a heavily struck word; below, in pencil, a sign with a small upper loop, then the outline of the gallery's "erwartet", with a short flat end. The first sign looks more like his "die" than his "zu", so "die erwartung" is not excluded. Either way: an expectation, not a refutation.
3. *051 r02.8, r03: over what does R range?* (ER) is clear, E underlined; "zugelassenen" agrees with the gallery. The quantifier is over K, as (c) needs.
4. *051 r12.13, r04.5:* "abzählbarkeit" stands, with no word on an enumeration; "erweiterung" (of the formalism) stands and supports C1a.

No reading closes the hole; it is the lecturer's: tacit for C1b, indicated by one word for C2.

## 6. Verdict and what remains open

`sound with a supplement`. C1a is proved as written. With the satisfaction relation, C1b (for some P) and the failure of the axiom become theorems for finitely many basic relations including + and ·. For arbitrary boundaries C1b is false.

The checks (`checks/run_all.py`, 10 pass) test finite instances only; the inductions are by hand; (a) is quoted as standard, not written out. Open: whether he meant C1b.
