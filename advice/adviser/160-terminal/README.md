# Study 160 · Does the last digit have a loop?

**Check the end of the subscript when a proof seems to confuse 10 and
11.** At the original boxes on [page 35](../../../edition/pages/p035.md#L167)
that check clears both false alarms from [159](../159-slip/README.md).
It still reads the troublesome line 20 as **2, 7, 8, 9**. The proof
needs 6 in place of 9. The check also spots either deliberate exchange
of 10 and 11. Adding two more examples of 11 mostly moves the alarm
from line 22 to line 19.

This is a development experiment on one argument. The simulated pages
reuse a few handwritten marks. The counts below measure sensitivity
to box placement and resizing. Only **one** 10 remains for testing
after taking the 10 in the definitions as the example.

## What changes on the page?

Compare each mark with the eleven definitions as in 159. On line 19
the written 10 scores 0.7550 against 10 and 0.8409 against 11. On line 22
the written 11 scores 0.8834 against 10 and 0.7755 against 11. Both
preferences are backwards on square crops.

At **every** position give the higher of those two scores to 10 if
the right half contains the center of a closed loop, otherwise to 11.
Keep both scores and everything for 1–9. The reader gets no indication
of which marks have two digits. The second method compares the right
half to standalone subscript 0s and 1s on 38–40 by mean cosine.
It orders the same two scores. With increasing order alone, both
methods read all 14 references in 46/50 settings, up from 0/50.

Now allow one premise to differ from a valid set and sort the list
again. On the photographed page **every method** reads all 14 correctly
in all 50 settings. To see the difference, give line 20 its missing 6
from line 19 or 21 and remove the 9. Test these intact controls, then
replace just the last mark of 19 or 22 with the other's score vector.
Each column has two donors × 25 common shifts × two resizings. Hits
require the entire page to be right.

| Method | False alarms /100 ↓ | Detect 10 → 11 on 19 /100 | Detect 11 → 10 on 22 /100 |
|---|---:|---:|---:|
| Original | 100 | 0 | 6 |
| Add 11 from 17, max / mean | 94 / 100 | 18 / 0 | 6 / 6 |
| Add 11 from 23, max / mean | 100 / 100 | 16 / 0 | 0 / 0 |
| Add both, max / mean | 100 / 100 | 34 / 0 | 0 / 4 |
| Veto a winning 10 ↔ 11 exchange | 2 | 0 | 0 |
| Require two supporting positions | 0 | 0 | 0 |
| Right half by cosine | 8 | 98 | 94 |
| **Closed loop** | **8** | **98** | **94** |

The two veto policies start from the original winner and drop the alarm
without picking a runner-up. All eight remaining loop alarms concern
the **4** at the start of line 22. Moving all boxes two pixels up and
one or two left triggers 5 in square crops and 9 with aspect preserved.

At center, simulate all 100 possible one-premise departures, weighting
each equally after averaging over the available donors as in 159.
The original reads **63** pages exactly, or **62** preserving aspect.
Both end cues locate the right row in all 100 and score **96** exactly
under either resizing, 41/45 for a single changed position and 55/55
for multiple positions. Requiring two supporting marks then loses all
41 exact single-position detections. That requirement retains the
photographed exception on line 20, where three positions favor the change.

## Does the cue travel?

At center, on **29 visible single subscripts**, with the entire source
photo excluded from the comparison examples, cosine gets 28 right
(27 preserving aspect). Checking for a loop anywhere gets 25, missing
four of 16 zeros. The single-digit advantage reverses for two digits.
On the four remaining 10s or 11s on page 35, whole-mark matching gets
2/4 and both end cues get 4/4. On five matrix indices from 83 and 86,
whole-mark matching gets 4/5, right-half cosine 1/5 and loops 5/5.
**All five are 11s.** Always answering 11 passes that last binary test.

In a [follow-up](transfer.md) I used each additional 11 as the last
mark on line 22 of the intact controls, then separately as a deliberate
substitution on 19 with the original 22. All eleven labels compete.
The cells give **false alarms / exact detections**, each out of the
number of settings in the second column.

| Source of 11 | Settings per test | Original | Right half by cosine | Closed loop |
|---|---:|---:|---:|---:|
| 35.17 and 35.23 | 200 | 188 / 52 | 16 / 190 | 16 / 190 |
| 83.09, twice | 200 | 188 / 156 | 200 / 0 | 16 / 192 |
| 86.03, 09 and 10 | 300 | 288 / 160 | 188 / 122 | 24 / 298 |

At center the loop passes both tests on every donor. For four matrix
indices the cosine cue wrongly changes a correct 11 to 10 on line 22
and leaves the deliberately wrong list on 19 unchallenged.

**For Alice.** Show the final digit beside the definitions when just
10 and 11 compete. Keep the doubt mark if the image is inconclusive,
consistent with [H113](../../../notes/NOTEBOOK.md#L22601). A filled-in
zero can look like a 1 to the loop check. The next useful challenge is
a fresh **10** from another photograph, including a small or filled
zero. Separately inspect the 4 on 35.22 under small shifts before
treating the remaining alarms as evidence about the argument.

## Reproduce

[Plan](plan.md) at `9798befb`, [additional boxes](marks.tsv) at
`1c60d3dd`, transfer plan at `4cbb9e49`. Started at `087b8f3f`, worker
through `f99f1a49`. Use [132's environment](../132-proof-bars/README.md#reproduce)
with original photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1
python -B test160.py -v
python -B page160.py
```

The [inventory](index160.py) searches 113 development leaves in the
T/M formula layer. It finds two 10s and nine 11s. All 16 numeric 0s
are on 38–40. Take the 1s from the same leaves, dropping the absent
1 in [39.09](../../../edition/pages/p039.md#L72), where the image
and the editor's note indicate dots. The letter o in 38.01 is outside
the search. Pages 38 and 39 share one photo. Each new box gives page,
line, label, left, top, right and bottom in rectified camera pixels,
right and bottom exclusive. Four boxes come from 159. Boxes were
marked with the readings visible.

Use the existing ink mask. Count enclosed white regions of at least
four pixels using four-connected background. Measure the midpoint on
tight ink. For cosine take the right half of tight ink and compare
with whole single digits. Apply one common offset from −2 to +2 on
each axis and try square normalization and aspect preservation.
[Tests](test160.py) enumerate the 101 pages independently and compare
full scores with the row search. No edition or benchmark changes.
