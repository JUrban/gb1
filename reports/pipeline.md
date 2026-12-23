# The pipeline: from photographs to readings with confidence

What goal (B) of the task asked for: a reusable chain that takes photographs of a manuscript in
Gabelsberger shorthand and returns what is written, with alternatives and confidences instead of
confident guesses.  This file says what the chain consists of, how to run it, and what has to be
redone for other material.  Numbers are in `reports/recogniser.md` and `reports/calibration.md`.

## Run it

```
python pipeline.py read --photos FOLDER --out OUT [--model models/final/best.pt] [--translate]
```

| stage | output | what happens |
|---|---|---|
| pages | `OUT/pages/<photo>_{L,R,S}.png`, `OUT/pages.json` | the sheet is found in the photograph, perspective removed, a spread split at the gutter (`--single` for single leaves, `--rotate180` for upside-down shots) |
| lines | `OUT/lines/<page>/lNN.png`, `<page>.json`, `<page>_lines.jpg` | ink extraction (blue ink on grey paper), ridge-based line segmentation, every line deskewed and scaled to 96 px height |
| readings | `OUT/readings/<page>.json` | per line: raw reading of the recogniser; 20-best readings with lexicon and language model (optical and language score kept apart); where each word stands; for each word its optical support among all candidate words without language model |
| report | `OUT/<page>.md` | line-by-line reading with confidence classes and alternatives, running German text, optionally English |

Each stage is skipped when its output exists.  The photographs are only read
(`SOURCES.sha256` pins the supplied files; checked after a run).

Confidence classes: H ≥ 0.90, M ≥ 0.60, L ≥ 0.30 (printed `[Wort?]`), U < 0.30 (printed
`⟨Wort?⟩`, left out of the running text and never translated).  The probability is calibrated
on pages the recogniser has not seen (`src/htr/calibrate.py`).  Formulas are not read: a
formula region is the single symbol `¤`.

One spread (two pages, about 45 lines) takes about 20 s on the GPU plus 8 CPU processes for
the search.  Without a GPU, hide it (`HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=`) and the same
code runs on the CPU (threads capped by `HTR_THREADS`, default 8).

## Parts and where they come from

| part | file | trained / built from |
|---|---|---|
| recogniser | `models/final/best.pt` (CNN + Conformer-style encoder + CTC, 10 M parameters) | 1,340 hand-aligned lines of this manuscript, Ruess dictionary outlines, cut-and-paste lines from word crops (`src/htr/train.py`) |
| lexicon, language model | `models/lm/` | Bernays's transcribed text (1927 lecture, 1929/30 pages), German Wikipedia articles on logic and mathematics, a general frequency list (`src/lm/build.py`) |
| decoder settings | `config/decoder.json` | tuned on the dev pages (`src/htr/tune.py`) |
| calibration | `models/lm/calibration.json` | dev and test pages read blind (`src/htr/calibrate.py`) |
| candidate vocabulary for optical support | built at run time | word types of the Bernays transcriptions and the dictionary headwords (`src/htr/evidence.py`) |
| translation | local vision-language model with glossary and structural check (`src/mt.py`) | `transcription/TRANSLATION_GUIDE.md` |

## What the recogniser can and cannot do

* It was trained on **one hand** (Bernays, 1929/30) and on the vocabulary of one subject.
  On words that occur in its training lines it is right about two times in three before the
  language model and the confidence filter; on word types it has never seen it is right about
  one time in five (dev pages; see the recogniser report).  It reads this manuscript's
  vocabulary; it has not learnt Gabelsberger's system in general.
* The confidence model knows this: "does the word occur in the training transcription" is one
  of its inputs, so unseen words are rarely printed without a question mark.
* Other hands, other subjects: expect far worse readings and an optimistic calibration.  The
  calibration must be redone on transcribed pages of the new material.

## Adapting it to other material

1. **Pages and lines** have no manuscript-specific parameters apart from the ink colour model
   (`src/ink.py`: blue-black ink on light paper) and the expected text height.  Check
   `OUT/lines/<page>_lines.jpg` first.
2. **Transcribed pages of the new hand**, if any exist: parse them into tokens, align them to
   the lines (`src/autoalign.py` does it automatically from a first model; `scripts/check_align.py`
   draws the result for checking; the format is described in `annotations/align/README.md`), then
   train with `src/htr/train.py --init models/final/best.pt`.  In this project the automatic
   alignment put 89 % of the words on the right line with a nearly untrained model, and noisy
   alignments were the main reason why early models did not learn; hand-checking the alignment
   of a few dozen pages was worth more than any change of architecture.
3. **Word bank and cut-and-paste lines**: `src/htr/wordbank.py` cuts word images by forced
   alignment; `--bank` in training pastes them into new lines.  Repeat after the model improves.
4. **Language model**: add in-domain text to `data/lm/` and rebuild (`src/lm/build.py`).
5. **Calibration**: hold out some transcribed pages, read them with `read_pages.py --blind`, fit
   `calibrate.py`.
6. **Review**: `src/edition/review.py` makes sheets that put each proposed word next to known
   outlines of the same word; a reader who cannot read shorthand can still say whether the
   shapes agree (`annotations/review/BRIEF.md`, `reports/review.md`).

## Commands used for this manuscript, in order

```
python src/build_pages.py                      # photographs -> data/pages (manifest in annotations/)
python src/lines.py                            # line images
python src/texparse.py                         # expert transcription -> tokens per page block
python scripts/check_align.py all              # validate the hand alignments (annotations/align)
python src/lmtext.py && python src/lm/build.py # language model, lexicon
python src/htr/train.py ...                    # recogniser (exact calls in notes/NOTEBOOK.md)
python src/htr/wordbank.py --model M           # word crops by forced alignment
python src/htr/tune.py --model M --out config/decoder.json
python src/htr/read_pages.py --model M --pages 30,53,89,118,25,45,64,85,91,113 --blind --out data/readings_blind
python src/htr/calibrate.py --readings data/readings_blind --fit dev --test test --out models/lm/calibration.json
python src/htr/score.py --readings data/readings_blind --pages test
python src/htr/read_pages.py --model M --pages all             # data/readings
python src/edition/proposals.py [--translate]                  # transcription/machine_readings.tsv
python src/edition/lexicon.py                                  # lexicon.tsv, occurrences.tsv, contact sheets
python src/edition/unresolved.py                               # unresolved.tsv
python src/edition/build.py                                    # edition/pages/pNNN.md, edition/index.md
```
