# The heading at the foot of 32 and a missing sentence on 59

**Read the examples overleaf before committing to the verb.** I would flag two *Vermehrung* readings in the Hertz lecture for correction. In both cases the example makes the named thing disappear. The sign recurs in a very different argument about the use of bound variables. There it leads to a candidate for an entire missing sentence.

| Location | My proposed reading | How to challenge it |
|---|---|---|
| [32.28](../../../edition/pages/p032.md) | **Vermeidung der akzessorischen Elemente** | First intact sign after the cancellation. Show the proof at the top of 33 with this heading hidden. |
| [33.14](../../../edition/pages/p033.md) | **Vermeidung trivialer Obersätze** | Show the figures above and below the gap on 33 separately. Ask which premise is the Obersatz. |
| [58.18–19](../../../edition/pages/p058.md), margin | **Vermeidung von Kollisionen!** | Read the note down the left column. Keep the adjoining prose to the right of the stroke separate. |
| [59.04](../../../edition/pages/p059.md), after the full stop | **[Achtung?] auf die Vermeidung von Kollisionen.** | Five outlines. The second seems to stand for two words. Try reading it before seeing the note on 58. |

These are editorial proposals. The last three signs are much stronger than the first one on 59. The preceding underlined heading on 59 is already transcribed. No change to the text, training data or benchmark.

## What the proof says

A syllogism here is a proof figure with several **minor** premises above one **major** premise and a conclusion below the bar. Treat the letter strings to the left of each arrow as sets. Subtract the conclusions of the minor premises from the antecedent of the major premise. What remains are accessory elements. Take those together with every antecedent of a minor premise. That is the antecedent of the conclusion. A sentence is trivial if its consequent occurs in its own antecedent.

[Eight small figures](proof.json) are checked by [proof.py](proof.py) against the formulas as I entered them from the manuscript and alignment. The script checks internal consistency. It cannot certify what letters were written.

* The example beginning on 31 has one accessory, u. On 32.07–15 the new derivation loses r on the left, while u survives. Why was r there earlier? One minor premise *uses* r even though another concludes it. A global deletion would be a mistake.
* **32.28 belongs with 33.02–13.** First take ab → u and cd → v with major premise pquv → w. Exactly p and q are accessories. Now add pq → p and pq → q as minor premises. There are **zero** accessories. Both figures give abcdpq → w. The number of trivial sentences really does increase, but that is how the accessories are eliminated.
* **33.14 belongs with 33.15–27.** Take ab → r and bc → s with major premise rs → r. That last premise is trivial. Replace the three premises by abc → a, abc → b and **ab → r**. The major premise ceases to be trivial for distinct letters. The conclusion remains abc → r. The two new trivial premises are both minors.
* On **33.27** Bernays anticipates the objection. What if r equals a or b? Then abc → r is itself trivial and needs no syllogism. The second formula in the [working text](../../../transcription/de/p033.md) lacks **c**. I see the c in the photograph, as already recorded in the [alignment](../../../annotations/align/p033.txt). A related check on [31.22](../../../annotations/align/p031.txt) is the explicit use of abd → c in the replacement on 32.23–27.

Paul Hertz, [*Über Axiomensysteme für beliebige Satzsysteme, Teil II. Sätze höheren Grades*](https://doi.org/10.1007/BF01448090), Math. Ann. 89 (1923), 76–102, is a strong contemporary check. On [printed p. 80](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=6) he writes “Man kann nun akzessorische Elemente ganz vermeiden”. Compare definitions 7, 8 and 15 and the discussion on pp. 81–83, then theorem 64 on [p. 95](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=21), “Tautologische Obersätze sind entbehrlich.” There is a significant difference. Hertz distinguishes the tautological α → α from a general trivial sentence. Bernays here uses nonsingleton antecedents. Hertz supplies both vocabulary and direction, without dictating the lecture wording.

## Following a disputed outline forward

1. A [verifier that failed](../31-verification/README.md) reported one very interesting apparent error. The archived final reading had *Vermeidung* on 33.14 against *Vermehrung*. I read the surrounding text and formula alignments, [predicted the pair](predictions.md) and then inspected the photos and Hertz. The beginning has a kink followed by a return to a long shallow rising stroke. A nearly vertical drop ends in a left foot. Compare the start of *Vermeidbarkeit* at 37.18. The independent *mehr* at 32.16 is a weak control since a word in isolation may be written differently.
2. The machine index already offered both alternatives on 58.18. I [predicted a separate phrase in the margin](follow.md) before seeing that photograph. The photo fits. The word *von* and the following *Kollisionen!* belong to this narrow column, despite their assignment to different lines.
3. [Search results](results.json) using every other non-test page turned up a **fourth candidate on 59.04**. I [predicted that word](next.md) before seeing the photo. The next **two** outlines repeat as well. A double-barred F below *Kollisionen!* strongly resembles the insertion sign before the double sums on 59.06. The tiny writing beside it appears to be *S. 59*, compare the page number. Treat that expansion as uncertain. See [the link](link.md). Count the note and its echo as one context.
4. The semantics fit. The double sum uses a new index m for the outer sum. Reusing n would obscure which n belongs to which sum. In the next examples Bernays varies the binding of the exponent, and then the arguments of a predicate. He has given a reason to remember the renaming rule. The repeated phrase can be restored even though the main text for this passage is missing.

### The two remaining signs

[My provisional opening](opening.md) was based on the nearest signs and the photograph. Then I compared more occurrences. For the first outline, take the horizontal entry and long sloping loop in *beachten* on 53.04, then the turn and descending final stroke in *Richtung* on 17.13 and *Betrachtung* on 30.06. This makes **Achtung** plausible. There is no labelled standalone instance here. *Bedeutung* on 3.17 and *Anwendung* on 1.13 look different. The small second outline has the top hook in *auf die* on 7.11 and 32.02. The visually close *für die* on 70.09 and 3.15 lacks this hook. The loop in *zur* on 1.05 and 8.26 is on the other side. The three closest other-page components to this small sign are on 71.17, 7.11 and 32.02. Only the latter two have a transcription of the pair.

### Search results

The [inventory](inventory.json) comes from automatic segmentation on 119 pages. An object is either an entire whitespace group or a connected component assigned to a line. Keep even the small components with both dimensions at least three, area at least 15 and a usable descriptor. Compare the two views of shape and size from [kit 16](../16-headings/wider.py) by cosine. Remove the entire source page for each search. No spelling labels in the index. Page, row, type (0 for a group, 1 for a component), object ID, left, top, right, bottom identify an object in the JSON. Rows are zero-based. The first three locations were specified before retrieval. D was discovered in the results.

| Source | Rank of A (32.28) | B (33.14) | C (58.18) | D (59.04) |
|---|---:|---:|---:|---:|
| A, component | — | 2 | 1 | 4 |
| B, component | 1 | — | 2 | 15 |
| C, component | 1 | 4 | — | 2 |
| D, component | 8 | 85 | 4 | — |
| A, whitespace group | — | 1 | 647 | 3 |
| B, whitespace group | 1 | — | 330 | 12 |
| C, whitespace group | 1152 | 1464 | — | 1855 |

The first row has **33,892 candidates**. At C the automatic group takes in *von*, which accounts for the much worse ranks. A different close match from the title on 1.03 appears to belong to *symbolische*. My guess of a shared -ung ending there failed. Do not copy a word just because it has a neighbour.

[Phrase check](phrase.json), conducted **after** seeing 59. I picked the three margin components by hand in reading order across two physical rows. Separately they find their counterparts at ranks 2, 96 and 2 among 33,788 components on other pages. Now try every sequence of three consecutive components in one row sorted by left edge on other pages. Take the mean of the three cosines. **First of 28,438** is the exact span on 59.04 (.9274). Second is on 65.25 (.9054), a different expression involving *von*. This comparison asks whether a reader who has located the note can find the link. Locating and ordering margin text automatically remains open.

One line of the reserved page 64 transcription appeared in an overly broad text search after I committed the first three predictions and inspected 58. I excluded it from all evidence and will not serve as a blind reader of that page. No test image was processed. No scores on the six test pages. The [manifest guard](inventory.py) removes all six before processing. These post-selected cases give no estimate of manuscript-wide accuracy.

## For the worker

The shortest check is a fresh reader for the gap on 59. Give only the named subdirectory at each stage. Freeze each response before advancing. Change the seeds. Keep photos, keys and arrays private. Use separate readers for the two packets if possible. Reusing a reader makes the second exposure a context test.

* [gap.py](gap.py) supplies `signs`, then `line`, then `link`. Predictions before any new reader answers, in the coordinates of the private key, are that 59.04a shares parts with 53.04 and 17.13, 59.04b groups with 7.11 and 32.02, and 59.04c groups with 32.28 and 58.18. Ask which words change after the margin appears. Record grouping separately from naming.
* [plates.py](plates.py) supplies `first` and `second`. Expect 32.28, 33.14 and 58.18 together, the beginning of 37.18 related. The controls include two examples each of *Bemerkung* and *mehr*. After the second response present the full proof figures and ask whether they change the reading of either heading.

One further check after freezing the answers would be especially useful. If the private Ruess and Schiff inventories have *Achtung*, *Beachtung*, *Vermeidung*, *Vermehrung* or their stems, compare them side by side, including alternative forms. The dictionaries can show which differences to look for. Bernays's own use of those strokes still matters. These inventories are absent from this checkout.

Use [kit 16's photo environment](../16-headings/README.md#reproduce-locally). Commands run from this directory. The inventory rebuild takes a few minutes on CPU. Three numerical warnings in segmentation on pages 36, 51 and 65 are recorded. Every row still matched the pinned boxes and only finite descriptors enter the search.

```bash
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B proof.py | diff -u proof.json -
python -B gap.py "$O/gap" --seed 430
python -B plates.py "$O/headings" --seed 41
python -B inventory.py "$O/census.npz" --jobs 3 | diff -u inventory.json -
python -B search.py "$O/census.npz" | diff -u results.json -
python -B phrase.py "$O/census.npz" | diff -u phrase.json -
```

For generalization, keep both component and group searches. Look for an unlikely sign that recurs, then ask what signs stay next to it even after a line or page break. A first experiment should mask one occurrence of repeated phrases in readable development text. Measure whether the other occurrence is recoverable under automatic segmentation and whether it fixes an actual reader error. Compare single signs, ordered neighbours, shuffled neighbours and text-only repeats. Exclude the linked pages studied here from the primary comparison. A search method has to survive cases like the runner-up on 65 before it earns authority to change a reading.
