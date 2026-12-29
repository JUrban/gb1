# Study 132 · Use the next line to check the premise

**For Alice and the next scholar packet.** Ask the reader for *all the
places that could repair the inference*. Show the photograph of each
of those places. When one other sign in the proof was wrong, checking
only the proposed target gave 27 wrong decisions and two right ones.
The same check looked excellent when every other sign was correct.

## A live example on page 51

Look at the [top of the right leaf](../../../photos/PB-Lect29-30/P3060491.JPG).
The [older alignment](../../../annotations/align/p051.txt#L4) describes
line 4 twice as `+(S & P-bar)`. The [later readings](../../../edition/pages/p051.md#L204)
put the long stroke over each whole conclusion. The difference matters.
A short bar on P would say *some S is outside P*.

| Position | Left diagram | Right diagram |
|---|---|---|
| 51.02 | Every M is P | No M lies outside P |
| 51.03 | Some S is M | Some S is M |
| 51.04 | Therefore some S is P | Therefore some S is P |

Both arguments give P without a short bar. The witness in 51.03 is
already an S, and the first line makes that very object a P. The two
51.03 premises survive [in a note](../../../edition/pages/p051.md#L65)
beside *Ableitung von*. Removing their locations leaves both questions
unanswered. Include math from the mixed row even when the transcription
supplies its words.

Now run the argument backwards, taking the old `P-bar` literally.
On the left the solver will wrongly insist that the first line says
*every M is outside P*. On the right it will wrongly remove the short bar
from the first line. Each would make a perfectly valid argument.
With the suspect location undisclosed the solver finds **two possible
one-sign repairs per column**, at row 2 or row 4. The first line is the
place to recheck in the photograph. Its two differently written premises
say the same thing. They support the later reading independently of the
old gloss on row 4. This is a check on a known discrepancy, with no
change to either text.

## Controlled test on 49–51

[Plan](plan.md) · [Manually located formulas and links](centres.txt) ·
[Image measurement](ink132.py) · [Solver](logic132.py) · [Replay](check132.py)

I used the 21 H26c conclusions plus the transcribed example on 50.20.
I knew the pages. I marked the centres and read the 61 expressions by
hand before measuring. For each trial I hid just the polarity of the
last term, or existence versus emptiness for a unary statement. All
other signs were supplied. The two candidates have a fixed order. A
reading wins only if it alone fits every checked step. Ties and
inconsistencies remain open.

| Evidence | Right / 61 | Wrong | Both fit | Neither fits |
|---|---:|---:|---:|---:|
| Earlier steps using photographed rules | 19 | 0 | 40 | 2 |
| Earlier and later steps using centres alone | 17 | 0 | 2 | 42 |
| Earlier and later steps using photographed rules | **54** | 0 | 2 | 5 |
| Add the local existence assumptions on page 50 | **59** | 0 | 2 | 0 |

Only 22 positions are conclusions. The first row resolves 19 of them.
Reading ahead adds **35 premises**. The detector saw long strokes above
24 centres. Requiring a nearby centre higher on the page removed two
extras (50.20a and 51.12b). The remaining 22 links to sets of parents all
matched the hand graph. Centres alone found those same sets but proposed
20 extra inferences. At 49.11 the result of one step becomes a premise
of the next. A detector that regards every conclusion as the end of
the argument would lose this link.

Two qualifications matter for the reader.

* [Bernays introduces an Aristotelian step](../../../PB-MathLog27-30.tex#L2935)
  on 50.20. From *every A is B* one gets *some A is B* if there is an A.
  The Bamalip example at 50.24 likewise needs a P. These two local
  assumptions settle five positions. There is no global assumption that
  every class is inhabited.
* Both readings at each of 51.12a and 51.12b work. If A is empty,
  its intersections with B and with the complement of B are both empty.
  In the other direction a witness in either intersection gives an A.
  Check the small stroke directly.

## What happens if we misread one more sign?

[Stress plan](stress-plan.md) · All disturbances below are artificial.
The sign tests use the two local existence assumptions.

| Task | What the solver could establish |
|---|---|
| Hide one sign and fix a different sign in the same step to its wrong value | 116 ordered cases. 27 wrong, 2 right, 87 inconsistent |
| Allow both specified signs to vary | The target was forced in 88 cases and ambiguous in 28 |
| Flip one sign without naming its position | 33 unique repairs, 26 ambiguous, 2 undetected in 61 trials |
| Flip two signs in one step without naming their positions | Of 58 pairs, 13 still made valid proofs, 43 had no one-sign repair and 2 allowed a partial fix |

The last two rows are exploratory. With the true pair in the search space,
the joint test is guaranteed to retain the original valid proof. Its
informative quantity is the number of *unique* answers. The 116 trials
share positions. The counts give no estimate of real error frequency.

With uniform independent position errors of up to five or ten pixels per
axis at half scale, mean exact parent sets fell to 21.47 and 19.80 of 22.
Without added existence assumptions, mean correct signs were 53.88 and
49.79 of 61. One of the 100 larger perturbations produced a wrong choice,
none of the smaller ones did. Real segmentation can also omit, merge or
duplicate a formula. The hand centres, selected ink and supplied formula
structure make this a test of reasoning with known alternatives.
End-to-end recognition and transfer to new pages remain open.

## Use in the scholar loop

Store a physical location for each formula and separate the inference
stroke from negations. When a proof fails, enumerate the smallest repairs
across **all** its positions. Ask for a fresh image reading at the positions
where those repairs disagree. Keep the original reading available even
when the proof fails. Bernays can be discussing an invalid argument.
On the next unseen diagrams, compare a question about the proposed target
alone with a question showing the competing sites, at equal image budget.
Include valid controls and score new errors as well as repairs.

## Reproduce

Coordinates are half-scale pixels after the repository page transform.
Suffixes distinguish occurrences within a row. Lowercase letters denote
complements, `M>P` inclusion, `+SM` an inhabited intersection and `-Mp`
an empty intersection of M with the complement of P. The last fields
give parent IDs for evaluation. The link finder receives only centres
and optional ink detections. The solver enumerates nonempty sets of
membership types and requires satisfiable premises. A second implementation
in the tests instead checks for unexcluded witnesses.

From a checkout with original photos as at `da7791a8` and this study,
use Python 3.12, OpenCV 5.1.0, NumPy 2.3.5, Pillow 13 and SciPy 1.17.
The scripts read the photos locally and write no images.

```sh
cd advice/adviser/132-proof-bars
python -B test132.py
python -B check132.py
```
