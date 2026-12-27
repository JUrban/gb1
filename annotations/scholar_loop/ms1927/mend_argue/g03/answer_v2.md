# V outside the relations formed, and the enumeration against reducibility (R101, R103)

## 1. The claims

K is the class of admitted relations: those got from Seq and = by &, v, ->, negation, (x), (Ex), with a+b, a·b and the like added (page 055 r28-r31, an insertion for page 050; likewise page 047 r08-r11, with numbers as the individuals). V(x,y) is (ER)(P(R) & S(R) & R(x,y)) (050 r20).

**C1** (050 r22 – 051 r04). V does not belong at all to the relations we had formed, however we drew the boundary; the formalism is in any case extended. Two senses:

- **C1a (form).** The expression V is not one of the forming expressions.
- **C1b (extent).** No admitted relation is equivalent to V.

**C2** (051 r11-r12). With definite basic relations the axiom of reducibility is not at all to be expected to be right. "(Countability.)"

**C3** (051 r13-r15). As a demand on the basic relations, the axiom puts into their domain the manifold to be got from logic.

## 2. The page's own argument

**C1.** V contains (ER), and R ranges over the admitted relations (051 r01-r03). The listed means have quantifiers over numbers only. So V is none of the expressions by which relations were formed: C1a for the lecture's own K.

"However we drew the boundary" needs a condition that these rows do not state: *no admitted expression itself contains "there is an admitted relation such that"*. Page 028 r01-r07 says this of the laws of dyadic fractions: that there is a law of a certain kind cannot be part of such a law (Weyl's circle). Carrying it over to relations is my step; the lecture account compares them too. With it C1a holds for every such boundary, since V contains just that phrase. (Pages 028, 044, 047, 055 are cited as read, unchecked in the ink; page 028 is partly struck and illegible.)

This does not prove C1b, and the page does not separate the two.

**C2** has one word of reason, **C3** none; see section 3.

## 3. What is true

**C1b is false as a statement about every P and every K.** If P holds of one admitted real only, V is equivalent to it. If K contains all relations, V is in K for every P. There is even a *countable* such K: by Löwenheim–Skolem take a countable K, containing the arithmetical relations, such that formulas about members of K keep their truth when the relation quantifiers are restricted to K. Every such formula is then equivalent to a member of K; so V is in K for every P *written with quantifiers over numbers and over K* (an arbitrary P could leave K), and reducibility holds although K is countable. **Countability alone therefore does not refute the axiom**; C2 needs that the *enumeration* can be expressed, as in the theorem, which justifies the expectation for finitely many basic relations with + and ·.

**Theorem.** Let K consist of the relations formed from finitely many basic relations B1,…,Bm, among them Seq, =, +, ·, by the logical operations with number quantifiers. Then

1. there is an expression A(x), with one bound relation variable over K and only x free, equivalent to no predicate in K;
2. there is a condition P(R), formed like S(R) with number quantifiers only, such that V is a real and is equivalent to no relation in K.

The lecture's K is of this kind: functions given by elementary recursion are definable from + and · (Gödel 1931, from memory).

*Proof.*

(a) *Numbering.* Number the formulas and the finite sequences of numbers, so that "e is a formula with at most n logical signs", "the part of e", "s with z put at place i" are expressible in K.

(b) *Satisfaction by steps.* Let Tr(X,n) say: X(e,s) holds only if e is a formula with at most n signs and s a sequence for it; for atomic e, X(e,s) holds iff e is true of s; X(not-e,s) iff not X(e,s); likewise for &, v, ->; X((x_i)e, s) iff for all z X(e, s with z at i); likewise for (Ex_i). Tr has number quantifiers only.

- For each n at most one X satisfies Tr(X,n): induction on the number of signs.
- That X, call it Sat_n, **is in K**: Sat_0 is a finite case distinction over + , · and the B's; Sat_{n+1} is explicitly defined from Sat_n by the clauses. (The formula grows with n.)

(c) *The enumeration.* D(e,x): (EX)(En)(Tr(X,n) & X(e,⟨x⟩)), X ranging over K. By (b), D(e,x) holds iff e is a formula true of x. So D runs through all predicates of K, by one quantifier over *admitted* relations, like V.

(d) *Diagonal.* A(x): not D(x,x). If A were equivalent to a P in K with formula e, then at x = e: D(e,e) iff not D(e,e). This is 1. It is an A as 051 r09-r10 admit; so the axiom is **false** for these basic relations.

(e) *A real from it.* Put the pair (e,s) into one number p ≥ 1. T_n is the set of p with Sat_n; T is the union of the T_n. Let c_n be the sum of 3^-p over T_n, and R_n(x,y): x/y < c_n. R_n is in K, since x/y < c_n iff some partial sum exceeds x/y. S(R_n) holds: T_n is not empty and c_n ≤ 1/2.

(f) *The set is recovered from the real.* For w a set of numbers below p let σ(w) be its sum. Then p belongs to the set iff (Ew)(σ(w)+3^-p ≤ c ≤ σ(w)+(3/2)3^-p). (Different beginnings give disjoint intervals.) Comparisons with c are expressed by R. Call the set so recovered from R X_R.

(g) *The condition.* Let the pairs (e,s) in (e) be numbered without gaps, p = (e+s-2)(e+s-1)/2 + s with e, s from 1 on. So every p ≥ 1 belongs to exactly one pair, and Tr speaks about every member of X_R. P(R): (En)Tr(X_R,n), and R is the cut of the sum belonging to X_R. For R in K, P(R) & S(R) iff R is one of the R_n: if Tr(X_R,n), then X_R = T_n by (b), so R is the cut of c_n; conversely R_n satisfies both by (b), (e), (f).

(h) *V.* The c_n increase, so V(x,y) iff x/y < c, where c is the sum over T; and V is a real, below 1. If V were in K, X_V = T would be in K by (f), hence D, against (d). ∎

**"However the boundary is drawn."** Admitting all formulas with quantifiers over K gives just the class formed from B1,…,Bm, D, since quantifying over K becomes quantifying over the index e. This is again a finite list: each such widening leaves a new V outside. For an infinite stock without expressible enumeration C1b can fail.

**C3.** Page 044 r05-r11 says which manifold logic was to supply: the predicates that arise from the basic ones by logical formation. For these C3 is what the axiom demands: each predicate given by an expression A, also with bound relation variables, is to have an equivalent among the admitted relations, the domain got from the basic ones (my reading of "domain of the basic relations"). By (d), a stock containing + and · must then include a relation not formed from these: otherwise K would be the class of the theorem. That *all* relations are in K does not follow: the countable K above satisfies the axiom. With = alone it holds too (K09).

## 4. What it needs that the page does not name

- diagonal argument: page 041 (Cantor);
- "satisfies the clauses up to n" in place of a recursion: only page 102;
- no quantifier over K inside K: page 028, said of laws;
- numbering of formulas inside arithmetic: not in the lecture (Gödel 1930/31, Tarski);
- pairs numbered without gaps: not in the lecture (Cantor);
- countable K with reducibility: not in the lecture (Löwenheim–Skolem 1915–1922; page 108 names Skolem for Zermelo's axioms only).

The one essential supplement is **the expressibility of the satisfaction relation by formulas of bounded length**.

## 5. Rounds between argument and ink

1. *050 r22.6-7:* a figure like z, then the long rising stroke, as in 051 r01.1-2; in the gallery's "nicht mehr" the stroke comes first. So "gar nicht", not "no longer".
2. *051 r12.7:* a struck word; below, in pencil, a sign with a small upper loop, then the outline of "erwartet". The sign lacks the lower loop of his "zu" (050 r22.8): "zu erwarten" and "die erwartung" are about equally likely. Either way an expectation, not a refutation.
3. *051 r02.8, r03:* (ER) and "zugelassenen" are clear: the quantifier is over K.
4. *051 r12.13, r14.5:* "abzählbarkeit", with no word on an enumeration; "mannigfaltigkeit", underlined, without "all relations".

## 6. Verdict and what remains open

`sound with a supplement`. C1a holds under the condition of section 2; C1b (for a constructed P) and the failure of the axiom are theorems for finitely many basic relations including + and ·. C1b does not hold for every boundary. Both table lines should stay "stated, tested only", with a note.

The 13 checks (`checks/run_all.py`) test finite instances only; the inductions are by hand; (a) is quoted, not written out.

Still unproved: C1b, and the failure of the axiom, for infinite stocks without expressible enumeration (for some it is false); C3 for the manifold of all relations (false for the countable K). Undecided: whether he meant C1b.
