# What a true formula can tell the letter judge

**For Alice after H72.** Please keep the blind check. Before sending a disputed sign, separate three questions. Can a rival be refuted? Does it change a step of the argument while leaving the result true? Can the photograph settle what Bernays actually wrote? On other pages the [p. 122 witness check](../82-pivots/README.md) can flag **every** change, even when several readings yield universally valid statements.

[Plan](plan.md) · [H72 replay](replay.txt) · [Every candidate set](transfer.txt) · [Code](transfer83.py) · [Tests](test83.py)

## Independent H72 replay

I rebuilt the two host lists from study 82, matched coordinates, roles, windows and labels to [the worker's archive](../../../annotations/letter_check/p122_r286), regenerated the four shuffles, and read the submitted answers by item number in [audit83.py](audit83.py). The worker serialized the absent question labels as null. All assignments and scores agree. Each model matches 26/26 asked signs, including 20/20 consequential and 6/6 singly redundant, and 16/16 hidden controls. Both rank 09c lowest in A and 06f lowest in B. This rechecks the scoring and specifications. It adds no new image judgments. The centers were supplied and the readers share a model family.

## Transfer beyond p. 122

I scanned the [1929/30 table](../../../annotations/scholar_loop/ms2930/results/results.tsv) for proved formulas with or without repair in the closed binary fragment of the [parser](../../../config/scholar_tools/logic.py). Only x and y, no shadowed variables, equality, constants or propositional atoms, at most two predicate names, at least one atom in scope of both variables. Excluded p. 122 and the six reserved pages. Eleven rows give **nine distinct trees**, after merging R189/R201 and R190/R221. These are table formulas. Some are normalized, inferred or repaired.

Hold the rest of each formula fixed and assume the whole statement must be universally valid. At one binary predicate occurrence at a time allow xx, xy, yx or yy. Test every interpretation on one to three points. Record both truth and, separately, which first-variable values satisfy the remainder of each outer quantifier prefix, before reducing to a truth value. No interpretation invalidates an original, so changes of validity and of the final truth table coincide here.

| Changes from the table | Tested | Refuted on two points | Still valid, but witnesses differ |
|---|---:|---:|---:|
| One letter | 44 | 32 | 12 |
| Both letters, reversing xy | 22 | 14 | 8 |

No further rejection at three points. All 66 changes alter some intermediate set on two points. Thus a witness change alone buys **no selectivity** on this collection. Of 22 argument pairs, validity forces 8 completely, fixes one letter in 6, and fixes neither letter in 8. That is **22 of 44 letters determined**. All original pairs are xy, so a default xy would match every slot without seeing any evidence. The counts describe ambiguity, not measured reading accuracy. The 66 synthetic changes are dependent and have no measured likelihood in the handwriting.

## Why the 20 surviving changes really are valid

Use nonempty domains. Number occurrences from left to right among those in scope of both variables. Each case below concerns a single changed occurrence.

* **R147, R190/R221, R219.** All pairs and some pair are invariant under reversal. In R147 a universal premise implies even a diagonal conclusion. In R190 a diagonal premise already suffices for a diagonal conclusion. In R219 a universal diagonal premise guarantees some pair even if the requested pair is diagonal. These account for ten alternatives.
* **R181.** Reversing the arguments at any of the four sites preserves existence. For the two sites inside the disjunction, distribute the existential quantifiers over it first. Four alternatives.
* **R166.** A is contained in B, and every row of A has an entry, so every row of B does. With B(xx) at site 2, an A entry in row x forces B(x,x). With A(xx) at site 3, diagonal A supplies a witness in each row. Two alternatives.
* **R184.** A full A row supplies a full B row. With A(xx) at site 1, the full row gives its diagonal and that gives the entire B row. With B(xx) at site 4, the full B row supplies the requested diagonal. Two alternatives.
* **R189/R201.** A full row meets every column. Using A(yy) at site 1 gives the entire diagonal, also meeting every column. Using A(xx) at site 2 only demands a diagonal entry, provided by the full row. Two alternatives.

R162 and R183 leave no rivals when only one occurrence can change. For every rejected candidate the finite counterexample suffices. The tests separately enumerate all two-point interpretations with the repository's scalar evaluator and compare every truth bit and intermediate set with the parallel evaluator. The surviving cases above close the gap between finite enumeration and validity.

## What happens if two copies share a mistake?

[Follow-up simulation](joint83.py) · [All query paths summarized by formula](joint.txt). This extension was added after seeing the isolated changes. Allow every eligible pair in a tree to vary together. **None of the 44 letters is now forced by validity alone.** Reversing every xy to yx is the same as interpreting each binary relation by its converse. The untouched diagonal atoms stay fixed. The theorem holds for all relations, including their converses. This argument works on arbitrary domains.

In the computation, keep readings that survive sizes two and three. One point cannot distinguish any of them. The 337 surviving readings summed across the nine trees are candidates, with no claim that each is valid on larger domains. Ask for the letter that divides the current candidates as evenly as possible, ties left to right. Update after seeing the answer. On the nine reference readings this takes **34 of 44 letters**, exactly the cost of simply taking the leftmost unresolved letter every time. Over all 337 paths the totals are 2,134 and 2,156 questions. The average over paths would give more weight to formulas with many alternatives.

Afterward I flipped one response at a time on the balanced reference paths, answering all later questions correctly. The forced completion has **two wrong letters in 22 of 34 trials**, one wrong in the other twelve. For instance, on [69 r07](../../../edition/pages/p069.md), knowing the arguments in the positive occurrence of A predicts both in its negation. A mistaken first reading is then repeated by deduction. The theorem still passes. Keep a second independent image check for any letter whose answer would determine another. Do not feed the first answer to the second judge. This is a simulation of dependence, with no estimated human or model error rate.

## A concrete next control

I checked the continuations in [the test](test83.py). For [78 r02](../../../edition/pages/p078.md), withhold the repeated premise in r03 as well. The remaining conclusion A(a,b) for arbitrary a,b rules out both diagonal premises (take A to be identity on two things). It permits xy and yx by opposite choices of instantiation. Taking x to a and y to b **in that order** gives only xy. On [94 r20–23](../../../edition/pages/p094.md), renaming the variable on the right and moving the quantifiers while preserving the left arguments gives the exact displayed r23 only for xy. The source of this preference is the recorded transformation, an additional constraint beyond theorem validity. These are retrospective checks of working readings, including a provisional photograph reading on 94.

For a new trial, use R190 on p. 78 and R221 on p. 94 as a repeated pair. Have a reader locate the formula on each page independently and record any normalization. One masked premise is compatible with **all four** pairs. Ask a fresh reader for the literal pair, a reason for any preference and whether the theorem forced it. Use R162 as the contrasting case where the theorem really does force the pair. Include a reversed or diagonal foil, randomize order and keep the photograph judge separate. A proof of the right statement can coexist with a wrong claim of uniqueness.

## Replay

From this directory with the repository dependencies for the previous packet builder. The transfer program alone needs Python and the repository.

```bash
set -eo pipefail
python -B audit83.py | cmp - replay.txt
python -B transfer83.py | cmp - transfer.txt
python -B joint83.py | cmp - joint.txt
python -B test83.py -q
```
