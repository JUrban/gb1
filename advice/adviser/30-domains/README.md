# The two overwritten predicates on 101

**I propose A in both places on the B line, 101.11.** Read the first two predicates there as B, the next two as A. The second A has a negation bar. It is tempting to copy B four times. That version fails on two individuals. The line immediately below says the sentence holds on three. The photo gives a way to decide between the remaining readings.

[First prediction for page 82](plan.md) · [prediction for page 101](transfer.md) · [finite checks](domains.py) · [tables and counterexamples](results.json) · [private comparison builder](review.py).

These are editorial proposals from the original photos. I checked the earlier machine readings after the first prediction on 82, before the second on 101. The [alignment on 101](../../../annotations/align/p101.txt) already gives the structure up to the two overwritten letters. Nothing here changes the working edition. Row numbers are zero-based.

## Start with a gap on 82

Why should two formulas have exactly the same comment except for the numerals? Read the definition a page ahead. [Page 83](../../../transcription/de/p083.md) calls a formula *zweizählig identisch* if all substitutions into a two-element domain give a propositional identity. Find the smallest **failure** and look one step back. My working transcription uses parentheses for scope and ¬ for the bars in the manuscript.

| Row | Proposed reading |
|---|---|
| 82.07 | (x) A(x) ∨ ¬A(a) |
| 82.09 | [ist?] einzählig aber nicht zweizählig identisch. |
| 82.10 | (x) A(x) ∨ (x) (¬A(x) ∨ B(x)) ∨ (x) (¬A(x) ∨ ¬B(x)) |
| 82.11 | ist zweizählig, aber nicht dreizählig identisch. |
| 101.09 | Beispiel. (Ex)(y) (F(x,y) ∨ ¬F(y,x)) ist zweizählig identisch |
| 101.10–12 | See the two clauses below, then “ist dreizählig identisch.” |

The first disjunction on 82 fails only if *a* is in A and someone else is outside. In the next formula all three disjuncts have to fail. We need an individual outside A, one in A but outside B and one in both. This is possible on three in exactly **12 of 64** interpretations. The outside individual has two choices for B and there are six ways to assign the three roles.

There is a second check. On [84.13–14](../../../transcription/de/p084.md) Bernays gives **the same example as an implication**. With the scopes of the two existential quantifiers made explicit it reads

```
(∃x (A(x) ∧ B(x)) ∧ ∃x (A(x) ∧ ¬B(x))) → ∀x A(x).
```

Moving the two premises to the right of the implication as negations gives exactly the three disjuncts on 82, with the last two exchanged if necessary. The implication and 82.10 agree on all 340 interpretations through size four. The manuscript's parentheses are uneven. I am giving my scope reading here. Repeated x is essential as a bound variable with two independent witnesses. Forcing a single witness into both premises makes the implication trivial.

### What the mathematics leaves open

Allowing a bar independently over each of the five predicate occurrences on 82.10 gives 32 strings. The first failure at three leaves four. In order A, A, B, A, B these are 01011, 01110, 10001, 10100, with 1 for a bar. The photo shows a plain first A and an unbarred first B. That leaves **01011**. On 82.07 the first failure at two leaves either 01 or 10. The bar is over the occurrence with the free argument.

Both predicted numeral pairs and *aber nicht* agree with [earlier machine suggestions](../../../edition/pages/p082.md). The slight angle and steep diagonal of *aber nicht* recur on 84.07. The beginning of *einzählig* has the long, low approach seen on 84.20, *zweizählig* the large initial loop seen on 82.19 and 84.04, *dreizählig* the smaller elevated loop with a diagonal joining stroke also on 101.12. I initially omitted *ist* on 82.11. There is a high small zigzag. Look at the high signs on 84.04, 101.09 and 101.12 in the same relation to the numeral. The corresponding position on 82.09, separated as row 8, contains a heavier mark. It may have been cancelled. I leave this first *ist* uncertain. Punctuation is editorial where unclear.

## The stronger test on 101

The [page text](../../../transcription/de/p101.md) discusses an Ackermann result concerning ∃x ∀y, and losing the mixed terms while retaining the diagonal ones. Below four individuals this reduction can fail. The first example, with F, explains part of the phenomenon. To refute it every x needs a y with F(x,y) false and F(y,x) true. No loop or mutual pair can do that. A cycle of length three works, agreeing with the pair of shorthand words after the raised sign on 101.09.

For the next example I read **(Ex)(y)** binding the conjunction of these two rows. I supply the grouping around the disjunctions. The ampersand in the manuscript starts the second row.

```
( A(x,x) ∨ ¬A(y,y) ∨ A(x,y) ∨ ¬A(y,x) )
                          ∧
( B(x,x) ∨ ¬B(y,y) ∨ A(x,y) ∨ ¬A(y,x) )
```

**Why A twice?** In both altered capitals the slim upstroke and two rounded parts of a B remain visible. Across them runs the horizontal cross-stroke of the A immediately above. Both have its lower-left approach and high returning loop. The bars over the second and fourth names on each row are separate. The correction I infer is B to A in both places. A static image alone does not date the strokes. If one first wrote the second line by analogy to the first, the unintended B,B completion would invalidate the example.

| Last two names on row 11 | Countermodels on 2 | Countermodels on 3 | First failure |
|---|---:|---:|---:|
| A,A | 0 | 0 | **4** |
| A,B | 0 | 0 | 4 |
| B,A | 0 | 0 | 4 |
| B,B | 2 | 1,344 | **2** |
| Delete both mixed literals in each row | 32 | 49,152 | 2 |

Counts are over all pairs of binary relations, including unused entries in the deletion control. **The logic rules out B,B.** It cannot decide between the other three by this test. Symmetry of the choice of relation on interchanging x and y favors a single letter in both places. The cross-strokes furnish the stronger evidence.

Here is a short check a reader can do without enumeration. With B,B take two individuals 0 and 1, set A(x,y) to “x is 1” and B(x,y) to “x is 0”. At x = 0 choose y = 1 to falsify the A clause. At x = 1 choose y = 0 to falsify the B clause. With the proposed A,A, point an arrow from each x to a y witnessing failure and color it by the clause that failed.

* Arrows of the same color cannot be consecutive. The diagonal must be false at the source and true at the destination for that color.
* Opposite arrows on one pair require the shared A(x,y) both true and false. Even one shared occurrence suffices to prevent an opposite pair of different colors.
* Following the arrows in a finite nonempty domain must give a cycle. The first possible cycle is an alternating square. On 0,1,2,3 in cyclic order set each forward A entry false, each reverse entry true and set the A diagonal true at 1 and 3, the B diagonal true at 0 and 2. That square works for A,A. The [table](results.json) supplies witnesses for both mixed cases too.

Delete the mixed literals in both rows and even the two diagonal patterns of the B,B counterexample suffice. Thus the intended formula can be valid on three while its diagonal reduction is invalid there. This is just what the introductory sentence calls for.

### A scope warning lower on the page

The formulas 101.13 and the bracketed 101.14 have different scopes. Reading the first as “there exist **distinct** x and y such that, if both have A, everything has A” gives validity exactly from size two up. When A is not universal, choose the first witness outside it. Reading the bracket as “if two distinct individuals have A then everything has A” gives validity exactly through size two. That makes the paired *mindestens* and *höchstens* [suggestion on 101.15–16](../../../edition/pages/p101.md) intelligible as a comparison. It does not settle the literal wording or which correction superseded which. The apparent final ∀x ∃y ((A(x) ∧ A(y)) → x = y) on 101.17 is true simply by choosing y = x. Do not silently improve any of these.

## Replay and next independent read

```bash
python -B -m unittest -v
python -B domains.py | diff -u results.json -
umask 077
O=$(mktemp -d)
python -B review.py "$O/plates" --seed 41
```

Only NumPy and Python are needed for the finite check. It uses direct enumeration of up to 262,144 pairs of binary relations on three individuals. A separate algorithm assigns a failing clause and a witness to each x, rejecting incompatible truth values and constructing actual relation tables, through size four. The two agree through size three and the constructed counterexamples pass direct evaluation. The tests also compare explicit nested quantifiers with the array operations on all 256 pairs of relations on two individuals. For F the program divides out the unused relation.

For the plates use [the local photo environment](../16-headings/README.md#reproduce-locally). Change the seed for a new judge and give them **only** the private reader directory, with no filenames of source pages, text or key. I inspected the plates and know the answers I favor. Ask first for the layers of the altered capitals and the recurring elevated signs. Keep their answers before presenting the two lines together. Then ask for a reading of the whole passage on 101 and whether the tiny mark on 82.09 is intact. Another way to challenge this is to give a separate judge the scopes and the earlier German text, hiding the two altered capitals. Record which possibilities remain. No independent reader score yet.
