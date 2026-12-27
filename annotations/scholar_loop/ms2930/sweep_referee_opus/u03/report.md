# Referee's report on R289 (p. 123, r12-r13)

**Verdict: stands.** No step of the proof fails. Two wordings should be more exact, and one side remark needs a reason it does not give.

## The statement

The page says: "Jedes Axiomsystem der ersten Stufe lässt sich auffassen als eine solche Beziehung zwischen den variablen Prädikate[n]." I looked at the photographs of r12 and r13; I claim no independent reading of the shorthand. "Eine solche" points back to r08-r11: relations given by a first-level formula in predicate variables. (a)+(b) says this.

Two conditions are added, both openly.

* *Finitely many axioms.* The table's row R289 has it too. On p. 90 the lecture writes 𝔄1, …, 𝔄k and puts variables for Pu, Gr, Inc and "="; p. 102, as read in `whole.md`, combines several axioms into one formula by conjunction.
* *No free formula variable in an axiom*; see the last doubtful point.

I call the statement the page's, for axiom systems as the lecture uses them. For infinite lists "jedes" is not proved, and `answer.md` says so.

## The steps

Steps 1-4 (the lemma) follow. The induction hypothesis covers all values v, as step 4 needs. The variables are new and one for each predicate, as step 2 needs (J03: otherwise the lemma fails). Step 5 follows from the lemma and the table of &.

Points I doubted:

* **(a), "whose free signs are just these variables".** Literally so only if every basic predicate occurs in some axiom, which is the natural reading. If a predicate T is listed that no axiom mentions, add (x)(y)(T(x,y)→T(x,y)); the models stay the same (J04). (b) is not touched.
* **Free individual variables, "(K04)".** K04 is a sample on domains 1-2 and proves nothing in general. The reason is the meaning of (x), as used in step 4; it is immediate.
* **The infinite list.** The argument is right. At a quantifier r ≥ 1, so at most q−1 things are in use and an unused one exists among q. P(x) is true on both sides. A closed formula has q ≥ 1. The domain of q things fails A_(q+1). Comparing two domains is legitimate, because (b) demands one F for every domain.
* **"it needs (X), so it is not of the first level".** Asserted, not shown. An axiom with a free formula variable contains no (X), and p. 120 speaks of first-level formulas with formula variables. Needed is the rule of p. 114: as a premise such an axiom is interderivable with its closure by (X). `lecture_v3.md` (on "First stage") says this, so the exclusion can be justified. The remark limits the statement and is no step of the proof.

## The first reader's programs

All six checks pass when run. K02 compares F with descriptions of the models written directly on sets, completely for four systems on domains 1-3. K03 and K04 are called samples and are samples. K01 and K05 are as described. K06 tries q against q+1 and q+3 things only, though its line says "more than q things"; J08 covers all sizes up to 9. I count no check as testing less than claimed in substance.
The item also asked for `lines.tsv`; it is not in `proof/`. A missing form, not a missing argument.

## My own checks

Eight checks, eight pass; my own evaluator, none of the first reader's code.

* J01: the lemma on all 68380 formulas of nesting at most 2 over five atoms, two basic predicates exchanged, all interpretations on domains 1-2.
* J02: (b) on 7600 systems of two closed axioms (partly a sample).
* J03, J04: the two conditions on the variables named above.
* J05: generalisation of free variables, 33800 cases.
* J06: 6000 random closed formulas of depth q ≤ 4 have the same value on q, q+1 and infinitely many things, P holding of all.
* J07: A_q separates q−1 from q things, so the bound is sharp (q ≤ 5).
* J08: the counting step, q ≤ 6, all sizes up to 9.

No counterexample was found. The general statement rests on the induction, which I checked by reading.
