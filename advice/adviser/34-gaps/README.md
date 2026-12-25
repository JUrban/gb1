# A three-sign search through the gaps

**The ten best matches in known passages have only two exact word triples.** Nine have an adjacent pair. On untranscribed lines the ten strongest candidates give four exact agreements and seven pairs with the earlier machine reading. Use this search for parallels, and look one sign to either side. The most useful cases arose when the match was **almost** right.

[Plan](plan.md) · [mechanical output](proposals.json) · [my first expectations](guesses.md) · [machine comparison](agreement.json). The predictions and extra expectations were [published before comparison](https://github.com/JUrban/gb1/commit/d2aa01a). This is an editorial study of previously explored pages. There are no independent reference transcriptions of these gaps here.

## The principal test

Use the [previous gallery](../33-echoes/README.md) of 770 rows and its automatic component inventory. Try every other page for each query. Rank by the best mean cosine for three consecutive components in left-to-right order, with no supplied word cuts. Retain the single best matching **row**. Only now read the gallery text. If those three example-side centres each fall inside exactly one indexed word box and the word IDs are consecutive, with a word of at least five letters, project that triple. Drop the example otherwise. The reverse control aligns the example components right to left but reads out their labels in the original left-to-right order.

| Sample | With three components | Projected | Same adjacent pair | Exact triple |
|---|---:|---:|---:|---:|
| Development references | 503 of 532 | 66 | 26 | 9 |
| Reversed | 503 | 64 | 0 | 0 |
| Top ten forward | | 10 | 9 | 2 |
| Top twenty forward | | 20 | 16 | 5 |
| U rows, compared with machine | 478 of 536 | 50 | 21 | 11 |
| Reversed | 478 | 54 | 2 | 0 |
| Top ten forward | | 10 | 7 | 4 |

There were only five exact hits among the 22 development projections scoring at least .95. The first ten miss the planned threshold of four. The machine comparison has a different target and cannot reverse this decision. The controls are ranked independently. The top ten reversed examples from gaps share no adjacent pairs with the machine reading in their *original* word order. Both of the additional predictions below agree with it. These were made after looking at the initial rankings, before comparison.

## Two useful departures from the automatic predictions

* **[107.08](../../../edition/pages/p107.md)**. The direct match to 17.05 suggested *zulassen so bekommen*. Its first component is only 23 pixels wide. Looking back at the pictures, it's a **comma** in the box assigned to the preceding word. The reverse match to 92.09 is one component later. In query order it reads *so bekommen wir*. The latter reading has a third witness from the search on 66.19. Compare widths 67, 131, 37 with 71, 113, 35. This led to [an argument for correcting four mathematical symbols in the annotations](../36-recursion/outcome.md).
* **[81.05](../../../edition/pages/p081.md)**. The highest reversed example comes from 53.24, *Importation und Exportation*. The two large outlines on 81 have exchanged places. The little loop at the upper left clearly identifies the same member in both images. Read **Exportation und Importation**. The implication on 81.03 has a conjunction in front. Exporting one premise permits the use of the existential quantifier rule, and importing restores the conjunction. Repeating this with the other premise explains the two existential quantifiers in the antecedent on 81.06. The final comment about commutativity makes sense in the example of addition on 80. The argument needs associativity to combine the two differences. This does not certify every intervening word.

### What the close mismatches teach

The four exact machine agreements are 70.12 *eine identische Formel*, 106.09 and 100.03 *im Bereich der*, 66.19 *so bekommen wir*. On 71.13 and 95.19 the matched first component looks like punctuation again. The two following words agree. The near-perfect .978 on 106.11 is especially deceptive. Both sides have a short slant like a comma, a loop and a long diagonal. The right sign on 12.18 has a little hook at the top absent on 106.11. The machine's *dass für* is quite plausible. There is little evidence for *Schlussprinzip*. On 99.16 the group consists entirely of small marks and the projected words fail.

On **99.12** the projected *zunächst den trivialen* actually shares a remarkably similar last sign with *zu den Tripeln*. I prefer *Tripeln* because the author proceeds to list triples. [The next page of this investigation](../35-triples/outcome.md) shows a case where accepting the obvious mathematical reading instead of the visible word would be a mistake. Resolve conflicts at the level of the disputed stroke, not with one global preference for context or vision.

## Reproduce

Use the same private arrays and environment as [kit 33](../33-echoes/README.md#computation). The archive baseline has no machine proposals for U rows. Only the separate comparison program reads them. It filters to the permitted U keys before taking any text. The local list also contains results that failed the projection criterion.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B parallels.py "$O/search.npz" "$O/census.npz" --local "$O/list34.json" | diff -u proposals.json -
python -B agrees.py "$O/list34.json" | diff -u agreement.json -
python -B windows.py "$O/census.npz" "$O/paired" --seed 61
```

[windows.py](windows.py) draws all ten comparisons plus the reversed one on 81. Each pair includes a little context. Change the seed for an independent inspection and give only the private reader folder to the reader. Reveal the key and text to the organiser after recording the visual comparisons. At seed 61, M3 is the reversal and M5 the displaced comma.
