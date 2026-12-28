# Which stroke could decide between the two formulas?

**For Alice on the three [H91](../../../annotations/ms1927/unread_marks_h91/README.md)
disagreements.** Twice the argument reader adds round parentheses around
the final letter. Once it substitutes the first letter. In the
[boundary case](../103-rows/README.md) the last letter survives **every**
minimum edit alignment. It is the letter inside the proposed parentheses.
Locating it can focus a second look. Finding it on either line leaves
the actual question open.

I would give a fresh reader the full colour rows before revealing the
two candidates. Ask them to mark the letter and trace the nearest
stroke on each side independently. For each, record its shape, whether
it belongs to this expression or another line, and allow no stroke or
unclear. Mix in one-sided controls. Freeze those reports, then show the
candidates in random order with the argument. Record the literal reading
and any expansion required by the mathematics separately. A scholar can
infer the argument of a function even if Bernays omitted punctuation.
In the third case ask for the initial letter and a second example in
the same hand.

## The real disputes differ from the errors on controls

[Plan](plan.md) · [Sign comparison](edges104.py) · [Counts](edge_counts.json)

I repeated the stroke removal at the three 1927 sites using the
reported endpoints. At one site both readers' right endpoints again
selected the same component affecting the neighbouring strip. In
normalized sign order the two readings agree at the left end. Removing the last
letter of the handwriting reading fails to reduce its distance from
the argument reading. Removing the latter's last sign helps but leaves
a second difference.

For each sign I checked all possible exact partners, deletions and
substitutions by adding the optimal costs before and after each step.
The [worker's distance](../../../src/formulas.py) agrees throughout.
At none of the three sites can trimming a prefix or suffix from either
reading resolve the dispute. No interior sign of the handwriting reading
must be discarded or replaced either. The two insertions around a common
letter and the initial substitution emerged after the alignment check.
In contrast, **all four** wrong formulas named on the 28 H91 controls
differ from the hidden reading by a single run at the right end. Three
are shorter and one longer. Those errors alone give little guidance on
whether to accept the longer proposal here.

## Finding a letter between two landmarks

[Estimator](point104.py) · [Counts](point_counts.json)

On 1929/30, hide one interior centre at a time. Interpolate on the
straight line between two known centres. The baseline uses the fraction
of numbered blank steps to the target. The alternative uses the fraction
of normalized sign steps in the [printed skeleton](../../../annotations/letter_locate).
Each blank counts as one sign, as do intervening operators and brackets.
No fitting. A hit is within 25 px horizontally and 35 vertically.

| Neighbouring anchors | By blank order | By sign count | Fixed / lost | Median horizontal error in px |
|---|---:|---:|---:|---:|
| Hand, pp. 122–123 | 4/25 | **19/25** | 16 / 1 | 62 → 14.4 |
| Opus, same targets | 4/25 | 18/25 | 15 / 1 | 67 → 12 |
| Sonnet, same targets | 3/25 | 18/25 | 16 / 1 | 67 → 13.3 |
| Agreed marks, 19 further pages | 66/161 | **95/161** | 38 / 9 | 37.5 → 18.4 |
| ↳ Within a single formula | 65/139 | 87/139 | 31 / 9 | 27 → 15.7 |

The 39 hand locations span seven rows. All 25 interior targets have
both neighbours for all three methods. The other 55 rows have 265
[agreed locations](../99-same-ink/README.md) used once each by both
readers, a selected and weaker reference. Some spans cross prose, where
normalized characters can badly estimate shorthand width. Using the
outermost anchors instead of the nearest available ones reduces sign
count hits to 12/25 with hand marks and 56/161 with agreed marks.

Use this to aim a crop **between** known letters when the formula
structure is known. These are repeated measurements on the same rows.
The result does not establish a letter recognition rate, nor does it
justify extrapolation to the end of a disputed expression.

## How much can the two sides tell us?

[Additional plan](additional.md) · [Detector](visual104.py) · [Counts](visual_counts.json)

I used the 269 single Latin letters in math mode among those 304
centres. The typed skeleton supplies literal neighbouring parentheses
after ignoring whitespace. These are indirect labels. There are 24
letter identities on 21 pages from 17 photographs. Only five identities
on six photos supply the 49 positives.

Each 160 × 120 px patch from the rectified original contributes nine
unsigned gradient bins per 10 × 10 cell. Normalize each cell and then
the concatenated vector. Compare the two outer 60 px bands against a
control using just the central 40 px. Choose the class with greater
mean cosine similarity on **other photographs**, excluding both pages
of any shared photo. Balanced accuracy averages the hit rate for pairs
and the rejection rate for everything else. There were no ties.

| Region | Pairs found | False pairs with one neighbour | False pairs with neither | Balanced accuracy |
|---|---:|---:|---:|---:|
| Sides | 41/49 | 15/95 | 1/125 | 88.2% |
| Centre | 47/49 | 63/95 | 52/125 | 71.8% |
| Sides, hand locations only | 18/18 | 13/20 | 1/1 | 66.7% |
| Sides, agreed locations only | 23/31 | 2/75 | 0/124 | 86.6% |

Requiring the same letter in each training class leaves 150/269
queries. On these, the sides score 74.4% against 79.9% for the centre.
Removing that restriction on the same queries gives 85.9% and 66.5%.
Forty of 58 one-sided examples are false pairs with same-letter
training on the sides. Page style, context and the shapes of letters
can all predict these labels. The pooled score is a poor guide to a
reader facing two plausible variants of the same letter.

## A ten-pixel shift can change the vote

At each affected H90 right endpoint I used all the development examples
and tried offsets −10, 0 and +10 on both axes. Each entry counts votes
for a pair at nine positions including the original.

| 1927 dispute | Sides at original, Opus / Sonnet | Sides over grid, Opus / Sonnet | Centre over grid, Opus / Sonnet |
|---|---|---|---|
| Displaced stroke | Yes / no | 3/9 and 1/9 | 9/9 and 9/9 |
| Other possible pair | No / no | 0/9 and 0/9 | 8/9 and 9/9 |

I then ran the same offsets on the development set with the photograph
excluded. For the sides, **39/49** typed pairs changed vote across the
grid, five always voted yes and five always voted no. Of 95 one-sided
examples, 32 changed and two always voted yes. The nine probes overlap
and supply no independent votes. Even unanimous rejection misses genuine
typed pairs. Moreover [H90](../../../annotations/ms1927/unread_marks_h90/TASK.md)
asked for positions, so a range end need not be a letter centre and its
height is shared by the whole formula. Both disputes stay open. No change
to the edition or benchmark.

## Reproduce

Run here with the [photo dependencies](../HANDOFF.md) and original scans.
The scripts verify the archived H90/H91 inputs for the sign and image
checks. No new reader, trained weights or held-back transcription needed.
The [tests](test104.py) enumerate all edit scripts on short binary strings,
exercise the masking and photo exclusions and check the development totals.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B edges104.py | cmp - edge_counts.json
python -B point104.py | cmp - point_counts.json
python -B visual104.py | cmp - visual_counts.json
python -B -m pytest -p no:cacheprovider -q test104.py ../103-rows/test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
