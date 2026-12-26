Comparison of Hertz's sentence systems with positive propositional logic: every syllogism admitted by Hertz corresponds to an evident implication formula.
Example: abef->t, bcd->s, ab->r, rstu->v; conclusion abcdefu->v.
Each sentence is translated by currying: P1 = A->(B->(E->(F->T))), P2 = B->(C->(D->S)), P3 = A->(B->R), P4 = R->(S->(T->(U->V))).
Conclusion: K = A->(B->(C->(D->(E->(F->(U->V)))))): five closing brackets beyond the innermost pair, i.e. six in all.
P5..P11 are the single premises A, B, C, D, E, F, U; their order is fixed by r19-r22 (T from P1,P5,P6,P9,P10; R from P3,P5,P6; V with P11).
r20 has P9 where P6 is needed for S (P2 needs B, C, D); that is a context row.
From P1..P11 follows V by modus ponens; deduction theorem gives P1->(P2->...->(P11->V)).
P5->(...->(P11->V)) is just K, so r24 must be P1->(P2->(P3->(P4->K))): the formula with four premises and K, "eine ... Formel" of positive logic.
