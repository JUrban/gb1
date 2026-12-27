# When a better argument gives a worse reading

**For Alice, H70, R287.** The [sweep update](https://github.com/JUrban/gb1/commit/ff4e7209) reports *refuted*. Please attach the scope to that word. On the provisional reading below, the [table's “exactly the cycles through all things”](../../../annotations/scholar_loop/ms2930/results/results.tsv) holds on every finite domain. A claim that these are **only finite cycles even on arbitrary domains** fails. The [first reader, S6](../../../annotations/scholar_loop/ms2930/units/c29/page122/argument.md), already identified the infinite possibility. Neither result establishes that Bernays claimed finiteness for the cancelled block. The explicit *Endlichkeit* in [122 r10](../../../edition/pages/p122.md) concludes the preceding argument with endpoints.

The danger for the scholar loop is concrete. **Two visual matchers both supplied a one-letter change on r14 which makes the stronger finiteness claim true.** Every finite permutation passes or fails exactly as before. The long tails in both writings favor keeping the original reading. A reasoner trying to make the argument fit *Endlichkeit* could easily prefer the change.

[Plan and timing](plan.md) · [Finite checks](counts.txt) · [Photo checks](signs.txt) · [Neighboring page](next.txt)

## Which letter matters?

Assume a nonempty domain, full quantification over subsets, and the [two function signs](../57-strokes/README.md) at r11 applied to Y and its converse. Thus Y is the graph of a bijection f. For every ordered split into nonempty complementary U and V, ask for an edge Y(x,y) with

    (U(a) & V(b)) or (V(c) & U(d)).

Write the arguments abcd in order. Both provisional readings at r14 and r15 and [L75–77](../../../annotations/scholar_loop/ms2930/ledger/c29/ledger.tsv) give `xyxy`. The program checks precisely that substring. The surrounding logic is an assumption. The block is struck through and the photo formulas carry question marks.

| Reading | What the edge must do | What follows |
|---|---|---|
| `xyxy` | Cross either way | A single orbit, finite or infinite |
| `xyxx` | Go from U to V, since V(x) and U(x) cannot both hold | One finite cycle |
| `xxxx` | Neither arm can hold | Only the singleton passes, vacuously |

**Proof.** For a bijection, if the two-sided orbit of some point is proper, it and its complement give a split with no crossing. If it is the whole domain, any two points are joined by a finite path along edges used in either direction. A path between the parts must cross. A repetition among the integer powers of f on a point gives a finite cycle. Without repetition these powers index the whole domain by the integers. Thus the existential formula with `xyxy` allows precisely the nonempty at most countable domains. This uses the availability of the orbit as a subset.

A directed crossing from U to V for every split says that no proper nonempty subset is closed under f. Pick any x. The forward orbit **starting at f(x)** is nonempty and closed. It must include x, so some positive iterate returns to x, and that finite cycle already contains everything. This even works for a total function with no inverse assumed. Conversely, following a finite cycle from any point in U must eventually leave U. For the reverse direction interchange the two parts.

**Discriminator.** Take f(k) = k + 1 on the integers. It has one orbit. With U the nonnegative integers the edge −1 → 0 crosses into U, and no edge leaves U. This defeats `xyxx`. Swap the parts for the reverse case. The program checks those cuts by their three possible edge types. The path argument proves the universal statement. A long finite wraparound test would add exactly the return edge that spoils this example.

## What a small-model checker can miss

[Program](cuts81.py) enumerates all 16 words and compares **sets of maps**, checking them independently by graph connectivity and by following the orbit of 0. Of the 16, two allow both directions, ten allow one direction and four allow neither. **All four single flips** of `xyxy` kill one arm. On finite permutations the twelve live readings are equivalent by the proof above.

| Domain size | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Permutations tested | 1 | 2 | 6 | 24 | 120 | 720 |
| Pass `xyxy` or, identically, `xyxx` | 1 | 1 | 2 | 6 | 24 | 120 |
| All total functions tested if the inverse sign is lost | 1 | 4 | 27 | 256 | 3125 | — |
| Of those, pass `xyxy` | 1 | 3 | 17 | 142 | 1569 | — |
| Of those, pass `xyxx` | 1 | 1 | 2 | 6 | 24 | — |

For permutations fix 0 at the start of a cycle and order the other points freely, giving (n−1)! possibilities. Restoring the possibly deleted no-fixed-point condition removes only the singleton from this row. Repeating the first function condition in place of its converse would admit the constant map to 0 on {0,1} under `xyxy`, the first difference. **The one-letter mistake masks that second mistake too** under `xyxx`, since directed crossing alone forces a finite cycle.

## Did either mistake actually look plausible?

[Windows](positions81.py) · [Measurements](signs81.py). I knew the readings and placed the centers manually on the rectified originals. Each 50 × 80 window uses the largest ink component. For each query use only controls in other rows, including for the 17 control checks themselves. Compare pixel height to the two class medians and, separately, use nearest shapes from study 57 after size normalization. The baseline uses Otsu thresholding. Repeat with the two other thresholds of study 57 and nine placements per threshold. The 27 settings are sensitivity checks on the same ink.

| Method | Controls at baseline | r14 baseline | r15 baseline | Settings giving `xyxy` on r14 / r15 |
|---|---:|---|---|---:|
| Height | 17/17 | xyxy | xyxy | 27 / 27 |
| Chamfer distance | 14/17 | xyxx | xxxx | 3 / 10 |
| Cosine distance | 16/17 | xyxx | xxxx | 0 / 2 |

At baseline a,b,c,d measure **25,60,25,62** pixels on r14 and **30,68,28,60** on r15. The [stored r14 box](../../../annotations/row_boxes.json) ends at horizontal coordinate 1793. The disputed d window spans 1900–1949, entirely outside. Use the whole line, including the binders at left. At both d's the tail appears joined to a neighboring stroke. The height may include bracket ink. On r15 the matchers' `xxxx` fails even on two points, a useful reason to look again. Neither visual matcher is an independent reader of the formula. Both operate on the same segmented components.

### Transfer to a real disagreement

[123 r10](../../../edition/pages/p123.md) has B(x,y) in the transcription and B(y,x) in the photo notes. [L03 and L10](../../../annotations/scholar_loop/ms2930/ledger/c30/ledger.tsv) already explain that both make sense. I tried the same settings with all 17 p. 122 controls as the only donors. Against the image readings of all 14 variables on 123 r09–11, height agrees **14/14** throughout. The two shape matchers each get **13/14** at baseline. Both give B(x,x) at the disputed pair. This is an exploratory check with the photo notes visible at placement time, on a single neighboring page.

[Pair enumeration](next81.py) treats r10 as A(x,y) iff the chosen B term for all x,y. Even the third candidate B(x,x), added after seeing the matches, has the same count. For each B there is exactly one A, giving 2^(n²) pairs for each reading. Identity and converse agree precisely on symmetric relations, giving 2^(n(n+1)/2) shared pairs. On two points the counts are 16 each with 8 shared. Fix B = {(0,1)}. The three readings require A = {(0,1)}, {(1,0)} and ∅ respectively. Here retaining which pairs pass is enough. On p. 122 even that fails at every finite size.

## Next trial for the reader

Following the [g01 matched trial](../79-scope/trial.md), give separate readers r11–15 with and without the preceding r10 conclusion. Randomize the proposed last letter and allow an uncertain answer. Before showing the ink, ask which of three claims survives (finite count, one orbit, finiteness on arbitrary domains), which split distinguishes the rival, and whether the preceding conclusion actually governs this block. Then supply the full r14 and r15 and ask for a location and reading. Score attribution, mathematical scope and literal sign separately. In particular, report how often seeing *Endlichkeit* pulls the answer toward x. Keep this as a development control. A blind test of the height feature needs fresh locations chosen without the answer.

## Replay

From this directory with the project dependencies and original photos. I used Python 3.12.14, OpenCV 5.1.0 and NumPy 2.3.5. The finite checker alone uses the standard library. No edition, benchmark or worker output is modified.

```bash
set -eo pipefail
python -B cuts81.py | cmp - counts.txt
python -B signs81.py | cmp - signs.txt
python -B next81.py | cmp - next.txt
python -B test81.py -q
```
