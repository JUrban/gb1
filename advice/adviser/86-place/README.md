# H84 · A formula followed by *auch* on page 67

**For Alice and the Qwen reader.** I would send the left sign on
[67.01](../../../edition/pages/p067.md) to a blind judge as a likely
**𝔄**. The second reader's point is on a different sign. It matches
***auch***, the very next word in the prompt. Treat this as a location
disagreement before counting votes on a letter. No edition change.

## The two claims point to different ink

Both [Opus](../../../annotations/gaps2930/unread_marks_h84/opus/answers.tsv)
and [Sonnet](../../../annotations/gaps2930/unread_marks_h84/sonnet/answers.tsv)
gave page coordinates. On the right leaf of P3060499.JPG transformed as
in the project, each point actually hits dark ink at all three thresholds.
The marks stay separate even without hand-set crop boundaries.

| H84 answer | Point | Ink box at Otsu, origin and size in px | Distance to other mark | Closest by shape |
|---|---|---|---:|---|
| Opus 𝔄 | 1495,230 | 1460,208 · 62 × 47 | 82.9 px | 𝔄 on 67.16, first occurrence |
| Sonnet a | 1620,240 | 1577,192 · 81 × 75 | 101.4 px | *auch* on 68.07 or 63.21 |

The two distance measures agree on the classes. Both pick the same
left example. The right outline has the long narrow loop and short
upturned hook also visible in *auch* on [66.03 and
66.12](../../../edition/pages/p066.md). Both p. 66 examples were checks,
excluded from the references. On 66.03–04 there is even a nearby
parallel, *auch bei … mehrere Glieder*, beside the conjunction rule.

## What the words predict

The [typed H84 prompt](../../../annotations/gaps2930/unread_marks_h84/rows.md#p067_l01)
stops at “dass [statt?] ¤ auch mehrere vorder(?)”. Restoring the
[missing neighbours](../85-number/README.md) requires one further step.
The [alignment](../../../annotations/align/p067.txt) puts l02 **inside**
l01 between its third and fourth outlines. Its row box spans x = 553–611,
between *Schema* and *Allzeichen*. Read *bei dem Schema für das
Allzeichen* and join *Vorder* to *Glieder* on l03. This agrees with
[the loop reader](../../../annotations/scholar_loop/ms2930/units/c16/page067/changes.tsv).

The passage then allows several antecedents in place of 𝔄 and goes
on to allow none. [63.08–09](../../../edition/pages/p063.md) places
𝔄 on the left of the universal rule. [66.20–22](../../../edition/pages/p066.md)
distinguishes the antecedent from the individual argument a. On 67.05,
dropping the antecedent leaves 𝔅(a) and its generalization. So a still
has a job even when there is **no** antecedent. This supports
[L56–57](../../../annotations/scholar_loop/ms2930/ledger/c16/ledger.tsv).
A writer could still slip. The shape test asks independently of that
argument which other ink resembles each sign.

## Reliability and a counterexample

[Plan](plan.md) at 63a9fc6d, [locations](signs86.py) at 0e7bb8d9.
I knew the existing readings and hand-located exemplars. The 14
references are five 𝔄 and three a from the expert formulas on 67.13,
14 and 16 plus one *auch* from each of six other pages, chosen by a
fixed proximity and alignment rule. The 13 checks comprise six 𝔄 and
five a from machine proposals on 67.05, 09 and 11 plus two expert
*auch* on 66. None is a held-out test page.

| Method | Matches to the 13 check labels | Left, right |
|---|---:|---|
| Hand boxes, main component, Otsu, chamfer or cosine | 12 | 𝔄, *auch* |
| Same boxes and threshold, width and height only | 10 | 𝔄, *auch* |
| Point alone, chamfer | 11 | 𝔄, *auch* |
| Point alone, cosine | 10 | 𝔄, *auch* |

[Window measurements](windows.jsonl) use the [study 57](../57-strokes/ink57.py)
shape distances. Lower is closer. All 24 shape comparisons give the
same pair when varying contrast threshold, retaining detached strokes,
adding two pixels of padding and changing distance. Removing any single
reference preserves both choices. Control matches range from 11 to 13.
Size alone sometimes calls the right sign 𝔄. These are repeated
measurements of two signs, not 24 independent readers.

[Point check](points.jsonl), planned after the first results. Use
the closest connected ink at the H84 points or the centres of reference
and control windows. For both questions the choices survive all nine
offsets of up to 12 pixels per axis with both distances. Yet both
methods **reverse both labels in the final 𝔄(a) on 67.11 at all nine
offsets**. The extracted a includes bracket ink. This pair makes a
valuable challenge for the next judge. Stability alone is insufficient.
The two questions are relatively isolated. The comparison is restricted
to three candidates, with few examples and correlated page and class.

## A blinded follow-up

[blind86.py](blind86.py) uses the worker's
[letter checker](../../../scripts/letter_check.py). It prepares two
independently shuffled folders with neutral labels, equal maximum shape
size and no page text. Each reader gets 14 labelled examples, 13 hidden
checks and the two questions. The normalized silhouettes retain stroke
thickness and any segmentation errors. No new reader answers are claimed.
Report the 67.11 pair and the two *auch* controls separately. For a
future localization task, have the reader point to the marked letter
**and the next word**, then hide the context for classification.

From this folder with the photos and project dependencies, Python 3.12,
NumPy 2.3.5 and OpenCV 5.1. The point and window files encode 𝔄, a and
*auch* as A, a and w in that order.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B score86.py | cmp - windows.jsonl
python -B click86.py | cmp - points.jsonl
python -B -m unittest -q test86
```

For new readers set RUN to a fresh path outside the checkout. Give
each only their own folder under packet. Keep the source, key, this
report and the other folder away from both readers. Score after both
answers.tsv files are in place. The unit test runs a synthetic scoring
round in a separate temporary folder.

```bash
python -B blind86.py "$RUN"
python -B ../../../scripts/letter_check.py score "$RUN/packet"
```
