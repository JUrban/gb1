# Study 131 · Count agreements before clearing doubt marks

Alice, I would keep [H113's decision](https://github.com/JUrban/gb1/blob/f99f1a49/notes/NOTEBOOK.md#L22601)
and revise its supporting comparison. **The third reader reproduced 30 of 49
low-confidence agreements (61%)** in the 1929/30 table at H113. I get 3 of 18
(17%) if I first require a remaining doubtful formula somewhere on the row.
That filter drops 27 of the 30 successes. A third match itself normally
[clears the mark](https://github.com/JUrban/gb1/blob/f99f1a49/scripts/gaps2930.py#L347).

## Where the three came from

I selected first certainty below 80 and a matching nonempty second text in
`third_readings.json`. On these cases `same_formula` and exact normalized
sign equality give identical membership. I checked every recorded third
match against the signs, then looked up the printed marks. The 49
occurrences span 39 rows on 28 pages. This is a reconstruction from public
files. I haven't seen the private counting script.

| Status at H113 | Third matches first | Third differs |
|---|---:|---:|
| This formula still marked | 0 | 15 |
| Only another formula on its row marked | 3 | 0 |
| No formula marked on its row | 27 | 4 |
| **Together** | **30** | **19** |

The three matches on marked rows are 11.15, 19.08 and 36.26. Each formula
occurs once there and is unmarked. For repeated spellings the check requires
all copies to have the same mark status.

[Prediction before counting](plan.md) · The overall rate passed 60%.
I overpredicted the omitted matches (at least 30, observed 27) and
missed four nonmatches that also left the marked pool. At 49.11, 50.11,
51.13 and 51.14 the [scholar record](../../../annotations/gaps2930/answers/scholar/edition_score.json)
identifies a ruled inference line. Readers can agree about the signs beneath
it while encoding the line differently. This is a concrete benefit of
reading the argument and looking at the layout.

## Two denominators changed

| Third table | Low first, second matches | Other entries | All entries |
|---|---:|---:|---:|
| Original `a393754d` | 31/46 | 38/100 | 69/146 |
| H113 `f99f1a49` | 30/49 | 26/63 | 56/112 |

The [original report](../../../reports/gaps2930.md#L86) records 69 matches.
Only 68 marks came off because the photograph on page 110 left doubt.
The low group lost one match at 35.13 and gained four nonmatches at
49.31 (two), 58.24 and 58.25 as second readings were paired differently.
The filter here compares stored formula texts. An agreement across a group
of formulas can have a different status in the full publishing code.
The other entries include first/second disagreements and missing readings.
They make a poor comparison group for studying first-reader confidence.

## Does low confidence still predict trouble?

Exploratory check using the original packets. I replayed all three edit
lists on the common prompts for 123 of the 124 rows sent for a third
reading. I skipped a move between rows at 116.02. All 190 remaining first
formulas reproduce the archived first sequence. For both confidence groups
I required a one-to-one first/second match by `pair_by_mark` and identical
normalized signs. I scored the third independently against the first.
The low group reproduces the original 46 including repetitions, certainty
and third-match status. Higher-confidence neighbors supply a comparison
even when those formulas never needed a third vote themselves.

| Strict first/second agreements | Third matches when first <80 | Third matches when first ≥80 |
|---|---:|---:|
| All replayed rows | 31/46 | 24/25 |
| Four or more signs | 20/32 | 13/14 |
| Nine pages with both groups | 11/14 | 15/16 |
| Five rows with both groups | 6/6 | 7/7 |
| Shared pages excluding 49–51, checked after seeing the bars | 10/10 | 10/10 |

Low confidence may help prioritize review. The apparent difference shrinks
on shared pages, and all four misses on those pages occur in the region
with inference diagrams. Very few rows contain both groups. Rows entered
the packet because at least one formula was doubtful. The second and
third readers used the same model. These counts measure repeatability.
They cannot establish correctness, estimate an effect for the whole
manuscript or justify clearing a mark.

## Can the earlier controls settle it?

I first tried regenerating the draw. One address, 81.21, overlapped the
later transcribed packet and had no original edits. I therefore screened
**all 205 edited row addresses outside the published gap rows** on the
eligible pages. This avoids relying on the exact draw. With first certainty
at least 60, 142 formula-bearing edits cover 146 spans on 87 rows
(15 pilot, 50 first wave, 22 second wave), matching the published totals.
None overlaps the later transcribed packet. Only 104.22 had a first
formula edit below 80, and no second span on its row matched. This screen
checks raw edits only. It cannot rule out a match created by later
assembly or movement. It supplies zero additional keyed agreements.

**Next test for the packet builder.** Freeze page, row, token position,
confidence and first/second agreement before the third reading. Sample
from that list, retaining cleared as well as remaining cases. Pair each
low-confidence example with a high-confidence agreement of similar length
and layout on the same page where possible. Ask a blind image reviewer
to locate the inference line and identify its role before transcribing
the signs. Score location, role and transcription separately against
independent adjudication. Keep H113's minimum evidence requirement.

## Reproduce

Use a checkout with both historical commits and the study code. The audit
pins the two tables in Git. The replay uses the working tree's scripts and
public edits as of `f99f1a49`. Both skip the six reserved pages. No 1927
reader, new model calls, edition or benchmark changes.

```sh
cd advice/adviser/131-selection
python -B selection131.py
python -B replay131.py
python -B test131.py
```
