# Referee's report: R208 (page 86, page 87 r00-r01)

**Verdict: stands, with a gap; the gap is closed below.**

## The statement

The definitions (r01-r17) need no proof. The rule r21-r23 is itself a stipulation, so what can be proved is that its results are formulas, that they equal the direct replacement, and that the name of the variable does not matter. The answer proves these.

It is the page's statement only **in part**, for two reasons.

* **Bound variables.** The Setting excludes them. The page asks that a occur as a *free* variable (r19-r20) and gives an ε expression as its counterexample, so expressions with bound variables are in view. The answer admits the restriction, but not in its headline.
* **Several arguments.** The Remark says the text describes one argument place. The rule r21-r23 does; but r06 and r08 name formula variables with several functionals, A(a, b) among them.

## Closing the gap

Let formulas contain binders, and let F[a := 𝔞] replace the *free* a only.

1. *Section 1.* The induction gets one more case. Replacing inside the body of a binder leaves a formula (or functional) there, so the whole keeps its kind. No condition is needed for this.
2. *Section 4.* The first step puts F for Aa and the second replaces the free a of this F, so the result is F[a := 𝔞] by definition, and by 1 it is a formula. Induction on H goes through binders in H as well.
3. *Section 5.* Let c occur in F neither free nor bound. The free a of F become c; no binder of F captures them, since none binds c. So the free c of F[a := c] stand exactly where the free a of F stood, and the second replacement hits just these. Hence F[a := c][c := 𝔞] = F[a := 𝔞]. A bound c spoils it (J08).
4. *Several arguments.* Replace a, b, ... in F at once; 1 and 2 hold word for word.

Being a formula is not yet being *correctly* inserted. For that, no variable of 𝔞 may become bound in F, and no other free variable of F may become bound in H (J12). The page does not state these conditions here; the answer mentions them as not covered.

## The steps

All inductions in sections 1 and 3 to 5 are right within the Setting. Smaller points:

* Section 5, case c = a: m is the identity and the equation holds. The proviso is exact: for F containing a, another letter c serves if and only if c is not in F (J06, on all small cases).
* Section 5 goes from F written with a to F written with c. The converse holds with the roles exchanged, so if a is not in the formula written with c. Otherwise it can fail (J09).
* Section 6 uses 0 = 0 and 0 = 1, which show no a. With a = 0 and a = 1 at the place 0 the same result comes out under the page's own condition (J10).
* Remark: putting c, d first and then the arguments one after the other needs c, d new to the arguments too (J11). The answer says only "new variables"; its K10 makes the second step at once.

## The first reader's programs

`run_all.py` prints 11 of 11. One check tests less than claimed. **K07** is said to test the two steps against direct insertion, but its first step replaces a by a, so both sides are the same call. With a deliberately wrong replacement function (`checks/mutate_k07.py`) K06, K08 and K09 fail and K07 still passes. Only its second half, that the result is a formula, is a real test. The others do what they say, as samples.

## My programs

`checks/run_all.py` prints 12 of 12. J02 and J03 test the lemma of section 3. J04 replaces K07: it makes the two steps on written text and compares with insertion on trees, with F containing A admitted. J06 to J09 test the change of variable, with binders in J07 and J08. I found no counterexample to the statement.
