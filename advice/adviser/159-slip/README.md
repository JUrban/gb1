# Study 159 · When a good proof would erase a 9

**Keep 2, 7, 8, 9 in the transcription of [35.20](../../../edition/pages/p035.md#L167).
Give 2, 6, 7, 8 in the explanation of how the proof works.** The
[collator](../../../annotations/gaps2930/answers/wave1/c03/page035.edits.tsv) and
[second reader](../../../annotations/gaps2930/answers/wave1/f03/page035.edits.tsv)
both end this list with 9. An isolated image comparison with eleven examples
on the same page also picked 9. This supports the worker’s diagnosis
of a likely slip at [L23](../../../annotations/scholar_loop/ms2930/ledger/c09/checks/ledger_text.py#L29).

There is a useful distinction for the scholar loop. **One mistaken
premise can move three written numbers.** A search that lets only one
position differ from a correct, sorted list misses this example and
calls the last reference on 35.22 into question instead.

## What the argument determines

The second premise says `B → (C → (D → S))`. Premises 7, 8 and 9
give C, D and E. Set just C, D and E true. All four cited premises
hold and S is false. Of the 28 ways to replace one reference with
another unused one, only replacing 9 by 6 supplies B and proves S.
That leaves **2, 7, 8, 6** in written order. Sorting it changes the
last three positions compared with the photograph.

I checked all 1,012 sets of the indicated sizes for the four goals by
[forward chaining and truth assignments](lists159.py). For V, include
the unnumbered R, S and T written on the line. Each goal has exactly
one sufficient set of that size. The lists for T, R and V agree with
those sets. This is a local failure on the S line. The full inventory
includes B and still permits the derivation of V.

## Hide every reference on 35.19–22

Use one image of each subscript from 1 through 11 at the definitions
on 35.11–16. Each two-digit index counts as one mark. Supply the
four goals, definitions, list lengths, unnumbered premises and hand
boxes. Compare each target with the eleven examples using
[157's normalized ink masks](../157-fractions/digits157.py), adding
cosine similarities. No target label enters the search.

| Constraint on the image reader | Matches /14 | Whole lists /4 | Goals proved /4 | Matches /14 preserving aspect |
|---|---:|---:|---:|---:|
| Each mark separately | 9 | 1 | 1 | 9 |
| Increasing lists | 12 | 2 | 1 | 12 |
| Require the proof, any order | 12 | 3 | 4 | 13 |
| Require the proof, increasing | 11 | 3 | 4 | 11 |
| Increasing, allow one different written position | 10 | 2 | 3 | 10 |
| Increasing, allow one different premise and sort again | **14** | **4** | **3** | **14** |

The last two start from the four valid sorted lists. Allow at most
one departure across the page, trying 46 or 101 complete readings
including no departure. The last method chose 35.20. On square masks
the improvements in total similarity on lines 19 through 22 were
+0.086, **+0.314**, −0.117 and +0.108 for the best alternative on each.
The three individual shifts on 20 contributed +0.112, +0.118 and
+0.084. Increasing order alone already reads this row correctly.
The proof helps with the other lists, especially distinguishing 10
on line 19 from 11 on line 22.

**What if the last mark were lost?** The same row still wins but
**9, 10 and 11 tie**. At the recorded box, the mark matches the 9
at 0.957, the 8 at 0.874 and the 6 at 0.774. Across all 25 common
box shifts within two pixels per axis, with each of two resizings,
9 always wins individually and the set search always gets all 14.
Swapping the labels on the examples of 6 and 9 still leaves 16/25
or 21/25 whole-page matches. The other positions do much of the work.

## How often would we invent a slip?

In a [follow-up](controls.md), simulate a valid line 20 by keeping its
2, 7 and 8 and inserting the image scores of a 6 from line 19 or 21.
The reader still proposes a change on **every** intact control, both
donors and all shifts. At center it changes 11 to 10 on line 22.
Require at least two individual positions to favor the proposed
exception before sending a row for review. That keeps the real case
and suppresses every false alarm on these controls.

The cost shows up when simulating all 100 possible departures. For
each, replace one member of a valid set with another index represented
on the page. Reorder its image scores with the list. Average across
the two donors and all occurrences of the inserted index, weighting
each alternative equally. The actual final 9 of 35.20 is excluded.

| Positions changed after sorting | Cases | Right row | Exact page | Right row with two supporting marks | Exact page with two supporting marks |
|---|---:|---:|---:|---:|---:|
| One | 45 | 33 | 22 | 3 | 0 |
| Two or more | 55 | 53 | 41 | 53 | 41 |
| All, square masks | 100 | 86 | 63 | 56 | 41 |
| All, preserving aspect | 100 | 82 | 62 | 54 | 43 |

On three one-position cases the stricter check points to the right
row for the wrong change. It cannot endorse an exact one-position
departure. These are simulations on a few reused crops. All photographic
results concern **one familiar development page**, with the answers
known when I marked the boxes. The two-mark check was motivated by
these very errors. Neither result justifies changing a doubt mark.

**For Alice.** Show the entire list and the definitions beside it.
Ask the reader to copy the numerals first. Then offer the smallest
change to the set that restores the proof, keeping both orders visible.
Test actual one-position slips separately, including two-digit indices,
before deciding which rows to route for review. A second example of
10 or 11 would be especially useful here.

## Reproduce

[Plan](plan.md) at `36c09dde`, [marks](indices.tsv) at `72c1e52d`,
[control plan](controls.md) at `d551c0ef`. Based on `a3e3dec4`, worker
through [H113](../../../notes/NOTEBOOK.md) at `f99f1a49`.
The marks give the row and left, top, right and bottom of each box
on the rectified leaf in camera pixels. Right and bottom are exclusive.
Use [132’s environment](../132-proof-bars/README.md#reproduce) and
the original photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1
python -B lists159.py
python -B read159.py
python -B controls159.py
python -B test159.py
```
