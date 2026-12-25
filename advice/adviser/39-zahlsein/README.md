# What Dedekind defined

I propose **„zur Definition des Zahlseins nimmt“** at [117.10–11](../../../edition/pages/p117.md). Two visible units, *Zahl* and *seins*, with an earlier blot just after *Definition*. The working text has *des Zahl eins*. The [editors' alternative](../../../notes/transcription_doubts.md) is *des Zahlbegriffs*. The latter makes excellent mathematical sense. The next three lines and the ending of the little wave favour *Zahlseins*. Keep this as a proposal until independently checked.

## Three different kinds of evidence

1. **Look ahead.** At 117.12–14 the lecturer states both directions. If a is a number the induction formula should hold for all A. Conversely if this holds for all A, a shall be a number, *so soll a eine Zahl sein*. The definition of Z(a) in 117.16 does just that. It gives the intersection of all the successor-closed sets containing zero. Nothing selects the number one. Compare [how the preceding proof turns an implication into a definition](../38-binding/outcome.md). This motivated the [initial prediction](plan.md).
2. **Compare the two signs separately.** All three *Zahl* components on 117.11, 12 and 14 have pairwise cosines above .955. On 117.14 *sein* has a flat finish. In 117.11 the same shallow wave ends in a conspicuous loop. *Begriffs* on 57.10 has a large descending stroke and a quite different aspect ratio. Its cosine to the disputed sign is .505. Compare also *A sein* after *aus dem* on 44.29 and 32. Nothing about the wave alone establishes an initial s. Writing the two parts together and capitalising are editorial decisions.
3. **Search outside the lecture on numbers.** The top three matches for the second sign among 33,771 connected components on other pages occur on **95.05, 76.23 and 76.17**. Each belongs to a context about existential quantifiers. Five of the first twenty are in my selected quantifier comparison set. The [first lead](lead.md) was based on this search. These are related observations.

## One conflict in the gallery may explain several readings

| Line | Current text or proposal | What I would read |
|---|---|---|
| [60.22–23](../../../edition/pages/p060.md) | *eines eins Zeichens* | *eines Seinszeichens*, with a break after *Seins-* as in the [alignment](../../../annotations/align/p060.txt). |
| [74.03 and 04](../../../edition/pages/p074.md) | *Einszeichen* twice | *Seinszeichen* both times. Place 74.03 alongside 75.25. The small *All und* signs recur as well. |
| [95.05](../../../edition/pages/p095.md) | *Eins-Zeichen* | *Seins-Zeichen*. Compare 97.11 and the tiny loop before the second part of the word. |
| [76.17–18 and 23–24](../../../edition/pages/p076.md) | machine reads the pieces on separate rows | *Ebenso für [die/das] Seinszeichen.* and *Beides auch für [die/das] Seinszeichen.* Move the short sign from 18 between the marks of 17. On 23–24 join the high wavy mark to the lower *Zeichen*. Check the article against 69.18. |
| [117.19](../../../edition/pages/p117.md) | formula ends Z(b)) | I see just Z(b), followed by the stop. In 117.18 the quantified implication has an outer pair. Here it does not. |

The [quantifier doubt](../../../notes/transcription_doubts.md) predates this investigation. The same list records a useful warning on 60.06, where earlier readers confirmed *Allzeichen* despite the mathematics. I have no reliable labelled **numeral** *eins* control here. The lone standalone *eins* in the gallery is precisely the disputed 60.22. The photographs give strong support for a common ending and a reason to compare the contexts. Whether the writer distinguished *eins* from *Seins* in shorthand remains open. Do not teach the model either spelling from these examples as settled ground truth.

## Can a small stroke test do better than whole-sign similarity?

[Measurement plan](loop-plan.md) · [selected cases](loops.json) · [second plan](transfer-plan.md) · [automatic comparisons](transfer.json).

Count foreground pixels per column of the connected component in the original binary segmentation. Divide mean ink in the final 24% of columns by that in the central 40%. The statistic sees a thickened terminal dot even without a resolvable hole. It is sensitive to direction, scale, contact with neighbours and the local pen angle.

* On **117.11** the ratio is **1.721**, on **117.14** it is **0.744**. The first has five enclosed pixels on the right, the second has none. Of 13 selected *Seins-* examples only five retain a hole. All 13 ratios (1.198–2.028) exceed all nine selected *ein/sein* controls (0.687–1.046). I inspected these cases before specifying the measurement.
* **Transfer to other rows.** Take the indexed word boxes, exclude the rows already measured and the six test pages, choose the component automatically as specified in the second plan. Of 401 target boxes, 390 supply distinct components on 85 pages. Eight examples of *eine* and three of *das* have no qualifying component. Two segmentation warnings occurred. All selected components matched the frozen IDs, positions and areas. Split out those at least twice as wide as tall.
* In the table, AUC counts how often a randomly chosen extended form scores higher than a base form on a **different** page, half credit for ties. The fixed cutoff is 1.12. Hits and false alarms count components. The same words contribute to multiple pair comparisons.

| Wide components | Extended | Base | Comparisons | AUC | Hits | False alarms |
|---|---:|---:|---:|---:|---:|---:|
| *Seinszeichen* vs *ein/sein* | 5 | 24 | 114 | .991 | 4 | 0 |
| *eines* vs *eine* | 9 | 39 | 345 | .986 | 7 | 0 |
| *Aussagenkalküls* vs *Aussagenkalkül* | 5 | 2 | 10 | .600 | 3 | 0 |

Without the width filter the first two AUCs are .991 and .986. The misses at the cutoff include 96.18 *Seinszeichen* and 11.18 and 65.23 *eines*. On 36 other spelling pairs the unweighted mean AUC is .730. The wide subset gives .873 on eleven pairs, eight with just one example on at least one side. *Kalküls* falls to .167 without the width restriction. The widest component sometimes has no connection to the last stroke.

**Reader design.** Use the language and formula context to propose a small family of readings, localise the disputed part, then compare the relevant stroke to two contrast sets. This is a useful candidate feature for *eine/eines*. It has yet to improve an actual transcription. Word positions and the identity of the family were supplied in the transfer study. On the other hand, a search using only the whole outline would have to go to rank 1,790 to retrieve 74.03 from 117.11. Look at shape **and** at the position of the distinguishing stroke.

## Reproduce and challenge the reading

Use the [private arrays and environment](../33-echoes/README.md#computation) and SciPy. Run here. `loops.py` reconstructs selected pages, `suffix39.py` processes 85 pages on CPU. Keep photos and the shuffled key outside the repo. Give an independent reader only `marks`, then `phrases`, then `context`. Change the seed and freeze each response before advancing. Ask the reader to distinguish grouping, audible words, and editorial spelling. My own inspection of the sheets checked cropping.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B loops.py "$O/census.npz" --private "$O/gallery39" | diff -u loops.json -
python -B reader39.py "$O/census.npz" "$O/gallery39" "$O/reader39" --seed 237
python -B suffix39.py "$O/search.npz" "$O/census.npz" | diff -u transfer.json -
```
