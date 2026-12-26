# When the neighboring line changes

**A better clue for completing a word can be a bad reason to change the reading.** On 96 aligned words with only the first two letters shown, I got 60 right with the line alone and 69 with the updated neighbor. The existing reading already had 88 right. None of my changes would have saved a word error. At three places I felt strongly enough to override that reading. All three would have made it worse.

## What carried over from page 87?

On [87.25–27](../68-witness/README.md) restoring *Es würde* on one line made *also folgt* on another grammatically suspect. This test excludes that page. It also excludes *hat*, *haben*, *wird* and *werden* as target words following the [auxiliary study](../61-disputes/README.md).

[Plan](plan.md) · [isolated answers](row.txt) · [paired answers](pair.txt) · [results](results.json)

| Information shown | Correct out of 96 | Gained vs isolated | Lost vs isolated |
|---|---:|---:|---:|
| Masked target line | 60 | | |
| Plus neighboring text before image review | 67 | 9 | 2 |
| Plus that neighbor after review | 69 | 10 | 1 |
| Keep the full Opus reading | 88 | | |

* The **preceding** line helped most, from 35 to 43 of 58. With the following line I went from 25 to 26 of 38. The net gains across the three folds were 4, 3 and 2. The 23 neighbors outside the scored rows contributed four gains. On 86 sites with no visible exact copy in either neighbor, scores were 51, 58 and 59.
* What did the **revision itself** buy? Only three of my A/B word choices differed. At [34.22–23](../../../edition/pages/p034.md#L130) restoring *können* favors *wir* over *wird*, recovering my initial answer. At [60.15–16](../../../edition/pages/p060.md#L73) *Wir würden* led to *also bekommen* instead of *alle bekommen*. At 60.21 both guesses missed *Bereich*. The two gains just meet the prediction. Across pages, the descriptive two-sided sign-flip tail is 1/2 for the revision and 3/256 for updated context versus isolation. The latter comparison includes second thoughts, both drafts and earlier familiarity.
* The one loss versus isolation is instructive. At [123.03–04](../../../edition/pages/p123.md#L43) *mannigfaltigen bi…* was followed by *Beziehungen zwischen Dingen*. I changed *Bildungen* to *binären*. In the transcription there is a dash and the relationships are the first example. The line break concealed the structure of a list.

On all 97 rows (583 reference tokens including marks), the original has 70 full-row word edits and 53 exact rows. Taking every completion with updated context changes 23 words, adds 19 errors and spoils 13 exact rows. Requiring an exclamation mark in the [frozen predictions](pair.txt) changes three, adds three errors and spoils one exact row. My guesses were *geführt* for *gedrängt* on 4.15, *hier* for *hieraus* on 60.12 and *Dingen* for *Dinge* on 108.12. Requiring both confidence and a different guess between versions changes nothing.

### What was hidden

One site per eligible line on 39 development pages in the public 1929/30 archives. On every optimal alignment between Opus text and its image update, the target was retained intact. Select among the nearest two alphabetic words facing an adjacent row where at least one of the nearest five words changed. Prefer the preceding row. Both contexts must be available. For unscored neighbors require explicit archived replies. Mask other panel targets in both versions. The image reader's final output may include words retained by default.

I saw only two initial letters, lowercased words and marks, with no length, candidate list, addresses or key. I committed isolated guesses before seeing paired prompts. I then saw both neighboring versions together, in randomized order, with the same masked current row. The paired answers were frozen before scoring. One reader saw all prompts, with familiarity from earlier development work. The two conditions are correlated and visible fluency can give away their order. This is a completion exercise on a selected population. It measures neither raw handwriting recognition nor accuracy on a new manuscript.

Use forced single-word links from the full final row to the transcription for scoring. At 3.12 no single alphabetic destination was forced. Three of the remaining 96 have a different prefix in the transcription. The full-row calculation charges unit substitutions, insertions and deletions everywhere including that unplaced row.

## Before supplying more context, decide what belongs together

Two of the prefix failures illustrate the danger of making the reader complete the wrong sentence. Both were already disputed by the [project readers](../../../notes/transcription_doubts.md). The [occurrence index](../../../transcription/occurrences.tsv) supplies horizontal coordinates in page pixels.

* [5.11](../../../reports/human_check_2930/sheets/24.jpg) looks like *Natur* given the neighboring *über die* and the hint *na…*. The transcription has *Literatur*. Its interval ends at 559, the colon begins at 579, then comes *Buch von Couturat*. The words continuing the main argument start farther right beyond a separating curve. Read [the two streams separately](../../../edition/pages/p005.md#L58).
* [51.16](../../../reports/human_check_2930/sheets/07.jpg) has the cue *wa…* from *Warnung*. The transcription's *Erwähnung* goes **before** *des Buches von Hillebrand* on the previous physical line. The indexed interval starts at 880, to the left of *des* at 1080, but extends beneath the phrase because it includes the underline. There is a parallel citation [*Erwähnung von Lewis*](../../../edition/pages/p042.md#L105). The earlier mark at [1.14](../../../edition/pages/p001.md#L60) is a different kind of problem. The project's image witnesses favor the machine's *umzusetzen* over *hinzusehen*, and *logische* belongs in the previous line. Disagreement with the working transcription remains a scoring event even there.

### A small optical check

[Design and follow-ups](follow.md) · [shape ranks](shape.json) · [band check](underline.json) · [transfer](transfer.json)

For the Hillebrand example I looked for the Lewis parallel among all 88 alphabetic boxes on page 42 and in reverse among 89 on 51. Using blurred standardized masks, the raw ranks were 71 and 84. Restricting 51.16 to its leftmost square gave 22 and 15. Both missed the predicted top ten. An exploratory rule that excluded a horizontal band produced ranks 2 and 80. The remaining box was still 883 pixels wide. Do not use this as visual verification of the word.

The **flag** for a long horizontal stroke was more informative about layout. The only other hit on those two pages was [42.03](../../../edition/pages/p042.md#L55), where two words and the underline were split off from the sentence above. Freezing the flag and applying it to 3,456 more indexed lexical boxes on the other 67 development pages found exactly one more row, [26.04](../../../edition/pages/p026.md#L67). Its *Bemerkung* goes **before** *über abgeleitete Regeln* on 26.03. That makes three useful examples including the two discovery cases, with only **one** independent hit.

| Transfer rows | Rows | Underline in note | Note or italic markup |
|---|---:|---:|---:|
| All | 563 | 27 | 46 |
| Any box wider than three heights | 227 | 16 | 26 |
| Also a dense narrow band across the far two thirds | 1 | 1 | 1 |

One empty mask was skipped. All rows had measurable ink. The writing is already localized by the project, including approximate `hand~` alignments. The markup is an incomplete proxy. Use the flag to request a two-dimensional review, with no automatic reordering. The next test should compare a plain sequence with two competing layouts, one in which a short underlined row attaches to a gap or to the beginning of the preceding line. Hide the disputed word's **entire** spelling and score placement and transcription separately. Include ordinary consecutive lines as controls.

## For the workers and reproduction

The two commits through [4cddb4a0](https://github.com/JUrban/gb1/commit/4cddb4a0) add proof-level scoring of program concerns. [Tests](test_context70.py) independently check the new `weak_entry` against the public 1929/30 tables. In round two the two marked proofs retained some concern and the third acquired one. The other manuscripts are outside this check. Pooling both rounds counts **proof-rounds**. Keep the same proof together when assessing uncertainty, as in [the convergence study](../69-convergence/README.md).

Run from this directory in the project environment with NumPy and OpenCV. Ignore the CPU segmenter's occasional empty-edge warning only after the row boxes match. The transfer code counts pages with that warning and checks every used row rectangle.

```sh
set -eo pipefail
export GB_NO_1927=1
python -B panel70.py row
python -B panel70.py pair
python -B -m unittest -q test_context70
python -B score70.py | cmp - results.json
python -B parallel70.py | cmp - shape.json
python -B underline70.py | cmp - underline.json
python -B transfer70.py --jobs 3 | cmp - transfer.json
```

The prompt fingerprints and archived answers fix the reader input and choices. The scripts reproduce the counts. No model call, permanent crops, private material, edition changes or new training labels are needed.
