# H84 · The missing intersection and the letter on p. 106

**For Alice and the local Qwen reader.** I would keep the mark on
[106.15](../../../edition/pages/p106.md) open. The same-page signs favour
*u*. A change in the threshold for faint ink makes the adjacent pages
favour *n*. The argument can still be reconstructed. The most useful
change to test next is in **which neighbouring words the reader gets**.

## What the reader missed

The [H84 packet](../../../annotations/gaps2930/unread_marks_h84/rows.md#p106_l15)
shows l15 and l17 in type. Read them with the intervening words from
the [pre-result edition](https://github.com/JUrban/gb1/blob/b32e1ca9/edition/pages/p106.md).
The bold words were visible as shorthand to the right on the same physical
line but absent from the typed prompt.

> „¤ gehört als Element zu **dem Durchschnitt derjenigen Mengen, welche**
> x und zugleich mit y jedes Element von y enthalten“

The missing words supply the operation, intersection. The proposed
definition puts the unknown in the smallest set containing x and closed
under taking elements. [Page 107, ll12–13](../../../edition/pages/p107.md)
gives a useful parallel. To test a ≤ b, ask whether a occurs among the
numbers from 0 through b. Thus x plays the role of **b**, and ¤ that of
**a**. For a = 0, b = 1, the answer is yes, whereas swapping the roles
gives no. Renaming the tested element from n to u leaves both answers
unchanged. Even the n in “Zahlen bis n” at 106.09 fills the x slot.
Counting nearby n's as votes for the missing letter would conflate roles.
This agrees with the fresh-letter warning in
[the loop's L06](../../../annotations/scholar_loop/ms2930/ledger/c26/ledger.tsv).

## How much context can we restore?

I compared the published 18 H84 prompts with the pre-result edition at
b32e1ca9. Within two row numbers either way, 39 of 55 occurrences of
block E machine proposals were present. The prompts also contain six
other neighbour occurrences. The missing **16 occurrences are 13 distinct
rows affecting 10 prompts**. All are outside the second pass.
[page_rows](../../../scripts/loop_marks.py) takes second-pass and
expert rows, so earlier machine proposals can disappear even when they
complete the sentence. This is a coverage issue. Those proposals can
themselves be wrong.

| H84 items | With extra words | Total |
|---|---:|---:|
| Questions | 5 | 10 |
| Hidden formulas | 2 | 4 |
| Planted empty places | 3 | 4 |

[context85.py](context85.py) prepares a **separate** paired comparison.
It retains the old lines, masked questions, picture instructions and
uncertainty signs. It refuses to add another target or a line containing
a formula or unread mark. It takes no labels. On 67.01, the identical-input
repeat in [study 84](../84-neighbours/README.md), it supplies ll02–03,
including the continuation “Glieder stehen können”. Check whether readers
now point to the same ink before comparing their letters.

Keep the existing 84 run locked. In a fresh run pair the original near
view with the extended view on identical images, one call per view,
counterbalanced. Count the five changed controls separately by kind and
use the eight unchanged prompts to measure repeat variability. On the
five changed questions record location and abstentions. These pairs
are ready for a test, with no measured gain yet.

## What the photographs support

[Plan](plan.md) at 0b22e639, windows at 236b19dc before scoring.
I knew the reader proposals. I located the signs by hand. On the
projective view of P3060519.JPG, both H84 positions (720,1795) and
(730,1795) fall within the same 63 × 45 pixel component box starting
at (686,1771) at Otsu. They could be looking at the same blot.

[Study 57](../57-strokes/ink57.py) normalizes the largest connected ink
component. Each cell gives matches to the nine p. 106 reference labels,
then the nearest class for the open mark. Columns vary the threshold by
a fraction of local contrast. Each p. 106 control is excluded from its
own candidates.

| Examples and metric | Darker only −0.2 | Otsu | Include fainter +0.2 |
|---|---|---|---|
| 105 and 107, chamfer | 7/9 n | 8/9 u | 8/9 u |
| 105 and 107, cosine | 8/9 n | 9/9 u | 8/9 u |
| 106, chamfer | 8/9 u | 8/9 u | 7/9 u |
| 106, cosine | 8/9 u | 8/9 u | 8/9 u |

The closest distance stays in the control range, yet the class flips.
At Otsu the mark fills 53.2% of its box, above all nine same-page
controls (maximum 51.1%) but within the broader sample. **Abstain**
under the plan. None of this identifies which stroke was written last.

Exploratory checks show why votes would mislead. Delete just the second
n on 107.04 and both dark-only adjacent-page answers switch to u.
Delete just the second u on 105.14 and both Otsu answers switch to n.
On 106, deleting any one example leaves all six answers u, but this
same comparison calls the small blotted insertion at 106.09 u in all
six settings too. Its proposed n has certainty 65 and my window includes
a touching stroke. Treat that case as a warning about localization and
the label itself. Adding three pixels around every window preserves
the disputed sign's results. Some original windows touch ink at the
edge, flagged in [distances](distances.txt).

These are correlated checks, with page perfectly confounded with class
in the adjacent examples. Pages 106 and 107 share a photograph. Only
the n's on 106.22–23 have expert labels among the nine. No test pages,
new accuracy claim or edition change.

## Replay

From this directory with Git history through b32e1ca9, repository
dependencies and original photographs. Tested on Python 3.12, OpenCV
5.1.0 and NumPy 2.3.5. The context audit uses only Git and the standard
library. Use `python -B context85.py --pairs` for the two text views.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B context85.py
python -B -m unittest -q test85
python -B number85.py | cmp - distances.txt
python -B sensitivity85.py | cmp - sensitivity.txt
```
