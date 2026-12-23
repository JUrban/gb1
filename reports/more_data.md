# More data, more hands — work in progress

Started 2026-12-23.  Question: the recogniser reads 72 % of the words on unseen pages of the
manuscript; can more material make it better, and more general?  This report is updated as results
come in; the lab notes are in `notes/NOTEBOOK.md`.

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
| `faulhaber` (user's download of the critical online edition, CC BY-SA 4.0, growing) | diary pages in Gabelsberger handwriting, transcription with **manuscript line breaks** | yes, line by line | 123 entries / 66 scans so far: 1,327 text lines, 20,322 words; pipeline `src/fh_*.py` |

## A flaw found on the way: the dictionary was at the wrong size

A word seen only as a printed dictionary outline was read no better in the manuscript than a word
never seen (7 % of 15 against 13 % of 101).  The shapes agree — Bernays writes textbook outlines —
but not the size: on 117 words present in both, the manuscript's outline is 1.64 × as tall, 1.39 ×
as wide, strokes 1.70 × as thick.  Augmentation covers ±10 %.  Rescaled copies
(`src/ruess_rescale.py`; ratios afterwards 1.00 / 0.93 / 1.21) are under test: production recipe,
two seeds, nothing else changed.

| run | dev raw CER | dev raw WER |
|---|---|---|
| unchanged recipe, three seeds | 0.172 / 0.176 / 0.174 | 0.455 / 0.464 / 0.433 |
| dictionary at manuscript size, two seeds | *running* | *running* |

## Faulhaber: from scans to labelled lines

1. `fh_parse.py` — the edition's HTML → text lines per scan, with flags (struck out, added above
   the line, unreadable, tabular) and the share of longhand (27 % of all characters).
2. `fh_pages.py` — crop the page (dark ground; facing-page sliver and leaf edges), cut lines,
   normalise like manuscript lines.
3. `fh_align.py` — per scan a monotone alignment of text lines to line images, scored by the
   recogniser (cost = how much worse the text explains the image than the free reading, per
   character).  Works with a recogniser that cannot read the hand, because the text and its order
   are known.
4. `fh_export.py` — keep unambiguous pairs of clean, mostly-shorthand lines; scans with number
   divisible by 8 are a check set that is never trained on.

| round | recogniser used for alignment | text lines | paired | kept for training | check lines | CER of that recogniser on the check lines |
|---|---|---|---|---|---|---|
| 0 | production (Bernays only) | 1,325 | 802 | 258 (4,829 words) | 34 | 0.66 |

## Plan (see the notebook entry "Generality")

1. One recogniser trained jointly on all sources; figures on Bernays's dev pages by exposure
   bucket, on the Faulhaber check lines, and leave-one-hand-out.
2. Sign-level targets (one symbol per shorthand sign, after Heil & Nauwerck's result on another
   shorthand) on the same data.
3. Readers of `gbres1`: machine labels from the joint recogniser, or self-supervised pre-training.

## Sources of the Faulhaber material

Kritische Online-Edition der Tagebücher Michael Kardinal von Faulhabers (1911–1952),
https://www.faulhaber-edition.de — scans and transcriptions CC BY-SA 4.0.  The files are the
user's download and are not part of this repository.
