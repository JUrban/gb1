# Proofs on pages 99-102

e stands for the epsilon term, x for a bound variable where he writes a again, A( ) for his German A, k and b for the German data a, b of the recursion.

## 1. Quantifiers from the choice function (p. 99 r01-r03)
Statement: with A(e_A) <-> (Ex)A(x) and A(e_notA) <-> (x)A(x) one has the calculus of quantifiers.
1. The two equivalences agree with the choice axiom A(b) -> A(e_A). r02, r03: L01, L02.
2. Axioms and rules for (x), (Ex) follow; the rules by putting the epsilon term for the free variable. r01: L03 (the derivation is not on this page).
3. The description is contained in it. r03: L04.

Verdict: *complete as read* (a statement; the proof is supplied by L03).

## 2. Consistency with a single epsilon (p. 99 r05-r22)
Statement: a proof figure with one epsilon term e, for one formula A, in which only A(t)->A(e), e/=0 -> A(e), A(t) -> e<=t are used, cannot end in a false numerical formula.
1. Free variables removed. r11: L52, not checkable here.
2. e := 0; kinds 2 and 3 are true. r13: L06.
3. If a formula of kind 1 is false there is z with A(z), not A(0). r14-r16: L07.
4. The first z0 with A(z0) is found in 0..z, z0 /= 0. r16-r18: L08.
5. e := z0; kinds 1 and 2 are true. r18-r19: L09.
6. Kind 3: A(z1) gives z1 = z0 with strokes, delta(z0,z1)=0. r19-r22: L10. The first z0 is needed, a later one fails.

L05: the three kinds together leave exactly one value for e, so step 4 finds the only possible one.

Verdict: *complete as read*, under one condition not said here: the value of A(z) does not depend on the replacement for e. L11 shows that it cannot be left out; page 117 states it.

## 3. Choice for functions, well-ordering (p. 100)
Axioms. A(g) -> A(e_f A); equality of choice. r01-r03: L12, L13. For numbers the second is provable. r04: L14.

Definitions and what they say:
1. f codes an ordering of a set of numbers. r05-r10: L15.
2. A(h,f): h is a segment. r12-r17: L16.
3. f is a well-ordering. r18-r24: L17 (equivalent to "every non-empty subset has a first element", all codes on up to 4 numbers), L18 (rejects the descending order), L20 (the sentence of r25).
4. The clause of r20. L19: it matters exactly when *every* number belongs to the ordered set; otherwise, with h the whole set, a non-member a satisfies the matrix because both sides are false.

The code presupposes f(a,b)=2 iff f(b,a)=3; the page does not write it.

Verdict: *complete as read* (definitions; checked on finite sets).

## 4. Well-ordering of the functions (p. 101 r01-r08)
If the functions are well-ordered by a relation, "the first f with A" makes equality of choice provable. L49; the sign, L50. That such an ordering may be postulated: L55, not checkable. r01-r03: L53, L54, not checkable.

Verdict: *complete with the change of L50* and the first reader's insertion of the functions; the reason is reconstructed.

## 5. Recursion schema (p. 101 r05 - p. 102 r22)
Statement: for given k and b there is f with f(0)=k and f(x')=b(f(x),x) for all x.
A(f,n): f(0)=k & (x)(x<n -> f(x')=b(f(x),x)).
1. Case function phi. p. 101 r09-r11: L21.
2. Goal. r12-r13: L22. Formula with n. r14-r16: L25 (the corrected < is needed).
3. Start: g0(x)=phi(x,0,k,0); g0(0)=k; A(g0,0); (Ef)A(f,0). r17-r22: L23, L24, L26.
4. Step function g(x)=phi(x,n',b(f(n),n),f(x)); its three equations. r23-r27: L27, L28, L29.
5. f(0)=k -> g(0)=k. p. 102 r01: L30.
6. x<n -> x'<n' -> g=f at x' and x. r03-r04: L31, L32.
7. The equation passes from f to g, below n, then below n'. r05-r09: L33, L34, L35 (needs L29), L36.
8. (x) before both sides; A(f,n) -> A(g,n'). r10-r11: L37, L38.
9. r12, (Ef)A(f,n) -> A(g_{f,n},n'): L39, fails; f is free on the right. The ink is plain. Not used afterwards (L40: what was meant).
10. A(g,n') -> (Ef)A(f,n'); hence (Ef)A(f,n) -> (Ef)A(f,n'). r14-r16: L41, L42. This rests on step 8, not on step 9.
11. Induction: (Ef)A(f,n), n free. r16-r17: L43.
12. n := a', the premise a<a' dropped. r18-r21: L44 (a<a' is true), L45, **fails**.
13. The recursion function is e_f B(f). r21-r22: L48, given the goal.

Verdict: *gap at step 12*. The a put for n is caught by (a) in A(f,n). Done correctly (L46) the substitution gives the premise c<a', which cannot be dropped. From "for every n an f" he goes to "one f for all n". The step is invalid in general: descending sequences exist for each length n, none without end.

Repair (reconstructed, L47): two functions with A(f,n), A(h,m) agree up to the smaller of n, m (induction); let f_n = e_f A(f,n), F(x)=f_x(x); then F(0)=k and F(x')=f_{x'}(x')=b(f_{x'}(x),x)=b(F(x),x). The theorem is true.

Outside the program: < was introduced by the recursion for delta (p. 116), so < or delta has to be kept as basic (L56).

## Against the lecture account
Nothing is contradicted. It calls the same passage of page 102 faulty; L45 confirms this. The first reader's remark that the properness clause was simply forgotten is made sharper by L19.
