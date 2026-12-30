# Study 154 · What a valid proof can hide

**Use a failed inference to ask for a parallel passage. Check the
surviving premises before borrowing from it.** On page 33 this recovers
one known gap. On 34 two arguments have identical endpoints. Borrowing
from the wrong argument gives a valid proof in all four deletion tests.

## A real gap after “Beispiel”

The [working text](../../../transcription/de/p033.md) has a gap. In the
rows passed to the scholar loop, 33.02 reads `Beispiel: ⟨…⟩`. The
next visible lines in our input are

```text
 c d → v
             p q u v → w
─────────────────────────
 a b c d p q → w
```

Use the [Hertz rule](../32-avoidance/README.md). In the last premise,
replace `v` by `c d`. This leaves `c d p q u`. We must remove `u` and
introduce `a b`. Earlier simple sequents on pages 31–33 provide **no**
candidate ending in a free position. Looking ahead through 35 gives
three distinct possibilities, `pq → p`, `pq → q` and **`ab → u`**.
Only the last completes the proof. It occurs on **33.07**, five lines
after the gap. Blocking the same photograph removes this evidence.

This is a replay. The [photograph](../../../photos/PB-Lect29-30/P3060482.JPG)
shows writing to the right of the introductory outline, and the
[alignment note](../../../annotations/align/p033.txt) and study 32
already identify it. The search used the single sequents in the edition
rows, excluding alignment notes. Other premises absent from that index
could work too. For instance `abp → u` would give the same set.

## How often would looking ahead help?

In a follow-up I removed each upper row in turn from the **other 13**
figures, keeping the complete readings of all remaining lines. Identify
a supplier by its last letter occurring on the left of the last premise.
Apply all these replacements simultaneously, leaving other letters alone
and merging duplicates. Require at least one replacement.

* **19/30** linked deletions broke the proof. All 19 were nontrivial.
* The other **11/30** were precisely the trivial premises, whose final
  letter occurs on their own left. On 33.13 dropping `pq → p` leaves
  `p` in place, and `pq → q` already supplies both `p` and `q`. This
  perfect split is specific to these examples. A trivial premise can
  still supply a letter no other premise provides.
* Removing each of four unrelated neighbors left the proof intact.
  All 13 intact controls pass. No search is triggered in these cases.

Search outside the **entire target figure** for one replacement. Require
its ending to occupy a free position and the repaired proof to work.
Count distinct letter strings in written order, ignoring spaces and TeX.
The next table covers all 19 failures, including those with no available
copy. The original can occur alone or among several candidates.

| Source in 31–35 | Original among candidates | Only original | Only a wrong line | Several | None |
|---|---:|---:|---:|---:|---:|
| Earlier rows | 11 | 7 | 0 | 5 | 7 |
| Earlier and later rows | **16** | 5 | 0 | 11 | 3 |
| Other photographs only | 13 | 7 | 0 | 8 | 4 |
| Both directions, check ending alone | 16 | 0 | 0 | 18 | 1 |

Reading ahead expands the shortlist. It can also turn a unique answer
into a choice. Keep the source and ask the reader to compare the ink.

### A dangerous parallel on 34

I also tried borrowing only from disjoint figures with exactly the
same last premise and result. [34.05 and 34.21](../../../edition/pages/p034.md)
both take `rs → w` to `abcd → w`. But the first uses `ab → r` and
`bcd → s`, the second `abcd → s` and `abcd → r`. Erase any one of
those four lines. The corresponding line from the other proof is
**uniquely proposed, logically valid and wrong** against the archive.
The alignment suggests an extra corrected `d` on 34.01. Both archived
readers omit it. Either way the sets in the conclusion agree.

Across the 19 failures this restriction alone gave six unique correct,
four unique wrong and nine empty answers. Requiring the other figure
to contain every surviving linked premise removed all four wrong
answers. All six successes come from one repeated three-line list on
[32](../../../edition/pages/p032.md) and [35](../../../edition/pages/p035.md)
tested in both directions. These two restrictions are exploratory.
The overlapping figures at 33.06 and 33.13 are excluded from this
stricter comparison.

## Can the ink locate the links?

This was the [registered test](plan.md), before the deletion experiments.
[153](../153-contrast/README.md) asked how to associate neighboring
formulas. Here the target is literal recurrence of a single conclusion
letter in the last premise above the bar. A recurrence alone does not
prove dependence. The layout detector admits contiguous earlier rows,
even the result of another inference. Each of 35 upper rows has a hidden
final letter. Of these, 31 match one position and four match none.
A figure is exact only if every match and rejection is correct.

| Rule at marked centers | Correct links /31 | Wrong slot | False link /4 | Missed link | No link proposed /35 | Exact /14 |
|---|---:|---:|---:|---:|---:|---:|
| First slot | 13 | 18 | 4 | 0 | 0 | 2 |
| Best ink match independently | 29 | 2 | 4 | 0 | 0 | 10 |
| Distinct slots, maximum number, then ink | **30** | 0 | 1 | 1 | 4 | **13** |
| Result width and summed ink | 29 | 0 | 1 | 2 | 5 | 12 |
| Full rule and row order | 20 | 10 | 0 | 1 | 5 | 9 |
| Full rule and summed ink | 29 | 0 | 1 | 2 | 5 | 12 |
| Full rule and mean ink | 25 | 0 | 0 | 6 | 10 | 9 |
| Link unanimous across legal assignments | 2 | 0 | 0 | 29 | 33 | 2 |

No link proposed includes correct rejections and missed links. The full
rule receives the suppliers' left sides, the last premise and the result.
It enumerates partial one-to-one assignments, comparing the resulting
set and final letter to the result. Width uses only the set size against
the result length. The archived matches occur together in exactly one
assignment in each of 13 figures. **33.06 has no solution.** In the
remaining figures only two links and zero skips are unanimous. On 33.13
there are 226 solutions. Permuting which supplier takes which selected
slot preserves the union.

| Reference layer | Links + unrelated | Exact independent | Exact distinct | Exact full rule with summed ink |
|---|---:|---:|---:|---:|
| Expert T, 31–32 | 10 + 0 | 4/5 | 5/5 | 5/5 |
| Machine M, 33–35 | 21 + 4 | 6/9 | 8/9 | 7/9 |

On 34.17 the previous result's `r` matched `c` at .7495, just ahead of
the actual `c` at .7462. All four upper rows begin with `abcd`, so the
rule cannot resolve the mistake. Keeping only the latest rows up to the
number of available slots before matching got 14/14 **after inspection**.
Here all four distractors are surplus rows at the start. Test interleaved
distractors next.

Moving the supplier centers −8 and +8 camera pixels gave 14 and 12
exact figures for distinct slots, 13 and 11 for the full summed rule,
14 and 13 for the latest rows. Width tied the full summed rule in counts
throughout. At +8 on 31.29 they made different wrong assignments.
These are hand-marked locations on **three development photographs**.
This measures linkage given locations and layout. It cannot estimate
transcription accuracy on unseen manuscript pages.

**For Alice.** Keep two separate reasons to reopen a line. A broken
inference calls for a scan of nearby mixed prose and formulas plus a
search in both directions. A valid inference can still have unexplained
ink above the bar. Check that ink even if the answer seems certain.
Use 34.05 versus 34.21 as a negative control for the next reader,
alongside the genuine repeat on 32 and 35. No change to readings or marks.

## Reproduce

Worker [H113](../../../notes/NOTEBOOK.md) through `f99f1a49`.
[Layout](masked.tsv) frozen in `fedacac7` and [locations](points.tsv)
in `0cbf0632`. Use [132's environment](../132-proof-bars/README.md#reproduce)
and original photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B layout154.py | cmp - masked.tsv
python -B links154.py
python -B look154.py
python -B test154.py
```

The [link output](links154.py) lists slot numbers starting at one,
with `-` for silence. [Retrieval](look154.py) prints the letters of
each sequent together, last letter after the arrow. [Tests](test154.py)
check the inventory, donor exclusions, simultaneous substitution,
photograph results, and both archived readings of the 45 machine
sequents, including potential donors.
