# When should the scholar loop ask to see one more stroke?

**For Alice and the local reader.** Use a disagreement between examples
to ask a reader a specific question. Keep the whole clause available.
In 730 two-choice trials, letting a small patch decide close calls
fixed 52 choices and spoiled 48. There is evidence about stroke
location here, but little reason to let it overrule a reading.

## The Hertz example cuts both ways

In [35.03](../../../edition/pages/p035.md) Bernays writes *Das Prinzip
eines jeden von Hertz zugelassenen Syllogismus*. In a contest between
*jede* and *jeden*, the full shape matcher picks **jede** there. Its
mistake goes the other way on [100.11](../../../edition/pages/p100.md).
The closest *jeden* on the visible ink is the very outline in 35.03.
It defeats *jede* even after the rest of the ink is shown.

One can read forward here. All three clauses on 100 use *jede*.

| Start | Where the noun arrives | Full shape | After letting a patch decide close calls |
|---|---|---|---|
| 100.11 *Jede Formel* | Same row | jeden | jeden |
| 100.12 *Jede im Endlichen identische …* | 100.13 *Formel* | jeden | jeden |
| 100.13 *dass jede im Endlichen …* | 100.15 *identische Formel* | jede | jeden |

The last two columns are separate treatments of the same upper crop.
The three clauses are a theorem, an equivalent statement and a remark
about an earlier proof, as [c24 S4–S6](../../../annotations/scholar_loop/ms2930/units/c24/page100/argument.md)
explains. The brace on 100.14 inserts words into the preceding clause.
Following the head noun through that insertion resolves the grammatical
choice. An indiscriminate majority vote over the three whole shapes
would make all three wrong. In the [Hertz passage](../../../annotations/scholar_loop/ms2930/units/c09/page035/argument.md)
the dependency is different, *eines jeden … Syllogismus*.

**Next reader trial.** Freeze the alternative endings, ask for the noun
and its coordinates before the ending, then reveal the nominated noun.
Compare with the same number of adjacent rows that omit it. Include
[12.18](../../../edition/pages/p012.md) *jedes Schlussprinzip* and
35.03 so always answering *jede* fails. Record a separate abstention
if the noun cannot be found. These are proposed development examples.
The argument and grammar observations above were made after scoring.

## Why the mirror appeared to win

On the [393 earlier controls](../89-forecast/README.md), the real ink
gave the correct example a larger lead over the rival than the mirror
did in **328** cases, a smaller lead in 60 and essentially the same lead
in five. The mean improvement in the signed cosine gap, balanced first
by spelling and then ending, is +.04835. The comparison holds total
ink at every height constant. Reflecting the hidden band preserves
its norm, so the difference can only come from where ink sits along
the horizontal axis. [The scorer](score90.py) checks this identity for
each question.

Only 18 of those differences actually change the chosen word. The real
view wins eleven of them. The mirror wins seven. Averaged by spelling
and ending the mirror still leads 82.97% to 82.24%. One loss alone,
*Voraussetzung* on [67.14](../../../edition/pages/p067.md) against
*Seinszeichen*, costs 0.96 percentage points. That example has
weight 1/(2 × 13 × 4). The real view loses by .0084 in cosine, the
mirror wins by .0268. Removing just this question as a sensitivity
check gives 83.20% real against 82.97% mirror. **Keep the trial.**
It shows how a small outcome count and the weighting reverse the
ranking. It gives no evidence for reflecting ordinary handwriting.

## A test with fresh spelling pairs

[Plan](plan.md) · [Frozen questions](questions.tsv) · [Results](results.txt)

I used known positions of pairs such as *welche/welches* and
*jede/jeden* where one spelling adds a single n, s, e or r. Both
spellings had to occur on at least two pages. I excluded the six
reserved pages, p. 68, flagged labels, and every spelling from study
89. These are development pages. [Study 41](../41-endings/README.md)
already looked at some of these endings with a different task.

Of 598 hand locations, 19 had no qualifying component and one was
clipped. Each question uses up to three examples of each spelling,
with equal counts and at most one per photograph per spelling.
Both sides of the query photograph are excluded. The alternatives
are supplied. The correct spelling is one of them. Among usable
components there are 735 questions, five lacking a reference for one
of the two spellings. The **730 scored questions** use 574 distinct
outlines on 85 pages. Of these, 468 outlines have one question, 56
have two and 50 have three. Repeated outlines and shared references
limit interpretation of these rates.

**Choosing a place before looking.** Hide the bottom quarter of the
isolated component. Fit one example of each spelling to the visible
portion. In the predicted continuations, compare twelve pairs of
rectangles, each with its reflection. Skip the first four normalized
rows below the cut. Pick the pair where the forecasts differ most
on left-minus-right ink density. Freeze the locations and transforms.
Then look at those two boxes alone. If the left is darker, pick the
candidate predicting a larger left-minus-right difference, and
conversely. Abstain for contrasts below .02 or forecasts separated
by less than .02. The fixed comparison always asks at the same two
places near the outer ends. Abstentions get half credit.

| Treatment | 48 pairs with both sides | 50 pairs using available sides |
|---|---:|---:|
| Fit to upper crop | 61.52% | 60.97% |
| Extend with blank space | 59.17% | 58.25% |
| Reveal actual lower ink | **63.10%** | **62.47%** |
| Reveal mirrored ink | 60.94% | 59.95% |
| Ask at fixed places alone | 52.88% | 53.65% |
| Ask at predicted places alone | 55.25% | 55.42% |
| Use predicted places only for visible gaps ≤ .05, otherwise keep visible choice | 62.15% | 62.02% |

**The planned threshold is fragile.** Average within a spelling, then
over both sides, then over pairs. Only 48 pairs (711 questions) allow
this exactly. The other two lose one side because examples on facing
pages share a camera file. On the 48, 55.25% clears the .55 goal and
the advantage over fixed places is 2.38 points, clearing .02. But the
predicted places win 19 pairs, tie ten and lose 19. Leaving out any one
pair puts the gain between 1.54 and 2.96 points. The plan did not say
how to weight incomplete pairs. With the available sides of *kein/keine*
and *solche/solcher*, the advantage falls to 1.77 points. Giving the
missing sides half credit gives 2.02 points.

The actual ink improves the balanced cosine gap over the mirror by
.01373 on the 48 complete pairs. Counting all trials equally, actual
ink beats the mirror 500 to 482 correct. The upper crop alone gets
**509**. Against the upper crop, revealing everything fixes 45 and
loses 54. Do not infer an overall transcription gain.

**Failure modes for the reader.** The question about the two boxes
gets 246 right, 192 wrong and abstains 292 times. In 77 cases the two
examples clearly predict opposite sides. Of these, 44 are right, 13
wrong and 20 abstain. In 13 other cases both examples clearly predict
the wrong side. In [120.04](../../../edition/pages/p120.md) both
*jede* and *jeden* predict more ink on the right. The left box is
darker by .736. Picking the less wrong prediction coincidentally
gives the correct spelling. The figure script includes this case, the
mistake on 100.13 and a successful switch on [1.04](../../../edition/pages/p001.md)
from *welches* to *welche*. Keep a “neither example fits” response.

## Reproduce

Run in this directory with the project camera files, Python 3.12,
OpenCV 5.1 and NumPy 2.3.5. [Collection](collect90.py) and
[registration](ask90.py) use the methods of study 89. The figure
also needs Pillow and DejaVu Sans. Leave the masks outside Git.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
OUT=$(mktemp -d)
python -B collect90.py "$OUT/words.npz"
python -B ask90.py "$OUT/words.npz" | cmp - questions.tsv
python -B score90.py "$OUT/words.npz" questions.tsv > "$OUT/new.tsv"
python -B panel90.py "$OUT/words.npz" "$OUT/locations.png"
python -B ../89-forecast/samples89.py "$OUT/ref.npz"
python -B ../89-forecast/forecast89.py "$OUT/ref.npz" > "$OUT/results.json"
python -B score90.py --old "$OUT/ref.npz" "$OUT/results.json" > "$OUT/old.tsv"
python -B report90.py "$OUT/new.tsv" "$OUT/old.tsv" | cmp - results.txt
python -B -m unittest -q test90
```

In the question table the address is page, row and zero-based word
index. The two width and shift triples register the examples, x and y
mark the selected left rectangle in the normalized 96 × 32 lower band,
and k = 0 denotes a skip. In the score tables 1, 0 and −1 mean correct,
tie or abstention, and incorrect respectively. Margins favor the indexed
answer when positive. These simulations depend on component boundaries
from complete ink. They do not measure detection of missing words.
