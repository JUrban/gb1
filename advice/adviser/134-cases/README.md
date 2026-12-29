# Study 134 · Why six cases survive on page 48

**Use the list to reconstruct a missing sign. Use a second look to decide
between two equally good arguments.** The clearest example is the first
live pair on [page 48](../../../photos/PB-Lect29-30/P3060490.JPG).
The reader knows one M should have a short bar. It puts it on the top M.
The reference and the stronger horizontal stroke put it on the bottom M.
Both placements prove the same thing.

## What transferred

I froze the [test and centres](plan.md) before measuring. I knew the
development pages and proposed the relations by hand. I fitted the
[study 133 reader](../133-joint/reader133.py) on 58 letter positions
from a single [photograph of 50–51](../../../photos/PB-Lect29-30/P3060491.JPG).
I excluded page 49 because it shares a photograph with 48. The test
uses three live vertical pairs on 48 and four lists of four expressions
on [47](../../../photos/PB-Lect29-30/P3060489.JPG). The reader gets the
operators, letters, expression centres, grouping and which column is
canceled. It must supply all 44 bar decisions simultaneously.
A sign here means **bar present or absent over one letter**.

| Evidence | Signs / 44 | Expressions / 22 | Whole lists or pairs / 7 |
|---|---:|---:|---:|
| Always plain | 29 | 9 | 0 |
| Independent visual decisions | 32 | 12 | 1 |
| Ink with local list and inference rules | 40 | 18 | 5 |
| Also use the other page and the explanation | 40 | 18 | 5 |
| Follow-up, same full rules with no ink, plain first on ties | 40 | 20 | 6 |

Local constraints fixed ten decisions and spoiled two. One fix was the
M at 47.13d, where the window falls off the page. We gave it zero
evidence. On the remaining 43 the change is 32 → 39. **All eight net
gains come from page 47.** On 48 the reader trades one error for
another and stays at 10/12. The four remaining misses are the M signs
of 47.11a, 47.11c and the two in the opening example.

The [reference for 47](../../../annotations/gaps2930/p047.json) and
[reference for 48](../../../annotations/gaps2930/p048.json) are project
readings of gaps, with uncertain passages. These counts measure agreement
on a constructed task. The handwritten text, its interpretation and the
layout were available to the experiment designer.

## What the argument supplies

The first two lists at 47.11–13 each cover all four ways to bar two
letters. The two rows at 47.16–17 each hold the outer letter's sign
constant, with both signs of M for each operator. The decoder tries
all orders within these rules. Taking one formula per row gives 16 pairs.

Read `A ∨ M` as holding for every object and `+(B & M)` as requiring
some object. Ask whether the two premises together force any of the
four A,B cells to be empty or inhabited. [The solver](cases134.py)
checks all 255 nonempty sets of A,B,M object types. An independent
[algebraic check](test134.py) agrees on all 64 signed premise pairs.

* With the same M sign, a constant M can satisfy that part of both.
* Two existential statements can use different witnesses.
* Opposite M signs and at least one universal give a consequence.
  Two universals exclude one A,B cell. A universal and an existential
  force one to be inhabited.

This gives two successes for each of the three eligible operator orders,
hence **six**. All four apparent rejects at 47.19–23 fail the same test
using their tentative readings. Even the last pair, with opposite M
signs, only offers two existentials. Their weaker consequences fall
outside the tested family.

### When the next sentence helps

Suppress one score at a time on 48.02–03 and retain all the other noisy
scores. A tie means the best assignments disagree on that sign. Assignment
counts include 47.16–17 and 48.02–03, excluding the first two lists.

| Cumulative rules | Assignments | Right / 12 | Wrong | Tied |
|---|---:|---:|---:|---:|
| Local rows and an informative consequence in each pair | 32,768 | 4 | 2 | 6 |
| Each displayed pair comes from the preceding rows | 512 | 10 | 2 | 0 |
| Six successful pairs in the product | 512 | 10 | 2 | 0 |
| Three shown plus A/B exchanges exhaust the six (48.04) | 128 | 11 | 1 | 0 |
| Exchange M with its complement between II and III (48.05) | 128 | 11 | 1 | 0 |

The count is invariant across all 64 candidate row orders and outer
signs. The A/B sentence, in contrast, rules out showing the same mixed
case twice. It recovers the top M in II when hidden. The following M
sentence then repeats a consequence already enforced. Swapping the
bottom image scores of II and III drops the full rule to 8 right and 4
wrong in this test and 36/44 with all scores present. Alignment matters.

## Follow-up after scoring

[Controls](controls134.py) show two ways to overstate the result.

1. With zero evidence, every sign has a legal opposite. Uniform legal
   assignments average 22/44. But simply breaking ties in favor of
   plain letters first gets **40/44**, including all twelve on 48.
   Flipping which early term varies fastest in each list and which
   middle sign comes first later gives 22–44 across eight conventions.
   Choosing the perfect convention now would use the answers.
2. Rank questions by the score lost if that sign must change. The two
   opening M positions tie for the smallest gap, 0.088 log odds.
   A correct answer to either would bring agreement to 42/44. A uniform
   random single correct answer averages 40.18. This assumes a reliable
   reviewer.

A direct reread also works here. Compare the largest of the detector's
nine stroke features between the two candidate M positions. The first
pair scores 0.756 above and 0.950 below. Across four horizontal pairs
on 47.16–17 and three vertical pairs on 48, the stronger peak selects
the marked M **7/7** versus 6/7 using learned log odds. Using peaks on
those seven comparisons gives 42/44. Extending it to both early lists
costs two signs at 47.13c–d and returns to 40/44. A missing window has
zero score, which unfairly favors its rival on a positive scale.
These comparisons were designed after seeing the errors.

**For Alice.** On the next table, freeze both the likely ordering and
its reverse before scoring. Have the solver identify two readings with
the same consequence and request a side-by-side stroke comparison
where they differ. Include pairs that repeat exactly and allow
“neither” when a crop is incomplete. Compare with the plain-first rule
and report switches both ways. Ordering alone is a strong competitor.

## Reproduce

From here in the study 133 Python environment, run

```sh
python -B score134.py
python -B controls134.py
python -B test134.py
```

The first command prints per-site scores and predictions. Side 0 is
the outer letter, side 1 is M. A masked prediction of −1 is a tie.
The last three columns in the summary count correct signs at 47.11–13,
47.16–17 and 48.02–03. No edition or benchmark changes.
