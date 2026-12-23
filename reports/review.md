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

## Limits

* The readers are a model, not palaeographers; their `same` is right nine times in ten, not
  always.  The verdict enters the confidence as evidence with that weight.
* The check depends on the word bank: a word without a transcribed example elsewhere in the
  manuscript cannot be checked, and a wrongly cut example misleads.
* The stretch of ink compared is the recogniser's own segmentation, so a reading that is wrong
  because the line was segmented wrongly can still look right word by word.
