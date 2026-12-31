# Study 170 · Is it a changed fraction or a swap?

**Check the two values before asking about their order.** On
[40.06](../../../edition/pages/p040.md), square crops distinguished
(¼, ½) from (½, ¼) in every setting when those were the only two
choices. But when I substituted **¾** for **½** without moving either
premise, the proof reader restricted to order changes called it a
swap **85.4%** of the time. Both changes preserve the argument.
These are simulations. The manuscript reading stays as it was.

## The cutoff did not transfer to every pair

[169](../169-exceptions/README.md) set a cutoff using the same ink
it later judged. This time I withheld both photographed fractions
from calibration. With the actual pair at positions 12 and 13, false
alarms rose from 90 to **248 of 1,800** intact settings. On reversing
them, detections rose from 58.9% to 72.2% and exact readings from
44.1% to 52.7%. The cutoff fell from 0.11394 to 0.08079.

For each of five quarters and six halves, I exchanged the chosen
marks with the originals of the same value. This gave 30 intact
tables. For each I also reversed the two premises. Each table was
read with 25 crop shifts and 72 sets of examples from page 39.
These settings repeat views of one familiar table. The original
order and the reversal each have 54,000 settings.

| Search and resizing | False alarms | Reversals flagged | Reversals read exactly | Intact readings spoiled | Pairs passing both limits |
|---|---:|---:|---:|---:|---:|
| Any one exception, square, old cutoff | 2.9% | 90.7% | 83.8% | 1,498 | 28/30 |
| Any one exception, square | 5.6% | 95.5% | 87.5% | 2,922 | 20/30 |
| Any one exception, keep aspect | 8.0% | 53.6% | 47.5% | 4,246 | 11/30 |
| Any one exception, require agreement | 6.3% | 81.1% | 74.5% | 3,327 | 5/30 |
| Order only, square | 0% | 100% | 99.3% | 0 | 30/30 |
| Order only, keep aspect | 6.7% | 92.4% | 91.2% | 3,600 | 24/30 |
| Order only, require agreement | 0% | 92.5% | 91.9% | 0 | 29/30 |

The first row reuses the original cutoff as a comparison. All others
withhold both marks. A pair passes at ≤5% false alarms and ≥50%
detection. A flag means leaving the strict return pattern. Exact
requires all 22 agreed fractions. Spoiled counts previously exact
intact readings lost relative to strict pairing. No method restored
an inexact intact reading to exact. Positions 18 and 21 supply image
evidence only. They are never moved, used as donors or graded.

All ten failures of the main square search involved the ½ from
position 13 or 17. With those halves, respectively, 248 and 138
intact settings per pair triggered alarms, regardless of the quarter.
For the ½ from 13, changing the quarter moved detections from 892 to
1,760. The quarter from 11 gave **248 false alarms and 892 detections**
against limits of 90 and 900. No cutoff on this score can meet both
limits for that pair. Raising it can only reduce detection.

## Why the narrower question worked

In a [follow-up](order.md) I removed the 12,288 possible single
changes, retaining 1,536 strict readings and 3,072 ways to reverse
one of the two free premise pairs. The reader still had to locate
the reversal. Every square cutoff was zero. [Direct scoring](verify170.py)
confirmed the correct location in 54,000/54,000 reversals and no
flags on the intact tables or either control exchange from 169.
Both intact and reversed orders gave 53,616 exact tables.

Even a local comparison given the two values and their location
got all 54,000 orders right. The numerator of both is 1, so only
the relative evidence for 4 and 2 in the denominators mattered in
that comparison. The harder problem is deciding which alternatives
to admit.

With the same zero cutoff I then tried the seven proof-valid single
changes from 169. None can be restored by the order search. Five
never signaled a reversal. Changing the ¼ at 8 to ⅜ did so in 0.2%
of settings. Changing the ½ at 13 to ¾ did so in **1,537/1,800**
averaged over the three eligible donors. The impressive order result
depends on the question being appropriate.

**For Alice.** Before accepting a swap, can a separate reader of the
two numerators alone detect a 3 in place of a 1? Test that check on
the three ¾ donors, all intact pairs and the simulated swaps.
Allow a pass. Count both the mistaken swaps prevented and the simulated
swaps missed. Keep [H113's doubt marks](../../../notes/NOTEBOOK.md#L22601).

## Calibration and checks

For each held pair, the 22 other slots stayed fixed. Calibration
filled positions 12 and 13 with every combination of the four
remaining quarters and five remaining halves. This duplicates two
background marks. Neither test mark occurs anywhere in calibration.
At each setting the gain is the best allowed score minus the best
strict score. Flag above the 1,801st largest calibration gain in
36,000 settings plus `1e-10`. Otherwise keep the strict winner.

The [planned](plan.md) tie stop fired on a duplicated ½, so I
[specified a calibration rule](ties.md) before resuming. In 1,080,000
calibration settings the wider search had 48,509 tied maxima with
square crops and 132,284 with aspect preserved. No strict winner,
test winner or order-only winner tied. The maximum score itself is
unambiguous. Agreement uses the smaller gain if both views uniquely
select the same table and zero otherwise, with square fallback.
Giving every calibration tie the smaller gain instead raised passing
pairs from 5 to 10, still short of 30.

## Reproduce

Based on `16b4d96f`, worker through `f99f1a49`. Plan `72b6fbad`,
initial search `a0557374`, tie amendment `17751eaf` and main run
`f5a332c5`. Order check `5f52d146` and `c4b563c6`. Use the
[169 environment](../169-exceptions/README.md#reproduce) with the
original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B hold170.py
python -B hold170.py --order-only
python -B verify170.py
python -B test170.py -v
```

Tests check all fold inventories, disjoint crop windows, unchanged
calibration with both held scores missing, grouped maxima against
direct sums, the tie stop and the previous equal-half controls.
Only code and aggregate results are included.
