# Study 137 · Reading the Hertz example across a page turn

**Use the list on [43](../../../edition/pages/p043.md) as a gallery
of Bernays's own writing.** Searching the whole next photograph for
each axiom independently found five of the seven live occurrences.
Two searches chose lines already claimed by other axioms. Requiring
seven distinct locations found **all seven**, including two that
the row segmentation split. Checking the cuts then added no further
location gain.

For Alice, the [scholar's argument](../../../annotations/gaps2930/answers/scholar/e05/page044.argument.md#L5-L7)
gets the readings right. I would qualify what the argument forces.
Each of the two split premises admits **six** different readings
from the local proof alone. The earlier list resolves both.

## Three sources of evidence

1. **The argument.** Bernays gives seven axioms, a target, and a
   starting sentence on 43.15–21. To use an axiom such as `gi → k`,
   replace `k` on the left of the current sentence with `g,i`.
   Combine repeated letters into a set and leave the right side alone.
   The first line on [44](../../../photos/PB-Lect29-30/P3060488.JPG)
   is canceled. Four horizontal lines mark steps with 1, 1, 4 and 1
   replacements.
2. **The list.** In the experiment each axiom must be used once.
   The solver knows the starting sentence and goal from 43. It gets
   no letters from the intermediate conclusions on 44. This assumption is specific
   to the worked example.
3. **The ink.** For each axiom I supplied a source rectangle on
   [43](../../../photos/PB-Lect29-30/P3060487.JPG). Both archived readers
   [C](../../../annotations/gaps2930/answers/wave1/c04/page044.edits.tsv)
   and [F](../../../annotations/gaps2930/answers/wave1/f04/page044.edits.tsv)
   agree on the active expressions once whole-formula underlines are
   ignored. Their readings on 44 serve as the comparison key. I knew
   both pages before designing this test.

### Why the previous page matters

Hide one premise at a time. Retain every other step on 44, but take
away the axiom list. Require two distinct letters before the arrow
and a different letter after it. Treat the left side as an unordered set.

| Hidden row | Forced by the step | Possible extra letter | Listed on 43 |
|---|---|---|---|
| 44.13 | `i` must enter, `k` must go | a, b, c, d, f, g | `gi → k` |
| 44.16 | `h` must enter, `f` must go | a, b, c, d, g, i | `gh → f` |

In the first case the other replacements already supply a, b, c, d
and f. The g is already there. Adding any one of those six alongside i
gives exactly the same result. The photograph and the previous page
supply the g. The same issue arises for h at 44.16.

The [pinned boxes](../../../annotations/row_boxes.json) also help explain
the fragment readings. Of 2,407 ink pixels in the box for 44.12, **2,269**
also lie inside 44.13 (94%). For 44.15 and 44.16 it is **2,052 of 2,115**
(97%). These are areas of the original photograph seen twice. Count
them once as evidence. Overlap alone cannot decide where to join text.
The formula on 44.03 also shares 99% of its ink with the next box,
which contains an inference line and part of a descending letter.

## How many questions are needed?

[Plan](plan.md) · [Proof enumeration](proof137.py) · [Replay](score137.py)

Try all 5,040 assignments. With the four premises at the third step
applied simultaneously, **24 orders survive**. All agree on 44.02,
44.06 and 44.16 and on the antecedent sets at 44.05, 44.08 and 44.14.
Those sets match the readings at all three places. The order of
letters inside a set remains unknown. Only the arrangement of four
premises within the third step is open.

| Rule for the block of four | Legal orders | Distinct sets at 05 / 08 / 14 | Questions chosen by solver | Top down | Random mean |
|---|---:|---:|---|---:|---:|
| Simultaneous | 24 | 1 / 1 / 1 | 09, 10, 11 | 5 | 4.80 |
| Sequential in page order | 60 | 1 / 1 / 4 | 11, 09, 13 | 6 | 4.93 |

The solver asks where a reliable answer minimizes the mean number of
remaining orders under a uniform distribution. On the first line the
counts go 24 → 6 → 2 → 1. The last of the four can be inferred.
Top-down and random orders count every requested position, including
redundant ones. A reader who already skips resolved positions also needs
only three in the simultaneous case. These are simulated perfect
answers. Neither model establishes the historical order of the cuts.

## Matching on two different photographs

The first experiment supplied [rectangles on both pages](boxes.txt)
with a gap around each arrow. [Ink comparison](ink137.py) crops the two
sides to their ink extents and compares blurred, resized masks by cosine
similarity. Each entry counts correct axiom identities out of seven.

| What the reader sees | Independent | Use each once | Also require the simultaneous proof |
|---|---:|---:|---:|
| Width of left side only | 3 | 3 | 5 |
| Left side | 7 | 7 | 7 |
| Right side | 6 | 7 | 7 |
| Both sides | 7 | 7 | 7 |

I expected a gain from checking the proof with both sides visible. The
nearest example already worked every time. Permuting source labels in
all 5,040 ways while keeping the proof rules fixed gives 210 perfect
readings. The three forced positions explain why the other four matter.
With the sequential model the corresponding count is 100.

**Order alone is a strong control.** With no target ink scores, taking
the first legal assignment in source column order gives all seven
identities under simultaneous replacement and five under sequential
replacement. The four freely permutable axioms happen to stay in
source order. This also explains how the failed numerical search below
could get all seven ordered identities right while finding no locations.

### Follow-up without target rectangles

[Plan after seeing the crop scores](search-plan.md) · [Search](search137.py)

Match the seven whole source formulas, arrows included, at 24 scale
combinations across the entire next leaf. No target row boxes or
letters enter the search. A dynamic program maximizes total correlation
with centres separated vertically by at least 30 half-size pixels.
A hit requires a centre within 20 pixels vertically of the marked centre
and at least 0.5 horizontal intersection over union.

| Search | Located | Correct slots in vertical order |
|---|---:|---:|
| Independent peaks | 5/7 | 5/7 |
| Different locations, any order | 7/7 | 7/7 |
| Different locations, either proof model | 7/7 | 7/7 |

Independent search placed `kuvw → r` at 44.09 instead of 06 and
`gi → k` at 44.16 instead of 13. Requiring different locations moved
both to the correct lines. The largest vertical error then was 7.5
pixels. The smallest horizontal overlap ratio was 0.80.

A numerical error in the first implementation gave 1.0 correlation
on nearly blank windows and no correct locations. On one such patch
direct scoring gave −0.005. I replaced the normalized OpenCV call with
double-precision correlation, excluding windows with total squared
deviation at or below 10⁻⁷. The search grid and scoring rules stayed
fixed. Every winning window now passes a separate direct pixel check.

**Next test.** On a second list, include a genuinely omitted axiom,
a repeat and two formulas on one line. Allow a formula to remain
unmatched. Ask for an ink check when the best assignment changes
under those options. A distance rule would reject valid side-by-side
uses, and a forced match could invent an occurrence. This demonstration
covers one worked example and gives no general transcription rate.

## Reproduce

Use Python 3.12 with NumPy, SciPy and OpenCV in the study 133
environment. From this directory run

```sh
python -B score137.py
python -B search137.py
python -B test137.py
```

The first replay prints shared pixel counts and proof choices. The
second prints the locations, scores and errors for all searches.
No images, edition changes or benchmark changes are included.
