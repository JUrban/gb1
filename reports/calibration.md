# Confidence: how sure the pipeline is of a word, and how that was checked

The task allows — and prefers — several alternatives with confidences over one confident
guess.  This page says where the confidences come from and how far they can be trusted.

## What is computed for every word of a reading

1. **Posterior from the n-best list.**  The decoder returns the 20 best readings of a line;
   the share of the (tempered) probability mass in which the word stands at this place.
   Alternatives of the word come from the same list.
2. **Optical support.**  Without any language model: on the stretch of the line that the
   recogniser assigns to the word, the likelihood of this word among 11 thousand candidate
   words (word forms of Bernays's transcribed texts and headwords of the Ruess dictionary;
   `src/htr/evidence.py`).  This is the pipeline's stand-in for "sign evidence": context may
   rank readings, but a word with no optical support does not become confident through
   context.
3. Whether the word is in the candidate vocabulary; whether it is a word at all (not a
   number or a stray letter); **how often it occurs in the lines the recogniser was trained
   on**; whether the raw reading without lexicon has the same word.

A logistic regression on these six inputs gives the probability that the word is right
(`src/htr/calibrate.py`).  Classes: **H** ≥ 0.90, **M** ≥ 0.60, **L** ≥ 0.30 (printed
`[Wort?]`), **U** < 0.30 (printed `⟨Wort?⟩`, never translated, left out of running text).

Fitted weights (dev and test pages together, 1,143 words): intercept −0.18; logit posterior
0.10; log optical support 0.13; in candidate vocabulary 0.47; is a word −0.73; log(1 +
training occurrences) 0.31; raw reading agrees 1.06.  The agreement of the raw reading and the
training frequency carry most of the information; the n-best posterior alone is badly
over-confident (it puts 87 % of the words into H, of which 80 % are right).

## Held-out check

Fitted on the four dev pages (397 words), applied once to the six test pages (746 words;
`reports/data/calibration_dev_to_test.json`):

| class | words | mean confidence | right |
|---|---|---|---|
| H | 330 | 0.943 | **92.4 %** |
| M | 293 | 0.792 | 70.3 % |
| L | 78 | 0.471 | 44.9 % |
| U | 45 | 0.156 | 15.6 % |

Expected calibration error 0.046 (raw posterior: 0.214); negative log-likelihood per word
0.443 (raw: 1.394).  Class M is nine points too optimistic on the test pages.

Other methods on dev (leave one page out): raw posterior NLL 1.00, temperature + isotonic
regression 0.51, logistic regression 0.39.

## The calibration that is used

Refitted on the dev and test pages together (`models/lm/calibration.json`).  Leave one page
out over the ten pages:

| class | words | right |
|---|---|---|
| H | 438 | 93.6 % |
| M | 464 | 77.2 % |
| L | 167 | 52.7 % |
| U | 74 | 17.6 % |

NLL 0.420, ECE 0.018.

## Second stage: visual review

Where a reader has compared the ink with known outlines of the word, the verdict moves the
confidence (`reports/review.md`).

## Untranscribed lines

The calibration above is from lines the expert transcribed.  A review of a sample of the
untranscribed lines (1,108 word positions; `reports/review.md`) shows slightly worse verdicts
for words of the same machine confidence, i.e. the confidences are a little too high there:
class H ≈ 0.91 expected right instead of 0.94, M 0.755, L 0.49, U 0.18.  In the edition a
word of an untranscribed line carries either its two-stage confidence (if it was in the
sample) or the machine confidence passed through the measured relation
logit p′ = 0.86 · logit p + 0.04.  Proposed words by class after that:
H 936, M 1,309, L 520, U 317 (588 lines).

## Limits — read before trusting an "H"

* **The untranscribed lines are not a random sample.**  The calibration is fitted on lines
  that the expert transcribed.  The lines the pipeline is needed for are the ones the expert
  left out: struck-out passages, insertions, marginal notes, pages with dense formulas, and
  pages not yet reached.  Words there are harder on average, so the stated probabilities are
  an upper estimate for them.  The visual review, which works on those lines directly, is the
  only check available without a second expert transcription (`reports/review.md` compares the
  share of confirmed words on both kinds of lines).
* An "H" means 92–94 % on transcribed lines: roughly one H word in fourteen is wrong.
* A wrong word with high confidence is typically a frequent word of the right shape in the
  wrong inflection (würde/würden) or a short function word (in/im, von/vom).
* The probabilities are per word, given the recogniser's own segmentation of the line.  A
  missing word is not visible in them.
* Formula regions (`¤`) and punctuation carry no confidence (they are not counted above).
