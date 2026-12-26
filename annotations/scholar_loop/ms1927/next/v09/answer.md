# The repaired proof of the recursion theorem as a derivation

**Item.** Derive (Ef){f(0)=a & (x)(f(x')=b(f(x),x))} (page 102 r21) and B(ε_f B f) (r22) from the axioms of pages 098, 100, 101, with the order defined as on page 037, by f_n = ε_f A(f,n), F(x) = f_x(x).

**Outcome.** Done, completely. Every step passes a proof kernel (`checks/kernel.py`); the derivation is `checks/derivation.py`. No recursion schema is used, and < is not a basic sign. The schema of induction can also be left out.

## What is used

* Logic: truth tables, detachment, rules for (x), (Ex), (f), (Ef), equality. For f(·) a term with one open place may be put (rule of page 117, used on page 102 r14).
* a'≠0; a'=b' → a=b.
* 098 r03: Pb → P ε_x Px. 100 r01: Ag → A ε_f Af. 101 r10, r11: φ.
* Either **098 r04**, Pb → ε_x Px ≤ b (787 kernel steps), or the **schema of induction** 098 r20 (600 steps).

Not used: 098 r05, a≠0 → a=(δa)', and equality of choice (100 r03).

P may be any formula, also one with (f) and ε in it. The derivation depends on this in step 1 (P contains ≤, hence (f)).

## The derivation

**Order.** a≤b :⇔ (h){h(a)=0 & (x)(h(x)=0 → h(x')=0) → h(b)=0}. This is Φ(a,b) of page 037, with "h(x)=0" for "P holds of x". a<b :⇔ a'≤b.

1. *Sets as functions.* For a formula P put H(x) = ε_y{(Px & y=0) ∨ (¬Px & y=0')}. By 098 r03 and 0'≠0: Px ↔ H(x)=0. So a≤b, Pa and (x)(Px→Px') give Pb for every formula P.
2. a≤a; a≤b → a≤b'; hence a<a'.
3. a≤b → b=a ∨ (Ey)(b=y' & a≤y): by 1 with the right side as P. Hence a≤0 → a=0, ¬a<0, and a<n' → a<n ∨ a=n (102 r09).
4. By 1: a≤b → a'≤b', hence a<n → a'<n' (102 r03); transitivity; a'≤b → a≤b.
5. *Induction.* Let Px be x=0 ∨ x=b and e = ε_x Px. P0 and Pb hold, so by 098 r04 e≤0 and e≤b. By 3, e=0; so 0≤b. With 1 this is induction for every formula.
6. By induction ¬a<a, so a<n → a≠n. Also a<b ↔ a≤b & a≠b, and a<b ↔ ¬b≤a, so the sign agrees with pages 098 and 116.

**Pages 101–102.** With A(f,n) as on 101 r16, fifteen formulas from 101 r20 to 102 r17 are derived one by one in his order: (Ef)A(f,0); the equations for g_{f,n}; A(f,n) → A(g_{f,n},n'); (Ef)A(f,n) → (Ef)A(f,n'); (Ef)A(f,n). 102 r12 is left out: f is free on the right, the kernel refuses it, and nothing needs it.

**The repaired end.**

* (i) A(f,n) & A(h,m) → (x≤n & x≤m → f(x)=h(x)), by induction on x. At 0 both are a. If x'≤n and x'≤m, then x<n, x<m, x≤n, x≤m, so f(x')=b(f(x),x)=b(h(x),x)=h(x').
* (ii) f_n := ε_f A(f,n). By 102 r17 and 100 r01, A(f_n,n).
* (iii) F(x) := f_x(x). F(0)=f_0(0)=a. As x<x', F(x')=f_{x'}(x')=b(f_{x'}(x),x). By (i) with n=x', m=x: f_{x'}(x)=f_x(x). So F(x')=b(F(x),x).
* F for f gives r21; 100 r01 gives r22.

## The step on the page

Putting x' for n in r17 gives an f with the premise c<x', c bound and x free, not r21. The fault of r18–r21 stands; this derivation replaces the step.

## Can induction and 098 r04 both be left out?

No (argument by hand). Take the numbers and one more thing c with c'=c, all functions on them, true choice functions. All other axioms used hold. For b(u,x)=φ(u,0,0',0), r21 would require at c a value u with u=b(u,c); there is none, since b exchanges 0 and "not 0". With the page 037 order, 098 r04 says in effect that every thing is reached from 0; it carries the whole content of induction.

## Trust

The proof rests on the kernel. Against errors in it: substitution and binding tested on 6000 random formulas in two-element structures; ten order theorems tested on small structures; the final formulas compared with separately typed text. Sequents with hypotheses are used, so the usual deduction theorem stands between this and a derivation in his bare calculus.

## For the account and the table

* ITEM.md contains no line of the table, so none is changed in `verdict.tsv`. For R237 (`lecture_v3.md`), whose status I cannot see: the existence theorem deserves `stated, proof supplied by a reader`; the step r18–r21 itself `fails as written`.
* X40, and the two places in `lecture_v3.md` saying "computed on initial segments only": the facts are now derived.
* S39: once function variables and the page 037 order are there, 098 r03, r04 give induction without the law for δ. This does not mend the proof on page 098, which has neither.

Nothing remains open in the item. No reading is at stake. Page 037 was seen only in the running text (`whole.md`).
