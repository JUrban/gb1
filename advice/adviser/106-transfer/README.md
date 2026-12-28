# Comparing the same letter in a different Bernays notebook

**For Alice.** Try a comparison question in the next photograph
round. Give the scholar two marked occurrences of one letter and ask
which has a parenthesis immediately on a specified side. Include
controls where both do or neither does. Require a location and allow
abstention. The detector tested here can only rank the two when we
already know **exactly one** should win. Neither disputed H91 reading
is settled by this experiment.

I took the [1929/30 visual method](../105-flanks/README.md) unchanged
to 1927. It found the extra sign **45 times in 55 comparisons**. Picking
the earlier occurrence every time got 41. On the 14
comparisons where that shortcut fails the model got **13 right**.
It also lost nine where the shortcut worked. The most interesting
result for a second reader is what happens when we allow it to pass.

## Only decide when the positions can move

For each letter, try the marked centre and the eight other combinations
of offsets −10, 0 and +10 px horizontally and vertically. This gives
nine scores per letter. Make a choice only if even the lowest score
for one occurrence exceeds the highest for the other. This requires
the same answer for all 81 ways of shifting the two independently.

| Sample | Answer every time | Answer only with disjoint scores | Passed over | Pick earlier on the same retained cases |
|---|---:|---:|---:|---:|
| 1927, trained on 1929/30 | 45/55 | **29/30** | 25 | 18/30 |
| 1929/30, each photo excluded from its own training | 33/40 | **17/19** | 21 | 9/19 |

The [plan](plan.md) specified the shifts. I chose to try abstention
**after** seeing how well the stable comparisons did on 1927, then
checked it on the reused study 105 data. Both are exploratory. In 1927
the 30 retained comparisons use 54 centres on 18 rows in ten photos.
All 21 opening comparisons and eight of nine closing comparisons were
right. On 1929/30 the equivalent figures were 13/13 and 4/6 on only
three photos. Shifting both copies together would have kept 37 on
1927 and got 34 right. The extra probes are a sensitivity test, never
additional independent observations.

## Two controls to show a fresh reader

* [46, row 17](../../../annotations/ms1927/formulas_second/g04/page046/edits.tsv#L10).
  In `(Ex) A(x)`, both occurrences of x have a closing parenthesis.
  Only the second has an opening parenthesis immediately before it.
  The detector chose the second x across the full grid. Its competitor
  on the first x is a handwritten E.
* [53, row 12](../../../annotations/ms1927/formulas_second/g06/page053/edits.tsv#L10-L11).
  The one stable error. In `R(x,y)` versus `P(x)` the detector preferred
  the **comma side** on the first x to the true closing sign on the
  second x under every displacement. Both [collator answers](../../../annotations/ms1927/collation/collators/n79_07/page053/edits.tsv#L20-L21)
  agree with the second reader. Give a fresh reader the raw row and ask
  them to mark the sign after each x before revealing either text.
  This is a good check of whether the reader can separate a comma and
  the next letter from one tall curved stroke.

Use these as worked examples or controls, withhold them from any
formal retest. A useful next experiment is to freeze the abstention rule
and compare uniformly selected pairs on new pages. Balance which member
comes first. Include both-positive and both-negative cases to test
whether readers can avoid making a spurious choice when no contrast
exists. The results here cannot measure that ability.

## How much is the shape contributing?

| Method at recorded centres | Opening /37 | Closing /18 | Overall /55 | Mean across 11 photos |
|---|---:|---:|---:|---:|
| Score the relevant side | 31 | 14 | **45** | 76.8% |
| Exclude all training photos with labelled pairs | 32 | 12 | 44 | 80.6% |
| Train and test on the opposite side | 24 | 6 | 30 | 48.5% |
| Pick the earlier letter | 26 | 15 | 41 | 64.8% |
| Count ink pixels | 19 | 9 | 28 | 52.9% |

The opening result exceeded the planned 70%. Closing signs remain a
concern. Picking the earlier occurrence beat the direct score by one
on that side, and only three closing comparisons put the answer second.
The direct score won **11/11** opening and **2/3** closing comparisons
when the answer came second, versus 20/26 and 12/15 respectively when
it came first. On the 14 later answers the opposite band got seven.
Two photographs account for 27/55 comparisons and 25/45 correct choices.
The other nine give 20/28. Treat this as a small transfer test.

For the [extra ink control](ink.md), pick the lighter left band or
heavier right band, counting pixels of the worker's ink mask with the
same averaging. The detector won 23 of 29 disagreements with that rule.
Simple ink mass does not explain its ordering. It may still recognize
the alternative E, comma, neighbouring letter or spacing. None of the
tests isolates the arc alone.

## What was given to the method

1. [Select](pool106.py) both readers' unique numbered formula edits at
   the same physical address, requiring both certainties at least 80
   and matching strings after whitespace removal. Exclude whole photos
   containing reserved sides before loading edits or scans. The sampled
   pattern extracts isolated Latin letters and letters immediately
   after E before a closing parenthesis. It excludes some adjacent
   variables and does not expand TeX. Count immediate round parentheses
   on each side. A single can be one argument of a longer expression.
2. I inspected the rectified photographs with the typed formulas in
   sight and [marked 85 centres](centres.txt) before measuring scores.
   Each line gives photo side, zero-based detector row, letter and
   rectified x,y positions in order. I checked the centred crops and
   the row counts against all 13 packet pages. No location was omitted.
   [Reconstruct the groups](centres106.py) in printed mark and string
   order. The 39 paired and 46 single locations yield 32 row-letter
   groups across 24 rows and ten different letters. The two readings
   and these informed positions are working labels. This gives the
   method the identities, approximate centres, relevant side and the
   existence of a contrast. End-to-end transcription accuracy remains unknown.
3. [Score](measure106.py) the 1927 patches with all 269 eligible 1929/30
   locations from 17 photos. The separate model averages normalized
   gradient histograms across nine offsets within each 60 × 120 px band
   beside the letter, then normalizes again. It compares mean cosine
   similarity to positives and negatives on that side. Within a row,
   compare each pair against each single of the same letter on the
   side absent from the single. The pair should score higher. Ties
   would earn half. None occurred at the nominal centres.

## Reproduction

Run here with the [photo dependencies](../HANDOFF.md) and original
scans. Temporary page images stay outside the checkout. [Counts](counts.json)
include changes under shifts, equal-photo means, per-photo totals in
sorted image order and the overlap with the extra ink control.
[Tests](test106.py) cover exclusion of reserved photos, selection,
order, direct calculation of the scores and the abstention rule.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B measure106.py | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q test106.py ../105-flanks/test105.py ../104-contrast/test104.py ../103-rows/test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
