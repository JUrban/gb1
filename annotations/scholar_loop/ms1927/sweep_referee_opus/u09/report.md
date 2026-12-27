# Referee's report on item (c) 9: R084 and R088

**Verdict: stands, with a gap.** R084 stands. In R088 the quantifier step of the general sentence uses a condition the claim does not state; without it the claim is false. I close it below.

## The statements

**R084 (p. 40, r04-r07).** The page says that forming the set of all ordinals gives a contradiction, without definition or proof. The reader proves this for von Neumann's ordinals and says that the definition is his choice. That is the page's statement under one definition; for ordinals as order types the proof as written does not apply. The entry should name the definition.

**R088 (p. 42, r10-r15).** The two examples are the page's. The general sentence speaks of *every* statement about a set; proved is the case where M stands only after "belongs to", as the reader says. So: in part. One further case is easy: an equation M = N becomes, by extensionality, "for all x: E(x) iff x∈N" (J15). M∈N remains uncovered.

## The steps

**R084.** I found no wrong step in L1-L4 and the theorem. Left unsaid, but available:

- L4 asserts without a reason that a∩b is an ordinal. It follows from the definition: v∈u∈a∩b gives v∈a and v∈b by transitivity of both; comparability and first elements pass to subsets of a. The program derives it (`lemma4`); J04 agrees.
- L2, L3 and the theorem use transitivity of a, b and w without naming it; it is part of the definition.

**R088, quantifiers: the gap.** The step cites "H has no free variable". H (for all x, x∈M iff E(x)) is closed only if E has no free variable except its argument. The claim does not require this; its proviso only protects the variables of t from the quantifiers of E, not the parameters of E from the quantifiers of φ.

*Counterexample to the claim as worded* (J11): two things 0 and 1, p = 0, E(t) is t = p, so M = {0} and H holds. Let φ be ∀p(p∈M). No variable of t is captured. φ is false; φ* is ∀p(p = p), true.

*Same omission in the sentence on set and predicate quantifiers* (J13): with a in M, φ = ∀E(a∈M) is true, φ* = ∀E E(a) false.

*Closing it.* Add: nothing free in E, other than its argument, is bound in φ. Renaming bound variables of φ always achieves this. Then H holds unchanged for every value of the quantified variable, so H ⊨ A↔A* gives H ⊨ ∀xA↔∀xA*, likewise for ∃ and higher quantifiers. The other cases are unaffected. For the page's bare property letter E and quantifiers over things, the proviso holds and the proof is complete.

## The first reader's programs

All 17 checks pass. `burali.py` really checks a derivation: hypotheses are compared with those claimed, cited instances are true axioms or earlier lemmas, and there is no circle. Three checks test less than they say:

- **K07** (irreflexivity needs well-ordering) cites no definition; transitivity and comparability are bare letters, so it cannot fail. The fact is true: J08 gives a model.
- **K14** compares a truth function with itself at equal arguments; it cannot fail. The fact is trivial.
- **K15** ("all formulas of two levels") joins level-one formulas only with atoms, and its property holds of everything or of nothing on each domain, so M is never a proper part (J14).

K17 is a sample, as labelled; the general fact is the instance a = M given in the text.

## My own checks

`checks/run_all.py`: 15 checks, all pass, no code shared.

- J01-J07: the lemmas, the unargued step of L4 and the theorem, on every membership relation on up to 4 things (extensional ones from L3 on). No counterexample.
- J09: both examples, all models up to 4 things.
- J10: the general sentence with E(t) = "t stands in R to something": level-one formulas over four atoms on up to 3 things; 15,912 level-two formulas on 1 thing, and on 2 things where M is a proper part. No counterexample.
- J11, J13: the counterexamples above. J12: the mended claim, level-one formulas, up to 3 things.
