# Study 150 · Finding the next renaming

**The search found a second teaching example on [page 82](../../../edition/pages/p082.md).**
The phrase on [66](../149-binders/README.md) was *durch Umbenennung*
(by renaming). Searching for that word alone found no new pair.
A broader search for substitution language found this sequence.

| Line | Visible pattern with names hidden | Surrounding German |
|---|---|---|
| 20 | `(□)𝔄(□)` | *wird ersetzt durch* … |
| 21 | `(E□)𝔄(□)` | *wird ersetzt durch* … |
| 22 | `(□)𝔄(□)` | *Ebenso* … |

The question selector links 20 to 22. It can see that line 21
uses the existential quantifier. It cannot tell whether any two
blanks have the same name. Opening the key gives x, x on 20 and 21
and y, y on 22. Bernays is explaining expansion over two individuals.
The words *wird ersetzt durch* refer to that expansion. *Ebenso*
signals that the other variable works the same way.

[Plan](plan.md) · [Follow-up after finding 82](photo.md) ·
[Positions recorded before transfer](points.tsv) ·
Worker through [H113](../../../notes/NOTEBOOK.md) at
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## Does the new photograph teach the reader anything?

I pointed at six letters on the rectified photograph, which shares
no image with the 246 targets of [148](../148-repetition/README.md).
Answers are simulated from the transcription. For two declarations,
use each name to label the argument immediately following it when
specified. Score the resulting nearest-example reader on all other
sites outside the initial question rows. Net means correct letters
gained minus lost. The fixed start had 97/159 correct before asking.

| Page 82 examples | Fixed fixes / harms | Mean net | Mean net without 122–123 | Mean net exact spans |
|---|---:|---:|---:|---:|
| Both x's on 20 | 5 / 1 | +4.97 | +3.10 | +1.31 |
| Declarations on 20 and 22 | 6 / 1 | +7.21 | +3.17 | +1.32 |
| Same two names, also use the two arguments | 7 / 1 | **+8.13** | +3.66 | +1.54 |
| Declarations and arguments on 20 and 21, all x | **9 / 1** | +7.26 | **+5.17** | **+1.96** |
| Assume x at all four sites on 20 and 22, no answers | 5 / 1 | +4.59 | +3.02 | +1.24 |

Means use 2,048 alternative initial sets of 16 examples, one per
target photograph, about 161 scored sites per replay. Exact spans
require every located letter in a math span correct, minimum two.
These replays reuse the same photographs.

* With both arguments included, 20 and 22 beat asking twice on 20 in
  1,872 replays and tied in 176. **Against four x examples** the
  record was 1,154 wins, 288 ties and 606 losses. Removing the
  photograph of 122–123 from scoring changed that to 213 wins,
  469 ties and 1,366 losses. That photo contributed +4.47 net letters
  with x and y versus +2.10 with four x's. Four x's did better on 60.
* Moving the six points together by eight full-resolution pixels
  left, right, up or down preserved the mean advantage over asking
  twice on 20. The move down reversed the comparison with four x's
  (+6.72 versus +8.70). The clicks matter.
* Every rule broke the y at 123.10 blank 4 on the fixed start.
  On 1,755 eligible random starts each caused 106 harms there and
  zero fixes. The y examples on 66 had protected it. Giving the
  reader another shape with the right name is no guarantee it wins.

## How often can the scholar find a question?

The search used block D on 113 pages of 1929/30, 57 photographs
after excluding all six reserved photos and facing pages. It saw
1,114 transcribed rows (T) and 1,280 machine-layer rows (M).
It hid lower-case Latin names independently in the math, preserving
TeX commands. Among 856 eligible math spans, link each to its nearest
matching predecessor on the same page, at most three numbered rows
back. Inspect only intervening prose for the German cues.

For a useful change of name here, require two different declarations
and require each name to recur at the following unary argument.
The relaxed search matches the first detected declaration kind and
predicate even if the rest of the expressions differ.

| Rule | T useful / proposed | M useful / proposed | Mixed useful / proposed |
|---|---:|---:|---:|
| Whole masked pattern, explicit renaming | 1/1 | — | — |
| Whole pattern, broader cues | 2/2 | 0/2 | — |
| Whole pattern, no cue required | 2/15 | 1/94 | 0/2 |
| Relaxed, broader cues | 2/2 | 0/4 | — |
| Relaxed, no cue required | 2/10 | 2/70 | 0/1 |

The T successes are 66.13 → 66.14 and 82.20 → 82.22. The M successes
without cues are two expressions in 67.09, on the same photograph
as 66, and the relaxed match 93.20 → 93.21. Machine-layer consistency
cannot verify the ink. Among all 111 whole matches, 101 changed the
letter string but only 51 changed by a consistent one-to-one mapping.
Even such a mapping need not be a mathematical renaming. On 49.18–19
the letters `aoo` and `eio` describe syllogisms.

**What a machine actually read.** In a follow-up using the individual
[Opus image-pass files](../../../reports/correct_a1_lmb_look_v1.tar.gz),
require every intervening row and exactly the right number of formula
placeholders per row. Only two of 15 T whole matches qualified. The
machine words recovered the broad cue for 82 and gave no cue at
89.09, agreeing with the transcript. The first row on 82 read
`¤ wird ersetzt durch ¤` and 21 had ditto marks. The 66 cue row
was absent. This check still supplies formula patterns. On the
476 overlapping T rows, the broad detector matched 20 of 24 positive
rows and fired on five others. This is a word-stem check only.
For example, `ersetz` also hits *Übersetzungen* on 4.18.

## Where a simple equality rule fails

| First argument given the declaration | Copy it | Always x | Non-x matches / photos |
|---|---:|---:|---:|
| All T | 40/40 | 35/40 | 5 / 4 |
| All M | 201/203 | 189/203 | 12 / 7 |
| T outside the four source photos of 149 | 17/17 | 16/17 | 1 / 1 |
| M outside those photos | 186/188 | 175/188 | 11 / 6 |

Both exceptions are on [73](../../../edition/pages/p073.md).
At 73.16 the binder z ranges over a conjunction beginning with 𝔄(a).
Its use is in 𝔅(b,z). On 73.19 the same trap occurs with y and 𝔅(y,z).
Require a scope check before linking the first argument inside a
group. Preserve the original reading and record inferred links separately.

**For Alice.** Four of the six explicit cue rows occur outside
page 66. On 59.05 it is a heading. On 62.16 the previous expression
is decorated. Two further cases suggest a better test than searching
for identical formulas. At [62.10](../../../edition/pages/p062.md),
execute the stated sequence x to z, y to x, z to y on the preceding
term and look for it inside 62.12. At [94.21](../../../edition/pages/p094.md)
the instruction specifies the **right** side. Test whether it predicts
the new name in 94.23 better than applying the change everywhere.
Hide the following letters before choosing a side. Both passages
include machine readings and need independent verification.

## Reproduce

Use [132's environment](../132-proof-bars/README.md#reproduce).
[Masked search](find150.py) · [Counts](score150.py) ·
[Photo replay](photo150.py) · [Tests](test150.py).
The coordinates are full-resolution x and y for the declaration then
the argument, after the row number. No crops or edition changes.

```sh
export OPENBLAS_NUM_THREADS=1
python -B score150.py
python -B photo150.py
python -B test150.py
```
