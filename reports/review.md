# Visual review of machine readings

A recogniser's confidence comes from the same network that made the reading.  This stage adds
a check that does not: a reader compares, word position by word position, the ink of the
manuscript with **known outlines** of the proposed word — crops of the same word from lines
that the expert has transcribed.  The reader does not need to know shorthand and is told
nothing about the context; the question is only "is this the same shape?".

In this project the readers were instances of a vision-language model, each working on its own
pages, seeing nothing but the brief (`annotations/review/BRIEF.md`) and the sheets
(`src/edition/review.py`).  A human reader can use the same sheets.

The verdicts are used in one way only: they move the confidence of the word
(`src/htr/review_cal.py`).  They never change a reading, and a reader's suggestion of another
word is kept as a note, not as text.

## Pilot (dev pages, first sheet layout)

Four readers, one per dev page (30, 53, 89, 118); readings of recogniser checkpoint b4 (epoch
40), made blind (no transcription as context).  Verdicts: `annotations/review/pilot_b4/`;
scoring against the expert transcription: `scripts/review_score.py` →
`reports/data/review_pilot_score.json`.  380 reviewed positions on lines without doubts in the
transcription.

| what stands at the position | verdict | n | machine word = transcription |
|---|---|---|---|
| word | same | 209 | 190 = 0.91 |
| word | similar | 39 | 28 = 0.72 |
| word | different | 19 | 2 = 0.11 |
| word | unclear | 4 | 0 |
| word | "is a formula" | 7 | 0 |
| word | noex (no known outline) | 72 | 12 = 0.17 |
| formula placeholder | formula | 23 | 21 = 0.91 |
| formula placeholder | "not a formula" | 2 | 0 |

* The verdicts separate right from wrong readings: 0.91 against 0.11 for the two clear
  verdicts.
* Words without a known outline are mostly wrong (0.17).  That is the same finding as in the
  recogniser report from another side: the recogniser reads the words it has seen.
* Suggestions of a better candidate: 19, of which 7 agree with the transcription.  Not usable
  as readings.

### Effect on the confidence

Second calibration stage, `logit p' = a · logit p + b[verdict group]`, groups *same*,
*similar*, *rejected* (different, unclear, struck, formula/not formula), *noex*; fitted and
evaluated by leave-one-page-out over the four pages (347 words):

| | negative log-likelihood per word |
|---|---|
| machine confidence alone | 0.394 |
| with review verdict | 0.316 |

| verdict group | machine confidence 0.5 → | 0.8 → | 0.9 → |
|---|---|---|---|
| same | 0.69 | 0.89 | 0.94 |
| similar | 0.53 | 0.80 | 0.89 |
| rejected | 0.04 | 0.14 | 0.25 |
| noex | 0.39 | 0.69 | 0.83 |

### What the readers reported about the sheets

They had to enlarge almost every crop themselves (≈250–330 thousand tokens per page); the
cleaned line image sometimes loses ink that the colour crop shows; the stretch that the
recogniser assigns to a word is sometimes a few pixels wide or beside the ink; short words
(ein, eine, den, es, des, ist, in) differ mainly in size and height above the writing line,
which tight crops do not show; some known outlines are cut badly (two joined outlines, a
quotation mark only); struck-out ink had no verdict of its own.

Second layout, used for everything after the pilot: per position an enlarged crop of the ink
next to the known outlines at the same scale, a guide line at mid-height through every crop,
rows only for positions where something can be compared, long lines split over several sheets,
verdict `struck` added.

## Round 2: dev and test pages, split model, second sheet layout

Ten readers, one page each; readings of the split model with re-ranking, made blind; known
outlines from the training pages only.  1,056 positions (every word of a transcribed line that
has a known outline).  Verdicts: `annotations/review/r2_blind/`; all tables match their
templates (`scripts/review_check.py`).  Cost: 190–300 thousand tokens and 10–14 minutes per
page.

Machine word = transcription, by verdict (851 positions on lines whose alignment is not
approximate; `reports/data/review_r2_score.json`):

| verdict | n | right | dev pages | test pages |
|---|---|---|---|---|
| same | 622 | 0.91 | 221/238 | 345/384 |
| similar | 173 | 0.74 | 32/40 | 96/133 |
| different | 37 | 0.14 | 3/16 | 2/21 |
| formula | 6 | 0 | 0/3 | 0/3 |
| unclear | 13 | 0.69 | 0/2 | 9/11 |

Inside each class of the machine confidence the verdict still separates (test pages):
H: same 234/247, similar 55/64; M: same 101/125, similar 38/63, rejected 5/23; L: same 10/12,
similar 3/6, rejected 4/8.  Words without a known outline are not reviewed; they are right
in 43 % of the cases and the machine confidence already knows it (all 45 words of class U on
the test pages are of this kind).

### Held-out check of the two-stage confidence

Review stage fitted on the dev pages (machine calibration also from dev), applied to all 691
words of the test pages (`reports/data/review_dev_to_test.json`):

| | NLL per word | H | M | L | U |
|---|---|---|---|---|---|
| machine confidence | 0.448 | 319 words, 92.5 % right | 254, 68.1 % | 73, 45.2 % | 45, 15.6 % |
| with review | 0.427 | 334, 94.3 % | 230, 69.1 % | 50, 36.0 % | 77, 20.8 % |

The gain is real but modest — much smaller than in the pilot (0.394 → 0.316), where the
recogniser was weaker and its remaining errors were easier to see.  What the better
recogniser still gets wrong is to a large part invisible to a comparison of shapes: endings
that the outline does not write (the readers answer `similar`), and short marks that differ
only in height.

In that run `unclear` counted as a rejection, as fixed after the pilot (0 of 4 right).  On
the test pages 9 of 11 `unclear` words were right, so `unclear` is now treated as no
verdict.  With that change the same dev → test evaluation gives NLL 0.413, H 338 words at
94.1 % (`reports/data/review_dev_to_test_posthoc.json`); this second figure was obtained
after looking at the test pages and is not a held-out result.

### The review stage that is used

Fitted on all ten pages (838 reviewed words; `models/lm/review_calibration.json`); leave one
page out over the reviewed words: NLL 0.397 → 0.348.

| verdict group | words | right | machine confidence 0.5 → | 0.8 → | 0.9 → |
|---|---|---|---|---|---|
| same | 622 | 0.91 | 0.76 | 0.88 | 0.93 |
| similar | 173 | 0.74 | 0.52 | 0.72 | 0.81 |
| rejected (different, struck, formula) | 43 | 0.12 | 0.09 | 0.20 | 0.29 |

### What the readers reported

Stretches that hold more ink than the reading accounts for (a neighbouring outline, part of
a formula, struck-out ink); one outline split over two positions; ink lost in the cleaned
line image; pairs they cannot separate by shape (identisch/identische/identischen,
variable/variablen, satz/sätze/setzt, wir/wird/werden, dann/denn, des/es); a handful of
wrongly cut known outlines (von, das, können, den, 0).  For the next round the known outlines
are chosen by mutual agreement of shape instead of alignment score alone
(`Bank._consistent`), which removes the reported ones.

## Limits

* The readers are a model, not palaeographers; their `same` is right nine times in ten, not
  always.  The verdict enters the confidence as evidence with that weight.
* The check depends on the word bank: a word without a transcribed example elsewhere in the
  manuscript cannot be checked, and a wrongly cut example misleads.
* The stretch of ink compared is the recogniser's own segmentation, so a reading that is wrong
  because the line was segmented wrongly can still look right word by word.
