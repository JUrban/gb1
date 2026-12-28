# When a y looks like a closing parenthesis

**For Alice.** Give the scholar the whole next letter. Before showing
the proposed formulas, ask the reader to mark both ends of the alleged
closing stroke and trace any connection into that letter. If the ink
could belong to either, keep the location open. A narrow crop could
hide exactly the evidence needed to reject a plausible reading.

In all six 1927 examples where a dot or comma and then a y followed
the target letter, the y contributed to the **closing parenthesis**
score. Suppressing its gradients lowered that score by a median 0.0130.
Suppressing an actual closing sign in the positive examples lowered it
by 0.0074. The six y occur on only three photographs and differ from
the signs in size and placement. We cannot infer how often human readers make this error.

## Two predictions on real errors

* [Page 50, row 12](../../../annotations/ms1927/formulas_second/g05/page050/edits.tsv#L5).
  Neither u in `u·y` and `R(u,v)` has an immediate closing sign. The
  detector insisted the first did. I [predicted](plan.md) that dropping
  the y alone would break this false vote. **It survived**, even with
  the dot removed too. Dropping the y weakened the nominal score from
  +0.01792 to +0.00770. The minimum across positions was still +0.00180.
  A different intervention that removed information about stroke
  direction while keeping gradient mass made the detector abstain.
* [Page 53, row 12](../../../annotations/ms1927/formulas_second/g06/page053/edits.tsv#L10-L11).
  The detector preferred the x in `R(x,y)` to the x in `P(x)` at all
  81 combinations of positions. **Both treatments of y broke the
  reversal.** Neither treatment of the comma alone did. Omitting the y
  reduced the first score from +0.02140 to +0.00612, still above the
  second at −0.00271. The ranges now overlap. The detector now abstains.

In both examples, changing only the other letter's surroundings
preserved the erroneous ranking. At p. 53 suppressing the arc of
`P(x)` even made the stricter rule accept the wrong answer. The rankings compare the two positions. The stricter
rule also requires the scores at one letter to stay positive and at
the other to stay negative under all pointing shifts.

## Across all 18 comparisons that ask about the right side

[Study 106](../106-transfer/README.md) supplied the locations and the
detector trained on 269 letters from 1929/30. I [marked](regions.md)
the immediate sign and, for the negatives, the following glyph before
measuring score changes. This gives 16 distinct positives and 17
negatives on six photos. One following glyph is outside the field,
so it contributes zero change. At one positive the two arcs touch.

| Gradients suppressed at the given centre | Fell on omission | Median change | Fell on spreading directions | Median change |
|---|---:|---:|---:|---:|
| Closing sign | 16/16 | −0.00740 | 16/16 | −0.01574 |
| Immediate mark when no closing sign | 13/17 | −0.00234 | 16/17 | −0.00435 |
| Following y | 6/6 | −0.013015 | 6/6 | −0.026561 |
| Other following glyphs | 5/11 | 0.00000 | 7/11 | −0.00248 |

Each cell below gives **correct / reversed / pass** against the
original labels. Rank requires disjoint ranges of scores. For each
comparison only the indicated side of the comparison was perturbed.

| Region changed | Omit gradients | Spread directions |
|---|---:|---:|
| None | 8 / 1 / 9 | 8 / 1 / 9 |
| True closing sign | 5 / 2 / 11 | 3 / 6 / 9 |
| Immediate mark at the negative | 8 / 1 / 9 | 10 / 1 / 7 |
| Following glyph at the negative | 10 / 0 / 8 | 12 / 0 / 6 |
| Both regions at the negative | 11 / 0 / 7 | 14 / 0 / 4 |

These interventions need the label and a hand-marked region. The last
row cannot be used as a transcription score. Omitting gradients also
changes how the model normalizes the remaining features. Spreading
their mass equally over the nine orientations removes direction while
introducing an unusual texture. The two tests can give different
answers, as on p. 50.

## Is the tail responsible?

In an [exploratory follow-up](followup.md) I split each y and closing
sign from top to bottom so the upper portion supplied 49.90–50.12%
of the gradient mass reaching the nominal position. For each half
I averaged the effect of suppressing it first and second. This accounts
for changes in normalization and gives two contributions summing to
the whole effect.

The lower portion contributed more at **3/6 y** and **13/16 closing
signs** with omission. With directions spread the counts were **0/6**
and **14/16**. Both halves of every y contributed positively under
both tests. The evidence for a tail alone is weak. The division only
approximates where a descender starts.

**Next test.** On fresh pages, compare a reader shown a tight crop
with one allowed to follow the same stroke through the next glyph.
Mix immediate closing signs, comma plus y, and comma plus other letters.
Include examples with the same punctuation on both copies, and measure
false claims and missed signs separately. Neither H91 dispute is
settled here. No edition or benchmark changes.

## Reproduction

[Regions](regions.txt) · [Main code](probe108.py) · [Counts](counts.json)
· [Follow-up code](parts108.py) · [Contributions](parts.json) · [Tests](test108.py)

Run here with original scans and [photo dependencies](../HANDOFF.md).
The second script also checks the first result. Both check unmodified
features against the old detector. The p50 and p53 arrays in the
counts give minimum, centre, maximum, rank and strict votes. A +1
prefers the first occurrence on the page, a zero passes. Each
follow-up site gives centre ID, fraction in the upper portion, upper
contribution and lower contribution.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B parts108.py | cmp - parts.json
python -B -m pytest -p no:cacheprovider -q --tb=short test108.py ../107-same/test107.py ../106-transfer/test106.py ../105-flanks/test105.py ../104-contrast/test104.py ../103-rows/test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
