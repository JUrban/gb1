# Line alignment of the expert transcription (report)

Status: 23 December 2026. Covers every manuscript page that has any expert transcription
(119 of 125; pp. 49, 73, 78, 86, 110, 111 have none).

## What the alignment is

The expert transcription (`PB-MathLog27-30.tex`) gives the text page by page, without line
breaks and with gaps (`TBC`, `-formulas`). The recogniser and the edition need to know which
words stand on which written line. `annotations/align/pNNN.txt` records this for each segmented
line of a page (`data/lines/pNNN.json`):

* a list of token indices of the page's transcription block (words, punctuation, formulas);
* `U` shorthand that the transcription does not cover;
* `F` formulas only, not covered by the transcription;
* `X` not text (page number, rule, stroke, stray mark);
* `!` after the line number: approximate (ink and tokens do not correspond exactly: a struck-out
  word without a token, an outline cut by the segmentation, an untranscribed formula on the line).

Format and rules: `annotations/align/README.md`. Validator: `scripts/check_align.py` (each token
used at most once, every line classified, token ranges inside the block; it also writes check
sheets with each line image above its assigned text).

## How it was made

26 pages were aligned by me while the protocol was developed. The other 93 pages were aligned in
24 batches by sub-agents working from one written brief (`annotations/align/BRIEF.md`): they look
at the colour line crops (`data/linecrops/`), the page overview and the check sheets, and place
the tokens using what can be read without knowing the shorthand: formulas, longhand words and
numerals, punctuation, the number of outlines on a line, and outlines that recur where the
transcription repeats a word. They do not read Gabelsberger. Each batch took 4–9 minutes and
130–190 thousand tokens.

Every file passes the validator. I inspected the reports of all batches and recorded their
observations in `notes/alignment_findings.md`.

## Totals

| | training pages (109) | dev (4) | test (6) |
|---|---|---|---|
| lines with transcribed tokens | 1,141 | 82 | 117 |
| … of them approximate (`!`) | 272 | 21 | 18 |
| word tokens on them | 5,756 | 507 | 838 |
| shorthand not transcribed (`U`) | 575 | 0 | 0 |
| formulas not transcribed (`F`) | 603 | 0 | 1 |
| not text (`X`) | 275 | 5 | 6 |

7,101 of the 7,188 transcribed word tokens (98.8 %) are assigned to a line. The rest stand on
ink that the segmentation did not put into any line image (page edges, outlines cut away),
or belong to passages that are transcribed in the block of a neighbouring page
(the addition on p. 54 belongs to p. 51, the insertion on p. 27 to p. 26).

## How far it can be trusted

* **Line level.** Lines are anchored by formulas, longhand and punctuation, which the readers
  read reliably: of eight formula readings that contradict the transcription, picked by me
  across batches and checked on the crops, eight were right. A line assignment is therefore
  normally certain where the line contains such an anchor, and rests on outline counts where it
  does not; the readers flagged the places where a boundary between two lines was a judgement
  (about 40 are listed in their reports and in the comments of the files).
* **Not word level.** The alignment says which words are on a line, not where on the line each
  word is. Word positions come later from forced alignment with the recogniser.
* **Reproducibility (independent second pass).** Thirteen pages were aligned a second time,
  blind, by other readers (`annotations/align2/`; they were told not to open the first-pass
  files, sheets or notes): nine of the ten dev/test pages (all but p. 85, the worked example of
  the brief), and a random sample of four partly transcribed training pages (26, 33, 100, 104;
  seed 20261223). `scripts/align_agreement.py`:

  | | pages | tokens on the same line | line kinds equal |
  |---|---|---|---|
  | dev/test pages (fully transcribed) | 9 | 1,536 / 1,539 (99.8 %) | 191 / 192 |
  | partly transcribed pages | 4 | 237 / 237 | 112 / 113 |

  The three token differences are a small word at a line break (p. 45 "der", p. 91 "da") and a
  full stop (p. 64). On the four gap pages the two passes classify every line the same way
  (38 with tokens, 19 `U`, 35 `F`, 20 `X`) except one line that is `F` in one pass and `U` in the
  other (p. 33 l20: a formula followed by a struck-out passage of shorthand). Agreement between
  two readers who use the same brief and the same visual anchors is not the same as correctness,
  but it shows that the assignment is determined by the page and not by the reader.
* **Limits set by the segmentation.** About one line in five is marked approximate. The common
  causes: a struck-out outline that the transcription does not mention; an interlinear
  insertion segmented as a line of its own; an outline cut between two neighbouring line
  images; a formula or remark on the same line that lies inside a gap.

## What it showed about the transcription

Details and page references in `notes/alignment_findings.md`; the same observations are printed
in block G of the edition pages concerned.

* The 110 gap marks cover about 575 lines of shorthand and 600 lines of formulas. Gaps marked
  `-formulas` often contain prose as well.
* Nine pages contain untranscribed text with no gap mark: pp. 9, 26, 34, 66, 70, 77, 102, 103, 108.
* 73 places where the ink differs from the transcription, most of them in formulas
  (wrong letter, connective or bracket; ditto marks expanded to words; punctuation).
* A handful of conjectures about doubtful or missing words from comparing outlines
  (p. 9, p. 29, p. 60, p. 94, p. 101). These are hypotheses for the recogniser to test, not readings.

## Use

* Training data of the recogniser: lines with tokens (approximate ones included), formula-only
  lines as the single placeholder symbol; dev and test pages are excluded from training.
* `transcription/unresolved.tsv`: one row per untranscribed line, gap mark, doubtful word.
* Edition block D (line-by-line diplomatic reading) and block C (formula lines).
