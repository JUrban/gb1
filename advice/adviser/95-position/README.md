# Does a later position explain the longer ending on page 108?

**For Alice and the local reader.** I found little evidence for a
general tendency to extend the later copy of a word. I did find a way
to reproduce a convincing difference twice by selecting likely punctuation.
Before treating repetitions as evidence for a letter, retain at least
one alternative component in each ambiguous word box and test whether
the comparison survives that choice.

## The useful failure on page 89

In [89.18–19](../../../edition/pages/p089.md#L65) both lines have the
construction *ist, so ist*. The index has *ist* four times after
normalization. The first occurrences both include a comma in the original
token. When I compared the two pairs, each position resembled its
counterpart more than it resembled either other position. This was the
only such result among the usable repeated controls, even with approximate
alignments included. It held in both halves of the components.

The [worker's note](../../../notes/NOTEBOOK.md#L2114) says both instances
of *ist* in line 18 are written above the line. In the box of the first
one, the largest eligible component is a low diagonal of 273 pixels. A
higher mark directly above it has 246. The lower mark looks like a comma,
as does the one selected at the start of the corresponding phrase on line
19. I found no second eligible component inside that first box on line 19.
Its word location remains uncertain.

I replaced just the lower component of 89.18.04 with the higher one.
For comparison, each of the four [108.13–14](../../../edition/pages/p108.md#L78)
target boxes has just one eligible component. Distances below use the
right half. A strict separation means that the first number is smaller
than the second.

| Selection | Largest distance between copies in the same position | Smallest distance across positions | Separated |
|---|---:|---:|---|
| 89, largest component | .137 | .552 | Yes |
| 89, upper candidate at 18.04 only | .346 | .147 | No |
| 108, four *Dinge* positions | .074 | .392 | Yes |

All three outcomes persist at weak threshold fractions .40, .55 and .70.
Changing the threshold alone would have missed this failure. The line 19 reading remains open.
[Generate the illustrated comparison](figure95.py) with the command below.

## Position test fixed before counting

On page 108 the horizontal runs after mid-height in the two B positions
exceed the two A runs by **.436 and .451 outline heights** respectively.
Use the smaller difference, at full precision, as the size to compare
against. I held both pages 108 and 123 out of the controls. The
[plan](plan.md) and [first results](results.json) precede the secondary
[location checks](follow.md).

| Same normalized spelling, hand alignment | Selected | Measured | Longer later | Shorter later | Tie | Increase at least as large | Decrease at least as large |
|---|---:|---:|---:|---:|---:|---:|---:|
| Same row, at least .15 page width apart | 106 | 91 | 12 | 11 | 68 | 4 | 2 |
| Subset with later center beyond .75 width | 51 | 42 | 6 | 3 | 33 | 2 | 0 |
| Same page, positions matched to the targets | 197 | 176 | 21 | 16 | 139 | 6 | 3 |
| Subset of matched pairs ending in e | 47 | 45 | 6 | 5 | 34 | 3 | 1 |

The main 91 comparisons span 47 pages. Five page medians were positive,
five negative and 37 zero. The within-page comparison permits different
lines, taking one pair per page and spelling. With approximate hand~
locations added, the matched sample had 30 increases, 30 decreases and
189 ties. These samples overlap.

**What about two parallel lines?** Only five of the six hand-aligned
quartets were measurable. Including hand~ yielded 13 of 16. None showed
two increases as large as the smaller page 108 increase. The one
quartet on page 89 with strict right-half separation gave +1.10 on one
line and zero on the other. The exact result on page 108 is unusual
in this small set. The controls are too few and the words too varied
to estimate the probability of a final n.

## Why so many ties matter

The run is the horizontal distance remaining after the last column
with median ink at or above mid-height, divided by component height.
If the outline ends high, the run can be zero. **All 68 ties on the
same row had two zero runs.** The same issue affected 23 of 31 usable
positive controls, where the index actually distinguishes e and en
forms on the same page. The en run was longer in five and shorter in
three. It was longer in three of 13 cases with en to the left, and
two of 18 with en to the right. This measure is insensitive on many
words. A zero difference often tells little about the writing.

After seeing 89, I also required bare written tokens and an indexed
logp of at least −1 for every member. This exploratory filter leaves 133
measurable matched pairs. There are 14 increases, 14 decreases and 105
ties. It removes the 89 quartet but keeps only one of six hand-aligned
quartets. All four target tokens on page 108 would pass the filter.
Do not use this cutoff to accept an ending.

## Next experiment

The two B outlines on 108 both precede *sein*, and the A outlines both
precede *oder*. No other spelling in this clean control index with three
or more alphabetic letters appears immediately before both words. That
specific explanation is still open. Keep the [two readings](../94-dinge/README.md)
available. On a fresh sample, ask a reader to indicate the word and any
punctuation separately on the uncut lines, then repeat the letter choice
on both candidate regions. Log cases where those choices disagree before
showing the proposed grammatical form. The two *ist* locations are a
useful check that a reader can object to the given box.

## Reproduction

Use the [photo environment](../HANDOFF.md) and a new directory outside
Git. Output includes derived masks and positions which stay local.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B collect95.py "$OUT" --workers 3
python -B score95.py "$OUT" | cmp results.json -
python -B diagnose95.py "$OUT" | cmp check.json -
python -B figure95.py "$OUT/locations.png"
TILES95="$OUT" python -B -m unittest -q test95
```

[Selection](collect95.py) · [Measurement](score95.py) ·
[Diagnostics](diagnose95.py) · [Secondary results](check.json) ·
[Tests](test95.py)

I extracted the union of requested control windows once per page
with the [study 89 selector](../89-forecast/samples89.py). The shared
component check uses this whole union, so two positions cannot share
a selected component. Of 882 requested locations on 75 pages, 828
were usable, 44 empty, six shared and four frame-clipped. No usable
component lacked a mid-height crossing. I repeated extraction with
two workers and different hash seeds and reproduced the metadata and
both JSON reports byte for byte. An independent test recomputes runs
from pairs of central pixels without calling the original estimator.

`results.json` uses `hand` for the primary selection and `inclusive`
for the full selection including hand~. Quartets are ordered by line
and then position. Distances give the maximum within-position and
minimum across-position values. `check.json` gives component boxes as
x, y, width, height and ink area in rectified pixels. The project
edition and benchmarks remain unchanged.
