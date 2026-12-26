# Referee's report: page 31, r13-r16 (R080)

**Verdict: stands, with a gap.** The gap is in part 1, case (i). I close it below.

## The statement

Rows r13-r16 (overview, and the photograph of r15) say: a system has *different* axiom systems if and only if it contains a cycle a1->a2, ..., an->a1. No lower bound for n is given, and "independent" does not occur.

`answer.md` proves the corrected form in R080, for any finite number of elements, with the page's one rule and its notion of a closed system. That is what the item asks for. It is not the page's sentence: it adds "independent", and it excludes a two-element cycle connected with nothing else. The answer says so openly. Of the page's sentence, read with "independent", the necessary half follows from the theorem; the sufficient half is false (a<->b alone). Hence "in part".

## The steps

All are in `steps.tsv`. All claims are true, and all but one follow from what they cite.

**The gap: case (i), "So the sentences of T inside C are exactly H".** The reasons given are (P) and "no c_i->c_{i+1} comes by the rule from two other sentences of H". The second excludes only a single application of the rule to two members of H. Thinning removes a sentence as soon as it is *derivable* from the others, by a derivation of any length. For m = 3 there is no difference, since only two other sentences remain. From m = 4 there is.

Example: a->b, b->c, c->d, d->a, a->d. This set generates a whole class of four; none of its members comes from two others in one application; yet a->d is superfluous, by way of a->c (J06).

*Closing it.* In H exactly one sentence starts at c_i, namely c_i->c_{i+1}. T generates c_i->c_{i+1}, so by step 0 there is a path in T from c_i to c_{i+1}. By (P) it uses only sentences of H, so its first step is c_i->c_{i+1}. Hence this sentence is in T. The same holds for H'. All premises used are available.

Steps I doubted and found sound:

* *Case (ii).* The sentence of T leaving the class must start at a, because those starting at b were dropped. Reversing all arrows keeps closure, derivability and independence.
* *(gamma).* If the first step x->z does not end in y, the rest of the path gives z->y in R, so z lies between.
* *Induction.* Every z between x and y is alone in its class, since it is linked to x. "Likewise between z and y" is a true mirror image: w = x would put x and z in one class. The count falls because z is not between x and z.
* *a->a not counted.* Deleting (beta) suffices, since paths between different elements need no step z->z.

## The first reader's programs

13 of 13 pass. I read them. K04 and K07 really list every independent axiom system (4 elements with a->a counted, 5 without). K05 and K08 build T, T' and M and test them. K09 is a sample and is called one. None tests less than claimed. But "complete listing up to 5 elements" holds only for the convention without a->a; with a->a counted it reaches 4, as the section "Checks" says.

## My own programs

`checks/run_all.py`: 9 of 9 pass, with no code taken over.

* J01, J02: all subsets listed directly for 1 to 3 elements, both conventions. Also tested there: exactly one independent axiom system exists if and only if the indispensable sentences generate R.
* J03, J04: by that criterion, the theorem on all 154303 closed systems on 5 elements with a->a counted, beyond the first reader's range.
* J05: the 6942 systems on 5 elements without a->a.
* J06, J07: the gap, and its repair for m = 3 to 12 in both directions.
* J08, J09: the two counterexamples to the page's sentence.

## Consequence

R080 may be called proved for every finite number of elements once the sentence in case (i) is replaced by: "and c_i->c_{i+1} is the only sentence of H that starts at c_i". The page's own sentence still fails as written.
