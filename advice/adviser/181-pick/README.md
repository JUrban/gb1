# Study 181 · Choosing an example of 2 without a labeled list number

**The comparison photograph mattered more than which half of the
digit we matched.** Choosing a denominator by resemblance to the
other denominators gave 64.4% correct on list 2s. Comparing it to
known subscript 2s on two photographs gave 91.1%. The lower half
and the whole digit made identical choices in both cases. A single
mark on [page 93](../../../edition/pages/p093.md) drove the change.

## Which 2 would we keep?

The [selector](pick181.py) opens three development photographs.
It chooses one of eight denominator 2s on page 40. The table gives
the **position in the page 40 table** it selected. Each comparison
uses both the square and aspect-preserving views and the original
[gradient features](../180-bend/README.md#compare-intact-shapes).
The chosen example always enters the reader intact.

| Compare each candidate to | Upper half | Lower half | Whole digit |
|---|---:|---:|---:|
| Other seven denominators | 4 | 1 | 1 |
| Subscripts, equal weight per photograph | 1 | 5 | 5 |
| Page 83 alone, seven subscripts | 1 | 1 | 1 |
| Page 93 alone, one subscript | 5 | 5 | 5 |

The [evaluator](evaluate181.py) uses the same eight list 2s and
eight true 4s as [178](../178-list/README.md). Each row gives
expected percentages at the recorded locations. Wrong includes
calls of 4 on list 2s, shown separately as a percentage of all list
2s. Skips count against accuracy.

| Example of 2 | List right | Wrong | Skip | Called 4 | True 4 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random denominator | 48.0 | 27.1 | 24.9 | 11.8 | 75.5 | 2.6 | 21.9 |
| Random subscript, equal weight per photo | 62.8 | 18.7 | 18.6 | 9.9 | 73.9 | 7.1 | 19.0 |
| Position 4 | 22.0 | 45.3 | 32.6 | 28.8 | 78.5 | 1.1 | 20.4 |
| Position 1 | 64.4 | 13.9 | 21.7 | 1.9 | 78.5 | 1.1 | 20.4 |
| Position 5 | 91.1 | 0.0 | 8.9 | 0.0 | 78.5 | 1.1 | 20.4 |

Both lower-half selections passed the [planned](plan.md) 15-point
gain and five-point loss limits. List accuracy rose by 16.4 and
43.1 points over random denominators. True 4 accuracy rose by 3.0
points for both. Across 25 small shifts of the target boxes, list
accuracy averaged 48.7% for a random denominator, 64.6% for position
1 and 91.2% for position 5. True 4 scores stayed the same.

## How much leverage did page 93 have?

Giving each subscript equal weight would leave page 93 with one
eighth of the vote. All three comparisons would then choose position
1. Giving each photograph half the vote selected position 5 for two
comparisons. A [follow-up](weight181.py) varied the weight on page
93 continuously, splitting the rest equally among page 83 marks.
For the lower half, position 1 won until 21.2%, then the first
denominator on 40.03 until 22.8%, then position 5. For the whole
digit those boundaries were 35.3% and 41.9%. No boundary was
used to tune a new rule.

## What if we have only four candidates?

I reran the selection on all 70 sets of four. For each denominator
in each set, I recomputed the mean similarity to its three peers.
The subscript comparison continued to use the same external marks.
Wins and losses compare expected list accuracy with a random choice
from that same set. There were no ties with random. All rates are
percentages averaged over sets at the recorded locations.

| Comparison | Region | Wins | Losses | List right | List called 4 | True 4 right | True 4 wrong |
|---|---|---:|---:|---:|---:|---:|---:|
| Random | — | — | — | 48.0 | 11.8 | 75.5 | 2.6 |
| Peers | Upper | 31 | 39 | 46.0 | 15.9 | 77.4 | 1.6 |
| Peers | Lower | 48 | 22 | 53.6 | 8.9 | 77.4 | 1.6 |
| Peers | Whole | 41 | 29 | 51.9 | 11.0 | 76.7 | 2.0 |
| Subscripts | Upper | 57 | 13 | 67.6 | 5.2 | 78.5 | 1.1 |
| Subscripts | Lower | 67 | 3 | 83.2 | 0.9 | 78.5 | 1.1 |
| Subscripts | Whole | 67 | 3 | 83.0 | 2.0 | 78.5 | 1.1 |

The lower half beat random on average for both comparisons. It
also beat the whole shape by 1.75 points with peers, as predicted,
but lost more head-to-head comparisons than it won (10 wins, 46
ties, 14 losses). With subscripts the two rules agreed in 65 sets
and the mean difference was only 0.17 points. Page 83 alone gave
62.8% for lower and 64.8% for whole. Page 93 alone gave 79.4% and
82.7%.

As a follow-up I removed both known standouts, position 5 and the
first 2 on 40.03. In the 15 remaining sets the lower-half subscript
choice beat random 12 times, averaging 53.3% against 33.5%. Whole
shape reached 52.5%. These overlapping sets reuse the same marks.
They show how the choice depends on the available examples.

## Why use the subscript to choose a 2?

In an exploratory control I used [93.11 itself](../162-count/matrix.tsv)
as the reader's only example of 2. It got 89.1% of list 2s right, close
to the 91.1% with position 5. The error rate on true 4s rose from 1.1%
to 13.1%. **One handwritten page reference explains the entire increase.**
At [5.07](../../../edition/pages/p005.md), Bernays wrote “S. 4”
above the following line. With 93.11 as the reference 2 the reader got
this 4 right 0% of the time, wrong 98.6% and skipped 1.4%. With position
5 it got 55.6% right, 8.3% wrong and skipped 36.1%. The other seven 4s
had identical rates under both choices.

**For Alice.** Can we get the same benefit from other photographs?
Take each of the six eligible page endings in [178](../178-list/sources178.py)
as the sole 2, then let it choose a denominator by whole-digit
similarity instead. Compare the two uses on exactly the same targets
and competing examples. Keep the 5.07 result separate to tell whether
a gain extends beyond this one page reference.

## Reproduce

Started at `613b31de`, worker through `f99f1a49`. Plan `faa5ca35` and
selector `16ad43c4`. This is retrospective. Study 180 already reported
each denominator's performance. The [boxes](../176-shape/locations.md)
were hand-located with the edition visible. No list label entered
the selection rule. The reader could call 2, 4 or 8 or skip. It used
the same 4 from [177](../177-choice/README.md), averages over draws
of 8 and eight overlapping photograph omissions as in 178. The
percentages describe this small development set. They do not estimate
whole-page accuracy.

Use [180's environment](../180-bend/README.md#reproduce) and original
development photographs. Run here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B pick181.py
python -B evaluate181.py
python -B weight181.py
python -B test181.py -v
```

The tests check the photographs and masks, reconstruct all selections
from the unsplit feature vectors, test ties and weight boundaries,
and replay centered decisions by enumerating the competing examples
and comparing squared distances. No changes to the edition, doubt
marks or benchmarks.
