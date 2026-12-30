# Study 155 · Read the premise with Bernays’s own letters below it

**The proof can check out with six transcription errors in 30 lines.**
On pages 31–35, give the reader the last premise and the result under
the bar. Hide the readings of *all* contributing lines above them.
With a separate assignment of the final letters, 13 of 13 inferences
pass the set check, but only nine reproduce every line in order.
A better visual matcher raises that to ten. All 13 still pass.

The useful part of the argument here is that it tells the reader
**where to look for handwriting examples**. A minor premise can only
introduce letters present on the left under the bar. Its final letter
must occur on the left of the last premise. For instance, on
[33.16](../../../edition/pages/p033.md) the row has two shapes before
the arrow. The result `abc → r` supplies examples of a, b and c.
The last premise `rs → r` supplies the possible endings. The reader
chooses **`bc → s`**, even though [154](../154-links/README.md)
found no complete copy to borrow.

## One missing row at a time

[Plan](plan.md) at `fc217404` and [rectangles](left.tsv) at `aa6c5323`.
I knew the answers and marked a single box for each group on the left,
including blots and cancellations. The reader counts connected pieces
and aligns them to the known conclusion. It receives the other premises
and the positions of the final letters and their possible counterparts
from study 154. The key is the exact sequence of letters on both sides.
The expert layer supplies 10 targets, the machine layer 20.

| Method | Broken when hidden /19 | Still works /11 | All /30 |
|---|---:|---:|---:|
| Shortest legal answer, alphabetical tie break | 5 | 0 | 5 |
| Count pieces, then alphabetical among legal answers | 13 | 9 | 22 |
| Count and compare shapes, no final set check | **16** | **11** | **27** |
| Also require the inference to work | 16 | 11 | 27 |
| Reverse the names on the conclusion’s letter images | 9 | 9 | 18 |
| Supply the true count and check the proof | 17 | 11 | 28 |

All these rows assume a nonempty subsequence of the result's left side
and an ending still free on the last premise. All 30 targets satisfy
that stronger order assumption, known in advance. In follow-ups,
permitting arbitrary permutations of each legal left set still gave
27/30. Taking the closest letter independently, allowing repeats and
keeping the free-ending restriction, also got 27.

* The full rule got **8/10 expert and 19/20 machine**. It matched 5/5
  unique, 8/11 ambiguous and 3/3 absent answers from the previous
  bidirectional search. The real gap at 33.02 is separate. All local
  methods recovered `ab → u` there, even shortest legal answer alone.
* Moving all left boxes eight camera pixels left or right gave 27 or
  26. The extra miss at 35.06 includes the start of the arrow.
* For 23 questions, other photographs contained every required result
  letter. Averaging their templates gave 21/23, tying the current
  result's examples. The last premise stayed local in both. The
  evidence supports using a small relevant alphabet. Any special
  advantage of the closest example remains open.

## All minor premises hidden together

This follow-up keeps the locations of contributing lines. It reads
their left sides by independent shape matches, allowing repeats. No
sibling reading limits the endings. Distinct assignment maximizes total
similarity using each position on the last premise at most once.

| Final letters | Exact lines /30 | Exact figures in order /13 |
|---|---:|---:|
| Centered masks, independently | 20 | 5 |
| Centered masks, distinct | 24 | 9 |
| [154’s symmetric matcher](../153-contrast/terms153.py), independently | 26 | 9 |
| Same, distinct | **27** | **10** |

The last two rows reuse known successes on these same images. The
centered distinct version got ten figures if row order was ignored.
On 33.21–22 it assigned `abc → b` then `abc → a` in reverse order.
Even when the left sides differ, exchanging assigned endings preserves
the union in the [Hertz calculation](../32-avoidance/README.md).
For example on 31.25–26, the centered matcher swapped s and t and
misread the cancellations. The union still worked. This check ignores
order and repetitions within sets. It tests one particular property
of a transcription.

## What to recheck

All three remaining misses with the stronger matcher have extra ink.
They are also exactly the three misses with one row hidden.

| Site | Extra material | Archived reading |
|---|---|---|
| [31.25](../../../annotations/align/p031.txt) | Struck signs before b and after d | `bcd → s` |
| [32.11](../../../photos/PB-Lect29-30/P3060482.JPG) | Foot of the f from 32.10. Of 73 pixels in the small top fragment, 46 occur in both hand boxes. | `bcd → s` |
| [34.01](../../../edition/pages/p034.md) | Blotted sign after b. The alignment retains a corrected d. Both archived readers omit it. | `ab → r` |

Dropping everything touching the top or bottom of a target box fixed
32.11 but spoiled three correct readings, leaving 25/30 in the
one-row test. Marking **which specific pieces to ignore** after seeing
the answers gave 30/30. That is a simulation of perfect help.
The apparent d on 34.01 deserves a separate editorial judgment.

### A question for the scholar loop

Take the proposed readings, remove each line in turn, and ask whether
the proof would break. If it would, search outside the entire figure
for one line that repairs it, using the other readings as they stand.
**Request a look at the ink when the search finds alternatives but
never finds the proposed line.** The search here has named external
rows on 31–35, in both directions.

| Proposed input | Errors | Flagged errors | Flagged correct lines |
|---|---:|---:|---:|
| All minor premises hidden, centered distinct | 6 | 2 | 0 |
| All hidden, symmetric distinct | 3 | 3 | 0 |
| Intact archival controls | 0 | 0 | 0 |

Simply flagging every line with no outside copy would flag 14 on
the symmetric run, including 11 correct ones. In the one-row test,
searching earlier rows alone caught two errors with one false alarm.
Searching both ways caught all three without a false alarm. Skipping
the requirement that removing the line breaks the proof added three
false alarms among the 11 redundant lines.

**For Alice.** Try asking which marks belong to the live row before
asking for a fresh formula. Keep 32.10 and 32.11 together in the
image, with the competing ownership of the f visible. On new figures
test the disagreement flag against an equal number of questions
about clipped or overwritten shapes. Include failures in pairs.
On 31 a second wrong ending hid the first from the flag.

These are exploratory checks on three familiar development photographs,
with manually supplied regions, active rows and two named formulas per
figure. The search assumes a correctly read external index. No estimate
of whole-page reading accuracy follows. No edition or benchmark changes.

## Reproduce

[Worker H113](../../../notes/NOTEBOOK.md) through `f99f1a49`. Use
[132’s environment](../132-proof-bars/README.md#reproduce) and original
photos. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B read155.py
python -B diagnose155.py
python -B joint155.py
python -B test155.py
```

The scripts print strings with the final letter after the implicit
arrow. In `read155.py` the `other` count has comparable coverage only
on the `cross` subset. [Tests](test155.py) include the overlap check
and exclusion of the entire current photograph from external templates.
