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

## Untranscribed lines: a sample, and what it says about the confidences

The lines the recogniser is needed for are the ones the expert left out.  Nobody knows what
stands there, so the calibration cannot be checked on them.  What can be compared is the
review: twelve readers were given 269 sheets of untranscribed lines — all such lines of the
six pages without any transcription (49, 73, 78, 86, 110, 111) and every third line elsewhere
(lines with (7·page + 13·line) mod 3 = 0; `data/review_us/plan.json`) — 1,108 word positions
on 64 pages.  Tables: `annotations/review/u_wave1/`; all match their templates
(`scripts/review_check.py`).

| verdict | same | similar | different | formula | struck | unclear |
|---|---|---|---|---|---|---|
| positions | 747 | 237 | 84 | 16 | 13 | 11 |

In 22 rows the reader named another candidate on the sheet whose outlines fit the ink better
(e.g. p. 110 l11 ob → wo, l16 sie → sowie; p. 86 l24 aus → usw.; p. 46 l11 Formel → Form);
the edition prints it beside the verdict ("rejected (closer: …)").

**Do words of the same machine confidence get the same verdicts as on pages where the truth
is known?**  (`src/htr/review_shift.py`, `reports/data/review_shift.json`)

| machine class | | words reviewed | same | similar | rejected |
|---|---|---|---|---|---|
| H | held-out transcribed pages | 403 | 0.84 | 0.16 | 0.00 |
| H | untranscribed sample | 483 | 0.81 | 0.15 | 0.035 |
| M | held-out | 352 | 0.67 | 0.24 | 0.09 |
| M | untranscribed | 455 | 0.63 | 0.27 | 0.105 |
| L | held-out | 82 | 0.56 | 0.32 | 0.12 |
| L | untranscribed | 147 | 0.46 | 0.28 | 0.26 |

The share of words that could be compared at all (a known outline exists) is the same, 0.80
and 0.82.  The verdicts are a little worse on the untranscribed lines in every class: these
lines are harder (more formulas, insertions, struck-out ink), and the confidences are
somewhat too high there.  Translating verdicts into probabilities with the review stage
fitted on the held-out pages gives the expected share of right words:

| machine class | mean machine confidence | expected right, from the verdicts | right on held-out pages |
|---|---|---|---|
| H | 0.935 | 0.91 | 0.94 |
| M | 0.776 | 0.755 | 0.75 |
| L | 0.48 | 0.49 | 0.54 |
| U | 0.17 | 0.18 | 0.15 |

So an "H" on an untranscribed line means about 91 %, not 94 %.  For the two thirds of the
untranscribed lines outside the sample, the relation between machine confidence and
two-stage confidence in the sample (logit p′ = 0.86 · logit p + 0.04: 0.95 → 0.93,
0.90 → 0.87, 0.80 → 0.77) is applied to every word without a verdict
(`machine.u_shift`); a word then needs a machine confidence of 0.92 to be printed as H.
For words that have no known outline this is an assumption, not a measurement.

Caveat: "expected right" rests on the readers' verdicts meaning the same on these lines as on
the held-out pages.  That cannot be checked without a transcription.

### An artefact of the sheets, found through the readers' notes

Seven readers independently wrote that the ink read as *für* is "a plain slanted stroke
without the loop at the foot that all three known outlines show"; 9 of 23 *für* were
rejected and 4 left unclear, against 0 of 12 on the held-out pages (where all 12 were right).
The word bank explains it (`reports/figures/fuer_bank.png`, the 48 most typical of its 64
crops of *für*): the usual form is the bare stroke; the three outlines shown on the sheets
were taken from the 12 best-aligned crops, which happen to be the form joined to a
following word.  The readers were right about the shapes and the sheets were wrong about
the word.  The nine rejections are set aside (`annotations/review/void.tsv`; the rows stay,
as "no verdict", with the reader's note), and the generator can now choose the outlines
among more crops (`review.py --pool 40`).

Is this a general problem?  A check that costs nothing, on the held-out pages: rejected
words whose three outlines would be replaced under the larger pool were right 1 time in 14,
the others 4 in 23.  So rejections made against outlines that would be replaced are no less
reliable in general, and only *für* is set aside.

### Cost, and what was not done

The readers are instances of a large general model working on images; one batch of about 25
sheets costs about 250,000–350,000 tokens.  The sample above cost about 3.3 million.  A second
wave over the remaining two thirds of the lines was started and stopped after five minutes
when its cost was questioned; it would have given every word a verdict but was not needed
for the question the sample answers.  Cheaper routes for a fuller review: the same task on a smaller model (tried on one page,
below); or a small network trained on the word bank to say whether a crop shows a given
word, calibrated on the 2,164 verdicts collected here (not tried).

### Smaller models as readers: a one-page trial

One held-out page (p. 91: 106 rows, of which 68 words on exactly placed transcribed lines,
11 of them wrong), the same brief and sheets, one reader per model
(`annotations/review/trial/`); the large model's verdicts on that page are from round 2.

| reader | tokens used | same (right / n) | similar | rejected | unclear | NLL: machine only → with verdicts |
|---|---|---|---|---|---|---|
| large model | ≈ 250–300 k | 31 / 35 | 23 / 27 | 1 / 4 | 2 / 2 | 0.387 → 0.374 |
| Sonnet | 101 k | 37 / 42 | 14 / 17 | 3 / 6 | 3 / 3 | 0.387 → 0.411 |
| Haiku | 107 k | 4 / 4 | 47 / 54 | 1 / 2 | 5 / 8 | 0.387 → 0.412 |

Sonnet gives the same kind of verdicts as the large model (same group for 49 of the 68
words) and rejects the same three gross errors, but also three right words.  Haiku answers
"similar" 88 times in 106 and separates nothing; it is not usable for this task.  Sixty-eight
words cannot rank Sonnet against the large model: the difference in NLL is three words, and
the weights that turn verdicts into probabilities were fitted on the large model's verdicts,
this page included.  What the trial does show is that Sonnet is a candidate at about a third
of the tokens and a lower price per token.  Before its verdicts could enter a confidence it
needs its own fit on the ten held-out pages (about 1 million Sonnet tokens).  Not started.

## Limits

* The readers are a model, not palaeographers; their `same` is right nine times in ten, not
  always.  The verdict enters the confidence as evidence with that weight.
* The check depends on the word bank: a word without a transcribed example elsewhere in the
  manuscript cannot be checked, and a wrongly cut example misleads.
* The stretch of ink compared is the recogniser's own segmentation, so a reading that is wrong
  because the line was segmented wrongly can still look right word by word.
