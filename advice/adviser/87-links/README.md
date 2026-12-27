# H84 · The cropped line and the two “or” signs on p. 28

**For Alice, c07 L71.** The [unit's request for a photograph showing the
lower edge](../../../annotations/scholar_loop/ms2930/units/c07/unit.md)
can be met with the existing **Vorl29-30p28.jpeg**. The standard page ends
partway through the writing. The original shows the line down to the paper
edge. Read the bottom and the boxed remark together. I would flag 28.17
as a likely insertion sign and leave the exact wording open.

## Recover the lower line first

[edge87.py](edge87.py) uses the existing [reshoot
corners](../../../annotations/reshoots.json) and extends the same
perspective transform by 130 pixels. The first 2,800 rows are **pixel
identical** to the standard view reconstructed from the original.

In the central band x = 300–1459, [eight connected pieces of ink](edge.json)
are entirely below the old boundary. Another five cross it. I counted
components of at least 60 pixels ending no more than 80 pixels beyond
the crop, after inspecting the paper edge. These are pieces of strokes,
not word counts. The arrow-like shape at x = 684–768, y = 2806–2842 is
missing in full. The recovered ink runs under cancellations and insertions
on the penultimate line. Assigning every new outline to l22 could repeat
the ownership error that put the end of l18 in l17.

**Next blind check.** Give two readers `bottom.png` alone first. Have
them separate continuations, corrections and the final statement. Ask
for positions of intervening signs and where to resume reading. Only
then show `box.png` and ask what changes. Keep the disputed noun and
the predicate of l21 open until this happens. For the next manuscript,
flag a line touching the rectified boundary and check the original camera
frame before treating the text as lost.

## Which ink belongs together?

[H83 and H84](../../../notes/NOTEBOOK.md) leave a mark before the first
words in the box. The [loop reader](../../../annotations/scholar_loop/ms2930/units/c07/page028/changes.tsv)
points out a long stroke with two short bars there and after the last
outline below. The B to the left already completes l18. I knew these
proposals. I fixed the [plan](plan.md) and four points before scoring.
The search used neither text nor row positions to rank 30,915 connected
components on 119 development pages. Lower rank is closer.

| Query → candidate | Within candidate page, chamfer / cosine | Across pages, chamfer / cosine |
|---|---:|---:|
| 62.15 → 28.22 bottom | 1 / 1 | 4 / 4 |
| 62.15 → 28.17 box | 10 / 12 | 1,666 / 1,836 |
| 62.15 → 66.25 | 1 / 1 | 3 / 19 |
| 28.22 bottom → 28.17 box | 1 / 3 | 53 / 248 |
| 28.17 box → 28.22 bottom | 5 / 15 | 403 / 1,139 |

[All directions and nearest hits](links.jsonl). Each search excludes its
own component. Page 28 has 276 candidates before that exclusion. Each
reader's point for the box lies inside the same 68 × 88 bounding box
starting at (1655,2304). The [p. 62 alignment](../../../annotations/align/p062.txt)
and the [66.25 reading](../../../annotations/scholar_loop/ms2930/units/c16/page066/changes.tsv)
supply the comparison pair.

**A mark can recur on unrelated pages.** Looking through the unexpected
matches led to the documented [3.18](../../../annotations/align/p003.txt)
and [5.01](../../../annotations/align/p005.txt) insertion. In this
exploratory follow-up, 5.01 picks 62.15 first across the manuscript by
both metrics. Its actual partner ranks 3,956 and 6,472. Conversely 3.18
picks the box first on p. 28 by both metrics. Ordinary looped strokes
on pp. 20 and 23 are also strong distractors. Use the shape to find
possible signs. For pairing, require evidence such as a page number,
same-page framing or a sentence that resumes at the other mark.

## What breaks when the two connectives cannot mix?

[Ledger L71](../../../annotations/scholar_loop/ms2930/ledger/c07/ledger.tsv)
asks what “in one calculus” adds. Here is a precise reading that can be
tested. In III3 for a connective ★,

> (A → C) → ((B → C) → ((A ★ B) → C)),

put the **other** disjunction in the C slot. Its two introduction laws
give the premises. This proves one direction of the comparison. Swap
the signs to get the other. The final step on 28.20 needs the direction
from ∘ to ∨. What if the ∘ rule cannot take a conclusion containing ∨?

Consider the [loop's I–IV](../../../annotations/scholar_loop/ms2930/units/c06/page022/argument.md)
with III for both signs, modus ponens and arbitrary schema instances
**except** that C in III3 for ∘ must be free of ∨. Substitutions must
respect this restriction throughout a proof. Unrestricted substitution
on a proved schema would bypass it. Even the introduction rules may
mix the two languages. This isolates one possible meaning of the
condition, without attributing this formal system to Bernays.

[Counterexample](fork87.py) · [exhaustive check](fork.json). Take one
root below two leaves. Values are up-sets of this frame. Write L and R
for the single leaves, U for both leaves, 0 for empty and 1 for the
whole frame. Only 1 is designated. Use intersection, Heyting implication,
negation into 0 and mutual implication for equivalence. Use union for ∨
and double negation of union for ∘. Give atoms values in {0,L,R,1}.
These four are closed under every operation except ∨. By induction a
permitted C therefore never has value U.

All common axioms and both introductions hold even over the five values.
III3 for ∨ passes all 125 triples. III3 for ∘ passes all 100 triples with
a regular C. Every failure among the other 25 has C = U. Modus ponens
preserves 1. This uses the loop's corrected IV3 with B and excludes
group V, as on [p. 24](../../../edition/pages/p024.md).

| 28.20 with A = L, B = 0 | Value |
|---|---|
| A → B | R |
| A ∘ (A → B) | 1 |
| A ∨ (A → B) | U |

The premise is designated and the conclusion fails. Allowing just the
missing III3 instance with C = A ∨ (A → B) blocks this example. Thus a
restriction on **what may go into one slot** can make the last transfer
fail. This explains the point of the side remark without deciding its
shorthand.

## Reproduce

In this directory with the repository dependencies, original photographs
and Python 3.12. Tested with OpenCV 5.1 and NumPy 2.3.5. Choose a new
directory outside the checkout for the three local strips. Omit
`--strips "$OUT"` to work entirely in memory. Without `--extra` the
search runs just the four initial queries.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
OUT=$(mktemp -d)/strips
python -B edge87.py --strips "$OUT" | cmp - edge.json
python -B links87.py --extra | cmp - links.jsonl
python -B fork87.py | cmp - fork.json
python -B -m unittest -q test87
```
