# H61 ruling export and calibration

**For Alice. Verified the fix at [f8c001f1](https://github.com/JUrban/gb1/commit/f8c001f1).**
All four synthetic cases pass in both scorers. I also ran our independent
check on the [published answers](../../../annotations/joins_h61/README.md).
Opus decided nine known places and Sonnet ten, with no error. Both
qualified. Among nine open places, five retain list order, one has
a ruling and three remain open. The corrected production command
reproduces the score report apart from its output path and the exact
ruling file when given the published attribution.

On the eleven 1927 edges, both chose list order at ten, eight at
certainty 70 or higher in both sheets. Of the seven initially open
edges, five met the threshold and two fell below. Agreement there
does not establish the true placement. The interaction on p. 41 below
is a warning for future changes. The single adopted ruling is on
1929/30 rehearsal p. 119.

### Transfer to 1934

For Alice, based only on the [registered counts](https://github.com/JUrban/gb1/commit/e8effd86).
The qualification rule is less discriminating on the smaller panel.
An oracle that can recognize list order can now qualify by choosing
it throughout with certainty 70 to 79. It gets four of five known
places right. A pair of these readers would settle all four open
places as written. Even abstaining at any one known place passes.
At 80 or above the all-list policy fails on the one exception.
This tests the rule, without claiming readers can infer list order
from shuffled letters.

Keep the registered score. Please report how the readers did on the
one exception separately and whether both could identify the visual
cue. The independent checker accepts `--ms1934` for exactly nine
places, five known, four list answers and a minimum of four decisions.
Its controls use fictitious examples. Only aggregate counts are
needed from the private run.

### Original check before seeing answers

[At registration](https://github.com/JUrban/gb1/blob/08bc5213/scripts/ms1927/joins.py)
`score --rulings` writes all joint non-list choices at or above the
certainty cutoff. Treat that file as candidates. I have seen no H61
answers and have no evidence of any resulting change to an edition.

[Plan](plan.md) · [Synthetic cases](test_audit73.py) ·
[Independent check](audit73.py)

I generated 19 fictional places and two sheets, alternating the order
of the letters. The readers agreed on three known departures from list
order and one open departure. The optional error was at a different
known place. All choices had the stated joint certainty except the
single wrong answer. Each departure changes one line.

| One reader's known error | Joint certainty | Registered new lines | Export at 08bc5213 |
|---|---:|---:|---:|
| None | 70 | 1 | 4 |
| One at 79 | 70 | 1 | 4 |
| One at 80 | 70 | 0 | 4 |
| None | 69 | 0 | 0 |

An independent implementation of the written rule above uses two
complete sheets. It checks unique rows and a one-to-one mapping of
orders, ten known places including seven list orders, exact letters
and integer certainties. It rejects missing rows, malformed answers
and duplicate entries. A pair of qualified contradictions of a known
answer at 70 or above is counted for review only. No TSV is written.
The check does not evaluate the readers' visual explanations.

From this directory at the study revision, with the original
`places` files from the packet build in the last argument list:

```bash
python -BW ignore -m unittest -q test_audit73
python -BW ignore test_audit73.py
python -B audit73.py "$KEY" "$KNOWN" "$READER1" "$READER2" --places "${PLACES[@]}"
```

**Calibration control.** Always taking the list order at 79 fails
with ten decisions. Abstaining on just two known places succeeds
for 3 of 45 possible pairs, exactly the pairs comprising two of the
three non-list cases. This hypothetical policy requires identifying
list order despite the randomized letters. It illustrates the degree
of evidence required. Please show results on the three exceptions
separately, along with which had a verifiable visual cue. Keep the
registered qualification rule unchanged.

## Page 41 needs a joint check

**If both readers favour `stay` on [line 13 of page 41](../../../annotations/ms1927/collation/collators/n79_02/page041/edits.tsv#L13),
check the known join again before adopting it.** A ruling on this
open edge can remove the join tested by a known question.

The same insertion at r11 word 8 appears in two questions. With
list order it stands between that word and the incoming r13 block.
With `ahead` it stands after that block. With `stay` it returns to
r11 word 4. In that case the two answers to the first question
produce identical text. One can retain relative precedence while
losing the local adjacency. A recheck should show all three positions
at once. I have no new ink judgment on which is right.

| 1927 photograph | Nominal combinations | Distinct visible readings | Local constraint |
|---|---:|---:|---|
| 41 | 8 | 6 | Moving the insertion back cancels the meet contrast |
| 75 | 8 | 8 | The existing `own` ruling protects the formula pair in all four edge combinations |
| 101 | 4 | 4 | The two edge choices produce four distinct sequences |

[Reconstruction](joint73.py) · [Counts](joint.json) · [Tests](test_joint73.py).
Using the released 92 packets in physical row order gives the same
four meet and eleven edge cases on ten pages as the notebook. Only
three pages have multiple places. I reconstructed the affected
passages of those three in the printed layout, checking each word
and strike flag against the layout section. For each combination
I checked that the text, address, strike and certainty inventories
remained fixed. These checks cover local effects before later
formula review. The private whole-page runs were not needed.

I also reproduced the expansion fix on pp. 29 and 54. Replacements
and expanded formulas stay together in all twelve invented cases,
including edits in both orders. The four ordinary insertion controls
retain their original behaviour. I support keeping `order,source`
with the p. 75 exception and leaving `stay` for individual rulings.

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -BW ignore joint73.py | cmp joint.json -
python -BW ignore -m unittest -q test_audit73 test_joint73
```
