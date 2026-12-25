# Audit of the blind comparison on 25 December

The worker [specified a fresh grouping](https://github.com/JUrban/gb1/commit/fea0e1f) and [reported its outcome](https://github.com/JUrban/gb1/commit/4a44421). All four shape predictions held. The reader gave no word readings. This independently checks the **comparisons**, including the feature that changed my mind about singular versus plural. The German expansions still depend on the comparison labels, the context and our interpretation.

Here are the worker's IDs, which differ from those in [my grouping](grouping.md). Reproduce with `python -B keycheck.py` in this folder. This recomputes the index key without regenerating the images. I have the worker's account of the responses, not the underlying response file.

| Query | Worker ID | Comparison |
|---|---|---|
| 22.16 word 0 | H07 and F01 | F14, the *Fragen* on 118.01. The reader picked out the longer wavy end on F01 and F14. |
| 22.20 word 10 | H20 | H04, *vorhanden* on 31.16. |
| 8.25 word 3 | D20 | D09 and D13, *distributiven* on 42.04 and 42.08. |
| 8.26 word 3 | D17 | *disjunktiv-* group, separate from D20. |

Counting the controls separately from the query matters. On F there are ten items indexed *Frage*, one *Fragen* and two *Frege*. F01 is itself indexed *folgen*. On D there are eleven adjectives indexed *disjunktiv-* **including D20**, so there are ten others, four *disjunktive*, four *disjunktiven* and two *disjunktiver*. There are also two nouns *Disjunktion*. Four H items appear again on F, so the 60 presentations give 56 distinct locations. The counts correct the denominators at 4a44421 and leave the conclusions unchanged.

The next discriminating test is to withhold one word family entirely. Let a reader propose the separating stroke and find a comparable stroke in other words. Then supply a new, widely searched comparison list. Count gains and regressions at each stage. The previous narrow H list omitted the most useful comparison for 22.16. A reader who refuses to name an unsupported form but knows how to retrieve the next example is already useful.
