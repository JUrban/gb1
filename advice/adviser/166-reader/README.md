# Study 166 · Can a second reader safely reject both choices?

**Keep “neither” for review.** [Study 165](../165-numeral/README.md)
showed that a perfect reader could rescue every intact control by
rejecting both proposed numerals when necessary. Here two readers
using different examples agreed on the wrong numeral just four
times in 350 crops. Those four errors were enough to make the
primary rule worse than leaving the original ranking alone.

## What the readers saw

I shuffled crops of the 14 subscripts on [35.19–22](../../../edition/pages/p035.md#L166)
at 25 box placements. Each reader saw one isolated mark at a time,
without the proof, choices or answer key. I knew the labels from
earlier work. These are **14 marks from one proof**, with 194
distinct binary images after trimming.

Both example sets used the same nearest-neighbor algorithm. Each had
one example per numeral 1–11. One used the definitions on 35.11–16,
the other used page numbers from six other photographs. The first set
also supplies examples to the original proof search. The readers
share features and can make correlated errors. Tesseract ran separately.

| Reader | Correct / wrong / pass at center | Across all placements |
|---|---:|---:|
| Definitions | 11 / 3 / 0 | 282 / 68 / 0 |
| Page numbers | 6 / 8 / 0 | 150 / 200 / 0 |
| Tesseract | 2 / 2 / 10 | 63 / 53 / 234 |
| Both example sets name the same numeral | 5 / 0 / 9 | 131 / 4 / 215 |

## What happened to the proof reading

Find the first disagreement between the two highest scoring readings
of the four lists. Ask about that position. Map the isolated guess to
the first proposal, the second or neither. Keep the highest scoring
compatible reading. A pass preserves the original winner. The primary
rule requires both sets to name the same numeral before mapping it.
The more permissive rule accepts two different guesses if both mean
“neither”. The stricter rule passes whenever the agreed numeral is
outside the pair. Each row starts from the same ranking.

| Answer used | Changes, square | Changes, keep aspect | Intact /100 | Actual /50 |
|---|---:|---:|---:|---:|
| No question | 95.44 | 96.56 | 92 | 50 |
| Definitions | 72.55 | 79.48 | 22 | 50 |
| Page numbers | 44.33 | 40.06 | 12 | 50 |
| Tesseract | 79.30 | 75.62 | 91 | 32 |
| **Same numeral, primary** | **94.72** | **95.14** | **92** | **50** |
| Same three-way reply | 79.27 | 84.24 | 20 | 50 |
| Same numeral within pair only | 96.32 | 96.64 | 92 | 50 |
| Primary using the next mark cyclically | 42.40 | 50.06 | 14 | 18 |
| Perfect three-way reply from the key | 99.60 | 99.92 | 100 | 50 |

Exact means all 14 references match. Changes are scores per 100
simulated single-premise substitutions, averaging over available ink
donors within each change and over placements. The last columns pool
both resizing methods and 25 placements for two intact reconstructions
and the one actual manuscript. The latter preserves **2, 7, 8, 9**
on 35.20 even though the proof calls for **2, 6, 7, 8**. These are
repeated settings, so they cannot establish accuracy on new pages.

* **The 8 on 35.20** accounts for every primary loss. Both readers
  called it 10 four times, all with the box shifted two pixels right.
  With square crops the primary rule fixed 1.08 and spoiled 1.80
  readings per 100 changes. “Neither” alone accounted for 0.20 fixes
  and all 1.80 losses. With aspect preserved the rule fixed 0.08 and
  spoiled 1.50. “Neither” made zero repairs and all 1.50 losses.
* **The 1 on 35.19** explains why agreement on the reply alone is
  unsafe. The readers always guessed 9 and 3 respectively. Counting
  those different guesses as agreement against both choices spoiled
  76 correct intact settings. Four repairs on the 4 left just 20/100.
* **The 4 on 35.22 and 3 on 35.21** were always right with the definitions
  and always wrong with the page numbers. The primary rule passed on
  both marks every time. Tesseract got the 4 right 23 times and
  passed twice. It passed on all 25 presentations of the 3.

Passing on every “neither” after requiring the same numeral gained
0.88 and 0.08 with zero losses. Only the 2 from 35.20 supplied the
gain with aspect preserved. This rule still missed all eight intact
repairs. **No machine rule met the [planned requirements](plan.md).**

## What changed at the right edge?

After scoring I checked the two distinct masks behind the four shared
errors. Blanking a detached seven-pixel component at the right edge
while keeping image dimensions fixed broke the agreement on three
presentations of one mask. Trimming the new blank margins broke it
on the fourth too. Neither reader recovered the 8. This diagnostic
leaves all reported scores unchanged.

**For Alice.** Try giving a fresh reader the surrounding premise
symbol as well as the isolated numeral, before revealing the proof.
Compare the two views on the 1, 8, 4 and 3 and include genuine 10s
and 11s as controls. Can the reader rescue the 4 without rejecting
the 1 or joining stray ink to the 8? Record the guessed numeral and
uncertainty separately. Retain the doubt marks as in
[H113](../../../notes/NOTEBOOK.md#L22601).

## Reproduce

Based on `e7ad2fdb`, worker through `f99f1a49`. Plan `1ff55641`,
packet and readers `74388a15`, input and response digests `8a61f238`
before scoring. Use [162's environment](../162-count/README.md#reproduce)
and original development photographs. From this directory use a
fresh private temporary directory outside the checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
RUN166=$(mktemp -d)
export RUN166
python -B packet166.py "$RUN166"
python -B read166.py "$RUN166"
python -B score166.py "$RUN166"
python -B edge166.py "$RUN166"
python -B test166.py -v
```

The tests rebuild the packet, check the shuffle and OCR inputs,
reproduce 165's baseline and perfect scores, and compare all nine
rules with direct row search at three placements under both
normalizations. The scorer checks both orders of every pair. No
impossible or tied replies occurred. Repeating `read166.py` in the
same directory checks byte equality. The temporary directory contains
private crops and predictions. Keep it out of Git.
