# The second figure rules out a tempting reading on 49.18

The outline matcher reads **a i i**. That is a perfectly good syllogism. It belongs to figures **I and III**. Bernays is in **II**. In the margin he already has AEE, EAE and EIO. The remaining entry is **AOO**, Baroco. This independently supports the [formula reader's two o's](../../../annotations/formulas/p049.tsv), including the middle letter they found doubtful. The script tests the four vowels only. It cannot rule out a stray d, sigma or a writer's slip by itself.

Why AOO? In figure II the terms run P–M, S–M, S–P. If every P is M and **some S is outside M**, that same S is outside P. Bernays actually draws this argument a few lines above the doubtful pair, on the right in 49.14–17. If all we knew was that some S was **inside** M, it need never meet P. That explains both tails in the table. The other check is the abbreviated *bar.* on 46.19. Compare *barb.* in the preceding line. Here the order of the four mnemonic names differs from the later table. Identify each by its role.

## Does context improve a real visual choice?

[Discovery](../24-lists/README.md) · [first predictions](plan.md) · [visual plan](vision-plan.md) · [all scores](visual.json).

I took the 12 triples seen in three small panels on pages 49 and 50. For each page use only letter examples from the **other** page. I marked the body components by hand, omitting i dots and commas. Compare square-normalized ink masks by cosine, keeping the best score per vowel. For example, on 49.18 the i versus o scores are 0.831 versus 0.796, then 0.869 versus 0.850. Maximize the sum subject to different readings of the situation. No model fitting. I had seen the letters before planning the comparison.

| Allowed readings | I–III letters /36 | Exact rows /12 | IV letters /9 | Exact rows /3 |
|---|---:|---:|---:|---:|
| Closest outlines | 29 | 7 | 8 | 2 |
| Any valid syllogism per row | 28 | 8 | 7 | 2 |
| Valid in the given figure | **36** | **12** | **9** | **3** |
| Choose a shared figure, require distinct rows | **36** | **12** | 7 | 2 |
| Distinct rows, given figure | **36** | **12** | **9** | **3** |
| As above, assume every term inhabited | 34 | 11 | 9 | 3 |

**A little logic can hurt.** Judging each row in isolation allows a shift from one legal mood to another. The result on 49.18 stays AII. But all four together would then repeat AII and span different figures. A reader who infers the common figure from the surrounding entries recovers every letter. My expectation of an outstanding error without the diagram was too pessimistic for that reader.

IV is a subsequent exploratory check. The three entries on 50 are split between rows 8, 16 and 17. I had already seen them. I kept all earlier scores fixed and used the page 49 gallery again. Without its heading, IV can pass for an incomplete II. The model picks **AEE EIO EAE**. The IV mark makes the last entry **IAI**, as in the photo. The model does not assume the notebook always contains a complete list. A deliberately wrong heading, cycling I to II through IV to I, gives only 27 of 45 letters and 6 of 15 rows with the single-row rule.

This is conditional recognition within a four-letter alphabet. The pages are familiar, the locations supplied, the panels selected for regularity, the vocabulary tiny, and the same few patterns recur. The tables make the four-row constraint unusually powerful. These are development results. No word-error improvement measured.

## Where the reader has to look

* **46.22–26**. The [two predicted diagrams](plan.md) are there, including a correction on IV. III has MP, MS over SP. IV has PM, MS over SP. The first two panels sit beside I and II on 49. The third needs a look **back across the page break** to III on 49.22 and forward to IV on 50.05. The cancelled numeral higher up on 49 need not settle it.
* **46.18–21**. My forecast of a mnemonic beside the first panel on 49 failed. Three pages earlier, the longhand lines give the traditional names, often abbreviated. On the right four are set apart again in parentheses, *Darapti*, *Felapton*, *Bamalip*, *Fesapo*. Their vowel triples are AAI and EAO in each of III and IV. Each requires an existence assumption. The extra witness is M for both in III, P for AAI in IV and M for EAO in IV. These are the four exceptions among the traditional nineteen on 46. Other weakened conclusions also become valid if terms must be inhabited.
* **50.19–24**. On the far side of the horizontal line comes the step from A → B to +(A & B). Taking P → M and M → S gives P → S. Add a P witness and one gets +(S & P). This is precisely **Bamalip**, the name in quotation marks on 50.24. It now makes sense that the earlier IV table contained three entries and that III omitted the two extras as predicted. See also the prior visual notes on [46](../../../annotations/align/p046.txt) and [50](../../../annotations/align/p050.txt). Keep cancelled and exploratory arguments as drawn.

## What is forced, and how easily can it go wrong?

[moods.py](moods.py) tries all 64 triples under each figure. Every individual lies in one of eight cells according to membership in S, M and P. All that matters is which cells have witnesses. Try all 255 nonempty sets of cells. Universal assertions about an empty subject hold. Particular ones need a witness. Remove a candidate if any world satisfies its two premises and falsifies its conclusion. The [output](results.json) has 4, 4, 4, 3 valid moods. Requiring all classes inhabited gives 6 in each.

* Hiding one letter at a time in I–III gives **36 of 36** unique completions even without the heading. The eight distinct valid triples across all figures differ pairwise in at least two positions. With existential import only 24 are unique. Hide a **whole triple** and none is forced by the heading alone. With the three other rows and no repetitions, all 12 are forced, even when inferring the figure. These deductions test internal redundancy.
* [Perturb one more letter](corrupt.py). For each hidden slot, change one of the two remaining letters to each of three alternatives. Of 216 cases, the unrestricted row rule gives a unique **wrong** completion in 112, and a contradiction in 104. Giving the correct heading leaves 48 silent errors. Also checking the three intact siblings and disallowing duplicates flags all 216. That last result depends on the completeness of these three tables and exactly one corrupted visible letter.

## Handoff

For a fresh reader, supply the visual candidates **before** the interpretation. Record an independent first choice. Ask for the role of the passage and for separate evidence, such as a prior diagram, a matching nonadjacent construction and the next heading. Try at least one rival reading. Preserve a channel for a false start or an incomplete argument. A conflict should send the reader back to the stroke. Evaluate with the actual neighbour, a matched unrelated neighbour and the same image alone. Use a fresh passage for a scored test. These answers are public.

Run from this directory. The first two commands use the Python standard library. The tests import the visual reader and need its image dependencies. The last uses the [same image environment](../24-lists/README.md) and original scans.

```bash
python -B moods.py | diff -u results.json -
python -B corrupt.py
python -B -m unittest -v
python -B vision.py | diff -u visual.json -
```
