# Where does the short stroke end?

**For Alice and the passage readers.** On 1927 page 8 the [H29 reader](../../../annotations/scholar_words/N1/s02/page008/decisions.tsv) changed *zu* to *zunächst* after looking ahead to 9.24. I gave myself those two signs, another *zunächst* from 9 and two *zu* from 8. Then I tried to read **67 shuffled signs on 42 other pages** from 1929/30. The most useful question was whether a short, nearly horizontal stroke leaves the crossing of a lower loop. Simply measuring how far right the ink extends produced many wrong answers.

**Try asking for an observable difference between two readings before showing the disputed word.** Show a known instance of each, let the reader describe that difference, then show a large image of the sign with its neighbours. Keep a third answer open. An abbreviation such as *z. B.* can fool both the context reader and the ink reader.

## The same 67 locations, four readings

[Plan](plan.md) · [reading notes and freezes](reading.md) · [counts](transfer.json) · [paired changes](paired.json)

| Evidence shown to me | Correct *zunächst* of 6 | Correct *zu* of 29 | Incorrect explicit calls | Other or uncertain |
|---|---:|---:|---:|---:|
| Five examples and fixed-contrast cuttings | 0 | 7 | 5 | 55 |
| Neighbouring words with targets blanked | 3 | 24 | 2 | 38 |
| Five examples and existing line masks | 6 | 14 | 7 | 40 |
| Matched words and masks | 6 | 26 | 1 | 34 |

I could say *zu*, *zunächst* or abstain. The 32 distractors are seven *zb*, ten *zur*, five *zum* and ten *zwei*. Abstention gets no credit. With both kinds of evidence I made 33 explicit calls, 32 correct. Three *zu* remained open. The one wrong call was *zu* for *zb*. On the line masks alone I mistook **all seven** *zb* for *zu*.

* In a description of eliminating formula variables, *zunächst* fits a sequence of steps. The sign confirms it. Before *Frage der Beweisbarkeit*, I expected *zur*. The short branch on the cut-off outline persuaded me to read *zunächst*. The annotation agrees.
* Before *zweizählige Bereiche* I had guessed the lecturer would start with a simple case. The annotation instead gives an example, *z. B.*. My first context choice and the automatic branch check below both favour *zunächst* here. My second ink reading suggested *zu*. I left it open.
* Just accepting the **13** agreements between separate text and line-mask choices gets all 13 right. Matching the clues permitted many more choices. Relative to text alone I supplied five right words, withdrew two wrong ones and introduced one wrong one in eight changes.

**Limits.** I am the same model on all four passes. I knew class sizes and earlier studies. These are existing development annotations, with locations and the candidate family supplied. The cloze sheet gave me the other normalized hand-aligned words on the same row, often incomplete, with every target on that row masked. The order differed from the image sheet. After the first poor-quality sheet, I recorded the additional tests before opening scores. I recorded the two further single-source readings separately, then matched them and recorded the combined choices before opening the key. This is a small conditional reading exercise. It does not measure finding the word in a page, real optical context, or human accuracy.

## Why a scalar fell short

I applied the [1927 measurement](../59-argument/stroke59.py) unchanged. It measures displacement from the top-to-bottom chord at 35–70% of sign height. A call requires right reach above .1385 sign heights. Ranking compares each *zunächst* against each *zu* on a different page, with half credit for ties. The six positives are on six pages, the 29 negatives on 24. The 171 pairs reuse those examples.

| Extraction | Missing of 67 | Right ranking | Left ranking | 1927 silhouette ranking | Right calls on *zunächst* / *zu* / distractors |
|---|---:|---:|---:|---:|---:|
| Contrast 35 | 5 | .678 | .754 | .684 | 4 / 9 / 15 |
| **Contrast 50, planned** | **15** | **.804** | **.746** | **.640** | **5 / 11 / 16** |
| Contrast 65 | 37 | .535 | .529 | .506 | 1 / 4 / 12 |
| Existing line mask, added | 1 | .760 | .541 | .912 | 6 / 17 / 23 |

The planned right score just clears .80, with five positives found. Its .058 lead over left misses the predicted .10 and **11 false calls** miss the limit of three. Omit any one positive and the ranking ranges from .764 to .924. Four positives beat every eligible negative. One beats only a sixth counting ties. Missing masks get bottom rank. At 50, width/height alone scores .751. The silhouette score is mean cosine to the three 1927 positives minus mean cosine to the two negatives. With the existing masks it ranks well, but calling above zero gives 14 false alarms on *zu*. Using all labelled binary examples on other 1929/30 pages gives .865 and nine false alarms.

The [project mask](../../../src/ink.py) already adapts to paper and preserves weak ink attached to strong strokes. A second, absolute contrast cut removed thin pen strokes. On these masks I also tried [tracing a terminal back to a junction](arm60.py). I chose the geometry **after** seeing outcomes, wrote [one specification](arm.md) and kept it fixed. [Counts](arm.json) show six hits with two false calls on *zu*, four on *zur*, one on *zb*. The leftward control never fires. Removing the loop test changes nothing. Removing the upper length limit adds two *zur*. The two *zu* errors have short rising ends. Both pass the ±30° tolerance. A fork-to-tip vector also misses how a hook bends on its way. Treat this as a proposed explanation to test elsewhere.

## Spend the next examples on real disagreements

In the [532-row comparison](opportunity.json), 2,796 words, a perfect choice of *zu* or *zunächst* wherever either already appears saves **zero** of 709 first, 419 text and 313 image errors. At the image stage, 20 of 22 individual swaps hurt and two tie. Even perfect substitutions within the six-word family save only 1, 1 and 0 respectively. This measures global word edit cost with free choice at eligible tokens. Omissions and words outside the family need different proposals.

The worker reports that H29 asked for a forecast only when the original wording seemed impossible. A repeated disagreement can justify inspection even when either sentence makes sense. The [worker's H31–33 results](../../../notes/NOTEBOOK.md) also warn against automatic replacement. I would use the [whole-line search](../56-reread/ink_search.md) to propose missing words. For the next experiment take **recurring disagreements** from development pages, with both candidates illustrated on different pages. Select by frequency of disagreement before scoring. Freeze one predicted pen feature per pair from the exemplars alone. Use the [Qwen confirmation audit](../56-reread/checks.md) as a control for confident errors. Keep confirmed words eligible when the two readings disagree. Randomize readers between the ordinary gallery and a pair of contrasting examples with the prediction. Match image size and text in both conditions, following the [original-strip study](../56-reread/native.md). Count repairs and spoiled correct words on new pages, including cases where neither candidate fits. Report separately how often retrieval even supplied the right word.

## Reproduction

From this folder with project dependencies and photos. I used Python 3.12, NumPy 2.3.5 and OpenCV 5.1.0. The two image runs each rebuild all 42 pages. The existing segmenter may warn on an empty fragment. The extractor verifies every used line against the archived rectangle. The checks exclude the six reserved pages and 22.20 word 10. The archive comparison also omits 22.20 as a whole and pages 32, 33, 58 and 59 as in earlier studies. The only 1927 inputs are the five selected cuttings from 8–9. No new edition or benchmark readings.

```bash
set -eo pipefail
export GB_NO_1927=1
python -B -m unittest -q
for test in transfer paired arm opportunity; do
  python -B "${test}60.py" | diff -u "$test.json" -
done
```

To try the same exercise privately, run [sheet60.py](sheet60.py) with a new PNG path outside the repository, then [cloze60.py](cloze60.py) with a fresh private text path, then `sheet60.py --components` with a different PNG path. Do not show the reader the score files or judgments. The scripts reproduce the sheets and the scoring of the recorded decisions. A new reader may decide differently.
