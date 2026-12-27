# Page 68, last word · What should appear below the crop?

**For Alice, c17 L16.** I favor the scholar loop's *Umformung*
(transformation). Look at the **right** end of the outline. All four
indexed copies predict a stroke continuing down there. None of the 47
usable *Formeln* copies do. The [extended view](../88-margins/README.md)
shows a downstroke turning left. I would return that location and the
four comparison rows to a reader. I would keep the general scoring
rule out of automatic correction.

## Ask the argument for a prediction

[The earlier reading](../../../edition/pages/p068.md) has *[in?]
[Formeln?]*. The [scholar loop](../../../annotations/scholar_loop/ms2930/units/c17/page068/loop.tsv)
asks how r22 reaches the claim on r14. Write F for ∃x B(x). The
antecedent must change from ¬A ∨ F to A → F. Page [65.11](../../../edition/pages/p065.md)
gives exactly this replacement, used in reverse. Importation and
exportation on 65.06 deal with conjunction and nested implications.
The [ledger](../../../annotations/scholar_loop/ms2930/ledger/c17/ledger.tsv)
checks the step and explicitly leaves the word to the reader.

The [reader's specific observation](../../../annotations/scholar_loop/ms2930/units/c17/page068/changes.tsv)
is the start of an *-ung* stroke where the page view ends. That makes
a test possible. Align examples using only what was available there.
Without moving them, ask what they put below the crop. I had seen the
recovered photo in study 88 and knew both readings. The [plan](plan.md)
preceded the scores. This is a retrospective check.

## What the extra ink contributes

The unextended view has one connected component here. The original
photo adds two pieces in the band just below y = 2800. The left piece
closes the beginning of the outline. The right piece occupies x =
1628–1657 and extends 23 px down. Coordinates refer to the standard
page frame. The new ink also tests a generous interpretation of
*in Formeln*. Ignore the first fifth of the visible width on the
assumption that the opening mark might be a separate *in*. This
approximates a split. It does not test the spelling of the first mark.

| View | Best visible template | Visible fit | Fit with lower part | Error on lower part |
|---|---|---:|---:|---:|
| Whole | Umformung 84.20 | .878 | .781 | 139.8 |
| Whole | Formeln 54.03 | .756 | .594 | 148.0 |
| Whole | Importation 27.21 | .528 | .371 | 218.0 |
| Whole | Exportation 53.24 | .529 | .423 | 163.8 |
| Opening hidden | Umformung 84.10 | .772 | .727 | 69.6 |
| Opening hidden | Formeln 54.03 | .794 | .671 | 122.3 |

Fit is cosine similarity, higher is closer. Error is summed squared
difference on blurred masks, lower is closer. Compare candidates
within one view. [All fits](target.tsv) include the fixed positions.
Both methods prefer *Umformung* on the restored view. With the opening
hidden, the visible winner changes when the lower part is revealed.

**Two reasons for caution.** First, predicting no ink at all gives
errors of 115.1 and 74.8 respectively. The best whole-outline copy on
84.20 predicts too long a tail. The other three whole-outline errors
are 54.0, 169.4 and 57.3 on 84.17, 84.02 and 84.10. All four are on
one page. Second, even padding the opening-hidden query with blank
space flips that close race, .7251 to .7237. The flip alone is weak
evidence. The **location** of the stroke is more persuasive.

In a descriptive check after seeing the results, I looked for any
predicted ink in the right half of the normalized area below the cut.
Both views give 4/4 versus 0/47 there. Two of four *Umformung* examples
beat blank on that half in the whole view, four of four with the start
hidden. These counts describe the available examples. They do not
supply a probability that the word is correct.

## Does the same reasoning travel?

I hid the bottom quarter of each of 393 indexed components on 91 pages.
For each one I compared its spelling with the strongest lookalike from
the opposite ending, using other pages only. The examples and their
positions were chosen using the visible part and frozen. The four
options above were excluded throughout. Scores first average within
each spelling, then within each ending, then equally over endings.

| Observation below the cut | 13 spellings in -ung | 45 spellings in -n | Balanced |
|---|---:|---:|---:|
| Ignore it | 74.41% | 84.97% | 79.69% |
| Actual ink | 74.11% | 90.37% | 82.24% |
| Blank, exploratory | 76.52% | 86.42% | 81.47% |
| Horizontally mirrored ink, exploratory | 76.61% | 89.34% | 82.97% |

**The planned test failed.** I wanted a gain of five percentage
points with neither ending worse. The gain was 2.55 points and *-ung*
fell slightly. On 82 *-ung* examples, three choices improved and two
worsened. On 311 *-n* examples, 18 improved and four worsened. Relative
to mirrored ink the real view wins 11 cases and loses seven, yet loses
on the balanced measure. Frequent spellings have more influence on
the raw counts. Comparing **only** the hidden squared errors gives
80.59% balanced, ties worth half.

[Why the controls matter](comparison.md). Selecting an unusually good
rival on the visible area can by itself make extra evidence look helpful.
The mirror preserves the amount of ink at each height. I cannot attribute
the average gain to predicting stroke location. Of 138 contests where
only one candidate predicted ink below the cut on the right, picking
the candidate that agrees with the presence or absence there gets 119
right. The visible choice already gets 121 right and the combined one
124. A striking individual example makes a poor global rule.

**Next test.** Before revealing a new margin, ask readers to point to
where two candidate readings predict different continuations, including
a candidate with no continuation. Collect the same predictions on known
words and retain cases where neither fits. Compare a second reading
with the real strip against an equally sized blank extension and a
mirrored lower part. Score the premarked locations separately from word
choices. In particular, test a new page with *-ung* examples before
treating the four on 84 as representative.

## Reproduce

From this directory with the repository dependencies, the original
1929/30 camera files, Python 3.12, NumPy 2.3.5 and OpenCV 5.1. The
optional comparison figure needs Pillow and DejaVu Sans.

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
OUT=$(mktemp -d)
python -B samples89.py "$OUT/ref.npz"
python -B forecast89.py "$OUT/ref.npz" > "$OUT/results.json"
python -B report89.py "$OUT/results.json" --table target | cmp - target.tsv
python -B report89.py "$OUT/results.json" --table controls | cmp - controls.tsv
python -B report89.py "$OUT/results.json"
python -B compare89.py "$OUT/ref.npz" "$OUT/results.json"
python -B -m unittest -q test89
python -B panel89.py "$OUT/ref.npz" "$OUT/results.json" "$OUT/compare.png"
python -B ../88-margins/extract88.py 68 bottom "$OUT/68.png"
```

[Sampling](samples89.py) uses hand locations in the development
index, skipping the six reserved pages, p. 68 and flagged doubts.
Of 463 windows, eight lacked a qualifying component and five touched
the frame. The 450 retained include 57 candidate examples. The address
in [controls.tsv](controls.tsv) ends in the zero-based index from the
occurrence table. *Formeln* on 120.18 was unusable.

[Registration](forecast89.py) normalizes the visible width to 64.
It blurs each side of the cut independently. The next 32 normalized
rows are scored with zero padding outside the word window. For 68.23
the original mask is computed before extension. Controls use an already
isolated full component to define the cut. This gives privileged word
boundaries and simulates missing pixels only. The spelling to be found
is always among the options. No word error rate or edition change follows.
