# Referee's report: the recursion theorem, pages 101–102

**Verdict: stands.** Certainty 97.

## The statement

The item asks for a derivation of page 102 r21 (first set up on 101 r12) from the axioms of pages 098, 100, 101, by f_n and F(x)=f_x(x), with the order of page 037. I compared 101 r09–r27 and 102 r01–r22 with the photographs. What is derived is r21 exactly, with 𝔞 a constant and 𝔟 an undetermined two-place function, and also r22, the same formula for ε_f 𝔅f. The conclusion has no hypotheses left. So the statement is the page's.

The *step* of the page (r18–r21) is not proved, and answer.md says so: it is replaced. That is what the item wants.

Two choices of the calculus are visible, and both are allowed:

* 098 r04 is read with ≤ in the sense of page 037. The item prescribes this. Whoever objects has the second derivation, which uses the induction schema (098 r20; page 102 r17 appeals to it) and not r04.
* For f(·) a term with one open place is put, also one with ε_f and with the open letter inside its scope, f_x(x). The insertion rule on page 117 permits this and itself inserts an ε-term.

## The steps

* **Order.** The definition is Φ of page 037 with "h(x)=0" for "P holds of x". Page 037 has F(a,b) for the successor relation; here it is b=a'.
* **Step 1.** H is a proper term. Px → H(x)=0 needs 098 r03; the converse needs also 0'≠0. Correct for any P, also one with (f).
* **Steps 2–4.** Correct. "a≤b → b=a ∨ (Ey)(…)" follows from step 1; a'=b' → a=b enters only at a<n' → a<n ∨ a=n.
* **Step 5.** Right: P is x=0 ∨ x=b, r04 is used twice with the same ε-term, e≤0 gives e=0 without induction, so 0≤b. Step 1 then gives induction for every P. No circle.
* **Step 6.** Correct; induction is available by then.
* **Pages 101–102.** Followed in the writer's order. r12 is rightly omitted (f free on the right, bound on the left); r16 comes from r11 and r15.
* **(i)** The hypothesis is x≤n & x≤m, the conclusion includes the end point, and x'≤n gives x<n by definition. Correct.
* **(ii), (iii)** F(x') uses A(f_{x'},x') at x, with x<x', then (i) with n=x', m=x at x. Both premises hold. Correct.
* **Independence.** The structure (numbers and c=c') satisfies the other axioms used, with all functions and true choice. f(c)=φ(f(c),0,0',0) has no solution. Correct; it is an argument by hand and is called so.

I found no step that does not follow.

## The first reader's programs

12 of 12 pass. I read the kernel: the rules for letters, binding, (Ef) and insertion are sound, and an axiom enters only by name and is recorded. The derivation is a real derivation, not a truth-table or finite test. Remarks:

* K12 tests less than its line says: it tries 50 numbers and c, and the rest of the independence claim is by hand. (My J08 takes the cases.)
* K02 shows induction for one undetermined set h(x)=0. This suffices, because the same procedure is run on the other formulas needed.
* K03 does not compare 101 r22 with typed text, though it is derived.

## My own programs

`checks/recheck.py` records the rule calls of the derivation and recomputes every conclusion in another representation (named bound letters), with my own substitution, truth tables, order formula and axioms. The end formulas are typed by me.

* J01, J02: all 787 and all 600 steps confirmed; the only axioms are the six he lists and 098 r04, or induction.
* J03: my checker refuses four false inferences.
* J04, J05: the order facts and step 5 on all 288 successor maps on up to 4 things.
* J06, J07: (i) and (iii) on all tables with two values on 0..4 and three values on 0..2, for every possible choice of f_n. No counterexample.
* J08: the independence example.

## Remaining trust

Sequents with hypotheses are used, so the usual deduction theorem is presupposed. It is standard, and answer.md names it.
