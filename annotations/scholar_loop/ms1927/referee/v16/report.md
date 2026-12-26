# Referee's report: the note for S. 46 (055 r28–r32 with 108 r00–r01)

**Verdict: stands.** No step is wrong. Three places (existence in A, the base point in B, the quotient in C3) are short; I close them below.

## The statement
055 r28–r32 and 108 r00–r01 are one bracket: it opens before the last word of 055 r32 and closes beside 108 r01. The answer renders the note faithfully, the clause on the defining expressions included. The note is a definition, so it has no truth value; A, B and C are the reader's own theorems about it, and the answer says so. S(R) is used as page 50 prints it, with the direction of both inequalities right, and numbers begin with 1 as on page 47. That the relation gives a *real number* comes from page 50 and 108 r03–r04; the opening words of r28 do not construe. The answer reports this.

## The steps
**A.** Uniqueness follows by induction. Existence is compressed: "f(a,b) fixes f(a,b')" does not by itself give a function. Closure: by induction on n there is exactly one function on 1..n satisfying the clauses; these agree on common arguments, and their union is f. This is the standard recursion theorem, not a gap.

**B, lemma.** Correct. I redid both cases.
- Near case: if |a_i−a_j|>T, then |b_i−b_j|>T too, and both new distances exceed T/2. For the base point, b_i≥1 gives b_i−1>T, so d−1>T/2>0; this is the fact behind "this gives d ≥ 1".
- Far case: d lies at least T>T/2 above every b_j.
- The relation is symmetric, so the return move needs no new argument.

**Consequence 1.** Correct.

**Consequence 2.** Correct. If R(x,y) fails, no greater ratio can satisfy R by the third condition, so r is finite; the fourth makes the inequality strict. The two far pairs exist for every positive r, r=1 included.

**C1.** The rational half is proved. The irrational half rests on Presburger's theorem, a named standard result, declared as cited. The remaining argument is sound: for irrational r, ar+b is zero only for a=b=0, so each linear condition has one sign in a cone about the ray far out, while on multiples of all moduli the congruences are constant.

**C2.** Correct; both identities hold.

**C3.** Correct. A prime dividing two moduli divides (i−j)v, and i−j divides n!, hence v. As numbers begin with 1, the remainder formula must also allow quotient nought: c<m, and u=c or (Eq)(u=q·m+c). The answer does not write this out; it is routine.

**C4.** Correct: the difference of the two sides is c(a+b−c), and c≥1.

## The reader's programs
All 11 pass. K01, K02, K05, K06, K07, K09 and K11 test what they say, within stated ranges; K06 replaces the irrational cuts by rational approximations, harmlessly. K04 samples the large classes; its printed line does not say so, but the answer does. K08 compares one pair of points for each set of conditions; it is labelled an illustration, and nothing leans on it.

One tests less than claimed: **K10** prints that the formula holds "for no other" value. For factorials and the third recursion it only tries the value plus one with the same code, which cannot succeed once the true value has. Uniqueness over other codes is searched for powers only, at one argument. The proof does not need it; my J10 supplies the search.

## My own checks (11, all pass)
- J01–J03: the game on (N, Seq, =) played out directly, without the thresholds: 11745 alike pairs of tuples, none told apart up to the ranks reached; as a control, too small a threshold does fail.
- J04: no rank-2 relation is one of 17 cuts.
- J05: all 65536 relations on a 4×4 square against the third condition.
- J06: every one-step recursion from small successor terms: the sum arises only with the function's own value, the product never.
- J07–J08: the identities, on grids that prove them.
- J09–J10: the moduli; the C3 formula for four recursions over all codes in a box.
- J11: linear conditions near root 2, with a rational control. An illustration only.

I found no counterexample.
