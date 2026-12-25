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

## What is left (Opus strict, 630 errors)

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
4. Folds 0–2 only (70 of the 119 non-test pages). The six test pages are untouched; the one test reading
   will be made with the arm chosen here and written down beforehand.
5. The 20-nat gate, the examples and the vote were tried on fold 0 only.

## Cost and how to run

An agent used 81,000 to 129,000 tokens for 7 to 11 pages, about 10,000 to 12,000 per page: roughly 1.3 to
1.5 million tokens for the 125 pages. As plain API calls (`scripts/correct_api.py`, not yet run: no
credentials on this machine) a page is about 3,500 tokens of input and 1,000 to 3,000 of output including
reasoning; at the list prices of 10 Dec 2026 (Opus 5.6: $4 / $20 per million tokens in / out; Sonnet 5.6:
$2 / $10) that is of the order of $10 (Opus) or $5 (Sonnet) for the manuscript. These are estimates, not
measurements.

```
scripts/correct.py make a1_lmb 0 DIR/pages                 # page files of fold 0
#   a reader (agent or scripts/correct_api.py DIR/pages DIR/answers) writes DIR/answers/pNNN.json
scripts/correct.py score a1_lmb 0 LABEL DIR/answers --out DIR/score.json
scripts/correct.py changes DIR/score.json DIR/answers
```
