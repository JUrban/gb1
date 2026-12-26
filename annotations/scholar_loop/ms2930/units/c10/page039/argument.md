# Page 39: independence proof; the dense example

S1 (r01-r04) definition. A sentence is read as a statement about a set a: a_k means "k belongs to the set a"; a_0...a_{k-1}->a_k means: if 0,...,k-1 belong to it, so does k. holds with "eine Menge", "zur Menge", "a_k" without arrow; as transcribed conflict (Ding; "-> a_k").
   Tacit: trivial sentences are true for every set, and syllogism and immediate inference preserve truth. Whatever is derivable from sentences true for M is true for M.
S2 (r05-r06) claim, example k=5: a_0a_1a_2a_3a_4->a_5 is independent of all the others.
S3 (r07-r08) choice of the model: M = {0,1,2,3,4}, no other element. holds
S4 (r08-r10) a_0...a_{k-1}->a_k for k=1,...,4 is satisfied, because the a_k concerned belongs to M. holds with the formula of the ink; as transcribed (a_0...a_4->a_5) conflict with S7. The word before the formula (r08.7) is open.
S5 (r10-r11) for k>=6 satisfied, because these ask something only in case 5 belongs to M. holds (5 is among the premises and not in M).
S6 (r11-r12) a_{k+1}->a_k is satisfied. holds: for k<=3 both are in M, for k=4 the premise 5 is not in M, for k>=5 likewise.
S7 (r12) a_0...a_4->a_5 is not satisfied. holds. So it is not derivable. The argument is the same for every k.
S8 gap: the independence of a_{k+1}->a_k is not treated. Reconstruction: M={k+1}. All a_0...a_{j-1}->a_j are vacuous (0 not in M), as is a_{j+1}->a_j for j other than k; a_{k+1}->a_k is false.
S9 (r13-r18) definition of a second example, "von London": elements a_{p/q}, q=2^n, p=0,...,q; a_{p/q}->a_{p'/q'} for p/q<p'/q', e.g. a_{3/4}->a_{7/8}. holds (3/4<7/8). Struck out in r13: a formula of the shape a_{10}->a_{11}.
S10 (r19-r20) claim: here striking out leaves nothing at all. holds. Reconstruction: between x<y lies a dyadic z, and a_x->a_y follows from a_x->a_z, a_z->a_y. More strongly, no non-empty set of linear sentences is an independent axiom system: an axiom a_x->a_y would follow from the chain that yields a_x->a_z, a_z->a_y, whose steps are all different from x->y.
