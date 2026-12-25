# The corrector: knowledge between the recogniser and the edition

25 Dec 2026. Notebook entries of 24 and 25 Dec have the experiments in order; this report is the summary.

## The question

Until 24 Dec every plan for a better reader asked for more transcribed pages of Bernays's hand. The
owner's objection: a human learns this script from far less and transfers it; what if there is no more
data? This report answers with a stage that uses no further training data of any kind.

## Diagnosis: the network reads letters, the decoder loses words

Reference reader A1 (10 M parameters, first trained on 49,275 lines of Faulhaber's diaries, then on the
manuscript), cross-validated on three folds: 540 lines, 3,247 tokens, each read by a model that never saw
its page. Word error 29.29 % (951 errors).

* Words never seen in the fold's training pages (475 tokens) are right in 43 %, words seen ten times or
  more in 89 %. Inside never-seen words the raw letter reading has 34 % letter errors, inside frequent
  words 13 %: the network reads known word shapes better than signs.
* But the raw reading (the network's letters, no dictionary) still shows most unknown words in a garbled,
  recognisable form: *ertatet* for verbreitet, *poltornizche distench* for platonische distanz,
  *liwenbeim … erltiffkalkl* for Löwenheim … Relativkalkül. The decoder, with a word list and a trigram
  model, replaces them by frequent words (*ton* for mathematik-generation).
* In a forced-choice exam (90 words, eight candidates, the truth among them) the decoder's word was right
  in 44 %, the best optical score in 53 %, a large language model given only the *text* of the readings in
  81 %, and the same model with the images in 94 % (Sonnet 89 %, Haiku 57 %).

So the missing part was not more examples of the hand. It was what a human reader brings: German, the
subject, the sentence.

## Method

`scripts/correct.py make ARM FOLD DIR` writes one text file per page: every row the fold model read blind,
in order, with its raw reading, its first reading and up to eight other readings of its twenty. No image
and nothing of the transcription. A reader gets these files and `config/corrector.md` and returns, for each
page, the rows it changes, each twice: `strict` (changes supported by the raw reading or an alternative,
and inflection endings that grammar requires) and `best` (conjectures from the sense included). Every
change is declared with a kind (alt, raw, ending, conjecture) and a certainty.

The readers were Claude models run as agents, each with one folder of 7 to 11 pages and nothing else; their
tool logs show no other path opened. The instructions were written before fold 0 was scored and were not
changed for folds 1 and 2. `correct.py score` computes word errors on the scored lines with a paired
bootstrap over pages, `correct.py changes` the fate of every changed token.

## Results

| reader | folds | tokens | A1 first reading | corrector, strict | corrector, best |
|---|---|---|---|---|---|
| Opus | 0 (development) | 1,076 | 327 = 30.39 % | 205 = 19.05 % | 191 = 17.75 % |
| Opus | 1 | 1,078 | 303 = 28.11 % | 204 = 18.92 % | 194 = 18.00 % |
| Opus | 2 | 1,093 | 321 = 29.37 % | 221 = 20.22 % | 218 = 19.95 % |
| **Opus** | **0–2** | 3,247 | **951 = 29.29 %** | **630 = 19.40 %** (−9.89; 95 % −11.97 … −7.97) | **603 = 18.57 %** (−10.72; −13.05 … −8.65) |
| Opus | 1+2 (confirmation only) | 2,171 | 624 = 28.74 % | 425 = 19.58 % (−9.17; −11.02 … −7.25) | 412 = 18.98 % |
| Sonnet | 0+1 | 2,154 | 630 = 29.25 % | 463 = 21.49 % (−7.75; −10.00 … −5.76) | 439 = 20.38 % |

* Lines better / worse (Opus, strict): 205 / 21.
* Never-seen words read right: 43 % → 73 % (fold 0: 41.4 → 79.3; fold 1: 43.8 → 70.0; fold 2: 43.9 → 69.6).
  Words seen ten times or more: 89 % → 92 %.
* Of 572 tokens Opus changed, 393 became right (69 %), 44 had been right and were spoiled (8 %), 135 were
  wrong before and after. By declared kind (changed / right / spoiled): raw 189 / 129 / 5; alt 168 / 122 /
  19; ending 50 / 32 / 6; conjecture 51 / 23 / 6.
* The stated certainty carries information (fold 0: 90+ → 78 % right; 75–89 → 72 %; 50–74 → 49 %; below 50
  → 25 %).

## Where the information comes from

Sonnet on fold 0 (A1: 327 errors), page files reduced:

| the corrector sees | strict | best | never-seen words right | lines better / worse |
|---|---|---|---|---|
| raw + first + alternatives | 234 = 21.75 % | 219 = 20.35 % | 71.3 % | 58 / 7 |
| the raw reading only | 247 = 22.96 % | 237 = 22.03 % | 74.1 % | 64 / 26 |
| first + alternatives, no raw | 288 = 26.77 % | 256 = 23.79 % | 53.4 % | 33 / 6 |

A knowledgeable reader with the network's letters alone, without word list, language model or decoder, is
at 23.0 %; the decoder at 30.4 %. The decoder's contribution is safety on common words (26 lines made worse
without it, 7 with it).

Additions that did not matter (Sonnet, fold 0, one run each): 120 worked examples from other folds
(raw, first, true) −5.5 errors strict and −9.5 best, inside the run-to-run variation; the network's letter
alternatives marked in the raw reading ±0; a token vote of several readers no better than the best single
one.

## What cannot check a correction

* The recogniser's own score. Taking a corrected row only if the fold model's CTC score does not fall by
  more than T nats loses most of the gain at every T (fold 0, Opus strict: 205 without gate, 227 at 20
  nats, 257 at 5, 281 at 0). The network's posteriors are wrong where it does not know the word.
* Agreement of the new word with the raw reading at its place (letters or consonant skeleton): AUC 0.46 to
  0.60 for "the change is right"; the corrector's own certainty: 0.63.
* Optical candidate lists. With perfect word limits and all 64,418 lexicon words scored on the ink, the
  true word of a decoder miss is at rank 1 in 16 % and within the first ten in 51 %.

For the edition this means: the corrector's change, its kind and certainty are recorded; A1's word stays
beside it as the alternative; `ending` and `conjecture` changes are marked as not read from the ink.

## Context is not the limit: rows with known text around

In the manuscript the 637 untranscribed lines are not whole pages: 585 of them stand on 81 pages among
transcribed rows.  The folds are harsher: every row of a page is the recogniser's reading.  Replay on fold 0:
every third scored row is left to read and the other two thirds are shown with their transcription
(`correct.py make --replay M/3`, three offsets, instructions `config/corrector_known.md`).

| Sonnet, fold 0, 1,076 tokens | strict | best |
|---|---|---|
| no row known | 234 = 21.75 % | 219 = 20.35 % |
| two thirds of the scored rows known | 231 = 21.47 % | 216 = 20.07 % |

Rows better 13, worse 9.  Certain context on both sides of a row does not help.  What limits the text pass is
the evidence in the raw reading of the row itself.  So the fold figures are a fair estimate for the
untranscribed lines, and the next gain has to come from the ink.

## The second pass: a reader who looks at the rows again

`scripts/look_again.py`.  A second reader gets, per page, the recogniser's readings, the text pass's reading
and guess, the row images (sheets of five labelled rows, and the single rows) and a gallery of labelled
outlines of this hand from pages the fold model has not seen (word bank, up to four crops for each of about
1,000 spellings).  It examines the doubtful places against the image and answers with a `final` text for
each row it examined and a list of checks (confirmed / corrected / reverted / unsure, what it saw, how
sure).  Instructions: `config/look_again.md`.  Developed on eight pages of fold 0 (pilot), then run once,
unchanged, on all other pages of the three folds.

| word errors | fold 0 | fold 1 | fold 2 | all (3,247 tokens, 540 lines, 70 pages) |
|---|---|---|---|---|
| recogniser A1 | 327 = 30.39 % | 303 = 28.11 % | 321 = 29.37 % | 951 = 29.29 % |
| + text pass (Opus, strict) | 205 = 19.05 % | 204 = 18.92 % | 221 = 20.22 % | 630 = 19.40 % |
| + image pass (Opus) | 155 = 14.41 % | 175 = 16.23 % | 161 = 14.73 % | **491 = 15.12 %** |

Image pass against text pass: −4.28 points (page bootstrap, 95 %: −5.46 … −3.19); lines better 111, worse 17;
pages better 48, worse 4.  Folds 1 and 2 alone, used for neither pass's development: 19.58 % → 15.48 %.
Without page 4 (much longhand): 19.09 % → 15.04 %.  A Sonnet image reader on the pilot pages: 86 → 67 errors
of 446 (Opus: 60).  Never-seen words right: 43 % (recogniser) → 73 % (text) → 80 % (image).

Of the tokens the image pass changed, 140 became right, 17 were spoiled and 91 were wrong before and after.
What the nine readers report, in agreement: the image decides whether a word is there at all (missing
words, surplus words, struck-out ink, formula letters read as words), longhand (names, years, numerals),
long technical words and short words with a sign of their own.  It does not decide endings, which the
writer mostly leaves out, or pairs that share one sign in this hand (wird / werden, hat / haben, das / dass).

## The test pages

The six test pages had been read by nothing of the new chain.  The arm (A1 with the last checkpoint, the text
pass and the image pass, all instructions unchanged) was written into the notebook and committed before the
read; the read was made once and nothing was repaired.

| six test pages, 99 lines, 778 tokens | word errors | never-seen words right |
|---|---|---|
| old chain: `b5_bank2`, lexicon + language model | 265 = 34.06 % | 26.7 % |
| old chain, re-ranked by the local language model | 243 = 31.23 % | 27.9 % |
| new recogniser A1, lexicon + language model | 182 = 23.39 % | 46.5 % |
| + text pass (Opus, strict) | 104 = 13.37 % | 81.4 % |
| + image pass (Opus) | **85 = 10.93 %** | 82.6 % |

Every one of the six pages improves at both steps (image pass against text pass: −2.44 points, page bootstrap
−3.51 … −1.41).  The four development pages in the same run: 30.00 % (old chain), 18.10 % (A1), 12.38 % (text),
10.24 % (image).  The test pages are easier than the average page (A1: 23.4 % here, 29.3 % on the folds), so
the level to expect on an arbitrary page is the fold figure of 15 %; the relative gain is the same (a factor
of about one half on top of A1).  Answers: `reports/correct_a1_blind_v1.tar.gz`.

## A reader without training on this hand ("eye")

The user's question of 24 December: what if there is no more data of this hand; people learn to read a hand
from little.  Test: a reader (Opus) gets the row images of whole pages and the gallery of labelled outlines
(about 1,000 spellings, none from the pages it reads) and nothing else: no reading of the recogniser, no
transcription, no training on this hand.  It reads every row and marks what it cannot name as `⟨?⟩`
(`scripts/eye.py`, `config/eye.md`; instructions written before the first result).  Pilot on eight pages of
fold 0, then, unchanged, on eight pages of fold 2 that nothing of this arm had touched (plan and decision
rule in the notebook before the run).

| word errors | pilot (fold 0; 83 rows, 446 tokens) | confirmation (fold 2; 110 rows, 695 tokens) |
|---|---|---|
| recogniser A1 + language model | 156 = 35.0 % | 201 = 28.9 % |
| eye alone | 134 = 30.0 % | 153 = 22.0 % |
| A: recogniser → text pass | 86 = 19.3 % | 121 = 17.4 % |
| A: recogniser → text pass → look again | 60 = 13.5 % | 89 = 12.8 % |
| B: recogniser + eye → text pass | 65 = 14.6 % | 106 = 15.3 % |
| C: recogniser + eye → text pass → look again | 54 = 12.1 % | 86 = 12.4 % |

With punctuation and case ignored (the eye does not follow the transcription's punctuation):

| | pilot (436 words) | confirmation (682 words) | never-seen words right |
|---|---|---|---|
| recogniser A1 + language model | 31.4 % | 26.4 % | 38 % / 42 % |
| eye alone | 17.4 % | 17.3 % | 69 % / 66 % |
| A, both passes | 9.2 % | 10.6 % | |
| C | 8.0 % | 9.7 % | |

1. The untrained reader with a gallery reads better than the recogniser that was trained on 49,000 diary
   lines and on this manuscript, on both sets of pages, and twice as well on words the recogniser never saw.
2. The two make different mistakes: a right word is in at least one of the two readings for 90.1 % (pilot)
   and 88.6 % (confirmation) of the words; in the recogniser's alone for 71.6 % and 75.8 %.
3. Given to the text pass as a second witness (`config/corrector_eye.md`), the eye is worth −4.7 points on the
   pilot and −2.2 points on the confirmation pages (page bootstrap −3.5 … −1.0).
4. Once the look-again pass follows, the difference is small and not secured: C against A −1.35 points on the
   pilot (−2.39 … −0.24), −0.43 points on the confirmation pages (−5.57 … +2.74; one page carries it, three
   pages are worse).  The rule written beforehand asked for one point on the confirmation pages.  **The
   edition is read with chain A**; C costs twice as much (eye about 42,000 tokens a page).
5. A Sonnet reader as the eye: 56.7 % word errors on the pilot pages, 281 outlines left open.  This step needs
   the strongest reader; the text pass does not.
6. Rows shown one by one, without their page, are read much worse (31–35 % on 14 rows of the *abundant*
   test, `reports/investigation.md`): the page is part of what such a reader reads with.

### How many labelled outlines it needs

Pages 41–43 (285 words) read four times with the same sheets and instructions and a different key to the
hand; one run each, plan in the notebook before the runs.

| key to the hand | spellings | word errors (punctuation ignored) | right: word in the gallery | right: word not in the gallery |
|---|---|---|---|---|
| none: the rules of the script only | 0 | 81.1 % (212 outlines left open) | – | 14 % |
| 2 transcribed pages | 129 | 37.2 % | 75 % | 58 % |
| 8 transcribed pages | 273 | 18.9 % | 87 % | 75 % |
| 78 transcribed pages | 979 | 16.1 % | 88 % | 71 % |
| trained recogniser A1 + language model | – | 26.0 % | | (never seen in training: 39 %) |

Without labelled outlines the reader cannot read the hand, and it says so instead of inventing a page.  Two
pages bring it to 37 %, eight pages to 19 %, below the recogniser that was trained on all pages outside the
fold and 49,000 diary lines; the remaining seventy pages add about three points, which three pages cannot
secure.  With eight pages it reads three of four words for which it has no example: it reads from the signs,
which is the transfer the recogniser lacks.

What this says about the question: most of the reading can be done by a reader that brings the script, the
language and the subject and gets a few hundred labelled outlines of the hand, about eight transcribed
pages.  Not yet tested on another hand; the Faulhaber and Schmitt check lines would allow that.

## Confidence of a corrected word

`correct.py calibrate` and `look_again.py calibrate` give every token of the result a category and the share
of such tokens that were right on the folds (tables in `config/corrector_calibration.json` and
`config/look_again_calibration.json`).  After both passes:

| where the word comes from | what the image reader did | tokens | right |
|---|---|---|---|
| recogniser's word, posterior 95+ | row not listed, or word not checked | 1,759 | 95.3 % |
| | confirmed, certainty 85+ | 115 | 89.6 % |
| recogniser's word, lower posterior | not listed or not checked | 569 | 84.9 % |
| | confirmed 85+ | 90 | 77.8 % |
| changed by the text pass | confirmed 85+ | 292 | 78.8 % |
| | not checked | 50 | 76.0 % |
| | confirmed with less certainty / unsure | 43 / 27 | 67.4 / 51.9 % |
| changed by the image reader | certainty 85+ / 70–84 / below 70 | 119 / 53 / 18 | 74.8 / 69.8 / 55.6 % |

Leave-one-fold-out, in the edition's classes: H (0.90+) 1,814 tokens, predicted 95.3 %, right 94.8 %;
M (0.60+) 1,343 tokens, predicted 80.3 %, right 80.0 %; L 47 tokens (too few to judge).  Two things follow.
The marks are honest: a word shown without a mark is right 19 times in 20, a word in class M four times in
five.  And a confirmation by the image reader does not make a restored word certain: a word the text pass
changed and the image reader confirmed is right in 79 %, so no restored word reaches class H.  The gain of
the second look is in its corrections, not in its confirmations.

*How a check finds its word (measured on 25 Dec after a point of the second worker).*  A check of the
image reader is given to every token of the row that is spelled like a word of the check, so a judgment on
one "der" also marks a second "der".  Without formula marks, 48 of the 822 fold tokens that carry a check
have a spelling that occurs more often on the row than it was checked (26 tokens, 1.0 % of all, hold a
judgment made for another occurrence); in the production readings 93 of 1,242 (51 tokens, 1.3 %).  A
stricter rule (the checked phrase found once as a run of tokens, or the word unique on the row) moves 39
of 3,211 fold tokens to another category and leaves the leave-one-fold-out result where it was (log loss
0.3383 against 0.3386; class H 95.2 % predicted / 94.6 % right against 95.3 / 94.8).  The rule is
therefore unchanged.

## Into the edition

`correct.py pages READINGS DIR [--known]` writes the page files for any readings folder (with `--known` the
transcribed rows of a page are shown as known text; refused for a blind reading).  `correct.py apply` and
`look_again.py apply` write the result back: every line gets `corrected` = the text with, per word, its
category, its probability and what it replaced.  `src/edition/machine.py` uses such a line for the
proposals: class H and M plain, L as `[word?]`, U as `⟨word?⟩`; the replaced reading is listed as an
alternative; a conjecture from sense alone is listed as *guess from sense* and is never the reading.

### The edition run (25 Dec 2026)

Reading: A1 (split model, last checkpoint) with the language model of all transcribed text,
`data/readings_ngram_a1`.  Rows to read: 724 on 84 pages (575 untranscribed shorthand rows on 78 pages, and
all rows of pages 49, 73, 78, 86, 110 and 111, which have no alignment).  Transcribed rows are shown to the
readers as known text, formula rows and non-text rows as one context line (`config/corrector_known.md`,
`config/look_again_known.md`); the chain was chosen by the rule fixed before the confirmation run (section
"A reader without training on this hand").

| | readers | rows | result | tokens |
|---|---|---|---|---|
| text pass | 6 (Opus) | 724 shown | 332 rows changed; 527 changes: alt 195, raw 212, ending 40, conjecture 80 | 493,000 |
| look-again pass | 7 (Opus) | 660 examined | checks: 617 confirmed, 385 corrected, 6 reverted, 32 unsure | 1,469,000 |

All answer files were checked against the page files (every page answered, every listed row a row to read);
the readers' tool logs show no path outside their folders (one loaded a system font to label its own crops).
Result (`data/readings_a1c`, step `corrected` of `scripts/final_sequence.sh`): 708 of the 724 rows carry a
reading, 454 differ from the recogniser's first reading.  595 lines have a proposal, 3,260 words: class H
1,764, M 1,444, L 52, none U (edition of 23 Dec: 588 lines, 3,082 words: 936 / 1,309 / 520 / 317).  (The
figures first given here, 3,308 / 1,489 / 53, counted 44 formula marks with attached punctuation as words;
found and corrected by the second worker, `advice/adviser/08-edition`.  Two rows, 27.02 and 39.20, had a
proposal although their ink is transcribed on a neighbouring row (a heading that the transcription moved to
page 26; the second half of "Strichungsverfahren"): since 25 Dec they are marked as rows without text of
their own, which took the count from 597 lines and 3,264 words to the figures above.  Both had been read
right: "Ableitung von ¤ aus ¤:" and "Verfahren".)

Rows without text of their own.  The image readers returned 42 rows empty: 27 struck out in the manuscript,
the others an underline, a bracket, or an insertion that belongs to a neighbouring row and was read there.
Such a row gets no proposal; its page lists it in block G with what stood there before and the reader's
note (for a struck-out row usually the struck words).  The first version of `apply` ignored an empty answer
and would have printed struck-out text as a reading; found when the readers' reports named the rows.

Limits of this run.  (1) Nothing on these rows can be scored: they are the rows nobody has transcribed.
The level to expect is that of the folds (15 % word error), probably somewhat worse, since rows an expert
left open are not a random sample.  (2) The probabilities come from transcribed rows read blind; the
correction for untranscribed rows is the one measured for the earlier chain's proposals, and the new
proposals have had no independent review.  Words of class M (80 % right on the folds) are printed plain: in
a line of eight words one or two can be wrong without any mark.  (3) The English of the proposals was made
by a language model (Sonnet) from the exported German with the edition's translation guide and passed the
structure check (formulas, gaps and doubt marks preserved) for all 595 lines; the local translator of the
pipeline (`proposals.py --translate`) was not used because the GPU was taken.  (4) One run; the readers are
commercial models; their answers and the translated lines are archived in
`reports/correct_a1_edition_v1.tar.gz`.

## What is left after both passes (491 errors on the folds)

| kind | errors | |
|---|---|---|
| another word | 141 | 28.7 % |
| ending only | 71 | 14.5 % |
| missing word | 54 | 11.0 % |
| rows with ditto marks | 41 | 8.4 % |
| punctuation or hyphen only | 40 | 8.1 % |
| formula mark against word | 35 | 7.1 % |
| extra word | 30 | 6.1 % |
| missing punctuation | 28 | 5.7 % |
| short word | 14 | 2.9 % |
| extra punctuation, formula marks, numbers | 37 | 7.5 % |

With punctuation and case ignored the three steps stand at 24.9 % → 15.3 % → 11.2 % on the folds (test pages
20.1 % → 10.6 % → 8.3 %).  Ditto marks: the transcription spells out what a ditto mark repeats, the readers
write the mark.  `look_again.py merge --dittos` and `apply` spell a run of marks out from the row above when
the count fits (the copied word keeps the mark's probability times its source word's); on the folds that
removes 14 errors, all on page 9, where the rule was written (491 → 477 = 14.7 %): a convention, not a gain
measured blind.  And some of the remaining errors are the transcription's: an independent test found that
its *evident* on pages 37–40 is Hertz's *abundant*, and two further words (`reports/investigation.md`,
`notes/transcription_doubts.md`).

## What is left after the text pass alone (Opus strict, 630 errors)

Never-seen words 142 of 475 wrong (22.5 % of the errors); words seen 1–9 times 186 of 1,018 (29.5 %); seen
10+ times 122 of 1,359 (19.4 %); formula marks 29; tokens of digits or punctuation only 77 of 119 wrong
(12.2 %); inserted tokens 74 (11.7 %). About a quarter is convention (numbers, quotation marks, where a
formula mark stands); the rest is words where the raw reading is too poor for a reader who cannot see.

## Limits

1. The reference transcription was made by readers with the same kind of knowledge. Where the ink is
   ambiguous, agreement with it is not independent evidence of what is written.
2. Corrections by grammar repair German where the reference sometimes keeps what Bernays wrote (*in jede
   nicht leere menge*). They must stay marked.
3. One run per reader and fold. The readers are commercial language models: the stage costs money, can
   change with the provider's model versions and is not reproducible bit for bit. The answers of every run
   are archived (`reports/correct_a1_lmb_text_v1.tar.gz`).
4. Folds 0–2 only (70 of the 119 non-test pages).
5. The 20-nat gate, the examples, the vote and the replay with known rows were tried on fold 0 only.
6. The image reader sees row strips.  Where the strip cuts an ink line in two, or an insertion stands between
   rows, it has to guess the row; conventions for ditto marks and struck-out words are not in its
   instructions, and 8 of its 17 spoiled tokens are of that kind.

## Cost and how to run

An agent used 81,000 to 129,000 tokens for 7 to 11 pages, about 10,000 to 12,000 per page: roughly 1.3 to
1.5 million tokens for the 125 pages. As plain API calls (`scripts/correct_api.py`, not yet run: no
credentials on this machine) a page is about 3,500 tokens of input and 1,000 to 3,000 of output including
reasoning; at the list prices of 10 Dec 2026 (Opus 5.6: $4 / $20 per million tokens in / out; Sonnet 5.6:
$2 / $10) that is of the order of $10 (Opus) or $5 (Sonnet) for the manuscript. These are estimates, not
measurements.  The image pass used 2.32 million tokens for 75 pages as agents, about 31,000 per page, three
times the text pass; most of it is images.

```
scripts/correct.py make a1_lmb 0 DIR/pages                 # page files of fold 0
#   a reader (agent or scripts/correct_api.py DIR/pages DIR/answers) writes DIR/answers/pNNN.json
scripts/correct.py score a1_lmb 0 LABEL DIR/answers --out DIR/score.json
scripts/correct.py changes DIR/score.json DIR/answers

scripts/look_again.py gallery 0 G                          # labelled outlines from pages outside fold 0
scripts/look_again.py make a1_lmb 0 DIR2 DIR/answers --pages 3,4,5 --gallery G
#   an image reader writes DIR2/answers/pNNN.json
scripts/look_again.py merge DIR2/answers DIR2/merged DIR/answers
scripts/correct.py score a1_lmb 0 LABEL DIR2/merged

scripts/correct.py pages READINGS DIR/pages --known        # any readings folder (read_pages.py), for the edition
scripts/look_again.py make-pages READINGS DIR2 DIR/answers --pages ... --gallery G --known
scripts/look_again.py apply READINGS OUT --stage1 DIR/answers --stage2 DIR2/answers
```
