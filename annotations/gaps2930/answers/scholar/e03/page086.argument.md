A formula for the propositional variables A_ik (i,k = 1..k), read as an ordering relation on k things.
Premise: irreflexive (not A_11 & ... & not A_kk) and transitive: for all triples (not A_ij v not A_jl v A_il), r04-r09.
Conclusion: there is a row i with all A_i1..A_ik false (a last element), r10-r13.
Proof r15-r24: otherwise A_{1 n1} is true with n1 not 1, WLOG 2; A_12 true, so A_21 false; A_{2 n2}, n2 = 3, and so on until the k things are used up.
r04 is the triple 1,2,3: not A_12 v not A_23 v A_13. r05 the triple 1,3,2: not A_13 v not A_32 v A_12: middle index 3 cancels, conclusion A_12 unbarred.
r07 dots stand for the remaining triples, up to r09 (1,2,1). r12 dots stand for the middle rows of the disjunction between row 2 and row k.
