# Study 149 · Read ahead to the renaming

**On page 66, two answers supplied four useful handwriting examples.**
Line 13 ends with [*Ferner durch Umbenennung*](../../../edition/pages/p066.md),
roughly “further, by renaming”. The transcription gives `(x)A(x)`
on lines 12 and 13, then `(y)A(y)` on line 14. I supplied this cue.
The reader still had to match the handwritten letters elsewhere.

Spend the same two answers either on both x's in line 12, or on
the first letter in lines 12 and 14. In the latter case, try using
each answer to label the argument of A within its own expression too.

| Two simulated answers on 66 | Fixes elsewhere | Harms | Correct /155 | Net exact spans |
|---|---:|---:|---:|---:|
| Before asking | — | — | 95 | — |
| Both x's on 12 | 8 | 1 | 102 | +3 |
| Declarations x and y | 7 | 0 | 102 | +3 |
| Declarations x and y, reuse at both arguments | **11** | **0** | **106** | **+4** |

This is an exploratory replay on the fixed [148](../148-repetition/README.md)
start. Both sets of coordinates for line 14 give this table. Adding
the y examples preserved all eight x repairs and saved the y that
the earlier rule spoiled at 123.10 blank 4. Three other readings went
from b to y at 51.26 blank 2, 123.10 blank 2 and 123.11 blank 4.

**Important qualification.** This is one hand-selected cue and much
of the benefit is on the photograph of 122–123. Leave that picture
out of scoring and the advantage shrinks from four letters to one.
These are selected located letters, with no claim about full-page
accuracy or automatic detection of the cue.

[Initial plan](plan.md) · [Missing positions](missing.md) ·
[Renaming comparison proposed after seeing the separate results](renaming.md)
· Worker [H113](../../../notes/NOTEBOOK.md) through
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## How sensitive is that comparison?

Of 2,048 random starting sets, 1,477 left all four sites available.
Each replay starts with one named letter per photograph. The two
location files determine the positions on 66.14. They are alternative
measurements of the same ink. Entries are mean fixes minus harms on
the **same** recipient sets, about 157 sites per replay.

| Two answers | Opus positions | Sonnet positions | Opus excluding 122–123 | Sonnet excluding 122–123 |
|---|---:|---:|---:|---:|
| Both x's | +4.48 | +4.48 | +2.73 | +2.73 |
| Declarations alone | +8.75 | +5.79 | +1.90 | +1.55 |
| Declarations and arguments | **+11.67** | **+8.82** | **+3.57** | **+3.40** |

With both arguments inferred, the reader beat the two x's in
1,421 starts and lost in 18 with Opus positions. With Sonnet positions
it won 1,363 and lost 25. Mean harms rose from 0.31 to 0.97 or 0.50
despite the net gain. Without 122–123, mean exact span gains were
1.15 or 1.21 against 1.19. Substituting [143's five alternate names](../143-recurring/stream143.py)
for initial replies and scoring gives +12.74 or +9.00 versus +4.50
on the full recipient set. The repeated starts measure dependence on
the initial examples. They provide no new independent manuscripts.

## Why the first test was misleading

On the 57 development rows in [148](../148-repetition/README.md),
[the parser](roles149.py) found 14 single declarations followed
by a unary application, such as `(□1)A(□2)` and `(E□1)U(□2)`.
It ignores runs of quantifiers. Only **ten** pairs had both positions
in the existing inventory, across five pages on four photos.
**All ten were x, x.** Even a reader that never asked and simply
put x in both places scored exactly as well as one that requested
both answers.

Take the first available unary pair on each source photograph in
turn. Reset between questions and give equal weight to each photo.
All four were available with the fixed start. For random starts,
63, 66 and 122–123 each had 2,048 opportunities and 118 had 1,328.

| Strategy | Answers | Fixed net | Random fixes | Random harms | Random net |
|---|---:|---:|---:|---:|---:|
| Earliest eligible site in any pair | 1 | +2.50 | 2.31 | 0.10 | +2.20 |
| Greatest visual reuse in any pair | 1 | +2.00 | 3.11 | 1.61 | +1.50 |
| Declaration only | 1 | +2.00 | 3.02 | 0.13 | +2.89 |
| Argument only | 1 | +3.50 | 2.53 | 0.23 | +2.30 |
| Copy declaration to argument | 1 | +5.00 | 4.40 | 0.31 | +4.09 |
| Ask both or assume x twice | 2 or 0 | +5.00 | 4.40 | 0.31 | +4.09 |

Removing both 63 and 66 as sources and recipients while retaining
the initial examples reduces the random gain from copying to +3.38,
close to +3.24 for the declaration alone. The two one-site controls
use the same opportunities. Visual reuse maximizes summed improvement
in best similarity on the other, unnamed recipient sites.

## What the location filter cost

The existing inventory requires two readers to point to the same
unique mark, or a supplied hand position on 122–123. It dropped
**both y pairs**. For the four incomplete pairs, take both positions
from each locator's file separately, even if given as coordinates.
Keep the original recipient inventory. Each entry below is a separate
question. The two figures in a cell use Opus and Sonnet coordinates
respectively.

| Row, blanks | Archive | Eligible random starts | Declaration alone | Copy to argument | Always x twice |
|---|---|---:|---:|---:|---:|
| 66.14, 1–2 | yy | 2,048 | +6.84 / +4.06 | +7.00 / +4.47 | −1.41 / −0.66 |
| 118.02, 1–2 | xx | 1,682 | +2.54 / +2.54 | +3.16 / +3.16 | +3.16 / +3.16 |
| 118.08, 1–2 | yy | 1,716 | +2.86 / +2.86 | +6.66 / +6.81 | −1.02 / −1.02 |
| 122.13, 5–6 | xx | 2,048 | +0.16 / 0.00 | −0.22 / −0.23 | −0.22 / −0.23 |

All four pairs were available with the fixed start. Copying yielded
+3, +3, +2 and 0 or +1 respectively. Both [archived formula readers](../../../annotations/gaps2930/transcription_formulas.json)
typed the two leading y's in 66.14 and 118.08 independently. Both
also differed from the transcript **later** in each formula. The
archive lists selected disagreements. It cannot establish a general
response rate. None of the ten complete pairs had a directly asked
endpoint in the separate letter-card trials. All teaching replies
here use the reference, including the first x on 66.12.

**Where to stop copying.** Across the implication, the next A had a
different argument in all three fully located comparisons (63.07,
66.12 and 66.13). On 60.03 the same declaration occurs in `(x)(a < x)`
and `(x)(x < a)`. Across the available single-binder comparisons on 60
the first operand agreed five times in six and the second once in
three. A variable can also be unused. These examples do not license
a general equality rule.

**For Alice.** Keep an explicit coordinate when a letter touches a
bracket. Record the provenance of its name separately. A useful next
test would find a renaming on a fresh photo from the preceding words
alone, have a reader name just the two declarations with permission
to pass, and have a second reader check the inferred arguments blind.
Score on other photos with and without the largest recipient photo.
Leave disputed terms after the arrow open.

## Reproduce

Use [132's environment](../132-proof-bars/README.md#reproduce) here.
The first command lists the roles, the second runs all tables from
the scans, and the third independently rebuilds selected galleries.

```sh
export OPENBLAS_NUM_THREADS=1
python -B roles149.py
python -B rename149.py
python -B test149.py
```

[Scoring](score149.py) · [Extra locations](missing149.py) ·
[Joint replay](rename149.py) · [Tests](test149.py). The two-width
matcher and five horizontal positions are unchanged from 148.
Exclude the whole question photo and every initial question row.
An exact span requires all its located letters correct, minimum two.
No private crops, benchmark changes or edition edits.
