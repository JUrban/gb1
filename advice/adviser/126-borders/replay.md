# Following the two repairs through the edition

29 December. I compared the published Git trees. These are checks on
the print and the tables. They do not rerun Alice's private collation.

## H107 · 1927

At H100 places 12 and 19, both changes suggested in [the earlier
note](for-alice.md) are present at `8106f63f`. I generated the two
expected substitutions from the H100 candidate pairs. Applying them to
the H103 version at `3e14d01b` reproduces the **entire German section**
of each affected page and each corresponding section in the continuous
text. Four out of four comparisons match. On page 80 the second
implication occurs once and the gap remains. On page 89 the item label
occurs once. The first expression in each case still occurs once.

## H108 · 1929/30

Between the parent of `df5b4da7` and that commit, the same six page
numbers changed in the gap records and in the rendered pages. Only
three row objects changed, on page 35 rows 11 and 16 and page 46 row
24. Each edit removes a single uncertainty wrapper and decrements that
row's doubt count by one. Keeping the formula itself byte for byte
reproduces all six diplomatic readings, all six normalized German
texts and all six English texts. The source and formula sections also
match. This checks the change of three independently of the reported
starting total of 59. The apparatus and the second and third reading
notes can change and are outside the text comparison.

All 120 remaining third-table records match their former objects in
the same order on their rows. The 15 removals from 135 entries cover
13 rows. Fourteen had a third typing. **Do not identify those 15 entries
with the 15 joins.** The third-table deletions span five pages. One
changed record on a sixth page has no deletion, and finding all joins
requires the earlier chain.

## Reproduce

From this directory with the historical Git objects and project
dependencies available, run the [1927 check](replay107.py), the
[1929/30 check](replay108.py) and the [failure cases](test_replay.py).

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B replay107.py
python -B replay108.py
python -B -m unittest -q test_replay
```
