# Study 156 · Let the arrow locate its formula

**A visual search found a missing conclusion on a line that already
had text.** On [37.12](../../../edition/pages/p037.md#L93) the scholar
loop receives “Vorteil der direkte Fortsetzung.” The photograph begins
that line with `abcd → w`. A search using one arrow from 31.05 found
it, and letter examples from pages 31–35 read it correctly. The
alignment note already records it. This is a way to bring that evidence
back into the reading when the loop has no formula slot to fill.

There is a trap in comparing totals. The scholar loop's T/M rows and
the live arrows on the photograph both give **53**. The rows give 45
on 36 including a crossed-out formula on [36.39](../../../edition/pages/p036.md#L272)
and eight on 37 without the mixed line. The photograph gives 44 and nine.

## Locating arrows on the next photograph

[Plan](plan.md) begun at `a5221964`. After adjusting parameters on
31–35, I froze the [detector](arrows156.py) at `a809d9ad`. Before
running it on [the next photo](../../../photos/PB-Lect29-30/P3060484.JPG)
I marked [53 live arrows](centers.tsv) at `5cf8cb95`. I knew the
layout changed and had counted shapes in the edition. This is one
adviser's reference, checked against the edition, on **one more
development photograph**. No reserved photos were used.

The search scans both entire rectified pages with a normalized
correlation at one third resolution. It checks for a thin shaft and
wider tip and suppresses nearby peaks. The scaled and reflected
searches try 24 shapes. All retained peaks count, even in shorthand.
Maximize one-to-one matches within 30 camera pixels horizontally and
20 vertically, breaking ties by squared distance. Strict halves both.

| Template | Peaks | Matched /53 | Strict /53 | Extras |
|---|---:|---:|---:|---:|
| Reflected, scaled | 4 | 0 | 0 | 4 |
| Original size | 35 | 33 | 27 | 2 |
| Scaled | 65 | **52** | **50** | 13 |

The frozen search has **98.1% recall and 80.0% precision**. On 36 it
found 43 of 44 with five extras, including a cancelled arrow. On 37 it
found all nine with eight extras. Tightening the criterion to require
candidate letters on both sides left just one extra in the follow-up.

## Can the same search replace the hand boxes?

On familiar pages 31–35, link peaks to existing edition rows *after*
search. As in [155](../155-local/README.md), supply the participating
rows and readings of the last premise and result. Hide all other
premise readings together. Assign distinct endings by visual match.
An exact figure requires every hidden premise correct in order.

| Locations and preprocessing | Centered /30 | Symmetric /30 | Symmetric figures /13 |
|---|---:|---:|---:|
| Hand boxes and points from 155 | 24 | 27 | 10 |
| Arrows, original components | 17 | 21 | 8 |
| Separate long horizontal rules | 20 | 23 | 9 |
| Also clip tall components near the arrow | 22 | **25** | **10** |

This fixes 32.11 where the f from above entered the hand box. On
35.10 the local b example is poor and all three lines get d in its
place. Two further errors involve extra ink on 31.25 and 34.01.
The stronger version on 31–35 actually hurt counts on the next photo,
from 48/53 with original components to 44/53 including the capital case.

## Reading the letters on 36–37

**Exploratory, after seeing the detection errors.** Read every group
before matching to the key. No target row boxes, proof structure, names
or letter counts are supplied. For training, use the simple lowercase
rows of [154](../154-links/layout154.py) on 31–35 whose detected
counts agree with the known reading. There are 66 source occurrences
of 34 strings before filtering. The new photograph has 52 lowercase
occurrences of 18 strings. The “new” column scores 27 occurrences of
nine strings absent from all 66, including excluded examples. These
are new combinations of letters. The capital `A → B` on 37.23 is
outside the training alphabet and the nearest example gives `b → b`.

| Method | Training rows | Left count /52 | Exact nearest /52 | New /27 |
|---|---:|---:|---:|---:|
| Original components | 58 | 47 | 33 | 14 |
| Horizontal rules removed | 62 | 48 | 33 | 14 |
| Also clip tall components | 63 | 43 | 30 | 13 |
| Clipping with no reuse of final letters | 63 | 46 | 32 | 15 |
| Clipping with divider removed | 63 | 48 | 34 | 14 |
| Clipping with both checks | 63 | **51** | **36** | **16** |

Clipping turned the column divider into letter-sized pieces five
times. Removing vertical components taller than 220 pixels before
clipping helped. In three more cases a leftward scan took the previous
formula's final letter, as in `srs → u` for `rs → u` in group J.
Stop at ink already assigned to an ending. Both checks together
retained 25/30 on 31–35. On 36–37 averaging similarity by letter
gave 29/52 and the most frequent training string of inferred length
gave 11/52. The latter guessed `abcd → b` on 37.12.

The single missed arrow is 14 pixels above the bottom edge on 36.
Adding 72 blank pixels below each page for search alone finds it.
With both checks all 52 lowercase counts then agree but exact readings
stay at **36/52**. One extra formula still appears at (489, 1456)
on 37. These adjustments need a fresh photograph.

## For Alice

Try reconciling each live image location with a text span before
running proof checks. Search across row boundaries. On 36 the
[c03 edits](../../../annotations/gaps2930/answers/wave1/c03/page036.edits.tsv)
explicitly warn of the same `abcd → s` in frames 38 and 39. Both
collators also located the last result below frame 45. Ask for a
full-width reread at unmatched locations, including next to prose.
Compare with reviewing the same number of marked gaps only. Count
missed formulas recovered, duplicated readings and cancelled lines
revived. Keep suggestions for review. The edition and benchmarks are
unchanged.

## Reproduce

Worker H113 through `f99f1a49`. Use [132’s environment](../132-proof-bars/README.md#reproduce)
and original photographs. Run here. Strings print with the arrow
implicit before the last letter. [Tests](test156.py) check the image
results, matching, training split, collator inventories and input rows.

```sh
export OPENBLAS_NUM_THREADS=1
python -B replay156.py
python -B transfer156.py
python -B read156.py
python -B columns156.py
python -B test156.py
```
