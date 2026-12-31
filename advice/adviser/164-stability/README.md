# Study 164 · The same wrong count in 25 crops

**Keep the digit count out of automatic proof repairs.** Requiring
agreement across nearby crops prevented the repeated mistake on
the 9 of [35.19](../../../edition/pages/p035.md#L166). The reader
still called the 6 of 35.21 two digits in every crop around its
marked position. With the original subscripts the question had
little room to help even with a perfect answer.

## How much does the count help the proof reader?

I kept [163's counter](../163-second/README.md) trained on 18 single
digits and artificial pairs. I tried two sources of 10 and 11.
In one condition substitute the large handwritten page numbers.
In the other keep all the original subscripts of 35.19–22.
Rank 101 readings, allowing one premise to change. At the first
position where the winner and a valid proof disagree on digit count,
ask the isolated counter. Keep only compatible readings and rank
again. A pass leaves the winner alone.

The new rule says **two** if the counter sees two in all 25 placements
within two pixels of the query on each axis. Otherwise it passes. Recenter
this window for each of 25 starting placements. The proof reader
itself gets only the starting placement.

Each score is the mean number of exact readings of all 14 references
per 100 simulated one-premise changes over those starting placements,
with seed 162. Average over alternative sources for the same number
first. Gains and losses show the effect of the new rule relative to
no question. The last column uses the true count from the simulation.

| Source of 10 and 11 | Resizing | Unaided | Ask once at one crop | Require 25 votes for two | Gains | Losses | True count |
|---|---|---:|---:|---:|---:|---:|---:|
| Page numbers | Square | 84.80 | 83.98 | 88.48 | 4.16 | 0.48 | 88.96 |
| Page numbers | Keep aspect | 92.40 | 88.10 | 92.68 | 0.76 | 0.48 | 93.16 |
| Original subscripts | Square | 95.44 | 90.66 | 95.16 | 0.20 | 0.48 | 95.64 |
| Original subscripts | Keep aspect | 96.56 | 91.50 | 96.08 | 0 | 0.48 | 96.56 |

With page numbers the reader asked 29.32 times per 100 under both
normalizations. With original subscripts it asked 32.08 times with
square crops and 31.96 with aspect preserved. For either source the
new rule declined to answer 12.36 and 12.44 times respectively.
Allowing a unanimous one gave the same exact scores.
Similarly, passing instead of saying one at a single crop left the
single-crop scores unchanged.

* The page-number gains all came from **one handwritten 10**.
  Across five seeds and 25 starting placements, the single crop
  improved both scores over unaided in 39/125 settings. Requiring
  agreement raised that to **93/125**.
* With the original subscripts the new rule improved both scores in
  **0/125** settings. The only gains came from one 11. Even supplying
  the true count bought just 0.20 on square crops and zero with aspect
  preserved. The new rule lost ground on both means for all five seeds.
* At seed 162 every remaining loss came from the 6 on 35.21. Across
  seeds the losses ranged from 0.26 to 0.48 per 100. At seed 164 an
  8 on 35.20 also cost 0.08 within that total.

The reader never asked on the actual exception (50/50 correct) or
intact controls (92/100). On the separate 11→10 exchange it raised
12 to 98/100 with page numbers and left 94/100 with subscripts.
The reverse exchange stayed at 96 and 98 respectively. These tests
reuse the same ink, with two possible sources of a 6 on the controls.
The actual exception is the 9 on line 20 where a valid proof needs 6.

## What happens on new examples from the same hand?

I marked all 18 eligible [two-digit page numbers ending in 6 or 9](marks.md).
Ask about the whole number, then separately about the last digit in
a narrower box. Count success on both if the whole gets two and
the ending escapes a false two. A pass on the ending is sufficient.

| At the original boxes, seed 162 | False twos at one crop | False twos after agreement | Passes on singles | Pairs called two after agreement |
|---|---:|---:|---:|---:|
| Earlier 135 examples | 34/87 | 21/87 | 66/87 | 48/48 |
| Matrix subset | 9/16 | 6/16 | 10/16 | 28/28 |
| New page numbers and endings | 10/18 | 10/18 | 8/18 | 18/18 |

Only **8/18** new page numbers passed both checks. The reader called
eight of nine isolated 6s and two of nine isolated 9s pairs in all 25
crops. Across seeds it made 9–10 such mistakes on the new endings
and 21–23 on the earlier singles. It called all 66 pairs two throughout
these centered checks.

**Were the 25 inputs identical?** I checked after seeing those errors.
Trimming blank margins sometimes makes different crops identical, but
each of the ten mistaken endings gave at least two distinct feature
vectors. The 6 of 35.21 gave 25. A straight cut between digits can
include stray ink. Five mistaken 6s (16, 46, 66, 76 and 96) had only
one connected component at center. Agreement across overlapping crops
cannot substitute for independent evidence.

**For Alice.** Keep the doubt marks as in [H113](../../../notes/NOTEBOOK.md#L22601).
On the original subscripts try asking which numeral is written where
the top two readings first differ, even when both have one digit.
First measure what a perfect answer could buy on the 100 changes
and intact controls. This can show whether another reader's time
would be well spent before building a packet.

## Reproduce

Based on `8489aea6`, worker through `f99f1a49`. [Plan](plan.md) at
`37caf848`, [rectangles](pairs.tsv) at `7fabaaa3` and initial programs
at `486c6a56`. After the first run I added the distinct-input check,
question totals and a check for tied rankings. The original results
reproduced exactly.
Use [132's environment](../132-proof-bars/README.md#reproduce) with
scikit-learn 1.8.0 and the development photographs. From here run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B proof164.py
python -B test164.py -v
```

Tests check every window boundary, compare the 135 original masks
with 162, check training overlap and verify the optimized gain and
loss calculation against direct reranking at three placements for
each source and normalization. No photographs or model files are saved.
