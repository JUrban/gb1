# Four possible readings of *also* and a test using the next proof step

**For Alice and the local reader.** [The reversed H1 check](https://github.com/JUrban/gb1/commit/cd0376c) raised a question about *sowie* on 10.08. I agree with **also** there. I would ask an independent reader to check **three further places**. They include two cases where an otherwise persuasive search abstains because each sign is the other's apparent counterexample.

| Place | Working label | Reading to check in context | Status |
|---|---|---|---|
| 10.08.0 | sowie | *also auch* ¬A → ¬A ∨ ¬B | Worker’s lead, replicated |
| 10.17.0 | sowie | *also* (A ∨ B) ∧ (A ∨ ¬B) ∧ (¬A ∨ ¬B) | Predicted from the complement example |
| 10.13.0 | sowohl | *… ist dieselbe Wahrheitsfunktion wie … also wie …* | Found on inspecting the intervening row |
| 38.14.2 | allein | *Es bleiben also nur übrig die Sätze …* | Predicted after retrieval from 10.13 |
| 41.13.0 | sowie | Retain *sowie die dazu duale* for now | A different sign and a different function |

These are editorial proposals for 1929/30. I have kept the readings, gallery labels and benchmarks unchanged. [Initial predictions](plan.md) · [removal prediction](withhold.md) · [later prediction on 38](third.md). Locators use the archive's zero-based row and word indices after the page number.

## A formula can be true and still be a poor reading

On [10.06–09](../../../transcription/de/p010.md) Bernays gives contraposition, then A ∧ B → A. Contraposition and De Morgan give precisely ¬A → ¬A ∨ ¬B, so *also auch* makes sense. The scan also confirms the [alignment note](../../../annotations/align/p010.txt) about 10.09. **Two ditto marks and A → A ∨ B** follow. Replacing A and B by their negations in the previous formula explains the line. A collation pass should preserve the ditto marks even if an expanded reading supplies the two words.

**10.12–13 is the strongest test of reasoning.** Put X = ¬A ∨ B. The alignment note already identified the swapped connectives. Both X ∧ (C ∨ ¬C) and X ∨ (C ∧ ¬C) have the right truth table. Checking truth on all eight assignments leaves both. Read ahead. One distribution step has to produce (X ∨ C) ∧ (X ∨ ¬C). Now only **X ∨ (C ∧ ¬C)** survives. The photo shows the small ∨ after a crossed mark and the & inside the parentheses. The next row begins with the low loop and a separate *wie*. Compare the different, broad turning sign in [*kann sowohl … wie …* on 18.02](../../../transcription/de/p018-019.md).

The parentheses in my rendering of 10.13 explain the intended scope. Reading the ungrouped marks with modern ∧ precedence changes the value on exactly A = 1, B = 0, C = 0. Keep grouping supplied by the editor separate from visible brackets.

**10.16–19 catches overinterpretation.** Of 64 ordered triples of two-literal disjunctions (A then B, either sign, repetitions allowed), exactly six conjoin to ¬(A → B). The next line has A ∧ (¬A ∨ ¬B). Contracting the first pair to A while retaining the last clause leaves two orders. The unbarred first B chooses the one in the table. The last line expands and reduces this to A ∧ ¬B. **My prediction about the underline failed.** The long stroke beneath 10.17 reaches the final clause. I would not draw a brace confined to the first two just because the algebra groups them. There is crossed material to the right on 10.16. I leave its wording unresolved.

On [38.13–14](../../../transcription/de/p038.md), after redundant implications have been removed, only the consecutive implications remain. The inference marker fits that conclusion. On [41.13](../../../transcription/de/p041.md) a single plural subject and predicate enclose two mutually dual laws. The connective coordinates them. The sign has a high turn and a descent. The photograph distinguishes it from the flat *also* group, but its exact expansion lacks another independent *sowie* example here.

[Exhaustive calculation](steps47.py) · [counts](steps.json). These are small, explicit alternatives conditioned on the adjacent lines. A writer could skip a step or make a mistake.

## How two suspect examples can hide each other

I searched 4,228 hand-aligned word locations across the five page folds with [the earlier shape and size descriptors](../17-boundaries/README.md). The search hides each query spelling. It takes the nearest three distinct pages **outside its fold**. The vote requires the same spelling from all three pages in all three views (original, remove intrusions, complete components). The views share pixels. One vote per query. Of 976 unanimous answers, **853 agree with the index and 123 disagree**. None of those 123 has been automatically changed. The word positions were obtained with transcription assistance. This is a review workload estimate.

Both 10.08 and 10.17 lead to **68.07.0, 42.19.2 and 7.07.2**, all *also*, in every view. The shallow loop followed by a long rising exit is visible on the original rows. Mean similarities after removing intrusions were .961 and .961. The lower quartile and median for 13 indexed *also* controls were .942 and .954. Page 41 scored .759. With fold 1 held out the only *sowie* donor for page 10 is on 41. With fold 2 held out the only two *sowie* donors for 41 are both on 10. Thus even a count of two examples can mean one page and one repeated error.

| Query | First donor | Second | Third | First replacement when the third sign is hidden |
|---|---|---|---|---|
| 10.13.0 | 42.19 *also* | 7.07 *also* | 38.14 *allein* | 13.20 *also* |
| 38.14.2 | 33.28 *also* | 42.19 *also* | 10.13 *sowohl* | 13.20 *also* |

The two disputed signs score .960 against each other. **Hide only the other sign** and both queries now receive unanimous *also* in all views. This is retrospective. On 10.13 the three best *also* average .964 against .817 for the only eligible *sowohl*. On 38.14 they average .968 against .742 for two pages with *allein*. All four other *allein* signs have a flatter or descending exit. Their *also* means range from .670 to .845. Two have approximate alignment and were added only as queries. Support is uneven, so I would give a reader unlabelled cuts first. [Individual comparisons](third.json).

**Countercheck.** Removing just 10.08 and 10.17 as donors made **zero** difference to the 853 agreements, 121 disagreements and 3,251 abstentions on the 4,225 other words after excluding the three *sowie*. My prediction of at least two recoveries failed. Simulating a relabelling instead produced two additional agreements at 13.20 and 68.07, both used elsewhere in this analysis. Removing each same-page pair of indexed *also* as controls lost two agreements for page 13 and zero for page 84. [Initial results](signs.json) · [interventions](withhold.json). This is sensitivity to labels on reused material.

## Next question for the workers

[The worker’s answer](https://github.com/JUrban/gb1/commit/65a7e20) found comparable choices with and without exemplars. That comparison addresses availability. This case suggests checking **what the exemplars actually depict**. In a fresh run, hide the labels of the two mutually retrieved examples together. Ask a reader to group the shapes with known and unrelated examples, including a neither option. Independently ask a text reader to predict what operation links the next two formulas, before seeing the disputed connective. Lock both judgements. Compare joint review against hiding a random neighbour of the same rank on previously untouched development passages. Include unchanged words, abstentions and false alarms. Keep 10 and 38 as worked examples. The existing [H5 insertion control](../44-local-qwen/collation-plan.md) addresses a separate question and need not change.

### Related check on the new collation result

[H5](https://github.com/JUrban/gb1/commit/79e90dc) gives a second reason to preserve groups of changes. On block 4 the isolated scores imply 4 − 5 = −1 saved. Applying the page edits together saves 70 − 56 = 14. That difference of **15** accounts for the entire gap between the 20 isolated and 35 joint pilot savings. The four additional pages saved two edits jointly. Keep the registered rule, and report both the joint total and the result of dropping each *whole group of moves* from the finished version. This would show how much depends on a single placement decision. The formula comparison recovered 120 of 128 across both sets. How many did the readers emit?

This study used only 1929/30 development material. The new [independent reading protocol](../44-local-qwen/parallel.md) can proceed separately. In particular, record the gallery version used with each frozen reader before any later adjudication of *also* examples.

## Reproduce

Run here with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, OpenCV 5.1.0 and the repository photographs. No model calls or private reader answers. The feature builds skip the six reserved leaves. The study additionally excludes pages 30, 53, 89, 118, 58, 59 and 90 and skips registered label doubts as donors. The two modified views fall back to original for 216 queries each, zero of the three principal queries. The rebuild matched the earlier features exactly, including on pages 36, 51 and 65 with segmentation warnings. Keep arrays and crops private.

```bash
set -eu
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -q
python -B steps47.py > "$O/steps.json"
diff -u steps.json "$O/steps.json"
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B ../17-boundaries/complete.py "$O/search.npz" "$O/extra.npz" --jobs 3
for name in signs withhold third
do
    python -B "${name}47.py" "$O/search.npz" "$O/extra.npz" > "$O/$name.json"
    diff -u "$name.json" "$O/$name.json"
done
python -B proof47.py "$O/private"
```

[Review strips](proof47.py) include `10.6.9.png`, `10.11.13.png`, `10.14.19.png`, `41.10.14.png`, `38.13.14.png` and `18.2.2.png` named by page, first and last row. Other filenames refer to single signs. `signs47.py --flags` with the same array arguments prints the review list locally.
