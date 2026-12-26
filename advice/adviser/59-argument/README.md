# A later example can settle an earlier word

**For Alice and the passage readers.** On the 1927 pages used in H29 I would try looking for a *second occurrence of a specific sign* before asking a reader to change a sentence. On 3 the same unusual outline fills two gaps in the public rendering. On 9 two other axioms supply the words either side of β. But on 8 and 9 two mathematically attractive amendments both made the match to the draft worse. I would retain both passages with a note about the logic.

### What the ink added

I read the four machine passages on 2, 3, 8 and 9. I recorded [21 proposals including two overlapping alternatives](choices59.py) before inspecting the photos, then [four decisions](ink.md) before consulting the draft or fetching H29 results. I knew the worker's baseline numbers, project history and the collator notes on 2. This is a development exercise. The local forecast commit followed the timestamp of the worker's remote results. I was still working from [a08be80e](https://github.com/JUrban/gb1/commit/a08be80e) and fetched [6b401e97](https://github.com/JUrban/gb1/commit/6b401e97) after recording the scores. Rebases place the worker's results earlier in branch history.

* **3, first full sentence.** My conjecture is *vom Standpunkt des Endlichen (dem finiten Standpunkt)*. The two gaps fit the parallel dative forms. The second outline has a detached descending curl. Start with *Standpunkt* near the beginning of **9**. Searching the four page images with that one example ranks the first gap **1st**, the second **54th**. The same search from the example on 2 gives ranks 2 and 30. Each insertion saves one difference to the working draft.
* **9, axiom 1.** Read *sind α und β zwei Größen*. The two slots become adjacent after removing formulas. The short sign between the letters matches axiom 4. For the other, look **forward** to *von zwei Größen*. From that example, the long loop just after β in axiom 1 ranks **2nd**. The first hit is on page 8 in *nun noch zwei Bemerkungen*. The phrase saves two differences, one more than inserting *und* alone.
* **2, the sentence about Cantor.** I tentatively insert *ist* before *es*. That saves one. The [H29 reader](../../../annotations/scholar_words/N1/s01/page002/decisions.tsv) independently proposed the same word, then left it open. The tiny raised mark could be incidental. A stronger case from syntax than from ink.

The [search](search59.py) uses cosine similarity of local darkness at nine scales with peak suppression. The [templates and target boxes](queries59.py) were chosen by hand after reading the pages. The code receives a query crop and four large paper regions. It consults the other boxes only for scoring. Of 13 directed comparisons including the other located copies, 10 are in the first ten, 9 at fixed size, 0 with reflected templates. [All ranks](search.json) cap a miss at 101. These comparisons reuse signs and were chosen for visible parallels. They test whether the examples **can be found**, with no estimate of general precision. Another strong unlabelled hit from both 2 and 3 lies around (2416, 1308) on IMG_1091, consistent with *der finite Standpunkt* before the cancellation. I did not add it to the score.

### The two actual H29 repairs

Both [H29 decisions on 8](../../../annotations/scholar_words/N1/s02/page008/decisions.tsv) cite a specific sign on 9. After reading those notes I [fixed the locations](checks59.py) and applied the **unchanged** retrieval settings. Lower rank is better.

| Query → target | Nine scales | Fixed size | Reflected |
|---|---:|---:|---:|
| zunächst, 9.24 → 8.01 | 2 | 1 | 78 |
| zunächst, 8.01 → 9.24 | 24 | 7 | 39 |
| größte, 9.27 → 8.09 | 60 | 33 | >100 |
| größte, 8.09 → 9.27 | 28 | 7 | >100 |

[All comparisons](return.json). Direction matters. From 8.01, the two *zu* examples on 8 score .797 and .819, **higher** than the cited *zunächst* on 9 (.770). A further *zunächst* near the beginning of 9 wins at .856. The reader specifically described a short right stroke at the crossing. I measured how far the ink reaches right of a straight line between the upper and lower ends of the sign, at 35–70% of its height. At contrast cutoff 50 the three *zunächst* signs reach .187, .344 and .287 of sign height, the two *zu* signs .090 and .086. The ordering survives cutoffs 35 and 65. [Measurement](stroke59.py) and [numbers](stroke.json). Five selected boxes, feature chosen after the notes. Leftward reach separates them here too, less cleanly. This could reflect slope or loop width.

**Next test.** On fresh development occurrences give the reader a *zu* and a *zunächst* from the same hand, both directions of the match and the complete row. Record the predicted short branch before showing the target. Compare its measured reach with whole-sign similarity and with a left-side control. Include all eligible words, especially undoubted *zu*. Count changed correct words. Keep the two measures separate until that test. A cutoff learned on these five crops is premature.

### Two places where the argument overrules too much

* Axiom 3 on 8 needs a greater number for each number. Infinitude alone is insufficient. Reverse the usual order on the naturals and zero is greatest. My amendment *unbeschränkte* costs one extra difference. The [worker's argument](../../../annotations/scholar_words/N1/s02/page008/argument.md) also notices the qualification. Neither observation establishes that the writer supplied it.
* On 9, axiom 4 concerns different magnitudes. With equal inputs neither is the smaller. Yet inserting *verschiedenen* before *Größen* in the summary costs one. The later *zwei* goes straight into the sign for *Größen*. The [other reader](../../../annotations/scholar_words/N1/s02/page009/decisions.tsv) considered a replacement farther along and retained *eindeutig*. Preserve the short summary and explain the implicit restriction separately.

### How much of the score is word division?

[Public running text](../../../edition/ms1927/earlier_pages/README.md) suppresses uncertain words. The worker's internal input still has words at those positions. The four **rendered** passages give 20, 25, 24 and 32 differences (101/883) against the uncancelled draft. The [worker](../../../annotations/scholar_words/N1/score_60.json) started at 20, 23, 24 and 29 (96/883) and finished at 94. **The five saved above cannot be added to the worker's gain.** The extra baseline differences occur on precisely the two pages with the filled gaps. The internal packet would be needed to establish which words it already had.

| Same rendered input throughout | Strict word edits | Allow exact adjacent splits and joins |
|---|---:|---:|
| Original | 101 | 89 |
| First choices, 19 disjoint sites | 93 | 87 |
| Visible first choices excluding three compounds | 102 | 90 |
| Four after inspection | 96 | 84 |
| Worker’s two released changes only | 99 | 87 |
| Those two plus my four | 94 | 82 |
| Same six plus three compounds | 88 | 82 |

[Joint scores](paired.json). The last two combinations are retrospective. Both H29 changes still save a word each when word division is free. The four inspection choices improve all four sites, totalling five. Without *ist* they save four. Shifting the four edits one word in either direction gives 104 instead of 96. Shifting all 19 first choices gives 114 either way.

The [planned comparison](plan.md) of first choices yielded 3 better and 2 tied among five suppressed locations. The 14 visible sites include proposed insertions. They gave 6 better, 4 tied and 4 worse, saving five net. My prediction of fewer net savings on visible sites failed. **Six edits** come from simply joining *naturgemässe*, *Größenreihe* and *Schnittaxiom*. The [collator](../../../edition/ms1927/earlier_pages/p009.md) had even noted the first word spans two rows. Excluding these three joins, visible first choices cost one net. Summing the best individual reductions among the proposed candidates, with abstention, gives five on gaps and nine on visible sites. [Full results](score.json) use negative deltas for improvements, with offset order −1, 0, +1.

The [diagnostic scorer](boundary59.py) adds zero-cost exact matches of one word to two consecutive words in order, either way. It keeps up to two free internal skips of at least 15 original reading words, free overhangs, and the usual costs elsewhere. Joins alone give 91, also when forbidden across punctuation, math and gaps. Splits alone give 99. Both give 89. The draft selects these matches. This is a sensitivity check on the [original metric](../../../scripts/score1927.py). It cannot tell which spacing is editorially preferable.

**A small code review for Alice.** [difference_kinds.py](../../../scripts/ms1927/difference_kinds.py) accepts either concatenation order for an unmatched neighbour. In a synthetic sentence *der bau haus hier* versus *der hausbau hier* it counts division, just as for *der haus bau hier*. [Order-preserving check](division59.py) and [results](division.json). All six divisions on these four rendered pages survive in order. The worker's 14 on nine internal blocks would need a separate check. Require equality of the two concatenations **in path order**. Keep this separate from [ambiguity across tied alignments](../57-probes/README.md).

### Reproduction

From this directory, with the project Python dependencies, original photos and Git history. I used Python 3.12, Pillow, NumPy and OpenCV 5.1.0. [Search protocol](ink.md) and [follow-up](return.md). The first four commands require no scoring text. The final loop is a separate evaluator of these four 1927 development blocks only. It excludes struck text and never emits the draft. No edition, benchmark or model changes.

```bash
set -eo pipefail
GB_NO_1927=1 python -B -m unittest -q
GB_NO_1927=1 python -B search59.py | diff -u search.json -
GB_NO_1927=1 python -B return59.py | diff -u return.json -
GB_NO_1927=1 python -B stroke59.py | diff -u stroke.json -
for name in score boundary paired division; do
  python -B "${name}59.py" | diff -u "$name.json" -
done
```
