# More data, more hands

Started 2026-12-23, results as of 2026-12-24, 22:53 (the sections "24 December" below are the newest).  Question: the recogniser read 72 % of the
words on unseen pages of the manuscript; can more material make it better, and more general?
Lab notes: `notes/NOTEBOOK.md`; commands of every run: `scripts/more_data_runs.sh`.

**In short**

* A second handwriting in the same shorthand — Cardinal Faulhaber's diaries with the edition's
  line-by-line transcription — is the material that helps.  Trained on both hands, the recogniser
  makes 11–12 % fewer character errors on Bernays's held-out test pages (decoded CER 0.162 → 0.143,
  95 % interval of the difference −0.032 … −0.006); word error falls from 0.341 to 0.329, which
  778 test tokens cannot secure.  At the end of the whole chain (after re-ranking) the character
  error is 0.156 → 0.140 and the word error 0.312 → 0.307: level in words.
* It also becomes a reader of the script and not only of one hand: on diary pages it never trained
  on, character error falls from 0.80 (production model) to 0.31.
* Printed material did not help: resizing the dictionary outlines to the manuscript's size changed
  nothing, and the books of `gbres1` have no keys; they wait for a recogniser good enough to label
  them.
* Targets that follow the script instead of the spelling (sign-level) made no reliable difference.
* 24 December: an audit and several focused studies found defects that cost accuracy for free
  (lines read without the padding they were trained with; a language model whose probabilities
  summed to 4-10 instead of 1; diary lines at 0.7 of the manuscript's size; a decoder that let a
  reading end in an unnamed word), and the diary material grew to 49,275 aligned lines.  With 2.5
  times more diary lines in the *old* training recipe the manuscript is read no better: the recipe's
  15,000 steps are now the limit, not the data.  Two long pre-training runs on all diary lines are
  under way; nothing below about them is a result yet.
* 24 December, afternoon: **the largest single gain so far is in the decoder, not in the recogniser.**
  The recogniser is too sure of its wrong readings; halving its log-probabilities before the search,
  not letting a reading end in a space, and the correctly normalised language model take three
  recognisers from 28.5 % to 23.0 % word error on the development pages (the best one from 27.6 % to
  20.7 %), before re-ranking.  Chosen on those four pages, so the size is optimistic; fold readings
  and one test-page reading will confirm or correct it.  Pre-training on 49,275 diary lines reads the
  diary hand at 0.162 character error (0.238 with 2,697 lines) but an unseen third hand hardly better:
  generality needs more hands, not more of one.
* 24 December, 17:00: **pre-training on the diaries, then fine-tuning on the manuscript, is the big
  step for the recogniser.**  The same recipe started from the diary-trained network reads the
  development pages at 10.0 % raw character error instead of 16.3 %, and at 17.4 % word error after
  decoding (73 of 420; 18.1 % without choosing the checkpoint on those pages).  The chain stood at
  30.0 % before and 26.2 % after re-ranking this morning.  Development pages only; test pages closed.

## Where the recogniser is weak

Ten held-out pages, 1,097 scored words, production model:

| word occurred in the training text | words | recogniser alone | after lexicon + language model |
|---|---|---|---|
| never | 116 | 0.12 | 0.28 |
| 1–2 times | 122 | 0.16 | 0.56 |
| 3–9 times | 211 | 0.42 | 0.64 |
| 10 times or more | 648 | 0.70 | 0.85 |

It recognises word shapes it has met and hardly reads signs.  For 221 of 292 wrong words the right
word is in the lexicon but not among the 20 best readings: the limit is the optical model.
Training text: 6,542 words of one hand.

## What did not help

* **Averaging three trained copies** (seeds): raw reading slightly better (dev CER 0.186 → 0.178),
  nothing after decoding (WER 0.300 → 0.305, 420 words).  Not adopted.

## Material

| source | what it is | labelled? | state |
|---|---|---|---|
| manuscript (Bernays) | 109 training pages, one hand | 6,542 words | in use |
| Ruess dictionary | 14,279 printed outlines with headword | yes, single words | in use — but see next section |
| `gbres1` (51 books, user, 23 Dec) | textbooks 1834–1925, readers, history | almost none: readers have no key; keyed rows only in a few textbooks | all readers and later textbooks cut into line images (`data/gb/lines`); to be machine-labelled later |
| `faulhaber` (user's download of the critical online edition, CC BY-SA 4.0, growing) | diary pages in Gabelsberger handwriting, transcription with **manuscript line breaks** | yes, line by line | 247 entries / 117 scans so far (1911–1919, 1933): 2,746 text lines, 37,678 words; pipeline `src/fh_*.py` |

## A flaw found on the way: the dictionary was at the wrong size

A word seen only as a printed dictionary outline was read no better in the manuscript than a word
never seen (7 % of 15 against 13 % of 101).  The shapes agree — Bernays writes textbook outlines —
but not the size: on 117 words present in both, the manuscript's outline is 1.64 × as tall, 1.39 ×
as wide, strokes 1.70 × as thick.  Augmentation covers ±10 %.  Rescaled copies
(`src/ruess_rescale.py`; ratios afterwards 1.00 / 0.93 / 1.21) are under test: production recipe,
two seeds, nothing else changed.

| run (dev pages, 314 scored words) | raw CER | decoded WER | word recall | words never seen (22) | seen 1–2 × (33) | 3–9 × (64) | 10 × + (195) |
|---|---|---|---|---|---|---|---|
| unchanged recipe, seed 1 (production) | 0.185 | 0.302 | 0.755 | 0.318 | 0.606 | 0.625 | 0.872 |
| unchanged recipe, seed 2 | 0.183 | 0.329 | 0.752 | 0.273 | 0.576 | 0.578 | 0.892 |
| unchanged recipe, seed 3 | 0.188 | 0.329 | 0.755 | 0.227 | 0.576 | 0.672 | 0.872 |
| dictionary at manuscript size, seed 1 | 0.187 | 0.312 | 0.745 | 0.182 | 0.576 | 0.656 | 0.867 |

No effect: every figure lies inside the spread of the three seeds (a second resized run, stopped at
epoch 60, was level with the baselines too).  The mismatch was real but is not what keeps printed
outlines from helping with Bernays's hand; the change is not adopted.  The table also shows the
resolution of the dev pages: the same recipe gives a decoded WER between 0.302 and 0.329.

## Faulhaber: from scans to labelled lines

1. `fh_parse.py` — the edition's HTML → text lines per scan, with flags (struck out, added above
   the line, unreadable, tabular) and the share of longhand (27 % of all characters).
2. `fh_pages.py` — crop the page (dark ground; facing-page sliver and leaf edges) and find the rows.
   The manuscript's segmenter joins neighbouring rows wherever loops touch, which on these close-set
   pages is often; the diary pages get their own row finder (row profile after levelling, one row per
   peak, touching rows cut apart, rows of differing slant treated strip by strip).  On the page used
   for checking: 28 rows found, 28 in the edition.
3. `fh_align.py` — per scan a monotone alignment of text lines to line images, scored by the
   recogniser (how much worse the text explains the image than the free reading, per character),
   with a check of width against text length, and for every pair the share of all alignments that
   contain it.  Works with a recogniser that cannot read the hand, because the text and its order
   are known.
4. `fh_export.py` — keep sure pairs of clean, mostly-shorthand lines; scans with number divisible
   by 8 are a check set that is never trained on.

| round | recogniser used for alignment | scans | text lines | paired | kept for training | check lines |
|---|---|---|---|---|---|---|
| 0 | production (Bernays only) | 66 | 1,325 | 776 | 226 (4,463 words) | 26 |
| 1 | production + 226 Faulhaber lines, 15 epochs | 117 | 2,746 | 2,408 | 1,170 (19,569 words) | **162 (2,575 words), frozen as the check set** |
| 2 | two-hand model (1,170 lines), epoch 110 | 225 | 5,004 | 4,549 | **2,697 (41,612 words)** | — |

Where two rounds are both sure of a pair they name the same text line: rounds 0 and 1 in 505 of
505 pairs, rounds 1 and 2 in 3,799 of 3,803.
Seven training pairs checked by eye against the longhand words in them: seven right.

Reading the 162 check lines (recogniser alone, no language model):

| recogniser | trained on Faulhaber lines | CER | WER |
|---|---|---|---|
| production | 0 | 0.803 | 0.983 |
| bootstrap (`f1_boot`, 25 epochs) | 226 | 0.586 | 0.912 |
| two hands (`f2_joint_r1a_s1`) | 1,170 | 0.379 | 0.774 (after decoding with a diary language model: 0.658) |
| two hands (`f2_joint_r2_s1`) | 2,697 | 0.311 | 0.686 (after decoding: 0.545) |

The first row is the measure of how little the production model had learnt about the script as
such: shown the same shorthand system in another hand, it reads one character in five.

## A second hand helps with the first

Production recipe, same seed, same lexicon and language model; the only change is that Faulhaber
lines are added to the training data.  Bernays's four dev pages (314 scored words):

| run | raw CER | decoded WER | 20-best oracle WER | word recall | never seen (22) | 1–2 × (33) | 3–9 × (64) | 10 × + (195) |
|---|---|---|---|---|---|---|---|---|
| Bernays only, seed 1 (production) | 0.185 | 0.302 | 0.241 | 0.755 | 0.318 | 0.606 | 0.625 | 0.872 |
| Bernays only, seed 2 | 0.183 | 0.329 | 0.241 | 0.752 | 0.273 | 0.576 | 0.578 | 0.892 |
| Bernays only, seed 3 | 0.188 | 0.329 | 0.236 | 0.755 | 0.227 | 0.576 | 0.672 | 0.872 |
| + 1,170 Faulhaber lines, seed 1 | 0.180 | 0.281 | 0.207 | 0.796 | 0.364 | 0.606 | 0.688 | 0.913 |
| + 2,697 Faulhaber lines, seed 1 | 0.172 | 0.286 | 0.219 | 0.780 | 0.227 | 0.545 | 0.734 | 0.897 |
| + 2,697 Faulhaber lines, seed 2 | 0.170 | 0.281 | 0.219 | 0.780 | 0.273 | 0.576 | 0.703 | 0.897 |

On these four pages all three two-hand runs are ahead of all three Bernays-only runs, before and
after decoding; the raw reading improves with the amount of Faulhaber data (0.185 → 0.180 →
0.172), and the second seed of the larger run repeats the first (0.170, 0.281).  The pages are
too few to rank the two-hand runs against each other (one word is 0.3 points).

**Test pages.**  The candidate was fixed before looking: the two-hand model with the most data.
Six test pages, read blind, 99 lines, 778 tokens; paired bootstrap over lines
(`src/htr/paired.py`, `reports/data/paired_test_b5_vs_f2r2.json`):

| | production (Bernays only) | two hands | difference | 95 % interval |
|---|---|---|---|---|
| raw CER | 0.190 | 0.169 | −0.021 | −0.032 … −0.010 |
| decoded CER | 0.162 | 0.143 | −0.019 | −0.032 … −0.006 |
| raw WER | 0.490 | 0.470 | −0.019 | −0.050 … +0.012 |
| decoded WER | 0.341 | 0.329 | −0.012 | −0.037 … +0.013 |
| 20-best oracle WER | 0.280 | 0.251 | −0.030 | |
| recall of words seen in training (638) | 0.737 | 0.752 | | |
| recall of words not seen (86) | 0.244 | 0.279 | | |

The improvement is secured for characters and points the same way for words, where it is small.

**The whole chain.**  With the re-ranking stage on top (local language model choosing among the
twenty candidates, its two weights tuned on the dev pages for each recogniser;
`reports/data/paired_test_b5_vs_f2r2_rs.json`):

| test pages, end of chain | production | two hands | difference | 95 % interval |
|---|---|---|---|---|
| CER | 0.156 | 0.140 | −0.016 | −0.031 … −0.002 |
| WER | 0.312 | 0.307 | −0.005 | −0.033 … +0.021 |
| recall of words seen in training (638) | 0.760 | 0.771 | | |
| recall of words not seen (86) | 0.267 | 0.302 | | |

Ten per cent fewer wrong characters, secured; in whole words the two chains are level (four words
of 778).  The re-ranker was already repairing from context part of what the better recogniser now
reads by itself, so most of the word-level lead is taken back.  With 2,697 diary lines the result
is a better recogniser, not yet a noticeably better edition.

## Targets that follow the script instead of the spelling

Gabelsberger does not write everything German spelling writes: a doubled consonant is written
once, the lengthening h and the e of "ie" are not written, ck, tz, dt, th, ph are one sign each, and
sch, ch, st, sp, pf, ng, qu and the diphthongs have signs of their own.  A recogniser trained to
output the spelling has to know the word to produce letters that are not on the paper.  With
`--signs` (`src/htr/signs.py`) it is trained to output what is written; the decoder searches over
these written forms, adds up the language model's probability over the words that share a form
(war / wahr), and lets the word trigram choose among them.  The 200 most frequent words keep their
spelling: they are written with fixed short forms, and many of them differ exactly in what the
rules remove (in / ihn, das / dass).  The idea follows Heil & Nauwerck's result for Swedish Melin
shorthand (IJDAR 2025), where targets close to a diplomatic transcription beat spelling.

What the scheme costs before any image is read: decoding a perfect sign sequence of the dev pages
gives WER 1.0 % (spelling: 0.35 %, the words missing from the lexicon), so about 0.7 % of the words
are lost to forms that the script itself does not tell apart.

Same data (Bernays + 1,170 Faulhaber lines), same seed, same decoder settings:

| targets | Bernays dev: decoded WER | decoded CER | 20-best oracle WER | word recall | Faulhaber check: decoded WER | decoded CER |
|---|---|---|---|---|---|---|
| spelling | 0.281 | 0.149 | 0.207 | 0.796 | 0.658 | 0.414 |
| sign-level | 0.271 | 0.134 | 0.181 | 0.793 | 0.612 | 0.391 |

With 2,697 Faulhaber lines the comparison was repeated:

| targets | Faulhaber lines | Bernays dev: decoded WER | decoded CER | oracle WER | recall | Faulhaber check: decoded WER |
|---|---|---|---|---|---|---|
| spelling | 2,697 | 0.286 | 0.145 | 0.219 | 0.780 | 0.545 |
| sign-level | 2,697 | 0.305 | 0.147 | 0.212 | 0.777 | 0.553 |

The lead of the first pair did not repeat.  **No reliable difference**; the scheme stays in the
code (`--signs`, decoder support, tests) and is not adopted.  Why so little: on the dev pages only
45 of 1,770 letters are ones the rules remove — the shorthand's economy lies less in silent
letters than in abbreviation, which no spelling rule captures.

## The book collection (`gbres1`)

Fifty-one books: Gabelsberger's manuals, textbooks from 1853 to 1925, readers, histories.  They are
almost entirely shorthand without a key.  What was tried:

* **Dictionary outlines at the manuscript's size** (the books showed the mismatch): no effect, above.
* **Machine labels.**  43,566 line images are cut from eleven readers and textbooks
  (`src/gb_harvest.py`), a general language model was built for them (`models/lm_gen`: 4.3 M
  tokens of public-domain prose from Project Gutenberg and the wiki sample).  A printed reader of
  1,509 lines was read by four recognisers: 59–64 % of the raw words are words at all, two
  recognisers agree on 38–46 % of the decoded words, and on two lines out of 1,509 in full.
  Nothing there can serve as a label yet.
* **The rules of the system**, as stated in the textbooks, went into the sign-level targets: tested,
  neutral.

So the books have not improved the recogniser.  They remain prepared material for a recogniser
that reads print, and three ways to get there are noted in the notebook (keyed textbook rows,
identifying the readers' texts and aligning them as was done for the diaries, self-supervised
pre-training).

## How general is it now?

| trained on | reads Bernays (dev pages, raw CER) | reads Faulhaber (check lines, raw CER) |
|---|---|---|
| Bernays + dictionary | 0.185 | 0.803 |
| Bernays + 1,170 Faulhaber lines + dictionary | 0.180 | 0.379 |
| Bernays + 2,697 Faulhaber lines + dictionary | 0.172 | 0.311 |
| 2,697 Faulhaber lines + dictionary, no Bernays material | 0.611 | 0.238 |

The first row is a recogniser of one hand; the third reads two hands with one set of weights and
is better at the first hand than the specialist was.

The first and last rows are the honest measure of generality: a recogniser reads a hand it has
never seen at a character error of 0.6–0.8, in either direction.  One training hand does not make
a reader of the script, and two hands make a reader of those two.  That agrees with the
literature on writer-independent recognition, where independence comes from the number of
writers.  What the second hand does buy is a better reader of the first, and a model that needs
only a few transcribed pages of a third hand to be brought to it (the diaries went from 0.80 to
0.59 with 226 lines and to 0.38 with 1,170).

## 24 December: defects found, the diaries at scale, what is running

### Defects that cost accuracy, found by review and fixed

| defect | how it was found | effect of the fix (development pages, two-hand model) |
|---|---|---|
| A line was read alone with at most 15 px of blank padding; in training every line carries padding up to its batch's width, and the normalisation layers average over it | code audit | raw character error 0.172 -> 0.163 with 320 blank columns appended (five models: 0.6-1.4 points each) |
| After a full stop inside a line the decoder scored the next word as a continuation of the sentence | code audit | diary check lines: CER 0.368 -> 0.361; manuscript: within noise |
| The language model was not a probability distribution: each component spread its floor over its own small vocabulary, so P(w given context) summed to 4.4-9.5 over the lexicon and every word outside the notes got nearly the same score | language-model study, confirmed by summing | rebuilt model `models/lm_best`: perplexity by leaving pages out 141 -> 108; decoded WER 0.293 -> 0.279 (6 words of 420: not secured) |
| The share of longhand in a diary line was inflated by the markup's indentation; a third of the clean lines were excluded instead of a fifth | yield analysis | 22 % more training lines from the same alignment |
| Diary line images came out at about 0.7 of the manuscript's size (the scale estimate does not mean the same on the two hands) | code audit | models read the other hand 8-9 points better at the matched size; all diary lines re-cut at 1.35 x |
| A reading could end in a space ("another word follows") and keep the score of a line it does not contain | audit with an outside reader's kit | with a wider per-frame gate: 123 -> 116 word errors; not yet adopted (weights to be re-tuned together with the new language model) |
| Held-out pages' word crops stayed in the cut-and-paste lines (no effect on the standard split; a leak in any fold run) | cross-validation harness | fixed before the first fold run |

Negative results of the same day: re-cutting the manuscript's lines does not help (raw character error
20.6 % old against 20.8 % new cut; of the 243 lines flagged approximate only 78 have a cutting defect);
fine-tuning the two-hand model on the manuscript alone is level (raw CER 0.163 -> 0.164); a character
model for unknown words, 4-grams and more general prose do nothing for the language model; recombining
readings across the 20-best list gives nothing.

An audit of where right readings are lost (development pages, 123 word errors): for 117 the recogniser
itself scores the wrong reading higher, for 81 by more than 10 nats; about 11 are recoverable by search.
The optical model is where the room is.

### The diaries at scale

The user's download reached 8,175 entries with 80,546 transcribed lines (983,039 words) on 2,796 scans.
Reading the scans on the GPU and aligning them to the edition's lines takes 23 minutes for everything.

| alignment round | scans | pairs | sure training lines | words |
|---|---|---|---|---|
| 2 | 225 | | 2,697 | |
| 3 (corrected longhand filter) | 511 | 12,531 | 8,219 | 122,477 |
| 6 | 2,790 | 72,879 | **49,275** | **677,598** |

Of the lines sure in rounds 3 and 5, 12,241 of 12,242 carry the same text: the alignment is stable under
a change of model.  6,812 lines from 335 scans are never trained on.

### More diary lines in the old recipe do not help the manuscript

`f2_joint_r3_s1` is the production recipe with 6,709 diary lines instead of 2,697, same 15,000 steps
(each diary line seen about 18 times instead of 42).  Same reading code and decoder for both:

| | Bernays dev: raw CER | decoded CER | decoded WER | best of 20 (WER) | diary check lines: raw CER | decoded WER |
|---|---|---|---|---|---|---|
| 2,697 diary lines (`f2_joint_r2_s1`) | 0.163 | 0.137 | 0.293 | 0.207 | 0.311 | 0.536 |
| 6,709 diary lines (`f2_joint_r3_s1`) | 0.164 | 0.140 | 0.279 | 0.188 | 0.298 | 0.519 |

Level on the manuscript (the word figures differ by 6 words of 420), a little better on the diaries —
while a model trained on 2,697 diary lines *alone*, seeing each about a hundred times, reads the check
lines at 0.238.  The joint recipe is short of steps for this much material, as an outside reader of the
repository had worked out from the sampling weights.  The consequence is a change of method, not more
of the same.

### What is running (no results yet)

Pre-training on all 49,275 diary lines at the corrected size, without any Bernays material, to be
followed by fine-tuning on the manuscript and by five-fold reading of its pages:

* fast arm: the present 10 M network and code, 20,000 steps;
* large arm: 29.5 M parameters, padding-independent normalisation, an auxiliary CTC loss, the revised
  augmentation, 40,000 steps at batch 16.

The test pages stay closed until one arm has been chosen on the development pages and the folds, and
that choice is written in the notebook first.

## 24 December, afternoon: the decoder, the complete diaries, a third hand

### The decoder trusted the recogniser too much

A study of where the right word is lost on the development pages (four recognisers) found that the
lexicon is not the problem: 6 of 420 tokens cannot be spelled from it, and a larger lexicon makes
things worse.  Of 109-115 wrong tokens per recogniser about 30 are among the 20 readings but not
chosen, 20-30 appear only with a much wider search, and 55-60 in no list; at nine error places in ten
the right text has the *lower* optical score.  The recogniser is confident where it is wrong, and
the remedy is to trust it less: its log-probabilities are multiplied by 0.5 before the search (with a
look-ahead over the lexicon, beam 192, ten symbols per frame).  Together with the rule that a reading
may not end in a space, and re-measured with independent code:

| settings | `b5_bank2` (production) | `f2_joint_r2_s1` | `p2_ft_jr2_s1` | truth among 20 readings (errors left) |
|---|---|---|---|---|
| previous, old language model | 120 | 123 | 116 | 95 / 87 / 83 |
| temperature 0.5, look-ahead, no final space | 113 | 106 | 102 | 76 / 68 / 67 |
| the same, correctly normalised language model | **107** | **96** | **87** | 71 / 65 / 67 |

(word errors of 420 on the development pages).  The normalised language model is worth 13 errors
under the old settings and 31 under the new ones, summed over the three: once the optical scores are
tempered, the language model decides more, and its defects cost more.  None of the words either
lexicon credits to the notes comes from a held-out page.  The values were chosen on these four pages
(each leave-one-page-out choice gives the same ones), and the figures are before the LLM re-ranking,
whose weights and whose calibration belong to the old score scale and have to be redone.  These are
the new default settings (`config/decoder.json`); decoding takes 1.6 s per line instead of 0.1.

### All of the diaries, and what they do

The download is complete: 4,293 scans, 114,000 text lines, 1.38 million words.  Aligned as round 7:
**69,641 training lines with 953,749 words**, 9,551 more on scans kept out of training.  Three faults
of our own parser were found in the targets and repaired (alternative readings of one outline joined
into one word, 476 lines; fractions glued to figures, 1,014 lines; words written below the line
included, 41); the edition itself turned out to be close to diplomatic: punctuation and abbreviations
are in the ink, so nothing is stripped or expanded.  The two hands differ in slant as well as in size
(main strokes 38 degrees from the vertical in Bernays, 14 in Faulhaber); a model of one hand reads the
other 4-6 points better when the slant is matched, in both directions and with two different models,
so the diary lines for the next run are sheared by 0.3 on top of the factor 1.35.

A 10 M network trained on 49,275 diary lines alone, read without language model:

| lines of | character error |
|---|---|
| Faulhaber, scans never trained on | 0.162 (0.238 with 2,697 lines; 0.30-0.31 for the two-hand models) |
| Bernays, never seen | 0.57 (0.50 with the slant matched) |
| Schmitt, never seen | 0.51 |

### A third hand, and how general the models are

Carl Schmitt's diaries (TEI edition, CC BY-NC-ND: kept local, and models trained with them are kept
apart) give 4,479 aligned training lines and 620 check lines.  No model has trained on them, which
makes them the first honest test of generality:

| model | trained on | Schmitt check lines, character error |
|---|---|---|
| `b5_bank2` | Bernays | 0.683 |
| `f2_joint_r2_s1` | Bernays + 2,697 Faulhaber lines | 0.557 |
| `f4_fhonly_r2_s1` | 2,697 Faulhaber lines | 0.543 |
| `p1_fh_r6z_s1` | 49,275 Faulhaber lines | 0.514 |

A second hand brings an unseen third from 0.68 to about 0.55; eighteen times more of that second hand
adds three points.  For a reader of the script, the number of hands counts.  Further material now on
disk and going into the next pre-training: 8,845 outlines from Schiff's dictionary (4,876 words that
Ruess's lacks), 1,659 rows of printed shorthand with their text.

### Smaller repairs

* 19 typing errors in the transcription (nicth, normalfrom, varaiblen, ...) are corrected in the
  training labels through a table; the source file is untouched.
* Training now takes its architecture from the start model and refuses tensors that do not fit (a large
  checkpoint given to the small recipe used to be loaded with most of its encoder reset, silently);
  the learning-rate schedule counts the batches really made (wide lines made 8 % more than assumed,
  so the last epochs of the pre-training ran at a learning rate of zero).
* The rescue of rare words in the cut-and-paste lines groups by the word without its punctuation
  and applies every check before choosing (423 forms gain a crop).

### Pre-train on the diaries, fine-tune on the manuscript

The production recipe (150 epochs, word bank, dictionary; diary lines mixed in at a low weight) was run
once more, started from the network pre-trained on 49,275 diary lines instead of the old start
(`models/f2_joint_a1_p1r6z_s1`, 1 h 45 min).  Development pages, new decoder, normalised language model:

| model | raw character error | word errors of 420 after decoding | truth among 20 readings (errors left) |
|---|---|---|---|
| `b5_bank2` (production) | 0.176 | 107 (25.5 %) | 71 |
| `f2_joint_r2_s1` (two hands, old start) | 0.163 | 96 (22.9 %) | 65 |
| `p2_ft_jr2_s1` | 0.164 | 87 (20.7 %) | 67 |
| **pre-trained start, checkpoint chosen on these pages like the others** | **0.101** | **73 (17.4 %)** | 44 |
| pre-trained start, last checkpoint | 0.100 | 76 (18.1 %) | 42 |

After 35 of its 150 epochs the run was where the old start ended.  Words that never occur in the
training pages are read right 41 % of the time (32 % before), words seen once or twice 77 % (64 %),
3-9 times 86 % (73 %), ten times or more 94 % (91 %): the gain is largest where the recogniser has to
know the script and not the word.  It also reads the diary check lines at 0.184 (0.30 for the old
two-hand models) and Schmitt, whom it never saw, at 0.496.

What a chooser can still add on top was measured three ways on the readings of the best older model
(87 errors): the local 8 B language model, 81 with weights tuned on these pages and 87 with weights
chosen on the other three; Sonnet and Opus given the 20 readings of every line in page order and
nothing else, 84 and 82.  The best reading in each list would leave 67.  After the decoder change the
choice among 20 whole-line readings is no longer where the errors are; they are in what the
recogniser offers.

Repeated on the new model's readings (73 errors; the best reading in each list would leave 44): the
local model 68 at its best weights and 82 when the weights are chosen on three pages and applied to
the fourth; Opus picking whole lines 66 (7 lines better, none worse); Opus replacing single words by
alternatives the recogniser offers 68.  A context reader held to the candidates does no harm and
recovers about a quarter of what the lists hold; whether re-ranking stays in the chain is decided on
the folds, not on 61 lines.

Ten of the 73 errors are tokens that differ only in an attached punctuation mark, seven are missed
stand-alone marks or numerals.  Counting letters, digits and formula marks only (407 tokens) the new
model makes 55 errors, **13.5 %**; the production model with the old decoder made 103, 25.3 %.

### The large network did not train as configured

The 29.5 M network (12 layers) on all 69,641 diary lines sat on the first plateau of the CTC loss for
30 epochs (loss 2.8; the 10 M network was at 1.1 by then) and wrote only the commonest vowels.  The
data were checked and are sound (the trained 10 M model reads random rows of the new file at 14 %
character error).  Started again with its convolutional layers taken from the trained 10 M diary
model and the twelve encoder layers fresh, it left the plateau after five epochs and was at 1.59
after ten (the 10 M network: 2.26).  A variant with half the learning rate and everything fresh was
stopped at epoch 7, before it could show anything.  33 minutes of GPU were lost; the configuration
should have been watched for 20 minutes before a 9-hour run was queued on it.

### Unseen pages in general: about 29 %, and the development pages are easy

The four development pages are 61 lines.  To measure on more, the same recipe is trained five times,
each time without a fifth of the manuscript's pages (and without their words in the language model and
the word bank), and each fifth is read by the model that never saw it (`scripts/cv.py`; 930 scored
lines in all; the six test pages are in no fold).  Two of the five folds are in:

| fold | lines | words | raw character error | raw word error | decoded character error | decoded word error |
|---|---|---|---|---|---|---|
| 0 | 186 | 1,076 | 15.9 % | 45.4 % | 12.6 % | 30.4 % |
| 1 | 165 | 1,078 | 14.7 % | 42.3 % | 11.1 % | 28.1 % |
| both | 351 | 2,154 | 15.3 % | 43.8 % | 11.9 % | **29.3 %** |

So the new recipe reads an unseen page of this manuscript with about 29 % word error, not 17 %.  The
17.4 % above is true of the four development pages, which are easier than the average page: on
development page 89, which is in fold 0, the fold model makes 24 errors and the model above 20 (of
132), so the fold models are not much weaker; the other pages are harder.  Page 4 alone (a reading
list in Latin script with English titles, not shorthand) has 64 % and a sixth of fold 0's errors;
pages 3, 5, 60, 104 and 108 are between 30 and 43 %.  With punctuation ignored fold 0 is at 25.5 %.

This changes how every figure in this report is to be read.  All development-page figures, old and
new, are flattered by the same pages, so the order of the models stands, but the level does not
carry over.  The old chain cannot be run on the folds (its starting model was trained on every
page), so the like-for-like comparison of old and new is the single reading of the six test pages,
where the old chain had 34.1 % (32.9 % for the two-hand model).

What the folds have settled so far, on two folds:

* The decoder's flattening of the recogniser's certainty is right in kind; on fold 0 its best value
  is 0.6-0.7 instead of 0.5 (316 against 328 errors, interval of the difference −2.1 … −0.3 points).
  The size of the general word list and the price of unknown words make no difference.  Nothing is
  changed before all five folds are in.
* Re-ranking with the local language model, with its two weights chosen on the other fold: 630 → 614
  errors (−0.7 points, 95 % interval −1.8 … +0.2).  Same direction on both folds, not yet secured.
  The old weights are outside the good region and are re-fitted either way.
* Confidence: fitted on fold 0 and tested page by page, the calibrated probability is close to the
  truth (expected calibration error 0.017; raw 0.140).  Words marked high are right 94 % of the
  time, medium 78 %, low 43 %.

### Running (24 December, 22:53)

* The large pre-training in its repaired form (`models/p1_big_r7zs_h_cnn_s1`): epoch 194 of 550,
  loss 0.50 and falling; ends about 07:00 on 25 December, its fine-tuning on the manuscript about
  11:00.
* Folds 2-4 of the new recipe, one after the other beside it; the last is read by about 04:10.  Then:
  the figure on 930 lines, the decoder settings, the decision on re-ranking, the calibration.
* After that the choice between the 10 M and the 29.5 M model is written down, and only then are the
  test pages read, once.

## 25 December: where the gain came from, and what this report is no longer about

This report follows the question "can more data make the recogniser better".  The answer so far, on pages no
model saw:

| step | word error on the folds (3,247 tokens) | on the six test pages (778 tokens) |
|---|---|---|
| chain of 23 Dec (recogniser `b5_bank2`, lexicon + language model) | no fold figure (its start model saw all pages) | 34.1 % |
| recogniser pre-trained on 49,000 diary lines of another hand (`A1`) | 29.3 % | 23.4 % |
| + a reader with knowledge of German and logic, text only | 19.4 % | 13.4 % |
| + the same kind of reader looking at the rows again | 15.1 % | 10.9 % |

More data gave about a third of the gain (the diaries; 34.1 -> 23.4 on the test pages).  The larger part
came from readers that use no training data of this hand at all (`reports/corrector.md`), and the work has
moved there: the user's question of 24 December was what to do when there is no more Bernays data, and
whether reading can be learned from little, as people do.  Later findings in that direction (a reader who
reads the pages from the images with only a gallery of labelled outlines; a term the transcription had
missed) are in `reports/corrector.md`, `reports/investigation.md` and the notebook.

Still running from the data side: the large pre-training on all 69,641 diary lines (`p1_big_r7zs_h_cnn_s1`),
to be fine-tuned and judged on the folds; a fold with consonant-skeleton targets (`w3`).  Two agent studies
of the spelling target concluded that it is not where the errors come from (notebook, 25 Dec 01:12).

## What is next (as of 23 December; superseded by the sections above)

1. More diary pages: the download stands at 466 entries of about 10,900; on the diaries' side the
   error is still falling fast with every doubling, and the manuscript's raw error has followed
   (0.185 → 0.180 → 0.172).  The chain is incremental: `scripts/more_data_runs.sh faulhaber TAG MODEL`.
2. Measure the re-ranking stage with the two-hand model (its 20-best lists contain the right line
   more often), then decide on installing it as the production model; the edition is unchanged so far.
3. A second seed of the two-hand recipe and the model without Bernays material are training.

## Sources

* Kritische Online-Edition der Tagebücher Michael Kardinal von Faulhabers (1911–1952),
  https://www.faulhaber-edition.de — scans and transcriptions CC BY-SA 4.0.  The files are the
  user's download and are not part of this repository; neither are the line images and training
  files derived from them (`data/fh/`).  A model trained on them should be passed on with this
  attribution.
* `gbres1`: scans of printed Gabelsberger books, 1824–1925 (user's collection).
* Project Gutenberg, 150 public-domain German prose works (language-model text only;
  `src/lm/fetch_gutenberg.py` lists how they were chosen).
* R. Heil, M. Nauwerck, *Handwritten Stenography Recognition and the LION Dataset*, IJDAR 28 (2025).
