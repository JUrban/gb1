# When all three readings agree on a doubtful word

**Alice, use the [short g01 comparison](trial.md) before a full matched replay.** I found that my [earlier suggestion](../77-support/README.md) overestimated how much the final machine reading would perturb the argument. The ten lexically different rows include just two differences in the logical cues I tested. Both are disputed readings. On one of them the ink favors the machine over the working transcription.

In [H65](https://github.com/JUrban/gb1/commit/13b6a38e), none of the 14 original page objections came back after mending. Seven of the 14 had a condition reported elsewhere in the notebook. All five overall verdicts still had gaps. H66 tests how often the objection disappears even without mending. The comparison here asks a different question. Does changing the words give the reader a materially different premise?

## What survives the three passes?

[Plan](plan.md) · [Test](cues79.py) · [All counts and residual addresses](counts.json)

I joined the three [text](../../../reports/correct_a1_lmb_text_v1.tar.gz) and [image](../../../reports/correct_a1_lmb_look_v1.tar.gz) development folds by address, requiring identical optical and reference strings. No reserved pages. For each row take a short ordered list of German cues to negation, scope, condition or modality, claim status and free or bound variables. Preserve repeats and group inflections. Compare with the archived working transcription. These are alarms. A meaning can change without a cue change, especially in a formula. Context can also make an apparent cue irrelevant.

| Stage | Ordinary word edits / 3,247 | Mismatched cue lists on 137 rows with reference cues | Extra lists on 403 other rows |
|---|---:|---:|---:|
| A1 with language model | 951 (29.29%) | 24 | 8 |
| After Opus text | 630 (19.40%) | 15 | 0 |
| After Opus image pass | 491 (15.12%) | 13 | 0 |

The final list matches on **124 of 137** rows that have cues. The text pass resolved 17 discrepancies and introduced zero on this measure. The image pass resolved three and introduced one. Do not read 124/137 as argument accuracy. Even the apparent lexical advantage is modest. Counting exact word forms present in the same row, ignoring order but respecting multiplicity, **20/211** cue words are missing after images (9.5%) versus **280/2,650** other words (10.6%). This last check ignores punctuation and formulas, and counts omissions or replacements separately from additions. Its denominator differs from word error rate.

**My review rule failed.** Flagging any change in the cue list among A1, text and final flags only 22 of 540, as hoped. But it catches **2 of 13** residual differences against a prediction of at least half. A random sample of 22 from the 287 rows with any lexical change would catch 0.84 in expectation. The two hits are 92 r08 (*wenn* to *wann*) and 104 r08 (the transcription's documented *nicth*). Outside g01's twelve unit pages the rule catches **0 of 7** in 19 flags on 470 rows. On only one of the thirteen does any earlier pass have the reference cue list. A final output can inherit the earlier reading without a fresh image judgment on that word.

### Eleven agreements worth interpreting

All three stages give the same cue list on the other eleven differences. On nine of those eleven they change some other wording. The cases are few enough to inspect.

* [60 r06](../../../edition/pages/p060.md) and [95 r04](../../../edition/pages/p095.md) split *All-Zeichen* differently, and [42 r25](../../../edition/pages/p042.md) is a whole cancelled line. Along with the [104 r08 typo](../../../annotations/typos.tsv), these account for four of thirteen. Removing just those four post hoc leaves one flag among nine differences.
* [87 r23](../../../annotations/scholar_loop/ms2930/units/c21/page087/argument.md) contrasts *erfüllbar* and *erfüllt*. The reader asks whether the interpretation is fixed. [120 r05](../../../annotations/scholar_loop/ms2930/argue/g01/answer.md) has a crossed word, *[keine?]*, missing in all three readings. The image reply records the strike. Both need separate decisions about the ink and the inference.
* The other six agreements concern 4 r18 (*müssen?*), 26 r01 (*sofern*), 92 r17 (below), 104 r22 (*Dann*), 112 r01 (extra *dann*) and 120 r18 (*alle*). No automatic corrections follow. For instance, inspect the start of [26](../../../edition/pages/p026.md) together with its brace. Agreement on a list can hide different guesses for the very word that is missing.

## Which word is on 92?

[Ink plan](ink-plan.md) · [Visual comparison](ink79.py) · [Neighbours and validation](ink.json)

On [92 r17](../../../edition/pages/p092.md) the reference has *An Stelle der Axiome nur solche ohne freie Variablen gesetzt werden*. All three passes have *können* where the reference has *nur*. The archived image reply checks *anstelle* and *solche ohne freie variablen*. It skips the modal. A [later page reader](../../../annotations/scholar_loop/ms2930/units/c22/page092/changes.tsv) independently of this study specifically proposed a raised wave without the final downstroke and noted the missing finite verb. Lecture fragments can omit verbs.

I rebuilt [study 32's scan inventory](../32-avoidance/README.md) and used [study 49's component and height rules](../49-agreement/diagonal49.py) at the hand-indexed interval (92, 17, **4** with zero-based word index). Choose the component with largest bounding area whose centre is inside the horizontal interval. Compare shapes with other pages only, excluding test pages, the exclusions in study 49 and listed label doubts. Hold out each query page during validation.

| Two choices | *können* correct | *nur* correct | Vote on 92 |
|---|---:|---:|---|
| Nearest shape | 13/13 | 22/24 | können |
| Nearest mean relative vertical position | 9/11 | 22/24 | können |
| Nearest mean aspect ratio | 8/13 | 24/24 | nur |

The best *können* is 114 r05 (cosine .9517), the best *nur* 88 r01 (.9445). The target centre is 0.574 median neighbour heights **above** the local centre. The means are 0.591 above for *können* and 0.235 below for *nur*. Two examples lack enough neighbours.

**Counterevidence.** Of 4,246 indexed comparison positions the closest is actually *nun* on 18 r07 (.9574), followed by *einen*. That *nun* is 0.362 below its neighbours. Among the four words the page reader considered, requiring a height difference at most 0.5 selects *können* on 108 r13. This extra rule was tried after seeing the miss. It reduces four-way performance from 49/54 to 46/54 including two abstentions. Keep the alternatives in a blind sign test. The comparison supports *können* over *nur* given a known interval and two choices. It cannot make the word certain.

## Implication for the next reader

Both versions still say *ohne freie Variablen*. [90 r18](../../../edition/pages/p090.md) gives the condition for the preceding equivalence. The important experiment is to see whether a reader can use that parallel when the condition itself disappears or contradicts the other page. The [packet builder](packet79.py) isolates those cases from actual archived errors and keeps formulas fixed. It also includes the real A1 miss *mich* for *empirisch* on 90 r25. I generated and checked all five pairs of sheets. No fresh scholar or grader has read them in this study.

## Reproduce

Use Python 3.12 here. Counts and packets use the standard library. For the visual comparison follow the [photo setup](../16-headings/README.md#reproduce-locally), keep the inventory outside the checkout, and set `T` to a private scratch directory there. Without `CENSUS79` the last test skips the image replay.

```bash
set -eo pipefail
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B cues79.py | cmp - counts.json
python -I -B packet79.py | cmp - coverage.json
export CENSUS79="$T/census.npz"
python -B ../32-avoidance/inventory.py "$CENSUS79" --jobs 3 | diff -u ../32-avoidance/inventory.json -
python -B ink79.py "$CENSUS79" | cmp - ink.json
python -B -W ignore::ResourceWarning test79.py -q
```
