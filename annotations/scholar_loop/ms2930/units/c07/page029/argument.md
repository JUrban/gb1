# Page 29: independence of I 2
S1 (r01, r02, r04) Claim: (A->(A->B))->(A->B) is independent of the other formulas of I, II, III, IV. holds.
S2 (r05-r07) Method: a valuation. A, B, C, ... have numerical values in the [interval] from 0 to 1 including the end points.
S3 (r08) Distinguished value 0.
S4 (r09-r12) A->B = Max(B-A, 0); A&B = Max(A,B); AvB = Min(A,B); A~B = |A-B|. The transcription's "Max((B-A),B)": conflict (A->A would have the value A); ink has 0. With 0 holds.
S5 (rec., not said) Substitution keeps "always 0"; modus ponens too: A=0 and Max(B-A,0)=0 give B=0. So every formula derivable from always-0 formulas is always 0.
S6 (r13-r17) A->(B->A) = Max{(A-B)-A, 0-A, 0} = 0, since each entry is <= 0. holds.
S7 (r18) (A->C)->((B->C)->(AvB->C)) is always 0. Text only claims it. rec.: AvB = Min(A,B), so (AvB->C) = Max(C-A, C-B, 0) = Max(A->C, B->C) <= (A->C)+(B->C). holds. (The transcription prints the chain formula: conflict, see r22.)
S8 (r19-r21) A=1/2, B=1: A->B = 1/2, A->(A->B) = 0, so I 2 has the value 1/2, not 0. holds. With S5 the claim follows, once the remaining axioms are checked.
S9 (r22-r26, in brackets) (A->B)->((B->C)->(A->C)): (B->C)->(A->C) has either the value (C-A)-(C-B) = B-A, or 0, or, if B>=C>=A, the value C-A; in every case the value is <= A->B (in the last because B-A >= C-A), so the whole is 0. holds. (In the first case B-A may only be taken when it is >= 0.) The formula is the chain form of I 4.
S10 (rec.) The other axioms: I3: both sides are Max(C-A-B,0). I4: from S9 by exchange. II 1, 2: A, B <= Max(A,B). II 3: (A->B&C) = Max(A->B, A->C) <= the sum. III 1, 2: Min(A,B) <= A, B. IV 1, 2: Max(B-A,0) <= |A-B|. IV 3: |A-B| = (A->B)+(B->A). All 0; confirmed by calculation on the values k/12.
