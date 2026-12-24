# The recogniser: what it is, how well it reads, what it cannot read

All numbers on this page come from the **split model** (`models/b5_bank2/best.pt`), which has
never seen the dev pages (30, 53, 89, 118) or the test pages (25, 45, 64, 85, 91, 113).
Decoder settings and re-ranking weights were chosen on the dev pages and committed (3efc89d)
before the test pages were scored; the test pages were scored once.  Scores are computed by
`src/htr/score.py` on lines whose alignment to the transcription is not marked approximate;
"blind" means that the reader gets no transcription as context, only its own reading of the
preceding lines.

## Result

| | raw reading | + lexicon and n-gram model | + re-ranking by a large language model (**the system**) | best of the 20 readings (oracle) |
|---|---|---|---|---|
| dev, 61 lines, 420 words: CER / WER | 0.186 / 0.455 | 0.153 / 0.300 | 0.147 / 0.262 | – / 0.236 |
| **test, 99 lines, 778 words: CER / WER** | 0.190 / 0.490 | 0.162 / 0.341 | **0.156 / 0.312** | – / 0.280 |

CER = character error rate, WER = word error rate (formula regions count as one symbol `¤`;
lower case; ß = ss).  On the test pages 23 of 99 lines are read without any error.  Per page
the WER runs from 0.24 (p. 25) to 0.38 (p. 45).  Files: `reports/data/score_{dev,test}*.json`.

About seven words in ten are right.  Which seven is what the confidence is for
(`reports/calibration.md`): of the words the system marks H (≥ 0.9), 92 % are right on the
test pages.

For orientation only (another shorthand system, another language, another corpus): the LION
paper on Astrid Lindgren's Melin shorthand reports CER 24.5–29.8 % and WER 44.8–55.1 % for
line recognisers trained on one writer (Heil & Nauwerck, arXiv 2308.07799).

## It reads Bernays's vocabulary, not Gabelsberger shorthand

| words on the test pages | n | read correctly |
|---|---|---|
| word type occurs in the training lines | 638 | 76 % |
| word type does not occur in the training lines | 86 | 27 % |

(dev: 78 % of 343 and 33 % of 30.)  Gabelsberger outlines are abbreviated by rules that leave
out most vowels and many endings; a recogniser trained on 1,141 lines of one hand learns the
outlines of the words it has met and their parts, not the system.  Consequences:

* a rare technical term on an untranscribed page will usually be read as some other, known
  word, or as a non-word; the confidence model takes "the word was never seen in training" as
  an input and marks such words;
* the Ruess dictionary outlines (14.3 thousand printed outlines with their words) are used in
  training but carry over little to the handwriting;
* another hand or another subject would need its own transcribed lines.

## Kinds of errors (dev and test pages together, 329 wrong among 1,181 words)

| kind | share | examples (transcription → reading) |
|---|---|---|
| words split or merged differently | 38 % | überlegenheit → über leiter; sinngemäss → snn gemessen; deutungsfähige sätze → kes hege satz |
| word not in the training lines | 17 % | deduktiven → deduktive; erklärung → regelung; widerspruch → deprch |
| another known word | 16 % | wird → werden; liegt → log; gegenteil → geteilt |
| word missing | 10 % | mostly a dash or a formula region not marked |
| right stem, other ending | 9 % | würde → würden; beide → beiden; identischen → identische |
| near miss of a short word | 7 % | vom → von; in → im; vor → vier |
| formula region confused with a word, extra words | 3 % | |

Endings are often not written in the outline at all, so "right stem, other ending" is decided
by the language model, not by the ink.  (`reports/data/error_types_dev_test.json`.)

## Model and data

* Input: a line image, 96 px high (`src/lines.py`).  Network: convolutional front end,
  six Conformer-style blocks, CTC output over lower-case characters, punctuation, digits and
  one symbol for "formula region"; 10.0 M parameters (`src/htr/model.py`).  Formulas are not
  read: the expert's LaTeX is not a transcription of ink positions, and learning it from 1,100
  lines is hopeless; a formula region becomes `¤`.
* Training lines: every line of the 109 training pages that the hand alignment
  (`reports/alignment.md`) assigns to words of the expert transcription — 1,141 lines with
  text, 1,744 with the formula-only lines.
* Auxiliary data: single outlines from the Ruess dictionary (sampling weight 0.03 per entry against 1 per
  manuscript line: with 14,279 entries about 20 % of the draws that are not synthetic);
  synthetic lines pasted from outlines; and **cut-and-paste lines**: word images cut from the
  training lines by forced alignment (6.4 thousand crops of 1.8 thousand word forms, worst third
  dropped), arranged in the order of sentences of the in-domain text.  35 % of the steps use a
  synthetic batch, 80 % of those from the word bank.
* Augmentation: small affine and elastic distortions, stroke thickness, blur, noise, erased
  vertical bands.
* Optimiser AdamW, one-cycle schedule, exponential moving average of the weights (the average
  is what is evaluated and saved).

## How it got there

| run | what changed | dev CER (raw reading) |
|---|---|---|
| b1, b2 (1–1.5 k steps) | first attempts; labels from automatic line alignment | 0.99; judged "not learning" — the runs were ten times too short |
| b2_long (6.7 k steps) | automatic alignment for 90 pages, hand alignment for 26 | 0.93 |
| b3_hand (8 k steps) | **every line aligned by hand**; weight averaging | 0.89 → 0.37 |
| b4_bank (4 k steps, from b3) | + cut-and-paste lines from a word bank | 0.46 → 0.27 |
| b5_bank2 (14.8 k steps, from b4) | word bank cut again with the better model; stronger augmentation | 0.29 → **0.172** |

What mattered, in this order: clean line-level labels (the automatic alignment of a weak
model poisons its successor); enough steps; cut-and-paste lines; a language model with the
manuscript's own vocabulary.

Tried and dropped (details in `notes/NOTEBOOK.md`): sub-word units instead of characters (no
difference where it was tested); averaging the output over variations of the line image
(0.285 → 0.286–0.293); a unigram look-ahead in the beam search and a penalty for general
words (no effect); lines-only training without auxiliary data (faster per step, worse per
real line seen).

## Decoding

* Beam search over the CTC output with a lexicon (words of Bernays's transcribed text, of
  German Wikipedia articles on logic and mathematics, and the 20 thousand most frequent German
  words) and a Kneser–Ney trigram model; out-of-lexicon words are possible at a cost
  (`src/htr/decode.py`).  The optical score and the language score are kept apart in the
  output.  Settings: `config/decoder.json` (dev WER 0.319 / 0.298 / 0.291 / 0.291 for
  language-model weights 0.6 / 0.9 / 1.2 / 1.5).
* The 20 best readings of each line are re-ranked by a large language model
  (`src/htr/rescore.py`; a local 8-billion-parameter model used as a text model) which scores
  each reading as German text after the two preceding lines.  It chooses among readings the
  recogniser found in the ink; it cannot introduce a word.  Dev WER 0.300 → 0.262 (weights
  chosen on dev), test 0.341 → 0.312.
* The gap that remains to the oracle (test 0.312 against 0.280) is small: the main limit is
  that the right reading is not among the 20, i.e. the recogniser, not the language model.

## The production model is the split model

The plan was to read the untranscribed lines with a model trained further on all transcribed
lines, dev and test pages included (`b6_all`, 40 more epochs).  Such a model has no held-out
pages, so the same recipe was run in parallel with the dev and test pages still held out
(`b6_check`), with the rule, fixed while both were running, that the new model is adopted only
if the check run ends at or below the split model's dev error:

| | dev CER / WER (raw reading) |
|---|---|
| split model `b5_bank2` | 0.172 / 0.455 |
| `b6_check` after 40 more epochs | 0.179 / 0.476 |

Restarting the learning-rate cycle moved the model away from where it was and 40 epochs did
not bring it back.  The 10 % more lines that `b6_all` has seen are unlikely to make up for
that, and nothing could show it.  So `models/final/best.pt` **is** the split model: every
number on this page is a number of the model that produced the edition's machine readings.

A second purpose of `b6_all` failed for a reason worth recording: it was meant to weigh
wordings of 31 doubtful lines "out of sample", because those lines were left out of its
training.  But it starts from weights that had been trained on 24 of them for hundreds of
epochs; leaving a line out of fine-tuning does not make a network forget it (it reproduces
rare words of those lines with probability 1.00).  Only lines on the ten held-out pages can
be examined independently, and for those the split model is the right tool
(`reports/doubtful_words.md`, `reports/conjectures.md`; `src/htr/compare.py` now follows a
model's ancestry before it calls a line unseen).

## Reproduce

```
bash scripts/final_sequence.sh            # lists the steps
bash scripts/final_sequence.sh tune       # … read_blind, rescore_dev, test, calibrate, train_prod, read_all, edition
```
