# Can an example suggest an unseen spelling?

After the [*Vertauschung* and *vertauscht* case](../26-connectives/README.md), I tried to get new words from the shapes of known relatives. **Yes for a menu with a marked position, rarely enough to justify an edit.** A German spelling prior does most of the work. [Taking the word cuts away](../29-uncut/README.md) changes the result substantially.

## Find a donor, then decide what to borrow

[Plan](plan.md) · [generator](families.py) · [scoring](evaluate.py) · [tables](results.json).

The task gives the gallery and the query their word cuts. On 4,669 development words, withholding each of five page folds in turn, **865** have no exact exemplar in the other four. We can make 268 of these by a simple exchange of endings on a gallery spelling. The nearest visual match is a usable relative 116 times. One of the first five is usable 159 times. In a separate diagnostic hiding all exact matches, 1,450 of the full 4,669 have a relative, 615 have one first and 900 have one among five. These counts give no credit for a plausible relative unless one of the proposed changes supplies the exact spelling.

Given a candidate change such as adding n, estimate its effect on shape from distinct training stems with both forms present. Move the donor's unit vector half that average distance, then renormalize it. Compare with borrowing the donor unchanged and moving in the opposite direction. Take maximum cosine over possible donors plus a small bonus for common changes. Only spellings absent from the entire training gallery are allowed here.

| Score for new proposals on the 865 | First | First five | First twenty |
|---|---:|---:|---:|
| Unchanged + count | 26 | 93 | 141 |
| Half change + count | 27 | 96 | 144 |
| Reverse + count | 16 | 86 | 133 |
| Unchanged + spelling prior | 55 | 119 | 158 |
| Half change + spelling prior | **59** | **129** | **160** |

The initial comparison with unchanged shape wins eight and loses five at five. An unconditional exchange of the fifth familiar word for the best unseen one **loses 48 and gains 27**. The first experiment got past a reach threshold. It gave us little reason to estimate suffix vectors.

## Which new words merit a slot?

[Follow-up plan after the first result](slot-plan.md) · [scorer](slots.py) · [all choices](slots.json).

The spelling prior divides successful exchanges by opportunities, borrowing strength from all stems and conditioning on their last one and two letters. The prior can distinguish appending n to *Frage* from appending n to *Behauptung*. It sees no dictionary, sentence or labels from the query fold. With the new penalty we can merge both lists by score or protect four familiar answers, giving the best new one a place only when it beats the fifth familiar score.

| Five slots on 4,669 | Correct | Gained | Displaced | Net by fold |
|---|---:|---:|---:|---|
| Familiar | 3,199 | – | – | – |
| Always swap fifth, half change | 3,210 | 59 | 48 | +2 +4 +4 −5 +6 |
| Protect four, half change | 3,231 | 44 | 12 | +9 +5 +8 +5 +5 |
| Protect four, unchanged | 3,230 | 43 | 12 | +7 +5 +7 +5 +7 |
| Merge, half change | 3,246 | 63 | 16 | +14 +8 +11 +4 +10 |
| Merge, unchanged | **3,248** | **65** | **16** | +13 +8 +12 +4 +12 |

The protected rule offers a new spelling 1,650 times, improving 30 pages and hurting four in the half-change version. The cheapest competitive method at five slots is to keep the donor shape. Neither variant solves placement. Some of the proposed German is dreadful.

## Where earlier readers needed help

In the [archive](../13-choices/README.md), I required the entire normalized reference row to agree in order with the word index. This retains 2,784 of 2,852 positions, including 235 of 247 words absent from all five saved answers on their row. Of those 235, 100 are also absent from the training gallery and 37 have an eligible relative. With the new prior and half change, the correct novel spelling occurs first 4 times and in five 21 times. At a fixed **total** of five slots per location the familiar search supplies 61 of 235, protecting four supplies 64 and merging supplies 66. The three gains from protecting four are *weitere* (3.16), *Bemerkungen* (28.01) and *zählige* (84.07). Even a perfect selector would have little new material in this hard subset.

This is retrospective. The archive had already been studied. The CTC cuts were forced with text and both gallery membership and editorial alignment come from existing work. No test pages, 1927 or 1934 were used for this search. See also the [independent review of the worker's X1 result](../22-selftraining/x1.md).

## Reproduce

Run here with the [kit 17 arrays and environment](../17-boundaries/README.md#reproduce). The first two builds need doing only once. Keep the features private.

```bash
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B ../17-boundaries/complete.py "$O/search.npz" "$O/extra.npz" --jobs 3
python -B -m unittest -v
python -B evaluate.py "$O/search.npz" "$O/extra.npz" | diff -u results.json -
python -B slots.py "$O/search.npz" "$O/extra.npz" | diff -u slots.json -
```

The `absent` and `all_donors` arrays are total, reachable, relative first and relative among five. The `familiar` arrays give exact hits among one, four and five. New-form arrays give one, five and twenty. Changed locations in the second file give page, zero-based line and word index, then 1 for a gain or 0 for a loss under the protected rule.
