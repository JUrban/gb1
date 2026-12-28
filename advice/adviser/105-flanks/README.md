# Can a reader see each parenthesis independently?

**For Alice on the two [H91](../../../annotations/ms1927/unread_marks_h91/README.md)
disputes about a final letter.** I would show the reader two other
occurrences of the letter on that sheet, where possible. Ask which of
those has an extra stroke on the left, then ask separately about the
right. Freeze the centres and the comparison before showing either
proposed formula. A reader who gets only one of the two sides on
controls should be allowed to leave the other side open.

There is a useful distinction here. A visual model could **compare**
two instances of the same letter on one row in 33 of 40 trials.
Asked whether both parentheses were present at a single location, the
same model found only **6 of 49** typed pairs. Even the earlier joint
detector found 41. My [prediction](plan.md) of at least 15 pairs
surviving all small pointing shifts failed. None survived.

## The extra stroke is easier to see on the left

Take a letter with parentheses on both sides, and an instance of the
same letter with just one immediate parenthesis on the same photograph.
Both already have one sign in common. Compare scores for the *other*
sign. Each detector learns from other photographs only. The opposite
band control learns the same labels from the wrong side of the letter.

| Which occurrence has the extra sign? | Relevant band | Opposite band | Relevant band trained without pairs |
|---|---:|---:|---:|
| Opening sign on the left | **133/142** | 74/142 | 126/142 |
| Closing sign on the right | 52/96 | 31/96 | 46/96 |
| Together | 185/238 | 105/238 | 172/238 |
| ↳ Same row only | **33/40** | 18/40 | 33/40 |

The 238 comparisons reuse **29 pairs and 34 singles**, covering just
two letter identities and three photos. The right side occurs on only
two photos. Giving each photograph equal weight gives 89.8% for the
relevant side against 35.0% for the opposite side across all comparisons.
These are descriptive figures. Context, letter placement and repeated
formula patterns could help identify a side even without tracing an arc.

An extra check excluded every training photo carrying any labelled
pair. That leaves a pool of 161 examples on 11 photos, with 19 opening
and 33 closing signs. The relevant band still won 170/238 comparisons,
including 33/40 on the same row. It called **one of 49** typed pairs
at the nominal centre. One-sided examples teach a useful ordering even
when the rule for combining two signs is very poor.

## The price of a stable answer

I reused the 269 letter locations on 21 development pages from
[study 104](../104-contrast/README.md). Of the 95 singles, 37 have an
opening sign only and 58 a closing sign only. A label records what the
typed skeleton puts beside the letter. It may differ from what Bernays
actually wrote. The 39 hand locations on pp. 122–123 share one photo.
The other locations come from agreement between two readers.

| Detector | Pairs at centre /49 | False pairs on singles /95 | False pairs on neither /125 | Pairs at all nine /49 | Singles called a pair at least once /95 |
|---|---:|---:|---:|---:|---:|
| Joint, study 104 | 41 | 15 | 1 | 5 | 34 |
| Joint, averaged | 43 | 37 | 6 | 16 | 61 |
| Separate | 6 | 2 | 1 | 0 | 4 |
| **Separate, averaged** | 6 | 2 | 0 | 0 | 9 |
| Separate, averaged, trained without pairs | 4 | 1 | 0 | 0 | 4 |

Each position is the reported centre or one of its eight neighbours
on a 10 px grid. The averaged version also takes a local mean over
such a grid around each position before scoring. These windows overlap.
**15 of the 16** stable hits for the averaged joint detector come from
the one photo with hand locations. On that photo it also calls 18/20
singles a pair at centre. A gain in repeatability can come from giving
nearly everything the same answer.

## An exploratory check of the cutoff

[Follow-up plan](followup.md) posted after the first scores. Each model
above calls a sign present if mean cosine similarity to positive examples
exceeds mean similarity to negative examples. With the two sides scored
separately this requires **both** differences to exceed zero. The
positive examples were more diverse by one measure. Their mean vectors
were shorter on both sides in every one of the 17 training folds.

For an alternative, take the nearer of the two training means by
Euclidean distance. This subtracts half the difference in squared
lengths of those means from each score. Median cutoffs were −0.01662 on
the left and −0.01841 on the right. Rankings for a given side on one
photo stay identical. No threshold search.

| Averaged detector with this change | Pairs at centre /49 | False on singles /95 | False on neither /125 | Pairs at all nine /49 |
|---|---:|---:|---:|---:|
| Joint | 42 | 24 | 6 | 11 |
| Separate | 25 | 15 | 3 | 5 |
| Separate, trained without pairs | 16 | 7 | 1 | 1 |

Of the 24 remaining misses by the separate detector, **21 were called
left only**. In a new manuscript I would first collect comparisons
where only the closing sign differs. For instance, compare the first
argument of a function taking two arguments with the sole argument of
another function. Use the same letter and similar neighbouring ink.
A reader should point out the difference between a comma and a closing
arc before being asked to settle a disputed pair.

## What happens at the two 1927 marks?

I repeated the [endpoint test](../103-rows/README.md) at both H90
readers' coordinates, training on the whole development pool.
Entries are pair calls out of nine, in Opus / Sonnet order.

| Dispute | Old joint | Averaged joint | Averaged separate | Averaged separate with new cutoff |
|---|---:|---:|---:|---:|
| Stroke reaching adjacent strip | 3 / 1 | 9 / 7 | 0 / 0 | 9 / 8 |
| Other possible pair | 0 / 0 | 1 / 4 | 0 / 0 | 0 / 0 |

At the boundary the changed cutoff reverses both nominal decisions.
At the other site the new cutoff gives opening signs on 7 and 9 probes
and closing signs on zero. This is exactly the sort of one-sided
answer often seen on known pairs. A range end need not be the centre
of the last letter, and assigning the nearby ink to a row is still
uncertain. **Keep both disputes open.** No edition or benchmark change.

## Reproduce

[Image features and folds](flanks105.py) · [Scoring](report105.py) ·
[Aggregate results](counts.json) · [Tests](test105.py)

Run here with the original scans and the [photo dependencies](../HANDOFF.md).
The two 60 px bands use study 104's cell histograms, excluding the
central 40 px at each sampled position. Normalize the bands separately
for the separate models, and normalize again after averaging. All
training images and labels come from other photographs in each fold.
The scripts check the old grid counts and the 1927 replay automatically.
The two entries in each 1927 array give the nominal call and the count
over nine probes. All planned folds had both training classes. No ties.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B report105.py | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q test105.py ../104-contrast/test104.py ../103-rows/test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
