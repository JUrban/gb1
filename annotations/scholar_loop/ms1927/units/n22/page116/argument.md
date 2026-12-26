# Scan 116 = p. 101. End of the elimination of epsilon; the function delta(a,b)

- S1 (r02–r03) By the procedure given (p. 97–100) a proof is changed into one in which the last epsilon is no longer used. So all epsilons can be eliminated one after another. holds. After the first row about seven words are struck out. The verb form in r03 stays doubtful.
- S2 (r04–r05) This gives at the same time the consistency proof for the unrestricted eps_a A a (free choice). Reason: the rest of the page prepares the least number function (p. 102), which satisfies the axioms of the choice function and is itself introduced by the restricted epsilon. holds with that link.
- S3 (r06) Definition by recursion: delta(a,0) = a, delta(a,b') = delta delta(a,b). The mark exchanges the two equations. delta(a,b) is a - b, but 0 if a <= b (task 3 of p. 8). holds.
- S4 (r07) a < b := delta(b,a) != 0. holds.
- S5 (r09) delta(0,c) = 0, induction on c: delta(0,c') = delta(delta(0,c)) = delta 0 = 0. holds.
- S6 (r10–r11) delta(a,b) != 0 -> a = b + delta(a,b), induction on b: if delta(a,b') = delta delta(a,b) != 0, then delta(a,b) != 0 (as delta 0 = 0), so a = b + delta(a,b) = b + (delta delta(a,b))' = b' + delta(a,b'), using x != 0 -> x = (delta x)'. holds.
- S7 (r12) delta(a',b') = delta(a,b), induction on b: delta(a',0') = delta a' = a; delta(a',b'') = delta delta(a',b') = delta delta(a,b) = delta(a,b'). holds.
- S8 (r13) delta(a+c,b+c) = delta(a,b), induction on c with S7. holds.
- S9 (r14) delta(a+b,b) = delta(a,0) = a; delta(a,a) = delta(0,0) = 0; so a < b -> a != b. holds.
- S10 (r16) delta(a,b) != 0 -> delta(a',b) != 0, i.e. b < a -> b < a'. By S6 a = b + d, a' = b + d', so delta(a',b) = d' != 0. holds.
- S11 (r17) delta(a',b) != 0 -> delta(a',b) = (delta(a,b))'. By S6 a' = b + e', where delta(a',b) = e'; so a = b + e and delta(a,b) = e. holds (note a = b, where delta(a,b) = 0, is covered).
- S12 (r18–r19) delta(delta(a,b),c) = delta(a,b+c), by cases. 1. delta(a,b) = d != 0: a = b + d, delta(a,b+c) = delta(d,c). 2. delta(a,b+c) = e != 0: a = b + c + e, delta(a,b) = c + e, delta(c+e,c) = e. 3. both 0: delta(0,c) = 0. holds, and the three cases exhaust all. (Mine: a direct induction on c would be shorter.)
- S13 (r20–r22) delta(a,b) != 0 -> delta(b,a) = 0, i.e. not (a < b & b < a). By S6 a = b + d, delta(b,b+d) = delta(0,d) = 0. holds. The first version in the bracket, with arrows > written, is struck out; the bar belongs over the new formula.
- S14 (r23) delta(a,b) = 0 & delta(b,a) = 0 -> a = b by induction on b: b = 0: a = delta(a,0) = 0; step: a = 0 is impossible, as delta(b',0) = b' != 0; a = c' reduces by S7 to c and b, so the induction hypothesis is needed for all a. holds.
- S15 (r24–r26) Hence a < b v b < a v a = b, and a != b -> a < b v b < a. holds.
- S16 (r27) delta(a,b) = 0 <-> a <= b. From right to left by S9 and S13, from left to right by S15. holds.
