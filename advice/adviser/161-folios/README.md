# Study 161 · The new 10 beat 11 and lost to 8

**The loop check transferred to a second handwritten 10. The proof reader
still missed it.** When the new 10 replaced 11 in the last list on
[page 35](../../../edition/pages/p035.md#L167), the reader got the whole
page right in **12/100** settings, down from **94/100** with the original
subscript in [160](../160-terminal/README.md). It usually chose 5 or 8.
Both are allowed if the proof contains one mistaken reference.

I found the additional 10 and 11 in the manuscript's **page numbers**.
They are larger than subscripts. The experiment moves their image scores
into existing lists. All results on the new pair reuse one photograph,
with two choices of a 6 for the intact control, 25 common box shifts and
two ways to resize the crops. These are sensitivity checks. There are
no new observed writer slips.

## Read the last digit in 11 other photographs

I took every eligible page number with at least two digits ending in 0
or 1. All 22 are present. Read each whole box independently, choosing
only between final 0 and 1. No page order, side or parity enters the
image comparison. A pair counts only when both answers are correct.

| At the recorded boxes | Final 0 /11 | Final 1 /11 | Pairs /11 |
|---|---:|---:|---:|
| Always 1 | 0 | 11 | 0 |
| Whole number against 10 and 11 from 35 | 11 | 8 | 8 |
| Same, preserving aspect | 11 | 9 | 9 |
| Right half against single subscripts from 38–40 | 10 | 10 | 9 |
| Same, preserving aspect | 3 | 9 | 2 |
| Closed loop in right half | **11** | **11** | **11** |
| Same, after reducing number to 30 pixels high | 11 | 10 | 10 |

The loop check works on the full-size numbers in 545/550 box placements.
The five misses are all **101**. Moving the box two pixels left puts
the middle zero's hole on the qualifying side of the midpoint.

Reducing the tight masks to subscript height drops the score to 519/550.
The strokes in **11** now enclose a six-pixel white region at center.
The fixed four-pixel threshold calls it 10 in every shift. Blanking the
trailing punctuation in the [recorded corners](corners.tsv) fixes one
shift of 111 and leaves every error on 11 and 101. On the original
numbers, blanking those corners raises whole-number matching to 10/11
pairs at center under either normalization.

## Bring both numbers into the argument

Each new number competes against **all eleven** definition crops from
35.11–16. Replace the scores for the 10 on 35.19 and the 11 on 35.22.
Keep the other twelve marks. As in 160, the end cue orders the two
scores for 10 and 11 at every mark. The other scores stay fixed.
Use the 101 possible pages from [159](../159-slip/README.md).
First check the original exception on 35.20, then simulate a valid
20 and try one exchange at a time on that intact page.

| Reader and source of 10 and 11 | False alarms /100 | Exact 10→11 on 19 /100 | Exact 11→10 on 22 /100 |
|---|---:|---:|---:|
| Loop, original subscripts (160) | 8 | 98 | 94 |
| Whole, new page numbers | 8 | 96 | 12 |
| Loop, new page numbers | 8 | 96 | 12 |
| Whole, reduced page numbers | 8 | 96 | 22 |
| Loop, reduced page numbers | 100 | 0 | 22 |

All these methods still find the real **2, 7, 8, 9** on line 20 in
50/50 settings. Testing only the real slip would hide the failure.

With the full-size 10 inserted on 22, square crops at center give
the greatest improvement over the valid list for **4,8** (+0.0800),
then 4,5 (+0.0790), 4,9 (+0.0696) and finally **4,10** (+0.0591).
Across all settings the loop reader picks 4,5 in 60 cases, 4,8 in
26, 4,10 in 12 and 5,11 in two. Reordering 10 and 11 cannot promote
either above a higher-scoring single digit.

## How much could one question buy?

In a [follow-up](question.md) on the full-size numbers, compare the
winner with the valid proof. At the first position where the **number
of digits** differs, ask for just that count and rerank once. On the
hard 11→10 exchange this asks 86 times. Supplying the correct count
from the simulation key recovers all 86, giving **98/100**. A width
estimate leaves the score at 12. The 10 has width/height 1.15 at
center, below the threshold of 1.35 learned from the definitions.

Copying the proof's count also gives 98 here because both 10 and 11
have two digits. Check the cost on **all 100** one-premise changes at
the recorded boxes. Each cell gives exact pages with square crops /
aspect preserved. Each alternative has equal weight after averaging
over donors, hence the half points.

| Change after sorting | Cases | Unaided | Width | Proof's count | Correct count supplied |
|---|---:|---:|---:|---:|---:|
| Same digit counts | 68 | 59.5 / 64 | 59.5 / 64 | 65.5 / 65 | 65.5 / 65 |
| A digit count changes | 32 | 21.5 / 26 | 18 / 18 | 0 / 0 | 21.5 / 26 |
| Total | 100 | 81 / 90 | 77.5 / 82 | 65.5 / 65 | 87 / 91 |

No best-score ties occurred. **For Alice**, show the original-size crop
before offering the mathematically expected reference. Ask a reader
to count digits blind to the proof, then compare the plausible digits.
Include single digits 5 and 8 and actual changes in length as controls.
The last column measures what a correct answer could buy. Whether an
independent reader can supply it often enough remains open. As in
[H113](../../../notes/NOTEBOOK.md#L22601), keep unresolved marks.

## Reproduce

Started at `f55ab41e`, worker through `f99f1a49`.
[Plan](plan.md) at `2f6268d3`, [marking notes](marks.md) and
[boxes](boxes.tsv) at `63c66f78`, follow-up plan at `5d9f39a8`.
The boxes give page, left, top, right and bottom in rectified camera
pixels with exclusive right and bottom. The annotations were made with
page identities visible. The single-subscript comparison excludes the
target photograph, including both pages 40 and 41 when either is tested.
No reserved photograph enters the search.

Use [132's environment](../132-proof-bars/README.md#reproduce) with the
original photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1
python -B folios161.py
python -B question161.py
python -B test161.py -v
```

The tests check the photo split, use independent flood filling for
the loops and compare whole-page enumeration with 159's row search.
The scripts write no images.
