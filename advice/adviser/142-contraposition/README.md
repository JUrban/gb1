# Study 142 · Which B did Bernays write?

**Looking across to the next argument fixes the disputed B on
[page 51](../../../photos/PB-Lect29-30/P3060491.JPG).** So does
a simpler check on the ink. A reader should see both columns and
the two genuine short bars farther right before deciding. There is
one unambiguous pair in this test. It cannot establish how often
Bernays intended such pairs.

[Plan](plan.md) · [Matching](match142.py) · [Scoring](score142.py)
· [Local controls](control.md) · [Two-day handoff](findings.md)

## Two arguments, four possible combinations

Read the left two columns below the first pair of proofs on page 51.
A lower-case letter here stands for a capital with a short negation bar.
A plus means there is a member of the indicated set, a minus means
there is none. Juxtaposition means intersection.

| Position | Left column | Next column |
|---|---|---|
| Premise | `-A` | `+AB` |
| Conclusion | `-AB` or `-Ab` | `+A` |

If A is empty then A has no members inside B. It also has none
outside B. The same ambiguity occurs in reverse on the right if we
hide the bar decision there. Both local implications hold under all
four combinations of B readings. **If** one column restates the
other by contraposition, the B readings must agree. Two combinations
survive. The photograph must still decide between them.

On the left, the line over the conclusion runs across the whole
formula, touching the top of B and the closing parenthesis. There is
no separate short stroke I can distinguish over that B. On the right
the B sits visibly above the inference line. Compare the short strokes
on the third column's conclusion and the fourth column's second
premise. This visual check used the original scan with knowledge of
the reference. It is not an independent transcription.

| Site | Local log odds of a bar | 45 × 3 component score | Local choice |
|---|---:|---:|---|
| Left B, 51.12a | +0.652 | 0 | barred |
| Right B, 51.12b | −1.903 | 0 | plain |

The joint log odds are −1.251, favoring two plain Bs. The sum
compares the two surviving assignments. It is a ranking score,
without a calibration claim.

## Can the reader find the parallel on its own?

Take all 22 detected steps from [study 141](../141-junctions/README.md).
For two disjoint steps on a page, exchange a premise and the conclusion,
flipping plus and minus at both. Any remaining premise stays unchanged.
Match by operator and number of letters. A reversed inclusion has no
matching operator here. No distance, letter names, bars or favored
addresses enter this search. Keep a pair only if each step has just
one possible alignment. This is stricter than having only one neighbor.

* **Two pairs of steps, three alignments.** Only the left two columns
  on 51 have a unique alignment. The two columns on their right admit
  two. Either negative two-letter premise in the far right column can
  be matched to the positive two-letter conclusion in the third.
  Forcing the wrong alignment would move a bar from 51.11a to 51.08a,
  spoiling two signs while keeping valid arguments. The reader abstains.
* **Control with roles unchanged.** There are 20 pairs, 24 alignments.
  The only unique alignment (50.11 with 50.14) fails the ordered letter
  check. Even if we use supplied names to filter all 24 alignments
  directly, the three survivors all describe genuine contrasts. Forcing
  equality on each pair separately spoils two decisions on 49.29a/30,
  two on 49.31b/32 and four on 50.06b/07. These harms are diagnostic.
  The actual search does not accept those pairs.

## What did the extra constraint buy?

Use the original manual [locations and comparison readings](../132-proof-bars/centres.txt)
on two familiar photographs of 49–51. Train on the other photograph
each time. Supply operators, letters, four unary statements and the
two existence assumptions in [133](../133-joint/README.md).
Hide all 114 binary bar decisions. Combine the legal readings of
two linked proofs only if corresponding names agree. Require equal
bar decisions at aligned sites and maximize the total visual score.
A tied maximum leaves the separate readings in place.

| Reader | Bars /114 | Both signs /57 | Complete proofs /21 |
|---|---:|---:|---:|
| 133 with local proof checks | 107 | 50 | 17 |
| 133 plus role exchange | 106 | 49 | 16 |
| 141 with local proof checks | 113 | 56 | 20 |
| 141 plus role exchange | **114** | **57** | **21** |
| 141 clearing unsupported bars locally | **114** | **57** | **21** |

The older reader spreads the error from 51.12a to 51.12b.
A separate [follow-up](control142.py) cleared any bar for which
the 45 × 3 stroke measurement was zero. It tied the paired reader
at these centres. The detector had already been developed on this
material and located every proof bar in study 141.

**Hide letter names as well.** Start with the unchanged [141
readings](../141-junctions/README.md) and combine corresponding
binary bar scores only for equal predicted names. Without replies,
the reader has `-Mm` and `+MP`. It abstains, staying at 42/55 whole
formulas. After one [two-letter reply](../139-one-example/README.md)
per photograph it has `-Ab` and `+AB`. Combining them fixes the left
B, giving **44 → 45 of 55**. Both requested examples stay outside
both scores. Clearing unsupported bars also gets 45. It changes a
second, already wrong reading at 49.14b without fixing the letter.
Ten whole formulas still differ. These scores assume known locations,
arities and operators.

## What if the columns really differ?

Both B positions alone can be flipped while preserving local validity.
Those are the only two such single flips in the accepted pair. For
each flip substitute the measured log odds and component score of
either genuine barred B on that page (51.11a or 51.11b) and score
against the modified reference. These are **four simulations**,
reusing two strokes. No photo or reference file was altered.

| Method | Errors across four replacements |
|---|---:|
| Local proof reader | 2 |
| Require the B readings to agree | 4 |
| Refuse to remove a bar with positive stroke evidence | 3 |
| Also refuse transfer if stroke presence differs | 2 |
| Clear unsupported bars locally | 0 |

A one-way veto misses the case where a convincing bar spreads to
a plain B. The symmetric check keeps the original disagreement but
cannot rescue a pair where both initial calls say barred. The last
two controls were proposed after seeing the first results.

## Does the parallel add anything beyond the ink?

Repeat the [100 placement trials](../141-junctions/placement.md)
with paired offsets up to five half-scale pixels on each axis.
These are repeated measurements of the same two photographs.
Changing where we look can make a genuine stroke disappear from
the search window.

| With supplied names | Mean bars /114 | Mean complete proofs /21 | Better / tied / worse than respective local reader by bar count |
|---|---:|---:|---:|
| 133 local | 103.48 | 15.87 | reference |
| 133 and the parallel | 103.66 | 16.05 | 43 / 32 / 25 |
| 141 local | 111.67 | 19.82 | reference |
| 141 and the parallel | 111.82 | 19.97 | 15 / 85 / 0 |
| 141 clearing unsupported bars | 111.95 | 19.92 | 26 / 71 / 3 |
| Same, keep original proof if deletion breaks validity | 111.82 | 19.97 | 15 / 85 / 0 |

For 141, pairing fixed the same B in 15 trials. The remaining 85
already had it right. Neither veto changed this. 51.08b and 51.11b
remained correctly distinct in all 100. There were no ties between
the two assignments. The paired reader got the entire set right
in 32 trials, the local reader in 31.

Clearing unsupported bars left an invalid proof in 20 trials.
The last row is a follow-up after that observation. It made
**exactly the same 11,400 decisions** as pairing, with no access to
a neighboring argument. It also made zero errors in the four
replacement trials. This comparison finds **no extra gain** from
the parallel over a local check that preserves validity. The parallel
gives a human reader a reason to revisit the sign and a second
place to check. It supplies no guarantee of authorial intent.

## Reproduce and inspect the handwriting

From this directory use the [132 environment](../132-proof-bars/README.md#reproduce)
and the original page photographs.

```sh
export OPENBLAS_NUM_THREADS=1
python -B score142.py
python -B control142.py
python -B test142.py
```

The optional [review sheet](review142.py) uses the study 136 cropper.
Run `python -B review142.py > "$OUT/columns.html"` with `OUT` set
to a private directory outside the repository. Open the local file
offline. Read the eight columns separately, save the answers, then
open the two page details. The sheet contains no answers. The mapping
is in the script. No new reader has been scored with it.
