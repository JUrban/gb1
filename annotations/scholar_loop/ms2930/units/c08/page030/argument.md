# Page 30: argument

**S1** (r01-r02) *Remark on the valuation of p. 29.* Instead of all values from 0 to 1 the three values 0, 1/2, 1 suffice. Status: holds.
Reconstruction: {0,1/2,1} is closed under A->B = max(B-A,0), A&B = max, AvB = min, A~B = |A-B|. All of I except contraction, and II, III, IV,
always take the distinguished value 0 (checked by machine for all three values). For A=1/2, B=1: A->B = 1/2, A->(A->B) = 0,
so (A->(A->B))->(A->B) = 1/2, not 0. These are the numbers of p. 29. (p. 29 as transcribed has max((B-A),B); the use there, C-A etc., needs max(B-A,0).)

**S2** (r03-r05) *Claim without proof:* no finite valuation has the property that the formulas derivable from I-IV (or from I-III) are
exactly those which always take the distinguished value. Status: holds as a theorem; gap in the text (no proof; the marginal stroke marks the passage).
Reconstruction. Suppose n values. Let G be the disjunction of all A_i ~ A_j, 1 <= i < j <= n+1.
 (a) G always has the distinguished value: under any assignment two variables A_i, A_j get the same value, so G has the value of the
     formula G' got by putting A_i for A_j; G' contains the member A_i ~ A_i, so it is derivable (III and I), so it has the distinguished value.
 (b) G is not derivable from I-IV: take the order with one root and one end point for each pair (i,j), at which exactly one of A_i, A_j
     holds. Derivable formulas hold at every point, but at the root every A_i ~ A_j fails, hence so does G.
 For I-III replace A_i ~ A_j by (A_i->A_j)&(A_j->A_i).
 The argument (a) is the one printed by Gödel in 1932 for the intuitionistic calculus. How Bernays proved it is not said here.

**S3** (r06-r08) *Theorem.* Take the full system I-V again. If a formula F that is not derivable is added as initial formula, every formula becomes derivable. Status: holds.

**S4** (r08-r10) Let N be a conjunctive normal form of F. Then F ~ N is an identical formula. Holds (p. 7).

**S5** (r11-r12) F ~ N is derivable, even without F; likewise F -> N. Holds: completeness of I-V (p. 24), and IV 1) with Schlußschema.

**S6** (r12-r13) With F added, N is derivable. Holds: Schlußschema.

**S7** (r13) Every conjunct "of F" is derivable. Status: **conflict**: the conjuncts are those of N. The ink has a clear Fraktur F. slip? of the writer.
With N: from N and A&B->A, A&B->B (group II).

**S8** (r13-r14) Among these there is one in which no two opposite members occur. Status: holds, with a gap: the reason is not given and the sentence
has no verb. Reason: otherwise every conjunct would contain some X v not-X, N would be identical, so F too, and F would be derivable.

**S9** (r14-r15) Example: A v not-B v C v E, derivable with the help of F. Holds.

**S10** (r15-r17) Put not-A for B, A for C and for E: A v not-not-A v A v A. Holds. In general: A for each unnegated, not-A for each negated variable;
this is consistent because no variable occurs both ways.

**S11** (r17) From this follows A. Holds: A->A, not-not-A->A, and III 3) repeatedly.

**S12** (r17-r18) From A every formula by substitution. Holds. The rule of substitution applies to F as well: F is added as an initial formula, not as an assumption with fixed variables.
