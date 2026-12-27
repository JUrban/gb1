# Referee's report, item 18 (R184, R186, R187)

**Verdict: stands.** One side remark outside the proofs gives only half its reason. It is closed below.

## The statement

I compared rows r03-r06, r15-r18 and r20-r23 of page 113 (text and overview photograph, r12-r19 also enlarged) and r02-r07 of page 093 (text only) with `answer.md`.

- **R184.** The page says that identity is characterised by the two formulas, as universal replaceability. The answer proves that they hold of identity and of no other relation. It does so for every domain, and also in the calculus for two signs that both obey the axioms. This is the page's statement.
- **R186.** The page says the three laws bring about replaceability only for statements in which no other basic relation occurs. The answer proves replaceability for all formulas in the one relation, and gives a countermodel with a further predicate. Its reading of "only" (without the restriction there is no guarantee) is the sensible one. The exclusion of operation signs is stated openly. It is necessary, and agrees with the remark on page 114, r19-r20.
- **R187.** Page 093 itself calls it a rule. "Nothing to prove" is right, so there is no proof to referee.

## The steps

All 24 lines are in `steps.tsv`. The places I doubted:

1. **R184, "Both axioms are needed".** The reason given is that the second axiom alone holds of every part of identity. That shows only that the *first* axiom is needed. For the second one needs a relation that obeys the first alone: the total relation on two things does (J03). The remark is true, and nothing in the proof uses it.
2. **R186, "x not in F"** must be read "x not *free* in F". Otherwise a formula that binds x falls under no case. The reason given (F(a) and F(b) are the same formula) fits exactly this reading, and the program uses it. A matter of wording, not a gap.
3. **R186, connectives.** With the simple arrow as hypothesis the case of "not" would fail (J09). The answer rightly proves the equivalence.
4. **R186, quantifiers.** The condition on the variable holds because bound letters are chosen apart from a and b, as the claim says. The hypothesis is applied to a formula with y free, which the claim covers. The lines before and after the two rules are propositional consequences of what is cited (J10).

## The first reader's programs

All 12 checks pass (13 seconds). The derivation checker is sound as far as I can see: it verifies substitution, the condition on variables, and propositional consequence by complete case distinction. Two checks test less than claimed:

- **K04** is cited for "the second alone holds of every part of identity". It tests that nothing but parts obeys it, and that the empty relation does; not that every part does. Its line also says "both are needed", which it does not test for the second axiom. J02 and J03 supply this.
- **K07** checks that each derivation is correct but never compares its last line with the formula to be proved. I ran the comparison (`checks/probe_k07.py`): right in all 1500 cases. In 835 of them the letter x is free; the others are trivial.

K06 does compare the conclusion; x is free in 31865 of its 38710 formulas.

## My own programs

`checks/run_all.py` has 12 checks, all passing, in under a second, without the first reader's code:

- R184: all relations on 1 to 4 things with all predicates (J01-J03).
- R186, the statement itself: for every equivalence, the types of k-tuples were computed by refinement. This settles at once all formulas with k letters, *of any depth*, in that structure: 3 letters on 1 to 5 things, 4 letters on 2 to 4 things, 97 cases, no failure (J04). With a further predicate, or without symmetry or transitivity, the same test finds failures (J05, J06).
- The steps of the induction, each from only what it cites (J08-J10).
- Operations: they can separate things that agree, with 3 things at the least (J11).
- R187: the page's formula holds just when one value fits (J12).

I found no counterexample.
