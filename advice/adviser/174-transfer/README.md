# Study 174 · Where was the example written?

**The [two-vote retry](../173-examples/README.md) recovered no page
endings.** It helped on one shifted view of a formula subscript.
The bigger effect came from changing the examples used for the
first reading. Page endings helped read other page endings and
hurt on formulas.

I found no further standalone 2, 4 or 8 **denominators** in the
permitted 1929/30 development text. This tests transfer to other
uses of those digits. All boxes were supplied with identities
known. The reader sees the isolated ink and three possible digits.
This leaves locating the digit and deciding which digits are
possible to the scholar.

## First reading and frozen retry

[Plan](plan.md) at `42a45fb4`, [locations](locations.md) at
`ba892f72` and [reader](transfer174.py) at `77e6a8ab`. One example
of each digit comes from the subscripts on page 35. On a skip,
ask whether adding each of five examples on 29.20–21 separately
leads to a 2 in both views. Require two supporting examples.
Never override a definite call.

| Sample | Correct | Wrong | Skipped | Newly correct | Newly wrong |
|---|---:|---:|---:|---:|---:|
| 27 page endings at center | 4 | 13 | 10 | 0 | 0 |
| 12 formula digits at center | 10 | 1 | 1 | 0 | 0 |
| Page endings, all 25 placements | 95 | 350 | 230 | 0 | 0 |
| Formula digits, all 25 placements | 257 | 17 | 26 | 1 | 0 |

The first three counts are before retry. Of **11** page endings
in 2, only the clipped 62 got a 2 at center. Four got a definite
wrong answer, six a skip. Across all placements **nine** endings
gave 130 skips on 2. The plan asked for recoveries on two distinct
endings and no new false 2s. Even allowing each example to move
independently by two pixels, at most five of those skips could
get two votes, all on **82**. Dropping the three [flagged](locations.md)
numbers still gave 0 recoveries in 120 skips with centered sources.

* One vote recovered 15 placements of just one ending, with no
  new false 2. Filling every skip with 2 recovered 130 and added
  100 errors across five 8s.
* On formulas the retry recovered the only skip on a 2. It came
  from [93.11](../../../edition/pages/p093.md). On the same mark
  both views favored 4 in **17** placements. Those errors were
  unreachable. The other seven 2s all share page 83. The four
  negatives are 4s and include a provisional reading on 99.17.

## What if we change the first examples?

[Exploratory comparison](comparison.md) at `9911b064`. Use the
same first reader without retries. For each query remove its whole
photograph from the examples, including a facing page. Of the 27
endings, exclude 12, 48 and 62 as examples in every case. Use
23 or 24 remaining examples either one per digit or all together.
For the latter, each view picks the highest similarity within
each digit. The reader still requires agreement between views.

| Examples | Endings right /27 | Wrong | Skipped | Formula digits right /12 | Wrong | Skipped |
|---|---:|---:|---:|---:|---:|---:|
| Page 35 subscripts | 4 | 13 | 10 | 10 | 1 | 1 |
| Page numbers 2, 4 and 8 | 12 | 3 | 12 | 10 | 1 | 1 |
| One other ending per digit, mean | 18.672 | 2.080 | 6.248 | 5.251 | 3.344 | 3.405 |
| All eligible other endings | 23 | 0 | 4 | 7 | 2 | 3 |

These are the marked boxes. Average all possible triples within
each query before adding across queries. The gain survives at
**the same budget of three examples**. Even so, the particular
three matter. With all eligible endings the reader fixed 11 of
13 prior wrong calls and filled nine of ten skips, losing one
right answer to a skip. On formulas it turned four right answers
into two wrong calls and two skips, while filling one skip correctly.

Across the 25 shifts the same four methods averaged **3.80, 11.40,
18.59, 23.00** right on endings and **10.28, 10.12, 5.24, 7.16**
on formulas. All ten wrong calls across shifts with all eligible
endings on the page-number task came from the apparently overwritten 12.
The 27 endings come from 27 photos. The formulas add only two
more photos, since 83, 93 and 99 share photos with 82, 92 and 98.
The shifts are repeated measurements.

**For Alice.** Before sending a difficult sign to a second reader,
try a reference from the same kind of writing. A useful next test
would match the width, height and stroke thickness of the examples
without telling the reader which are page numbers. Compare that
with selection by use at the same three-example budget. Here the
different roles also differ in size, shape and neighboring ink.
Keep H113's uncertainty marks. No edition or benchmark changes.

## Reproduce

Started at `49710c04`, worker through `f99f1a49`. Use
[173's environment](../173-examples/README.md#reproduce) with the
original development photographs and run here.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B transfer174.py
python -B compare174.py
python -B test174.py -v
```

Tests check all 975 crops and 121,875 example votes by distance.
They rebuild the comparison with the query photograph physically
absent from the eligible reference matrix and check every centered
triple. Only locators, code and summaries are included.
