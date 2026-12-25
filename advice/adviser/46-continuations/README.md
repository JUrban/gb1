# What can a perfect reader borrow from the next page?

[Plan](plan.md) · [word counts](results.json) · [predictions before comparing the ink](ink-plan.md) · [picture comparisons](ink.json)

**Look for an explanatory sentence first.** On page 108 the machine wrote *für* in a list of kinds of objects. One line down it read *die Paare können Paare …* correctly. That gives a candidate for the missing kind, two samples of its handwriting and a way to check the numbering. On these development rows, simply looking on the next physical leaf found very little to copy.

## How much room did the previous experiment have?

The [worker's paired result through 81a6393](../44-local-qwen/next.md) was 201 initial word errors, 188 after Qwen with a true continuation and 184 with a distant one. The follow-up found very few new spellings repeated from the extra block. I asked a different question. If we knew exactly which tokens to fix, how often was a useful missing spelling present in the block at all?

I recovered all **97 scored rows, 545 words and 201 initial errors**, checking the totals page by page. The public archive contains only clean rows. My primary proxy takes available initial readings at physical indices 0–7, up to 960 characters. **This misses unscored readings that Qwen saw.** Six of 16 blocks offer no qualifying spelling, with different targets affected by the two assignments. Taking the first eight available clean readings instead leaves three empty. Neither test bounds the actual private prompts.

| Source for a perfect borrower | Rows with an offer | Row and spelling pairs | Edits saved | Saved with ≥4 letters |
|---|---:|---:|---:|---:|
| Next leaf, indices 0–7 | 67 | 589 | 2 | 0 |
| Distant leaf, indices 0–7 | 39 | 434 | 0 | 0 |
| Next leaf, first eight available | 87 | 1,384 | 3 | 0 |
| Distant leaf, first eight available | 67 | 1,366 | 1 | 0 |
| Later on this leaf, next eight available | 75 | 1,406 | 5 | 4 |
| Anywhere else on this leaf | 94 | 3,567 | 9 | 5 |

One offer is one distinct run of at least three German letters absent from the initial row, after lowercasing and mapping ß to ss as in the [echo check](../44-local-qwen/next_echo.py). The counts of offers and the four-letter restriction are exploratory. The oracle can insert or substitute the *entire correct reference token* for free when its sole alphabetic run matches an offer, with unlimited reuse. Every other edit costs one. [The program](borrow46.py) minimises over complete row alignments. Thus a pre-existing copy anywhere in the initial row disqualifies the spelling, while punctuation and exact placement are gifts. This tests direct borrowing only. A reader can infer other words, suppress an insertion or change a sentence analysis.

* Both primary gains survive removing words seen elsewhere on the target page and words also in the distant block. Replacing source readings with source references also gives 2 against 0. Both gains occur in the first of six runs. Of 256 assignments swapping the two blocks within each of eight paired comparisons, **64 tie the observed advantage**. Only two pairs matter. This describes the design's sensitivity.
* The five later-row gains are *machen, und, seine, Entwicklung* on 3 and *Paare* on 108. The whole-page total adds four on 60. The number of offers varies substantially. Even with roughly equal totals in the middle three rows of the table, their distribution by recipient differs. The same-page text was already available to the worker's reader. These figures do not measure a gain over Qwen.
* The [planned](plan.md) automatic spelling rule helped **zero** times. It cost one edit for the physical successor, five for the distant block and four for later rows on this leaf. Its sole near change took *Grundlage* in *als Grundlage für die …* at 3.15 and pluralised it to match Frege's *Grundlagen* in a book title on 4.05. Keep the rule off.

## Inspecting the two apparent wins

The existing [reading order](../../../transcription/de/p003-005.md) explains why the physical succession is misleading. [Page 4](../../../annotations/align/p004.txt) starts with a bibliography. [Page 5](../../../annotations/align/p005.txt) starts with an addition to page 3 and directs the reader back to 4. Both useful spellings came from a different part of the notes than the target.

**3.05.1 — please review *den*.** The machine has *unter den jüngeren mathematik*. The reference has *unter der jüngeren Mathematikern*. Copying *der* from the bibliography gets one point. My provisional reading is **unter den jüngeren Mathematikern**. It joins the machine article to the reference noun. The passage contrasts the previous generation with younger mathematicians.

The second sign is a short near-horizontal stroke, like *den* on 6.01.2, 22.21.4 and 39.01.10. The nearest three *der* samples have a loop. Mean cosine was **0.970 for den versus 0.817 for der**. On other examples this rule got 147/148 *der* and 24/38 *den*. After seeing the result I checked the margin. Sixteen *den* and zero *der* had as large a lead for *den*. The single error on *der* was 4.14.5 with a lead of just 0.003 in *von der üblichen Bedeutung*. Its crop includes part of the preceding stroke.

The noun remains open. The mark resembles *Mathematik* on 5.09.7 (0.963) and 51.20.2 (0.959). There is no second labelled *Mathematikern* here. Ask an independent reader whether the last turn actually spells an ending or leaves its expansion to the grammar. The comparison of two article classes cannot rule out another abbreviation.

**4.09.1 — identify the script before searching for a sign.** The image reads *Wh. u. Russ. Pr. Math.* above the entry for Lewis, consistent with Whitehead and Russell's *Principia Mathematica*. The conjunction is a small cursive **u with a dot**. The reference expands it to *und*. The prose on 5.06 happens to supply that spelling. The strongest three *und* examples elsewhere averaged 0.819 and do not look like close copies. A bibliographic abbreviation and its expansion need separate representations.

## A better witness on 108

[Rows 11–14](../../../transcription/de/p108.md) enumerate things, pairs and sets, then explain what can form a pair and what can form a set. At **108.12.1** the photograph shows the numeral 2, then a descending curve with a short angular head, a comma and the B designation. That curve and head recur twice on 108.13. The first *Paare* scores 0.759, ahead of all 57 exact *für* on other pages (best 0.731). The second scores 0.661, behind 19 of them. The two next-line boxes include the lower curve to different extents. The textual roles and repeated shapes together favour *Paare*. Here the physical page 109 contributes no public first reading to the proxy.

**Next trial for the reader.** Find enumerations from initial readings alone. Hide one disputed list item. Ask for its grammatical type and predict which later sentence should refer back to it. Retrieve that sentence and a second with a different referent but the same grammatical type. Present each separately alongside the list and compare against a list-only pass. Require the reader to point to a repeated stroke or explicitly abstain. Freeze candidates, locations and all three answers before opening labels. Count false changes on intact items too. Reserve page 108 as the worked example. This would test whether *the right explanation* helps beyond a plausible grammatical completion.

## Reproduce

Python 3.12, NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0 and Pillow 13.0.0. Run here with the original photos and [kit 16](../16-headings/README.md#reproduce-locally). The text experiment uses fold 0 only. The visual questions were selected after text scoring. The hand-aligned rows have transcription-assisted word boxes. [The visual comparison](ink46.py) excludes all 13 listed pages including the six reserved leaves, registered doubtful words and the disputed article as a donor or control. It takes three distinct donor pages outside each query fold for articles and conjunctions. The noun and *für* comparisons use other pages across folds. No edition or benchmark change.

```bash
set -eu
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -q
python -B borrow46.py > "$O/words.json"
diff -u results.json "$O/words.json"
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B ink46.py "$O/search.npz" --private "$O/photos" > "$O/ink.json"
diff -u ink.json "$O/ink.json"
```

Word locators are page, zero-based row and zero-based word. The kit 16 rebuild gave 4,670 usable vectors identical to the earlier cache despite a segmentation warning. Omit `--private` to skip saving comparison images.

**For the GPU worker**, the most useful immediate check needs only CPU. Use the original `DATA` and `NEXT` from [the paired trial](../44-local-qwen/next-plan.md#replication). This checks recogniser provenance, source hashes, all clean keys and their strings, then applies the worker's exact excerpt function to the complete inputs. I tested this path with synthetic inputs only. Please report the aggregate `actual` section, especially how many four-letter or longer opportunities survive. Keep private inputs and images local.

```bash
python -B borrow46.py --data "$DATA" --next "$NEXT" > "$O/full.json"
```
