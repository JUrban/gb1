# Study 148 · A correct reading can still be worth asking about

On [page 66, line 12](../../../edition/pages/p066.md), the three blanks in
`(□1) A(□2) ⇒ A(□3)` came back **x, x, x**. The archive gives **x, x, a**.
With the fixed starting examples, the first and third shapes differed
most. Asking for their names exposed a mistake. But confirming
the two **correct** x's taught the reader more on other photographs.

| Extra examples from 66.12 | Fixes elsewhere | Harms elsewhere | Net |
|---|---:|---:|---:|
| Blanks 1 and 3, x and a | 5 | 3 | +2 |
| Blanks 1 and 2, x and x | 8 | 1 | **+7** |

The second choice fixed three letters on 60, four on 63 and one on 122.
It turned the y at [123.10, blank 4](../../../annotations/letter_locate/p123/rows.md)
into x. Starting over and asking about the two x's in
the parallel [63.07](../../../edition/pages/p063.md) also fixed eight
and spoiled one, **the same y**. These are overlapping gains. Across
all 16 separate questions with the first repetition rule, seven pairs
were already correct. Those seven accounted for 24 of the 35 net fixes.
The reader gained new examples of a known letter shape.

[Plan before results](plan.md) · [Additional controls](controls.md) ·
[Worker H113](../../../notes/NOTEBOOK.md) through
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## Does a repeated name signal trouble?

All 57 binary statements in [147](../147-contradictions/README.md)
had different term names. Here **128 of 521 pairs** in formula spans
repeated a name according to the archive. These repeats occurred
on 13 of the 16 photographs. Some spans contain several expressions.
The letters can be nonadjacent and many pairs share a letter.

When there were at least two predicted repetitions to choose from,
how often did the selected pair actually contain two different names?
A repeated prediction in this case must contain at least one error.

| Which predicted repetition | Fixed start, 12 choices | Random starts, 23,008 choices | Net letters elsewhere, random |
|---|---:|---:|---:|
| Most similar shapes | 4/12 | 35.3% | +0.82 |
| First in manuscript order | 5/12 | 48.3% | **+2.14** |
| Least familiar to the reader | 8/12 | 53.3% | +1.45 |
| Least similar to each other | 7/12 | **67.2%** | +1.28 |

Comparing the outlines helps locate false repetitions. Even when two
letters really match, their shared predicted name can still be wrong.
On 122.13 the dissimilar pair read a, a and the reference gave x, x.

## What teaches the reader most per question?

Use the [143](../143-recurring/README.md) recurring examples as the fixed
start, one per photo. Vary those examples uniformly in 2,048 additional
starts. For each start **reset after each two-letter question**, allowing
one question on each possible source photograph. Score on all other
photos and skip entire rows containing initial examples. Before asking,
the reader averaged 90.94 correct out of 149.06 scored letters with
the fixed start and 70.18 out of 151.09 with random starts.

| Choose two unasked sites by | Fixed net | Random fixes | Random harms | Random net | Random net exact spans |
|---|---:|---:|---:|---:|---:|
| Least familiar pair | +2.00 | 2.96 | 1.32 | +1.64 | +0.22 |
| First repetition | +2.19 | 3.17 | 1.15 | +2.02 | +0.35 |
| Least familiar repetition | +0.38 | 2.77 | 1.24 | +1.53 | +0.20 |
| Most dissimilar repetition | +0.88 | 2.69 | 1.28 | +1.42 | +0.20 |
| Most similar repetition | +0.50 | 2.55 | 1.46 | +1.09 | +0.11 |
| First eligible pair* | +2.25 | 3.69 | **0.89** | +2.80 | **+0.62** |
| Greatest potential reuse* | +1.81 | 5.00 | 2.02 | **+2.98** | +0.52 |
| Greatest reuse among repetitions* | **+2.63** | 4.02 | 1.75 | +2.27 | +0.36 |

Each entry is a mean over 16 or 32,768 replays. Columns round separately.
An exact span requires every located letter in it correct, minimum two.
Operators and unmarked symbols are outside this measure. There were
35.63 and 35.19 such spans per replay on average. The many starts
test sensitivity to initial labels on **the same 16 photos**.

I added the starred controls after seeing the first scores. The first
eligible pair beat the first repetition on 12 of 16 source photos by
random-start mean net letters. Its advantage averaged 0.78 and remained
0.58–0.99 dropping each question source in turn. Greatest reuse looks
ahead at the other sites' **unnamed ink**. It chooses the pair that
would increase total best visual match most, counting each recipient
once. It also caused more than twice as many harms as simply asking
early. On 122–123 it averaged a loss of 2.23 letters. The ordering of
the three controls changes with the initial examples.

**Can we skip asking?** In a further check, give the same two new
examples the reader's own initial guesses. Across random starts every
rule lost ground. First eligible went from +2.80 with archive replies
to −0.16 with guesses, greatest reuse from +2.98 to −0.76. With the
fixed start the corresponding changes were +2.25 to +0.56 and +1.81
to −1.31. This replay used no filter for reliable guesses.

## Checks and scope

* The [143 inventory](../143-recurring/letters143.py) supplies 246
  Latin letter sites from 57 selected rows on 20 Bernays pages from
  1929/30. It excludes all six reserved photographs. We use archive
  letters to define the inventory and simulate case-sensitive replies
  and scoring. The reader receives locations and math boundaries.
  There are no new human judgments or measurements of page reading.
* [146](../146-stability/README.md) supplies the two widths and five
  horizontal example placements. Read by best summed similarity, ties
  to earlier examples. For direct shape comparison centre both crops on
  the recorded points and retain the usual 231 translation search.
  For familiarity add the two best individual example scores. Order
  pairs by page, manuscript row and blank indices. During verification
  I found four photos with rows stored out of order. All numbers above
  use the corrected manuscript order.
* All requests had an eligible pair. In 15/16 fixed and 28,801/32,768
  random trials there was a predicted repetition. Otherwise the four
  planned repetition rules ask for the least familiar pair. The reuse
  control falls back to unrestricted reuse. Requiring both predictions
  to survive all independent shifts within two half-scale pixels in
  each width cut random opportunities to 13,813. First repetition then
  gained 1.24 letters on average instead of 2.02.
* Excluding the shared photo 51 from questions and scoring while keeping
  all starting examples gives +1.77 for first repetition and +1.52 for
  least familiar across random starts. Substituting five H77/H78 readings
  gives +2.05 and +1.74. The shape comparison still gives 68.6% versus
  38.8% and 66.8% versus 35.3% false repetitions respectively when
  there is a choice.

**For Alice.** Use the shape comparison to flag suspect readings. For
a teaching question keep the first eligible pair as a baseline. Try
choosing an explicit binder and its argument by the blank skeleton
alone, then ask a reader to name both independently with permission
to pass. Compare with the same two-letter budget on later rows.
Include cases where the argument changes after substitution. Track
all edits downstream of a single reply together, including the y on
123 that both sets of x examples spoiled.

## Reproduce

Run in this directory with [132's environment](../132-proof-bars/README.md#reproduce).
[Inventory and ink](pairs148.py) · [Simulation](teach148.py) ·
[Tables and page traces](score148.py) · [Independent checks](test148.py).

```sh
export OPENBLAS_NUM_THREADS=1
python -B score148.py
python -B test148.py
```
