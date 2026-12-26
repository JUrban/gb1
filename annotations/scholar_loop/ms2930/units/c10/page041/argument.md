# Page 41: the schema suffices for v, not for &

S1 (r02) claim: this is achieved with the schema and the formulas I. holds. Reconstruction. Put 𝔄 := (B->A)->((C->A)->A).
   a) B->((B->A)->A) from (B->A)->(B->A) by exchange; A->((C->A)->A) is I 1); hence B->𝔄.
   b) C->((C->A)->A) likewise; a premise added and exchanged: C->𝔄.
   c) Schema: BvC->𝔄. Exchanges give III 3).
S2 (r03-r06) definition: for the conjunction a schema with one more premise would do: from 𝔄->(𝔄'->𝔅), 𝔄->(𝔄'->ℭ) infer 𝔄->(𝔄'->𝔅&ℭ). holds
S3 (r04-r07) with A->(B->A), A->(B->B) it gives A->(B->A&B). holds (𝔄=A, 𝔄'=B, 𝔅=A, ℭ=B)
S4 (r08) from this formula and I follows II 3). holds. Reconstruction: B->(C->B&C); from A->B by chain A->(C->B&C); exchange C->(A->B&C); from A->C by chain A->(A->B&C); I 2) gives A->B&C. As formulas of I throughout: (A->B)->((A->C)->(A->B&C)).
S5 (r09) claim: the schema above (that of p. 40) does not suffice. Proved by S7-S9.
S6 (r10-r14) claim: with II 3) replaced by that schema, neither (p&(qvr))->(p&q)v(p&r) nor its dual (pvq)&(pvr)->pv(q&r) is derivable.
S7 (r15-r22) the valuation: values w,f,a,b,c, distinguished w. x->x = f->x = w; otherwise x->y = y; & and v commutative, w and f as greatest and least value; two different ones of a,b,c have conjunction f and disjunction w. (This is the lattice M3, f below a,b,c below w; x->y=w exactly when x<=y.)
S8 checked by computing all 125 triples (reconstruction, the text only states the table): I 1)-4), II 1), 2), III 1)-3) always w; the schlußschema keeps w (w->y=y); the schema of p. 40 keeps w, because x<=y and x<=z give x<=y&z. II 3) fails: at A=w,B=a,C=b the value is a->(b->f)=f (p. 42 has this computation).
S9 p,q,r=a,b,c: the first formula has a&w->f v f = a->f = f; the second w&w->a v f = w->a = a. Both refuted; S5 and S6 hold.
S10 (r23-r24) remark: the independence remains when w and f are added as signs (as in Schröder) with A->w, f->A, w->AvĀ, A&Ā->f. holds with the negation table at the top of p. 42 (w̄=f, f̄=w, ā=b, b̄=c, c̄=a): each of a,b,c differs from its negation, so AvĀ=w, A&Ā=f. The group V of p. 22 is not validated ((A->B)->(B̄->Ā) fails), as it must be, since p. 42 says II 3) becomes derivable with V.
