# The pipeline: from photographs to readings with confidence

What goal (B) of the task asked for: a reusable chain that takes photographs of a manuscript in
Gabelsberger shorthand and returns what is written, with alternatives and confidences instead of
confident guesses.  This file says what the chain consists of, how to run it, and what has to be
redone for other material.  Numbers are in `reports/recogniser.md`, `reports/calibration.md` and
`reports/corrector.md`.

**State of 25 Dec 2026.**  `read` uses the chain that the edition uses: recogniser A1, the n-gram decoder with
the settings "best" of `config/decoder.json`, the calibration fitted on A1's blind fold readings, no
re-ranking (`config/pipeline.json`; the previous chain is its `fallback` and is taken when the A1 file is not
on disk).  The two reading passes that brought the word errors of the test pages from 23 % to 11 % are now a
step of the pipeline (`passes`).

## The chain at a glance, and what needs a GPU (25 Dec 2026)

| | stage | who or what does it | needs | cost per page |
|---|---|---|---|---|
| 1 | page found in the photograph, cut into rows | classical image code (`src/pages.py`, `src/segment.py`) | CPU | seconds |
| 2 | first reading: raw letters, text, 20 alternatives, word positions, confidences | the recogniser (a network trained on transcribed rows) with word list and language model | CPU or GPU to run; a GPU to train | seconds on a GPU; on eight CPU threads about 11 seconds (measured with the larger network: 107 pages in 19 minutes); no tokens |
| 3 | layout: what is struck out, what is inserted where, what belongs to another page | a reader who sees the whole page with numbered rows (`passes layout`) | a language model with image input | 25,000 to 30,000 tokens |
| 4 | text: the first reading corrected from raw letters, alternatives and context, in the writer's order | a reader who sees no image (`passes text`) | a language model | 17,000 tokens |
| 5 | image: every row checked against the ink, with a gallery of labelled outlines of the hand | a reader who sees the row images (`passes look`) | a language model with image input | 61,000 to 64,000 tokens |
| 6 | readings with the passes' result, layout record applied, page reports with confidence marks and the running text in the writer's order | `passes apply` | CPU | seconds |
| 7 | editor: the places of the running text that cannot be right as they stand (a word that fits no sentence, a missing small word, a stray piece, a wrong order) | a reader who sees the text only (`collate.py editor-packet`, `config/editor.md`) | a language model | 5,000 tokens |
| 8 | collation: every row of the page compared with its enlarged photograph, the words of the reading numbered; writes a list of changes (insert, delete, replace, struck, valid, move, formula), each with a certainty and what was seen | a reader with the row images, the layout record, the editor's doubts, a sheet of the writer's signs and two sheets of the writer's formula notation (`collate.py packet`, `config/collation.md`, `config/collation_notation.md`) | a language model with image input | 62,000 to 66,000 tokens |
| 9 | the changes of certainty 60 or more applied; page files with the list of changes and the collated running text, formulas typed | `collate.py apply`, `collate.py edition` | CPU | seconds |
| 10 | formulas typed a second time by a reader who does not see the first reading; a formula of four or more symbols on which the two differ is printed as doubtful, with both readings; two typings that differ only by braces that print nothing are the same formula (`formulas.fprinted`, since 28 Dec 2026) | a second reader with the row images and `config/formula_reader.md`, then `scripts/ms1927/formula_check.py` | a language model with image input (Sonnet in the measured run) | 48,000 tokens, only on pages with long formulas |

**Where a list leaves an order open (optional, since 26 Dec 2026).**  A list of changes can put two pieces at
one word, insert text at the edge of words it moves, or move words that the layout stage had already reordered,
without saying which order is meant.  Stage 9 follows a rule there (the order of the list; the insertion goes
with the words; the words as they stand).  `scripts/ms1927/joins.py` finds these places by rule (30 in the 257
lists of the three manuscripts, on 22 pages) and asks two readers which order the paper shows,
with places of known order mixed in as a test of the readers; where both choose the same order and it is not
the rule's, one line in `annotations/collation_rulings.tsv` places that line of the list.  Measured (H61): 28
places, 15 with a known order; the Opus reader was right at 14 and undecided at one, the Sonnet reader right at
14 with one undecided, none wrong; they chose the same order at all 25 places both decided; 251,000 tokens for
the Opus readers and 262,000 for the Sonnet readers (9,000 a place and reader).  It moved two places of 13 that were open.  The readers also found three places
where neither offered order is what the paper shows; the brief now has an answer for that (`N`).

Stages 7 to 9 are a second pass, added on 25 December 2026 after the first edition (notebook, plan H to "packet v2"; `reports/ms1927.md`, section 2g).  The readers were Claude Opus in every measured run; their briefs are in `config/reader_briefs.md`.  Twenty
pages take about twenty minutes when the readers of a stage work side by side (fourteen reader sessions,
2.2 million tokens; `reports/ms1927.md`, section 2d).

**Name and record.**  This chain is `gb1 chain v3.1` (v2, stages 1 to 9, read the 1927 notebook and the 1934 manuscript; v3 adds stage 10, the third look at single letters, 25 Dec 2026; v3.1 changes how stage 9 places what several lines of a list put at one word and adds the optional reader stage for such places, 26 Dec 2026); its stages, models and briefs are written down in `config/chain.json`.  Every folder of results carries a `PROVENANCE.json` (`scripts/provenance.py`): the chain, the commit of the code, each stage's model, readers and tokens, and the stages every page went through, so that results of other chains and models can be compared with these later.

**26 Dec 2026: stages 8 to 10 on the rows of the 1929/30 manuscript that have no transcription**
(`reports/gaps2930.md`, `scripts/gaps2930.py`).  The rows are scattered between transcribed ones, so there is no
editor stage; the reader gets the expert's transcription of the other rows of the page as context, and
transcribed rows hidden among the work serve as controls.  1,326 formulas typed on 92 pages at about 63,000
reader tokens a page; of 80 control formulas of four or more symbols that both readers typed alike, 79 hold.
A third, blind reading of the formulas that were still doubtful (146) cleared 68 of them, at 1.15 million
tokens for 365 rows; where the first two readers had typed different formulas, the third sided with each
equally often, so a third reader of the same kind does not decide such a formula.

**What each part is worth** was measured on a notebook the recogniser has no page of (the 1927 notebook,
pages 1-10, 2,209 words, before the layout step existed; `reports/ms1927.md`, sections 2a and 3b):

| route | word errors | tokens per page |
|---|---|---|
| recogniser alone | 37.7 % | 0 |
| recogniser + text reader | 27.3 % | 10,000 |
| recogniser + text reader + image reader | 23.0 % | 66,000 |
| a reader on the images alone, no recogniser | 25.7 % | 65,000 |
| two image-only readings and a third reader who chooses, no recogniser (four pages) | 21.7 % | about 234,000 |
| the same with the recogniser as one of the two witnesses (four pages) | 20.7 % | about 154,000 |

With the layout step the chain stands at 16 % on those pages and at 24 % on nine later pages it was not
developed on (21 % with the layout record as the chain itself makes it).  On pages of the manuscript the
recogniser was trained on, held out of its training, the chain goes 29.3 % → 19.4 % → 15.1 %.

**The second pass** (stages 7 to 9), measured on seventeen pages of fifteen blocks the chain was not built on,
counts only: words that differ from the transcription 281 → 235 of 1,821 (15.4 % → 12.9 %), 47 words
repaired and 4 broken by single changes; all of the gain on pages with additions and struck passages
(17.7 % → 13.6 %), none on pages of formulas.  It is the first stage that reads formulas: 121 of 151 typed
symbol for symbol as the transcription has them, 20 differing in a sign, 10 not read.  It costs about 70,000
tokens a page, as much as the chain's image stage.  A Sonnet collator kept none of the gain (one pilot, two
pages), and on logic formulas a Sonnet reader typed 57 of 76 right against Opus 67.
Since 25 December all 92 pages of `edition/ms1927` carry the collated text (1,940 changes, 1,366 of them
formulas; 5.8 million tokens for the 82 pages collated after the test, 71,000 a page).  What is left of the difference from the draft transcription after it (228 of 1,812 words on the held-back blocks) was put place by place to judges with the photograph and the typed row; a control without the photograph then chose the chain's word even more often (126 of 142 against 103), so those verdicts say nothing about the ink and the estimate drawn from them is withdrawn: on that notebook the chain's word error lies between 1 % and the 12.6 % counted against the draft (`reports/ms1927.md`, section 2h).  Struck-out text is printed at its place as ~~struck~~ in the page files.

**Stage 10, the third look at single letters** (`scripts/ms1927/letters.py`, brief `config/letter_judge_blind.md`; H15
and H15c in the notebook).  Where the collator and the second formula reader type different letters at three or more
places of one page, that is one question, and it is asked once: a judge (Opus) sees the photographs of the rows and
nothing typed about them, the two candidates without whose they are, and rows of other pages where both readers typed
each.  On the 1927 edition 60 of 148 doubtful formulas held such a pair; ten questions on eight pages cost 214,000
tokens (21,000 a question) and settled 45 of them, nine questions for the collator's letter and one for the second
reader's.  Tested beforehand on planted questions from the 1929/30 key: 44 of 44 scored rows right, at an even chance
for a reader without the photograph.  A first form that also showed the judge the typed row was dropped when a control
answered its test from the typed rows alone (65 of 66).  The stage needs no transcription: the references are the
manuscript's own formulas on which two readers agree.

**Stage 11, a reader who follows the argument** (`scripts/scholar.py`, brief `config/scholar.md`; H26, 26 Dec 2026;
run on the left-out rows of 1929/30 only).  One reader per page reads the whole page as text, writes down what it
argues and what each formula has to say, then looks at the formulas in the photograph and answers keep, change or
open.  A formula changes in print only where a blind reader had typed the same formula.  On 205 formulas of 53
pages: 4 changed in print, 9 doubt marks resolved, none of the 45 control formulas touched; about 0.79 million
tokens.  Its gains came from ink the line cutter had cut off a formula and from letters settled by the sense of the
sentence.  `reports/gaps2930.md`, "A reader who follows the argument".

**The same reader after the chain's own passes: four tests, not a stage** (`scripts/scholar_words.py`,
`scripts/ms1927/scholar_pages.py`; briefs `config/scholar_words.md`, `scholar_verify.md`, `scholar_pages.md`,
`scholar_formulas.md`; H27 to H30, 26 Dec 2026; answers in `annotations/scholar_words`).  In each the reader
first writes down what the page argues and where the reading cannot be right, without a photograph; the forecasts
are frozen; then it gets the ink.

| test | pages | differences to the key before | reader's places | repaired | broken | tokens |
|---|---|---|---|---|---|---|
| H27 words, by the sense first | 1929/30: 8, 9, 41, 42 (blind folds; formulas shown as `¤`) | 63 in 361 tokens | 21 forecasts | 2 | 0 | 163k |
| H28 words, every word beside cuttings of itself | the same | 63 | 5 places listed | 1 | 0 | 205k |
| H29 words, formulas typed in the text | 1927 notebook: 2, 3, 8, 9 (development pages) | 96 in 883 words | 13 forecasts | 2 | 0 | 195k |
| H30 formulas | 1927 notebook: 6, 7 | 7 of 70 formulas not as the draft | 1 doubt; 73 formulas looked at | 0 | 0 | 93k |

The reader is safe and finds little.  The wrong words that are left make sense (on the notebook's development
pages both words are German words at 160 of the 182 places where reading and draft differ), so a reader for the
sense passes them; and to say that an outline is not a given word a reader needs the other word, which the
recogniser's alternatives hold at 53 of 221 wrong words on the blind folds.  On the notebook's pages 6 and 7 the
seven formulas that differ from the draft are typing, pairing by the scorer, and one slip of the draft: the
reader kept all 73.  What the differences are made of on the notebook (nine development blocks, 2,195 words, 264
differences; `scripts/ms1927/difference_kinds.py`): 77 another word (3.5 in 100; on the blind folds of 1929/30
122 of 2,762, 4.4 in 100), 72 another form of the same word, 28 from the division of compounds, 19 where one
word contains the other, 42 words only the reading has, 26 only the draft.  The other worker repeated the two
reading passes with two other models on twelve pages (743 words): 121 errors for this chain, 148 and 186 for
theirs, and a short check of the proof moved each by one (`advice/adviser/56-reread/pilot-results.md`).

Three more things were counted on the CPU the same day, without a reader (H31 to H33), and none became a step.
The recogniser's own frames, scored for every lexicon word at the finished reading's word limits
(`scripts/frames_second_word.py`): at a wrong word the transcription's word is among the ten best at 24 of 83
places and its other form among the five best at 44 of 53, but as a judge of endings the frames mend 1 and break
17, because at one right word in five they prefer another word.  The kind of a word (had the reader a labelled
outline of it?) as a second attribute of its probability on the notebook (`scripts/ms1927/word_kind.py`): it
sorts the errors on the development blocks (class M: known 88.7 %, new 74.8 % right) and not on the held-back
ones (84.9 and 83.5 %), so the notebook keeps the probabilities it has.  Joining two neighbouring words into a
compound by a word list or by the manuscript's own use (`scripts/join_compounds.py`): 2 mended, 9 broken by the
list on the three sets together.

**The probability of a word, and the doubt mark** (`scripts/newwords.py`, `reports/newwords.md`; 26 Dec 2026; no reader).
Each word of the final reading has a probability from a table fitted on held-out folds: by where the word comes
from and what the image reader did with it, and, since 26 Dec, by whether its spelling occurs in the transcription
the gallery was cut from.  A word without a labelled outline is right 76 % of the time on the folds, the others
92 %.  Printed plain from 0.80, with a raised question mark from 0.60, as `[Wort?]` below.  Tested on nine pages
outside the fit; applied to the rows of the 1929/30 manuscript without transcription only.

**A word judge without a sentence** (`scripts/outline_sheets.py`; H19 in the notebook; not a stage of the chain,
an instrument beside it).  Where two readings have different words at one outline, a judge (Opus) is shown the outline
alone, cut out of its row at the place a forced alignment gives, and labelled outlines of both words from other
pages; no sentence and nothing typed about the row.  It is the one judge form here that passed controls a reader
without the image could not pass: at planted places with a known answer it was right at 55 of 58 (1929/30) and 63 of
66 (1927 development blocks), for either kind of word, and at 76 of 76 where it gave a certainty of 90 or over.  Shown an
outline that is neither word (a third word of the same size, under the pair's own labelled outlines; H25) it answered
`neither` at 28 of 32 and chose a word at 3, none of them at certainty 90 or over.  It costs about 3,000 tokens a place.  Uses so far: the differences between the chain and the two transcriptions (on 1929/30
it sides with the chain at 93 of 119 decisions over every word difference of 70 pages, a reader of another make given
the same sheets blind at 77 of 120; at 76 of 89 on 1927; 52 places of the finished transcription went to
`notes/transcription_doubts.md`).  The make of the judge matters for the size of the preference, not for its direction:
where the two differ the Opus judge is for the chain 17 times and the other 3 times, so a single make's share should
not be quoted alone, and, when the other worker's independent reading of the 1934 manuscript is
frozen, the places where the two readings differ.  Earlier judge forms that showed the typed row are withdrawn: a
reader given the typed row and no photograph reproduced their verdicts.

**Two readings of the same pages, side by side** (`scripts/two_readings.py`, 26 Dec 2026; an instrument like the
judge, for a manuscript that has no transcription but two independent readings).  `count` aligns the two
sequences of each page in one monotone alignment (words written together on one side and apart on the other are one
step) and puts every position of both sides into exactly one class: same word, same stem by a suffix rule, written
together or apart, another word, the formula and mark classes, a word only one side has (single words apart from runs
of three or more, which are passages and not misreadings).  `key` writes the places of class "another word" as items
for `outline_sheets.py run`, with the two words on sides drawn at random, and can add planted places where both
readings agree, shown against the other word of a real dispute (an agreement control: without a reference the agreed
word is not known to be right).  It opens no transcription.  The second worker found a fault in its first form (a
joined word could take a neighbouring difference with it and so lose a dispute or hide a gap); the alignment was
rewritten and their cases are tests.  At their second point the key now holds only pairs that stand in every
alignment of least cost: where two alignments are equally good, which word faces which is the program's choice,
and such pairs are counted and kept from the judge.  Tried on four pages of the 1927 edition with sixteen words, four endings and four omissions planted
into a copy: every planted difference found and classed, nothing else reported, and the sheets show the outline of
the place named (two looked at).  The rule for a text made from two readings is written in the notebook before any
real pair is compared: where judges of two makes are both sure their common choice is printed as a *proposed* reading with the
other word beside it; elsewhere both words are printed.  How often such a proposal is right is not known (30 of 118
places reached it on 1929/30: that is its coverage, not its precision).

**What a whole manuscript costs.**  The 1934 manuscript (63 page images, 61 read through every stage, 25 Dec
2026, chain frozen beforehand) took 13.7 million tokens over 112 reader sessions: layout 1.75 million, text
0.85, image 3.80, editors 0.31, collators 3.97 (Opus, 10.7 million together) and 3.04 million for the second
reading of the formulas (Sonnet): 225,000 tokens a page, of which the first three passes are 105,000, the
second pass 70,000 and the formula reading 52,000.  The first reading took 39 minutes on the CPU and the
whole run 1 h 40 min from the first row to the frozen files, with readers in waves of ten
(`reports/ms1934_freeze.md`).  The pages are dense with formulas (1,037 of four or more symbols on 61 pages);
a manuscript of prose costs less at the last stage.

So:

* **To run the chain no GPU is needed.**  The recogniser reads on the CPU; the GPU is for training it.
* **The readers do most of the work.**  A chain without any recogniser reaches the same level.  What the
  recogniser buys is cost: the text pass on its raw letters, at 10,000 to 17,000 tokens a page, gets as
  far as an image-only reading at 65,000, and the whole chain costs a half to a third of the
  recogniser-free route of equal accuracy.  It also supplies the word positions (the gallery is cut with
  them, and a layout record is carried from one reading of a page to another with them) and the
  confidence marks.
* **More training of the recogniser has stopped paying at the end of the chain.**  A recogniser that was
  43 errors better at first reading on six test blocks was 8 errors better after the text pass (1,112
  words; `reports/ms1927.md`, 2b).  The recogniser is therefore frozen as the cheap first stage, and the
  work goes into the reader stages and the layout.
* **Not measured:** a chain without recogniser that has the layout step.  The layout record is tied to
  the rows and word positions of a reading, so this needs an image-only reading laid on the same rows.

## Run it

```
python pipeline.py read   --photos FOLDER --out OUT [--translate]       # photographs -> readings, reports
python pipeline.py passes layout --out OUT                              # material for the reader of the page layout
python pipeline.py passes text  --out OUT                               # material for the reader of the text (writer's order if there is a layout record)
python pipeline.py passes look  --out OUT --gallery GALLERY             # material for the reader of the images
python pipeline.py passes apply --out OUT [--translate]                 # corrected readings, layout record applied, reports rewritten
```

`--translate` uses a local model and needs the GPU.  Without one, the running text of a folder of page files
is put into English by a language-model reader (H85 to H87 of the notebook; used for the 1927 notebook and,
kept local, the 1934 manuscript):

```
python scripts/ms1927/english.py packet DEST --dirs FOLDER              # the running text in batches, each a folder for one translator; hidden control pages among them
python scripts/ms1927/english.py check DEST                             # which pages a program accepts (formulas, marks), what the controls say
python scripts/ms1927/english.py publish DEST [--out FOLDER]            # one English file a page, an index, the whole text, PROVENANCE.json
python scripts/english2930.py sources OUT                              # 1929/30: the machine-read rows as printed, one row a paragraph, for `english.py packet --dirs OUT`
python scripts/english2930.py publish OUT DEST                         # the accepted pages row by row into transcription/machine_rows_english.tsv (printed while the row's German is unchanged)
python scripts/ms1927/english.py review-packet DEST OUT                 # accepted pages with planted faults, for a second reader who compares English and German
python scripts/ms1927/english.py review-score OUT                       # planted faults found, the reader's own findings
```

A translator's folder holds the brief (`config/translate_reading.md`: translate what stands there, supply
nothing, mend nothing), the guide with its glossary, the German and a checker it runs itself.  About 3,400
tokens a page for the translator on the 1927 notebook.

| stage | output | what happens |
|---|---|---|
| pages | `OUT/pages/<photo>_{L,R,S}.png`, `OUT/pages.json` | the sheet is found in the photograph, perspective removed, a spread split at the gutter (`--single` for single leaves, `--rotate180` for upside-down shots) |
| edges (audit) | a table, four edges a page; strips of the flagged edges | `scripts/edge_audit.py scan`: the page is built again 130 px wider on every side and the ink beyond each old edge is measured; an edge is flagged when a stroke runs across it.  The page stage cuts writing where its quadrilateral lies inside the paper and where the split lies beside the fold: flagged on 54 of 119 pages of 1929/30, 27 of 117 of the 1927 notebook, 45 of 63 of 1934 (H88; `annotations/edges/`).  Not yet part of `pipeline.py read`: the readings that stand were made from the cut pages |
| edges (readers) | for each flagged edge: what stands beyond it, typed by two readers, and whose ink it is | `scripts/edge_pass.py packet`, `score`, `publish`; brief `config/edge_pass.md`.  A reader gets the row's band from the page built wider, the old edge as two ticks, the typed row without its end, and hidden controls (a mark set before the end of a row that ends inside the page, a mark set after it).  1929/30, side edges (H89): both readers 15 of 15 sound controls; 16 of 19 doubly typed ends are the row's end as typed, none differs from a second-pass row; 0.2 million tokens for 55 rows.  Top and bottom edges and the two notebooks: not run |
| formula marks left (1927) | for each `¤` of the edition: a formula, or the mark stays | two channels kept apart.  `scripts/ms1927/marks.py packet`, `score`: two readers with the row, its neighbours and one picture of the row, no argument; hidden controls (typed formulas taken out, marks set between words).  `scripts/ms1927/marks_argument.py packet`, `score`, `check`, `publish`: one reader with the typed pages and no picture names what the argument fixes, `not determined` or `nothing`; hidden controls of the same two kinds.  Printed as doubtful only where both readers of the ink and the reader of the argument name one formula; `marks.py apply` in `rebuild_edition.sh`; `english.py publish --more` lets the English follow (`carry`, or a page translated anew).  About 13,000 tokens a mark in all (28 marks: 361,852 tokens with the English) |
| two typed formulas at one place (1927) | for each place where the collator and the second formula reader differ: which one the argument requires, `either` or `neither` | `scripts/ms1927/arbiter.py packet`, `score`, `check`, `apply`, `publish`: one reader with the typed pages and no picture, both formulas in random order and one uniform typing; hidden controls cut from the two readers' real differences (a real change put into an agreed formula, a run at an end, another formula of the page, both wrong, pairs a third look settled).  The argument ranks; it lifts no doubt.  H92: 63 for the collator, 1 for the second reader, 63 undecided; 24 of 24 sound controls right; not applied (a gate failed on controls the builder had broken, since corrected).  About 1,070 tokens a place (135,529 for 127 places and 40 controls).  **Tried where the answer is known** (H93, `scripts/arbiter2930.py`, 1929/30): 30 places where it is known which of two typed formulas the ink has; decided 28, right 27; against the transcription's own slip 12 times of 13; `either` at 11 of 12 places that are two typings of the same ink; nothing wrong from certainty 75 up (70,983 tokens for 60 places) |
| the same places, the ink a third time (1927) | for each long formula on which the first two readers differ and the argument required one: the formula as a third reader types it | `scripts/ms1927/third.py packet`, `score`, `outcome`, `apply`, `kinds`, `publish`: one reader of another make than the collator, the row's words with every formula taken out, pictures of the stretch between the neighbouring typed words enlarged 1.5 times; hidden controls by length and letter style.  Where the third typing is the printed formula sign for sign, the doubt mark comes off.  H94: 10 of 34 (the second 5, another formula 19); 9 of 12 controls.  Of 119 disputed places 46 differ only in where the formula ends, 30 only in letter style, 39 in a sign: whole-formula comparison is the wrong instrument for long formulas.  About 4,700 tokens a place (220,677 for 35 places and 12 controls) |
| the same places, against the notebook's draft (1927) | for each kind of difference between two typings (letter style, where it ends, a sign): whose formula the draft has, in sums | `scripts/ms1927/keyed.py` (evaluator: fifteen held-back blocks, sums only), `style_rule.py outcome` and `apply` (a build stage that opens no transcription); `formula_check.py` joins a formula typed in pieces before it compares.  H95: the draft has the first reader's formula at 25 of 31 disputed places and the second reader's at none; the first reader's letter at 34 of 35 letters typed in two alphabets.  A second reading in another alphabet no longer marks a long formula; the same signs divided differently are one reading (10 places).  This withdrew the conclusion of the row above: its blind reader was of the weaker make.  No reader, no tokens |
| lines | `OUT/lines/<page>/lNN.png`, `<page>.json`, `<page>_lines.jpg` | ink extraction (blue ink on grey paper), ridge-based line segmentation, every line deskewed and scaled to 96 px height |
| readings | `OUT/readings/<page>.json` | per line: raw reading of the recogniser; 20-best readings with lexicon and language model (optical and language score kept apart); where each word stands; for each word its optical support among all candidate words without language model |
| re-ranking | the same files, marked `rescored` | only with `--rescore`: a large language model chooses among the 20 readings of each line (it cannot add a word).  Off by default: its weights were chosen for the previous recogniser, and the text pass below does the same job better |
| report | `OUT/<page>.md` | line-by-line reading with confidence classes and alternatives, running German text, optionally English |

Each stage is skipped when its output exists.  The photographs are only read
(`SOURCES.sha256` pins the supplied files; checked after a run).

### The reading passes

Each stage prepares a private folder with an `INSTRUCTIONS.md` describing the inputs and expected answer
files. A person or an agent with access to that folder can supply the answers. The historical measurements
below used external readers.

An [experimental local Qwen4 reader](../advice/adviser/44-local-qwen/README.md) can also answer a prepared
pass on the same host. Start the [loopback server](../advice/adviser/44-local-qwen/runtime.md) with the model
and vision projector first. For example, after `passes text` and before `passes look`, use a fresh output
directory prepared as above and run

```bash
python pipeline.py local text --out OUT --check-context --reasoning-budget 2048 --preserve-formula-spacing
python pipeline.py local text --out OUT --jobs 2 --reasoning-budget 2048 --preserve-formula-spacing
python pipeline.py local text --out OUT --jobs 2 --reasoning-budget 2048 --preserve-formula-spacing --verify-cache
```

The first command checks that each text request fits in one slot on the running server, including
the answer and reasoning allowance. It generates no replies. If any request is too large it lists the
affected groups and exits with an error. The second runs the reader and the third verifies completed
answers offline. After preparing an optional image stage, run
`python pipeline.py local layout --out OUT --check-context` or
`python pipeline.py local look --out OUT --check-context` to count the actual images with their prompts.
This requires the local server's multimodal chat token counter. Omit `--check-context` to read. Check layout findings
before using them to rearrange rows. The [four-page development results](../advice/adviser/44-local-qwen/budget.md)
give a first indication of text accuracy. Local confidence values remain provisional. An image confirmation
alone adds no confidence credit for this reader following the [wrong-strip check](../advice/adviser/44-local-qwen/foil.md).

Three experimental switches work independently on the local image pass.
`--whole-page` supplies the current reading across the page and asks the reader to
check rival interpretations against the target ink. `--original-strips` sends the
prepared JPEGs unchanged, including any metadata. `--checks-first` puts checks before
the final text in each row's response schema. The usual edit checks still apply.
The [development study](../advice/adviser/56-reread/options.md) describes the
differences from the research readers. Use a fresh prepared look pass for a new
configuration and repeat the same switches for preflight, reading and replay.

```bash
python pipeline.py local look --out OUT --whole-page --original-strips --checks-first --reasoning-budget 2048 --check-context
python pipeline.py local look --out OUT --whole-page --original-strips --checks-first --reasoning-budget 2048
python pipeline.py local look --out OUT --whole-page --original-strips --checks-first --reasoning-budget 2048 --verify-cache
```

Use `python pipeline.py readers --out OUT` for a read-only [inventory of local readers](../advice/adviser/44-local-qwen/provenance.md#look-up-an-existing-run).
It shows which packets supplied corrected pages, including rows routed across page boundaries,
and flags edited or missing answers. For model hashes and run names supply a reader profile
when starting a fresh pass. Keep the inventory with the private output files.

| step | folder | the reader sees | the reader writes |
|---|---|---|---|
| `passes layout` | `OUT/passes/layout` | each page whole, rows framed and numbered, the halves enlarged, the row strips; the current reading as numbered words | per page what is struck out, which rows or words are insertions or pieces of another row and where they are read, blocks for other pages, the writer's page number |
| `passes text` | `OUT/passes/text` | per row: the raw reading, the first reading, up to eight alternatives; the whole page as context; with a layout record the rows in the writer's order, each with a note on what the record knows | per row a strict correction (supported by the alternatives or the raw reading) and a best guess |
| `passes look` | `OUT/passes/look` | the page text after the text pass; colour crops of the rows (sheets of five and single rows); a gallery of labelled outlines of the same hand | per row the final reading, each change with what was seen and a certainty |
| `passes apply` | `OUT/readings_corrected`, `OUT/readings_corrected_layout_*`, `OUT/<page>.md` | - | - (merges the answers, attaches confidences from the passes' own calibration on folds, applies the layout record, rewrites the reports) |

Pages are numbered 001, 002, ... in the order of `OUT/pages.json`; `OUT/passes/pages.json` maps the numbers
to the page names.  The gallery is made from a word bank of the hand
(`scripts/look_again.py gallery -1 DIR --ban PAGES`: at most four crops per spelling, none from the banned
pages, none whose label is disputed, `config/label_doubts.json`).  Without transcribed pages of the hand
there is no gallery, and the image reader loses most of its value: with no examples a reader got 81 %
of the words of three pages wrong, with examples from two pages 37 %, from eight pages 19 %
(`notes/NOTEBOOK.md`, 25 Dec).  This holds for Bernays's hand, whose words stand apart and are written
large, and it carries to his earlier notebook (26 % with the 1929/30 gallery, `reports/ms1927.md`).  It
does not carry to another writer as it stands: on two pages of Faulhaber's diary a reader with a gallery
from three diary pages had 74 % of the words wrong, and 80 % when the same ink was also shown cut into
words; a recogniser trained on that hand reads the same lines with 31 %.  For another hand the passes
need a trained recogniser first.

**On a notebook the chain has nothing from (25 Dec 2026, `reports/ms1927.md`).**  The photographs of the
1927 lecture, same hand, two to three years earlier, read with a recogniser, word list, language model
and gallery that had seen nothing of that notebook; plan and expectations written before the run.

| manuscript pages 1-10, 2,209 words | word errors | words not found | reader tokens per page |
|---|---|---|---|
| `read` | 37.7 % | 28.1 % | 0 |
| + `passes text` | 27.3 % | 18.2 % | 10,000 |
| + `passes look` | 23.0 % | 13.8 % | 66,000 |
| + layout step, no word changed (development pages) | 15.8 % | 11.1 % | + 25,000 |

Of the words the recogniser never met in training it finds 43 %, the text reader 70 %, the chain 75 %.
The text pass is the cheap stage and the one that reads new words; two separate runs of it differ by
three to four errors in a thousand words.  Keeping the image pass only on the fifth of the rows where
the text reader was least sure of a change gives a little over half of the image pass's gain.  What was
tried to make the chain learn the notebook from its eleven transcribed pages and did not help: their text
in the decoder, and a sheet of the recogniser's observed confusions for the text reader.  **Layout step** (`pipeline.py passes layout --out OUT`, then `passes apply` again; instruction
`config/layout.md`, code `scripts/layout_pass.py`; it comes before the reading passes, and can also follow
them or stand alone on the first readings).  A reader gets every page whole, with the rows framed and numbered and the
current reading as numbered words, and records what is struck out, which rows or words are insertions and
where they are to be read, which frames are pieces of another row's line, which blocks belong to another
page, and the writer's page number.  `apply` writes the same words in four presentations
(`SUB_layout_layers`: moved; `_nostruck`: struck words removed; `_survive`: both; `_marked`: moved, struck words
written ~~so~~) and adds a section "The page as written" to each page report.  The record is tied to the
reading it was made for: `apply` warns when the rows have changed since, and
`scripts/layout_pass.py carry RUN NEW_OUT --from OLD_OUT --sub SUB` re-addresses a record to another
reading of the same rows (same frames; word positions through an alignment of the two readings), so a
page's layout is read once; `passes text` and `passes apply` do this by themselves.  **With a record, the
text reader gets the rows in the writer's order** (`scripts/layout_text.py`, `config/corrector_order.md`:
every row once, where it is read, a block for another page on that page): on nine reworked 1927 pages
329 word errors against 349, 355 and 353 for three runs in page order (1,112 words, layout step applied
in all; `reports/ms1927.md`, section 2c).  On 1927 it removes a
third of the chain's errors on the reworked pages and little on pages without insertions
(`reports/ms1927.md`, section 2c).

**Rehearsal on photographs (25 Dec 2026).**  Four photographs of the 1929/30 manuscript that show the four
development pages (30, 53, 89, 118) and their facing pages, taken from the metadata-free copies in
`photos/`, through `read`, `passes text` (one reader), `passes look` (two readers, gallery without these
eight pages and the test pages) and `passes apply`:

| | development pages (the recogniser has not seen them), 420 words | facing pages (in its training), 312 words |
|---|---|---|
| `read` | 76 errors, 18.1 % | 14, 4.5 % |
| after both passes | **39 errors, 9.3 %** | 23, 7.4 % |

The pipeline's rows are the rows of the project (same code, same boxes), so each row is scored against
the transcription of the same row.  The development pages were used to choose decoder settings, so the
first figure is not a test figure; the test pages gave 23.4 % and 10.9 % with the same chain
(`reports/corrector.md`).  The second column shows what the passes cost where the recogniser is nearly
right already (lines it was trained on): the readers change about three words in a hundred for the worse.
Three readers, 392,000 tokens; about seven minutes from photographs to reports.

Confidence classes: H ≥ 0.90, M ≥ 0.60, L ≥ 0.30 (printed `[Wort?]`), U < 0.30 (printed
`⟨Wort?⟩`, left out of the running text and never translated).  The probability is calibrated
on pages the recogniser has not seen (`src/htr/calibrate.py`).  Formulas are not read: a
formula region is the single symbol `¤`.

One spread (two pages, about 45 lines) takes about 20 s on the GPU plus 8 CPU processes for
the search, and about a minute more for loading the language model and re-ranking.  Without a GPU, hide it (`HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=`) and the same
code runs on the CPU (threads capped by `HTR_THREADS`, default 8).

## Parts and where they come from

| part | file | trained / built from |
|---|---|---|
| recogniser | `models/f2_joint_a1_p1r6z_s1/last.pt` (A1; CNN + Conformer-style encoder + CTC, 10 M parameters) | pre-training on 49,275 lines of another writer's diary (Faulhaber edition) and dictionary outlines, then the hand-aligned lines of 109 pages of this manuscript (the ten dev and test pages are not in it), dictionary outlines, cut-and-paste lines from word crops with sentences of the 1929/30 and 1927 transcriptions as templates (`src/htr/train.py`) |
| lexicon, language model | `models/lm_best_all/` | Bernays's transcribed text (1927 lecture, 1929/30 pages), texts on logic of the time, German Wikipedia articles on logic and mathematics, a general frequency list (`src/lm/build.py`, `build_adapted.py`) |
| decoder settings | `config/decoder.json` ("best") | chosen on the dev pages, then confirmed on three folds of the training pages (`scripts/cv.py`) |
| calibration | `config/calibration_a1.json` | A1's fold models reading their held-out pages: 75 pages, 3,192 words; leave-one-page-out ECE 0.010; classes H 1,191 words 93 % right, M 1,220 80 %, L 660 45 %, U 121 27 % (`src/htr/calibrate.py`) |
| reading passes | `config/corrector.md`, `config/look_again.md`, `config/corrector_calibration.json`, `config/look_again_calibration.json` | instructions and confidences from the same folds (`reports/corrector.md`) |
| previous chain (`fallback`) | `models/final/best.pt`, `models/lm`, `models/lm/calibration.json`, `config/rescore.json` | as described in `reports/recogniser.md`; re-ranking by a local large language model (≈ 18 GiB of GPU memory) |
| candidate vocabulary for optical support | built at run time | word types of the Bernays transcriptions and the dictionary headwords (`src/htr/evidence.py`) |
| translation | local vision-language model with glossary and structural check (`src/mt.py`) | `transcription/TRANSLATION_GUIDE.md` |
| translation without a GPU | a language-model reader a batch of pages, text only; a page is accepted by a structural check, hidden control pages measure similarity to a reviewed English and whether a missing word is supplied (`scripts/ms1927/english.py`, `english_check.py`, brief `config/translate_reading.md`; used for the 1927 notebook, `edition/ms1927/en/`) | the same guide |

## What the recogniser can and cannot do

* The confidences were calibrated on lines of this manuscript that an expert had transcribed.
  On its untranscribed lines a review of a sample suggests they are a few points too high
  (`reports/review.md`); the edition corrects for that, `pipeline.py read` on a new
  photograph does not (there is no review of a new page).
* **Material that the language model or the recogniser has seen as text is not a test.**  The transcription
  of the 1927 lecture is in the lexicon, the language model, the candidate vocabulary and, as sentence
  templates of cut-and-paste lines, in the recogniser.  For reading the photographs of that lecture as a
  test, everything is built with `GB_NO_1927=1` (`src/sources27.py`; language models and readings record
  it) and a recogniser trained with `--synth-no-1927`.
* It was trained on **one hand** (Bernays, 1929/30) and on the vocabulary of one subject.
  On words that occur in its training lines it is right three times in four; on word types
  it has never seen, about one time in four (test pages; see the recogniser report).  It reads this manuscript's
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
bash scripts/final_sequence.sh                 # lists the steps from the trained model to the edition:
                                               #   tune, read_blind, rescore_dev, test, calibrate, bank_split,
                                               #   adopt_split, read_all, examine, review_sheets, edition
```
