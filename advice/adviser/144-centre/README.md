# Study 144 · Look closely once the letter is located

On the same Bernays scans and with the same 16 questions as
[143](../143-recurring/README.md), hiding the outer columns of each
example raised agreement from **110 to 126 of 215** other letters.
With an approximate position, that same trick could hide the letter
itself. In proof diagrams, pointing at its horizontal centre by eye
raised the narrow reader from **103 to 150 of 157** when all the other
photographs were labeled.

These are two separate development tests with supplied locations.
The second uses considerably more examples. Neither score tells us
how many words or arguments the scholar loop reads correctly.

[Initial plan](plan.md) · [Position check proposed after the reversal](placement.md)
· [Horizontal measurements](clicks.txt) · Worker reviewed through
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49), H113.

## What to ask and what to compare

Start with no examples. Visit 16 photographs in page order. On each,
request the letter whose shape would improve the match to the most
other ink, summing positive similarity gains and ignoring the match to
itself. Simulate the reply with the archived letter. Save that crop
and name, read the photograph, then reread everything with all 16
examples. Closest example wins, earlier request on ties.

Compare 246 case-sensitive formula letters on 57 rows of 20 pages of
1929/30. The two locators agreed on 207 positions and 39 were marked by
hand. [143](../143-recurring/letters143.py) excludes the entire camera
image of each reserved page. The reader sees blurred 45 × 31 ink
patches at half scale. Narrow keeps the middle 21 columns, sides keeps
the other 24. Renormalize after masking. Use the same cosine search
over 231 translations. Selection sees images and grouping only.

**Fixed questions from 143.** On its original 215 recipients, full
went from 93 correct at the current photograph to 110 after looking
back (24 fixes, 7 harms). Narrow went from 104 to 126 (30 fixes,
8 harms). Sides alone went from 72 to 75 (19 fixes, 16 harms).

**Allow the questions to change.** Drop all 43 sites requested by any
of four rules. Each cell below uses the same 203 remaining letters.
Coverage counts those whose name occurs among the replies. Each score
is current → after looking back.

| Choose examples using | Count gains on | Coverage | Read full | Read narrow | Read sides |
|---|---|---:|---:|---:|---:|
| Full | All other sites | 166 | 86 → 102 | 96 → 119 | 66 → 70 |
| Full | Other rows | 164 | 90 → 107 | 92 → 111 | 67 → 75 |
| Narrow | All other sites | 171 | 90 → 106 | **109 → 131** | 61 → 54 |
| Narrow | Other rows | 159 | 92 → 111 | 106 → 124 | 65 → 65 |

Switching both steps to narrow on all rows fixed 39 and spoiled
10 relative to full after looking back. Changing the readout alone
accounted for 17 of the net 29. The other-row rule fell back to all
rows on two photographs for each width. On page 66, both full rules
requested **b** at (1006, 1404). Both narrow rules found the recurring
**x** at (444, 1285). Coordinates here are full rectified pixels.

Two extra checks after scoring. Omit each photo in turn, pick the
remaining 15 examples afresh and recompute the common recipients.
The final narrow advantage using all rows ranged from 15 to 39
letters, including 25 without page 66. Substituting the five changed
names from the [143 alternative readings](../143-recurring/stream143.py)
in both replies and scoring gave 104 vs 135 on 203. The deletion
runs overlap and the reference can itself contain errors.

## Is neighboring punctuation a distraction?

Give the reader **all** labeled positions from every other photograph.
Full scored 151/246, narrow 177 (42 fixes, 16 harms), sides 101.
Narrow won on 12 photos, tied on three and lost on one.

Using the [typed blanks](../104-contrast/point104.py) only at scoring
time, record whether an opening parenthesis precedes the letter and a
closing one follows. For each target compare the best correct example
with a different pattern against the best wrong one with a matching
pattern. Both existed for 210 targets. No ties occurred.

| View | Correct example wins /210 | Errors matching both flank flags /246 | Of those, parentheses on both sides |
|---|---:|---:|---:|
| Full | 87 | 58 | 13 |
| Narrow | **148** | 34 | 3 |
| Sides | 50 | 104 | 18 |

The middle column counts errors in unrestricted nearest-example
reading, including matches where both flags are absent. Of 49 targets
enclosed in parentheses, total errors were 21, 15 and 23 respectively.
This implicates neighboring ink. The mask also hides parts of letters,
and the typed flags cannot establish which strokes were visible.

## What changed on pages 47–51?

Start over with 114 term letters from [132](../132-proof-bars/centres.txt)
and 43 from the first 22 list entries of [134](../134-cases/centres.txt),
excluding the clipped right M at 47.13d. Score just A, B, M, P and S,
ignoring complement bars. Group by three photographs. One also supplied
different sites on page 51 in the first test. No proof constraints.
The [starting positions](../140-endpoints/ends140.py) assume fixed
horizontal offsets from the connective.

After the narrow view lost on all three photographs, I estimated each
letter body's horizontal midpoint on the rectified scans, ignoring bars.
I knew the labels and aggregate scores. I recorded these estimates
[before rescoring](https://github.com/JUrban/gb1/commit/0e72e89a).
Each line gives a formula ID and x in full pixels in left-to-right
order. Divide by two rounding down. Keep y fixed. As an automatic
comparison, move once to the nearest column to the mean x of binary
ink in the original patch. Re-extract both examples and targets.

| Position | Mean distance to marks in half-scale pixels | Within 10 | Full /157 | Narrow /157 | Full /147 | Narrow /147 |
|---|---:|---:|---:|---:|---:|---:|
| Fixed offsets | 7.03 | 122 | 129 | 103 | 79 | 69 |
| Automatic | 4.54 | 142 | 138 | 121 | 82 | 70 |
| Marked by eye | 0 | 157 | 148 | 150 | 85 | 92 |

The 157 columns use all other photos labeled. The 147 columns use
only **three** simulated answers, always the original full all-row
requests, after looking back. They exclude all ten distinct requests
from the four rules at the initial positions. Even with pointing,
three answers cover just 99 of the 147 letters.

* On the 122 sites originally within ten pixels, full scored
  110 → 110 → 116 and narrow 90 → 99 → 117 across the table.
  On the other 35, full scored 19 → 28 → 32 and narrow 13 → 22 → 33.
  Repositioning by eye fixed 50 narrow errors and introduced three.
  The narrow lead of two at marked positions came from one photo
  (+4, with −1 on each of the others).
* For the converse check on the 246 located letters, move every x
  ten half-scale pixels, alternating left and right in inventory order.
  Full fell from 151 to 120, narrow from 177 to 119. Reverse every
  direction and they scored 115 and 120. Automatic adjustment at
  the original positions gave 151 and 168. Moving every crop to
  its ink average can undo good positioning.

### Can archived readers supply the three replies?

At the original positions, [139](../139-one-example/example139.py)
can recover an answer only at a unique row and operator with a unique
parsed response. Its lookup covers the binary proofs. All first
questions here landed in the lists. Missing replies still cost a
question. Both archives gave the same available answers on the requested
sites. These were previously recorded formula readings, never fresh
answers to the new questions.

| Choose using | Count gains on | Requested sites, L or R | Full /147 | Narrow /147 | Sides /147 | Replies available | With available replies /147 |
|---|---|---|---:|---:|---:|---:|---:|
| Full | All | 47.16a R, 49.16a L, 51.11b L | 79 | 69 | 57 | 2/3 | 45 |
| Full | Other rows | 47.12 R, 49.15 L, 51.02a L | 74 | 66 | 56 | 2/3 | 69 |
| Narrow | All | 47.16d R, 49.13a L, 51.11b L | 75 | 59 | 58 | 2/3 | 30 |
| Narrow | Other rows | 47.12 R, 49.14a R, 50.11 L | 67 | 65 | 51 | 1/3 | 28 |

The first three score columns use simulated replies. The last reads
at the selection width. All scores are after looking back. The
difference between 79 and 45 in the first row is the cost of losing
the M example.

## Next test for Alice

When a proof fails and the scholar requests a letter, let the reader
**point as well as name it**. Keep the same questions and separately
move only the examples, only the targets, then both. Only the first
option can get by with three human points here. On new development
diagrams, compare those three points with automatic adjustment at
the examples and no adjustment, keeping a wide view of uncertain
targets. Count wrong names propagated to other rows and charge for
passes. Keep the original formula as an option even if it makes the
argument invalid.

## Reproduce

Use the [132 environment](../132-proof-bars/README.md#reproduce) and
run from this directory. No image derivatives are needed in Git.

```sh
export OPENBLAS_NUM_THREADS=1
python -B score144.py
python -B place144.py
python -B check144.py
python -B test144.py
```

[Scoring](score144.py) · [Masks and requests](centre144.py) ·
[Placement](place144.py) · [Sensitivity](check144.py) · [Tests](test144.py)
