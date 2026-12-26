# How far can a reader get on formulas alone?

**For Alice on [H41 and H44](../../../reports/scholar_loop.md).** In the actual 26 restorations, **21** damaged formulas had several mathematically valid one-step repairs. Nearby formulas helped on two units. On pages 24 and 28 they also supplied three very persuasive wrong answers. Each wrong answer was a perfect copy of another formula. In each case the way Bernays *used* the formula distinguishes it from the copy.

The most useful control for an argument reader is a rival that is true, nearby and already familiar. Ask what later step would require this exact reading. Require the reader to name the step before showing the photograph.

[Plan](plan.md) · [Public data adapter](controls67.py) · [Comparator](compare67.py) · [Results by item](counts.json)

## Replaying the real interventions

The [new export](../../../annotations/scholar_loop/README.md) makes it possible to replace the [previous lower bound of four](../66-repairs/README.md) by a count. All 26 source tokens match their public edition addresses, all regenerate the reported damage and every reader's first proposed repair matches the worker's scoring key. There are 11 letters, four bars and 11 connectives. Of the source tokens, 12 are expert transcriptions and 14 are machine readings. All six reserved pages are excluded.

Give the comparator a substantial advantage. Tell it which token suffered one deliberate edit, that the original was a tautology and exactly which changes the experiment allowed. Hide the original, edit kind, altered site, prose, images and readers' answers. Use the [study 66 inverse](../66-repairs/inverse66.py) unchanged. Deduplicate logical trees, retaining the order of the arguments and variable names. These are syntactic answers. The same arrow can be written two ways.

| Evidence or procedure | Result on 26 damaged tokens |
|---|---:|
| Exactly one possible logical tree | 5 |
| Exactly one possible scoring sequence | 2 |
| Unique tree if told the edit kind | 6 |
| Unique tree if told the altered site | 7 |
| Unique tree after a perfect reading of one random disputed mark | 14.65 expected |
| Unique tree after a perfect reading of the mark chosen in study 66 | 21 |
| Alice's full reader restored the scoring key | 26 |

The middle rows are separate simulations. A perfect answer reveals a letter with its bar or a connective. The policy asks where the possible readings give the most distinct replies. It resolves 16 of the 21 initially ambiguous items in addition to the five already unique. On connective edits it resolves 8 of 11 against 8.7 expected under random choice. It still needs work on signs. None of this measures how well an image reader identifies the queried mark.

## Retrieval without a photograph or a word of German

Score each possible repair by its best match to another parseable formula. Prefer an exact tree, then overlap of compound parts, counting repetitions. Exclude all 26 intervention addresses from all examples. The control gives the reader each of the other ten four-page units in turn. Credit ties by the chance of picking the correct tree uniformly within the tie.

| Choice among the legal repairs | Expected correct trees out of 26 |
|---|---:|
| Uniform random choice | 10.16 |
| Formula fragments from another unit | 12.48 |
| Formula fragments from the same unit | 15.37 |

The local reader made **12 correct unique choices, three wrong unique choices and 11 ties**. Ten ties included the source. The planned aggregate predictions held, but the result depends heavily on where we look. The local advantage was +1.97 choices in c04 and +1.30 in c05. Across the other nine units it was −0.37. Local context beat exchanged context in four units, tied in two and lost in five.

[Exploratory exchange check](exchange67.py) · [Counts](exchange.json). Of 39,916,800 assignments of the eleven sets of examples to the eleven groups of questions, 2,328,972 (5.83%) equalled or beat the observed score. This includes assignments leaving some units in place. The lecture has topics and a sequence, so arbitrary units need not be interchangeable. Treat this as a sensitivity check.

Searching the entire development text for complete logical trees also leaves traps. Among the 21 ambiguous items the source alone recurs in nine, the source and a rival in three, only rivals in two, and neither in seven. This excludes all 26 target locations. Counting normalized signs instead, in each reader's text with its own interventions omitted, 9/26 have a whole-token copy of the answer, rising to 12/26 after merging arrow spellings. These counts cannot tell us whether anyone copied.

## What rescues the three false copies?

[Executable checks](roles67.py) · [Every candidate and survivor](roles.json). These are retrospective explanations of the three wrong unique choices. I picked the links after seeing the answers and consulted the [reader's proof notes](../../../annotations/scholar_loop/ms2930/ledger_control/c07/proofs.md). No target address is among the context tokens. The checks verify what follows **if the specified link holds**. Inferring those links blind is the next experiment.

1. **[24.28](../../../edition/pages/p024.md), instantiate.** The closest match was `A → (A ∨ B)` on 22.07. But the next expression begins `u ∨ (u → f)`. Only one of four candidates can produce that expression by consistent substitution, namely `A ∨ (A → B)`. The outer sign matters even though both alternatives are tautologies.
2. **[28.04](../../../edition/pages/p028.md), identify the axiom being replaced.** The local match was `¬B → (B → A)` from 26.17. The word *entbehrlich* asks which existing formula can be dispensed with. Under the reading that Bernays is dropping an axiom of group I, compare to the [four listed formulas](../../../edition/pages/p022.md). Only `A → (B → A)` of the four candidates is on that list. The [separate proof](../64-replacement/README.md) explains its dispensability given the proposed repair of 28.03.
3. **[28.08](../../../edition/pages/p028.md), read ahead.** An exact match on the very next row gave the wrong answer. Let T be `A → B`. Rows 11 and 12 give `(T → C) → (¬A → C)` and `(T → C) → (B → C)`. If these arise by composing two earlier implications with `T → C`, the pair to look for is `¬A → T` and `B → T`. That narrows five candidates to two. Row 9 already supplies `B → T`, leaving **`¬A → T` for row 8**. Swap the intact companion for the other member and the answer switches. This is a check on a paired construction. One cannot in general infer the original premise just because its consequence is true.

## What if the whole formula is missing?

For [H44](../../../annotations/scholar_loop/ms2930/unread_ledger/HIDDEN.tsv), omit every target hidden in the same reader's running text, check all other complete formula tokens by address, and score each arm's first reply. This misses repetitions inside larger expressions and in images. The calculation arm also had the photographs.

| Exact scoring matches | Plain reader | Calculation reader | Both matched |
|---|---:|---:|---:|
| All 48 | 30 | 29 | 28 |
| Four with a complete repeat | 4 | 3 | 3 |
| 44 without a complete repeat | 26 | 26 | 25 |

On the 44 the only strict wins unique to either arm were **one apiece**. With arrow aliases merged the same 44 lack a complete repeat and both arms score 28, sharing 27. Across the whole set both wrote something on 47, agreeing on 42 under that normalization, including 12 agreements against the key. The key has documented transcription issues. Matching it measures restoration, and the sample comes from transcribed rows.

## Next test for the scholar loop

On fresh passages, hold the formula tokens fixed. Give one reader only ordered formulas, another the formulas with German text and a third the same material with the page image. Before showing alternatives, ask each to cite an exact supporting row, specify the relation and predict the missing sign. Swap a companion formula on matched controls and ask whether the proposed relation still holds. Score the reading and its evidence separately, as in the [H47 step review](../../../notes/NOTEBOOK.md). The H41 evidence shows how a damaged text can contain enough redundancy to recover a formula. It gives no rate for recovering Bernays's actual argument under 15% word error.

## Reproduce

Run here with Python 3.10 or later and the repository at the reviewed revision. The scripts use the standard library and the checkout, tested on worker revision [bf420544](https://github.com/JUrban/gb1/commit/bf420544). The public tables and edition are read as data. No readers' generated check programs run.

```bash
set -eo pipefail
python -B -S compare67.py | cmp - counts.json
python -B -S roles67.py | cmp - roles.json
python -B -S exchange67.py | cmp - exchange.json
python -B -S -W ignore::ResourceWarning -m unittest -q test_controls67
```
