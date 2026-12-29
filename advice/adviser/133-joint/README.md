# Study 133 · Read every short bar at once

**Checking whole proofs cut the visual reader's errors from 14 to 7.**
It fixed eight term readings and spoiled one. Four of the remaining
errors form two perfectly valid syllogisms. To spot them, turn the page
and read Bernays's table of what he just derived.

## Test fixed before scoring

[Study 132](../132-proof-bars/README.md) hid one sign while supplying the
others. Here **all 114 term polarities in the 57 binary statements** are
unknown to the decoder at once. Each letter might have a short negation
bar. A correct proof in this table means every one of its tested bars
matches the manual reading, including the absence of bars.

| Evidence | Terms / 114 | Both terms / 57 | Complete proofs / 21 |
|---|---:|---:|---:|
| Prior from left vs right position | 74 | 20 | 2 |
| Position prior with proof constraints | 91 | 36 | 11 |
| Photographed strokes, independent decisions | 100 | 45 | 12 |
| **Photographed strokes with proof constraints** | **107** | **50** | **17** |

The prior is learned from the other photograph. Always predicting no
short bar would get 85 terms right. Of 29 genuine bars, the independent
reader found 23 and added eight false ones. The joint reader found 24
and added two. Most of the gain came from **rejecting spurious bars**.

| Photograph held out | Independent | Joint | Fixed | Spoiled | Complete proofs before → after |
|---|---:|---:|---:|---:|---:|
| [49](../../../photos/PB-Lect29-30/P3060490.JPG) | 51/56 | 52/56 | 2 | 1 | 5 → 7 of 9 |
| [50 and 51](../../../photos/PB-Lect29-30/P3060491.JPG) | 49/58 | 55/58 | 6 | 0 | 7 → 10 of 12 |

[Predictions](plan.md) · Both gain thresholds were met. I underestimated
the fraction of errors removed, exactly half. In 1,000 shuffles of the
visual scores within photograph, operator and side, joint decoding averaged
84.12 terms and 9.24 proofs. None reached the real joint score on either
measure. This checks whether the scores belong to the right places. These
two photographs are far too small a sample for a general accuracy estimate.

### What the reader was given

I used familiar pages, the manual [formula centres](../132-proof-bars/centres.txt),
unbarred letter identities, operators, four one-term statements and the
two context-specific existence assumptions on page 50. The reference is
my study 132 reading. The scans supply the long inference lines and all
short-bar evidence. The 22 steps form 21 connected proofs because one
conclusion is used again at 49.11. No individual letter boxes were supplied.

The [visual reader](reader133.py) searches above two fixed offsets from
each centre. It rewards a short horizontal stroke and discounts continuation
to the sides or ink above and below. A ridge logistic model uses nine
measurements and a side indicator. Each fit, including scaling, uses
only the other photograph. Flipping all labels on the held-out photograph
leaves its predictions unchanged. Feature design and locations benefited
from seeing the pages.

The [joint decoder](joint133.py) tries all four polarity combinations
per binary statement. It requires consistent premises entailing the
conclusion at each detected step. It chooses the legal reading with
highest summed bar log odds. Across the 21 proofs, 15 admit eight
assignments, five admit two and one admits four. The evidence still
has to choose between them. These diagrams were selected as live proof
steps. A writer can also sketch invalid arguments, so preserve an
unconstrained reading when applying this elsewhere.

## Exploratory follow-up after inspecting the errors

I specified [two passage links](parallel-plan.md) by hand. These are
examples of what a scholar might ask. The ability to retrieve the
right links on a fresh page remains untested.

### Page 49 · Which syllogisms did he just list?

On [49.26–32](../../../edition/pages/p049.md#L159), the second proof
should read *no M is P, some M is S, therefore some S is outside P*.
Lose the two short bars on P and it becomes the valid first proof
again. Similarly the fourth duplicates the third. Merely forbidding
repeats relocates the first pair of mistakes.

At the [top of page 50](../../../annotations/align/p050.txt#L3)
Bernays lists four moods. The letters A, E, I and O say *all, none,
some,* and *some are not*. I reused the **raw vowel shape scores**
from [study 25](../25-figures/README.md), whose letter bodies were
marked manually. The nearest outlines alone give AIO, EIO, IAE, OAO.
I considered each proof after the III heading against the figure's
ordered terms MP, MS, SP. The proof at 49.23–25 has no canonical
reading in that figure and stays outside. The remaining four admit
two moods each. Score each against the corresponding row of vowels,
using the original bar evidence to break ties.

| Reading of those four proofs | Moods in left-to-right order | Terms / 24 |
|---|---|---:|
| Canonical forms with local evidence | AII AII IAI IAI | 20 |
| Also require distinct moods | EIO AII IAI OAO | 20 |
| Use the next page's rows, repeats allowed | AII EIO IAI OAO | 24 |
| Use the rows and require distinct moods | AII EIO IAI OAO | 24 |

My prediction for distinctness failed. The order cue helped. Of the
24 permutations of the table rows with distinctness required, six
give 24, twelve give 20 and six give 16. The real order is one of six
winners. The effect rests on only two contrasts. The earlier vowel
reader used examples on 49 to read the table on 50, so this follow-up
also crosses the main experiment's photograph boundary.

### Page 51 · Is the right column a translation of the left?

The [passage on 50.26](../../../edition/pages/p050.md#L195) turns
*every A is B* into *there is no A outside B*. On [51.02–04](../../../edition/pages/p051.md#L61)
the independent detector misses the bar on P in the right premise and
adds one in the right conclusion. The two errors agree with each other.
This is the very failure illustrated with deliberate flips in study 132.

Of 64 pairs of locally valid readings, 16 have equivalent conclusions
and eight have equivalent statements throughout. **Either requirement
recovers both signs.** The competing interpretations of 51.12a survive.
An empty A entails that both A intersect B and A intersect the complement
of B are empty. Logic alone cannot settle which was written.

With both hand-chosen links the same sample reaches 113/114 terms and
20/21 complete proofs. Keep that result separate from the planned 107/114.
It is an explanation of known errors, with no change to the edition.

## Next test for the scholar loop

Before seeing a disputed sign, mark whether two constructions should
**agree** (a change of notation) or **differ** (a list of cases).
Record the evidence for that relationship, including row order. Compare
the real continuation with a shuffled continuation and with no link.
Ask for another photograph reading where the best legal proof repeats
its neighbor or makes an alleged translation say the opposite. Include
genuinely repeated proofs as controls. Count new errors as well as repairs.

## Reproduce

Use the image environment from study 132 with Python 3.12, NumPy 2.3.5,
SciPy 1.17, OpenCV 5.1 and Pillow 13. From this directory run

```sh
python -B score133.py
python -B parallel133.py
python -B test133.py
```

[Primary replay](score133.py) prints counts and changed or incorrect
sites as address, side (0 left), log odds, manual bar, independent bar
and joint bar. [Follow-up](parallel133.py) prints assignments and controls.
I also regenerated the four archived sets of vowel scores from the scans
using `vision.visual()` in study 25 and obtained exact agreement.
