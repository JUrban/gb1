# Referee's report: R216 (page 93, r12-r16)

**Verdict: stands.** One citation in step 4 is incomplete; the missing premise is already in the proof.

## The statement

I read r12-r16 on the row sheets. The formulas agree with the text as read: to introduce the nested term one must first prove Sol_b B(a,b) and then Sol_a A(a, eps_b B(a,b)); Sol_a A(a,c) in general need not be proved. `answer.md` proves this under the rule of r02-r08: a proved Sol licenses the term and its starting formula, an inner eps only if its Sol was proved before.

"Enough" is largely an application of that rule: steps 1 and 2 are the whole licence. Steps 3-5 add what the page does not state (the pair is unique, the second condition has an eps-free form). The answer does not present them as the page's words. The page's "must" is covered by the remark on the order.

## The steps

All steps are true (`steps.tsv`, 17 lines).

* **Step 4, "x = e".** It cites only uniqueness in Sol_a C. That compares two things that both have C, so A(e,t(e)) is needed too. Without it the step fails (J03). The formula is the starting formula of step 2 and is displayed in step 3; the first reader's program calls it by name at this place. I count this as an unnamed premise, not as a missing argument. Full wording: "A(x,t(x)) by the line before, A(e,t(e)) by step 2, so x = e by uniqueness in Sol_a C".
* **Step 4, "y = t(x)"** likewise uses B(x,t(x)), but step 1, which it cites, states that formula.
* **Step 5** is right in both directions. "Without eps" means without this eps: A and B may contain earlier ones.
* **Order forced.** True of the formula in r15, by r07-r08. Its eps-free equivalent from step 5 could be proved at any time, so this is a matter of the rule's wording, not of logical dependence.
* **Semantic side.** Right for models of any size: t is fixed at each argument, then e. It is argued, not computed, and the answer says so.
* **Both two-element examples** are right.

## The first reader's programs

All 9 checks pass. I read the kernel: hypotheses, the variable conditions, substitution and the two introduction rules are handled correctly. K01 and K02 only take the two Sol statements apart and put them together again; that is proper, since they are the hypotheses.

Three checks assert less than their printed line says:

* K03 tests for the pair statement only that it begins with an existential sign.
* K04 tests only that the theorem is closed and rests on the premises, not which theorem it is.
* K05 tests only the same dependence and that one side has no inner eps.

Another theorem in their place could pass. I compared the theorems actually built with the announced formulas, and they are the same (J08), so nothing is lost. K06 refuses for the reason stated (J09). K07 is a sample and is called one.

## My own checks

`checks/run_all.py`: 9 checks, all pass.

* J01, J02: step 4, and the uniqueness direction of step 5, over all identifications of the five terms involved and all truth values. As these claims are universal and only finitely many instances of the premises are used, this settles them for domains of any size.
* J03: each of the four premises of step 4 is needed.
* J04, J05: on 1 to 3 things, exactly one choice of t and e satisfies the starting formulas; the two forms of the second condition are equivalent; the pair is unique.
* J06: on two things, the nested condition occurs without the general one and the reverse; both named examples are right.
* J07: the page's own example (r17-r19), numbers 2 to 60: the nested condition holds, the general one fails.
* J08, J09: the first reader's theorems and refusals, as above.

I found no counterexample.
