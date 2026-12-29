# Bernays, *Mathematische Logik* (1929/30), ETH Hs 973:212 — shorthand edition and pipeline

Paul Bernays's lecture manuscript is written in Gabelsberger shorthand with
formulas in ordinary notation.  This repository contains

* **(A) an edition**: every one of the 125 manuscript pages with facsimile,
  line-by-line reading, normalized German, English translation and an evidence
  log (`edition/pages/pNNN.md`), built on the expert's working transcription
  (`PB-MathLog27-30.tex`) and — where that has gaps — on machine readings that
  are always shown *with their alternatives and confidence* and are never
  silently merged into the text;
* **(B) a reusable pipeline** (`pipeline.py`) that takes photographs of a
  Gabelsberger manuscript and produces readings with alternatives and a
  translation, plus all the code that trained it.

Working notes with every experiment, dead end and decision are in
`notes/NOTEBOOK.md`; reports with the numbers are in `reports/`.

## Where things stand

* The expert transcription covers about 70 % of the shorthand lines.  All of it
  is placed on the manuscript lines by hand (`reports/alignment.md`),
  normalized, translated and reviewed (`reports/translation_review.md`).
* **26 Dec 2026: the rows the expert left out, read a second time against the photographs**
  (`reports/gaps2930.md`).  The transcription leaves 1,310 rows out: 635 with shorthand, where the pages had a
  machine reading with every formula as a mark `¤`, and 675 that hold formulas only, where they had nothing.
  Two readers typed the formulas of all of them independently from the row photographs (the later stages of the
  chain, which had only been run on the 1927 notebook): 1,326 formulas now stand on 92 pages.  146 of them were
  doubtful because a reader was unsure or the two typed differently; a third, blind reading cleared 68 of these
  (where it is the first reading symbol for symbol), and 78 are marked `[$…$?]` (59 after a reader of the argument and, on 28 December,
  a corrected comparison of two typings; 56 since 29 December, when a label or comma typed inside a formula by one reader and beside it by the other stopped counting as a difference; 48 since later that day, when the same signs over a whole row or over two rows, divided into formulas differently, stopped counting too: `reports/gaps2930.md`).  On 87 transcribed rows hidden
  among the work, 80 formulas of four or more symbols were typed alike by both readers; 69 are the
  transcription's symbol for symbol, and of the other 11, looked at in the photographs, 8 are slips of the
  transcription (`notes/transcription_doubts.md`), 2 another way of typing the same ink and 1 a reader's miss.
  The same pass's changes to the *words* are not shown to help on the controls and are marked as one reader's.
  The 36 rows whose words changed have English again.  Nobody has checked these rows against the manuscript.
  **Words the readers had no labelled outline of now carry a doubt mark** (`reports/newwords.md`, 26 Dec): a word
  whose spelling occurs nowhere in the transcription is right 76 % of the time on the folds, the others 92 %.
  With that in each word's probability, on nine pages kept out of the fit the plain-printed words differ from
  the transcription at 5.9 % (before 8.1 %) and the marked ones at 31 %; 576 of the 3,330 words of the machine
  proposals carry the mark.  No word is changed by it.  Five ways of adding a reader's vote, counted on stored
  readings, find at most one in eight of the remaining differences, and at six in ten of them an independent
  reader of the ink has the chain's word, not the transcription's.
  The same readers, given 241 rows the expert *has* transcribed, list 42 formulas that two readers of two models
  typed alike and not as the transcription (45 until 28 Dec, when three turned out to be one name typed two ways
  and a defect of the comparison): 27 are slips of the transcription (15 seen in the photograph, 12
  unbalanced or garbled as typed), 9 another way of typing, 6 undecided; about one formula in nine of four or
  more symbols has a slip (`notes/transcription_doubts.md`, block G of 29 pages).
  5.97 million reader tokens and 0.10 million for a third look at letters, 1.15 million for the third reading,
  0.04 million for the English and 0.12 million for the second reader of the transcribed rows; no GPU.
* **Does another training target help?  No** (`reports/probe_targets.md`): small readers on frozen features of
  another hand's recogniser, asked for a written-form key in place of the spelling, do not learn Bernays's hand
  from fewer lines and name fewer of the unseen words (spelling 16 %, consonant key 11 %); what moves unseen
  words is adapting the encoder to the hand.
* **Where blind readers agree against the transcription** (`reports/witnesses.md`,
  `notes/transcription_doubts.md`): 38 places on 20 pages have been put to readers who were not told the
  transcription's wording; in 37 the outcome is another word, tested each in a way its entry names ("abundant" for
  "evident", "Menge" for "Ding", "zum Ausdruck gebracht" for "gemacht", "zeigt sich" for "scheitert sich";
  three of them, proposed by the second worker, by sorting unlabelled outlines: "Fragen" for "Folgen",
  "vorhanden" for "vorhaben", "distributiven" for "disjunktiven").  They are
  shown at the head of block D of their page; the transcription and its translation are not changed.
* The remaining ≈ 573 lines of shorthand are read by a chain of three readers (in the edition
  since 25 Dec 2026; `reports/corrector.md`): a recogniser pre-trained on Cardinal Faulhaber's
  diaries and then on the transcribed lines of this manuscript; a reader with knowledge of German
  and logic (a large language model) who corrects its reading from the text alone; and a second such
  reader who checks the result against the image of the line with a gallery of this hand's known
  outlines.  On pages no part of the chain had seen it gets **about six words in seven right**:
  word error 15.1 % across three cross-validation folds (3,247 words), 10.9 % on the six test pages,
  which were read once (the chain of 23 Dec 2026: 34.1 %; `reports/recogniser.md`).
* **A different notebook, read from photographs alone** (first read of the 61 photographs of the 1927
  lecture, 25 Dec 2026, plan fixed beforehand; `reports/ms1927.md`): the recogniser's first reading has
  37 % word errors on manuscript pages 1-10 and 44 % over all transcribed pages (24 % on unseen pages of
  1929/30); a reader working from the row images and a gallery of 1929/30 outlines alone, with no
  recogniser, has 26 % on pages 1-11 (two separate runs: 25.8 % and 25.5 %).  **The full chain, with
  no part of it having data from this notebook, ends at 23 %** on pages 1-10 (37.7 % → 27.3 % after the
  text reader → 23.0 % after the image reader; expectation written beforehand: 20-28 %; on 1929/30 the
  same chain ends at 15 %).  A quarter of the words of the earlier lecture occur in no training row; of
  those the recogniser finds 43 %, the text reader working from its letters 70 %, the whole chain 75 %,
  the image-only reader 70 %.  A second look that is given the image reading and the recogniser's
  reading side by side reaches the same level (22 %) at twice the cost.
* **The page as a working sheet.**  A third of those errors were not misread words but words read in
  another place than the writer meant them: insertions with a sign, margin notes, a row cut in two,
  blocks headed "zu S. 12" that belong to another page.  A layout step (`scripts/layout_pass.py`,
  `config/layout.md`) gives a reader who need not know the script the whole page with numbered rows and
  asks what is struck out and what belongs where; it changes no word.  On the same pages the chain goes
  from 23.0 % to 15.8 % (these were the step's development pages); on the later transcribed pages, read
  by three readers with the frozen instruction, from 46.0 % to 39.0 %, and to 30.4 % once a chain of
  insertions over three pages, which the readers had recorded, is followed (a change made after
  scoring; both figures in the report).  The two page blocks that every earlier table set aside as
  "not aligned" were this chain.  The record is read once per page and carried to any other reading of
  the same rows, and it now comes *first*: a reader shown only the recogniser's words finds the same
  structure (all 24 struck rows, 38 of 42 moved rows, both links between pages), and a text reader who
  gets the rows in the writer's order makes fewer errors than three runs in page order (329 against
  349, 355, 353 on 1,112 words; rule and control set before the runs).
* **What pages of the same notebook teach, and which part of the chain reads new words**
  (`reports/ms1927.md`, 2b; every run with its plan written first).  Trained with the 202 transcribed
  rows of pages 1-11, the recogniser reads later pages 2.1 points better (777 → 747 errors of 1,420
  words), and the gain lies in words that occur in those rows.  Trained with the chain's *own* reading
  of the same pages instead, no transcription at all, it gains almost the same (759; with the layout
  record 556 against 550).  Given to the decoder or to the reader as notes, the pages gain nothing.
  And the text reader absorbs most of such a gain: after the text pass the better recogniser is 8
  errors ahead of 1,112 words, not 43.  Words that are in no training text are a fifth of new material;
  the recogniser matches 35-49 % of them, the text reader, who sees no image, lifts that to 66-77 %,
  and the image reader adds mostly known words.  After the whole chain they are 22 % of the text and
  46 % of the unmatched words, and a new word "confirmed" by the image reader is right 71 times in 100.
  The recogniser cannot check them (its fit to the ink does not separate right from wrong among the
  words the readers changed); a second reader who saw neither proposal nor recogniser can (85-91 %
  right where the two agree, half where they differ).
* **The complete chain on pages it was not developed on** (`reports/ms1927.md`, 2c).  Nine later pages of
  the 1927 notebook, the chain in its present order (layout record, text pass in the writer's order,
  image pass on every row): word errors 58 % at first reading → 24 %, 22 % without struck words (the
  development pages 1-10 stand at 16 and 15 %); with the layout record that this order itself produces,
  made from the recogniser's first reading, 21 and 18 %.  A majority vote over three layout records is
  worse than that one record.  The image pass took 329 → 270 errors, as expected
  beforehand; a rule for giving it only the doubtful rows, chosen on the development pages, did no
  better than random rows on these and was dropped.
* **Twenty pages of the 1927 notebook that nobody has transcribed** (`edition/ms1927/`;
  `reports/ms1927.md`, 2d).  The same chain, nothing changed, on pages 17-19 and 22-38 of the
  photographs: 4,397 words in 458 rows, for 2.2 million Opus tokens (111,000 a page) and nineteen
  minutes of reading.  They cannot be scored.  What the run says about itself (rows the readers
  changed, checks confirmed and corrected, confidences) lies beside the nine measured pages on every
  count fixed beforehand, so the estimate for these pages is the one measured there: about one word
  in four to five wrong.  The layout step found two cancelled pages and two insertions that belong
  to other pages, each recorded from both ends by readers who did not see each other's pages.
* **The whole 1927 notebook can now be read in one place** (26 Dec; `edition/ms1927/notebook.md`, 110 pages).  The eighteen pages that have a working
  transcription (the writer's 1 to 16, 20, 21) were the development and test pages and were never put with the
  edition; their readings by the same chain are now in `edition/ms1927/earlier_pages/` (3,575 words, 285
  formulas typed), kept apart from the 92 because they are not one frozen run.  Three of them got their second
  pass for this, and the six with long formulas a second reading of the formulas (18 of 90 longer formulas are
  marked doubtful): 296,664 Opus and 276,030 Sonnet tokens.
* **The rest of that notebook, and a test nothing was built on** (`edition/ms1927/`, now 92 pages;
  `reports/ms1927.md`, 2f).  The same frozen chain on the 72 page images that were left, ten loose
  leaves included: 49 reader sessions, 7.3 million Opus tokens (101,000 a page), every reader log
  clean.  Nine transcribed passages on these pages had been kept from everything; scored the old way
  (a block of the transcription is one unbroken passage) they gave 35 % word errors where 17 to 26 %
  was predicted.  Five of the nine blocks turned out to be two passages with untranscribed rows of
  formulas, once three pages, between them; scored piece by piece (`scripts/score1927.py --cuts`) the
  nine blocks have 12 %, and the six earlier test blocks 18 % instead of 24 %.  Both measures are
  given with every estimate: about one word in six wrong on transcribed passages, about one in four
  when everything the editors left out is counted too.  The confidence marks promised 88.5 % right on
  those fifteen blocks and 88.6 % were.
* **Whose word is right where the reading and a transcription differ?** (night of 25 Dec 2026;
  `reports/ms1927.md` section 2h, `annotations/outline_judge/`, `notes/transcription_doubts.md`).
  Judges who were shown the typed row turned out to follow the sentence (a reader without the
  photograph gave the same verdicts), and the error estimate built on them is withdrawn.  A judge
  shown **one outline and labelled outlines of the two candidate words, nothing else**, passed its
  tests: right at 118 of 124 planted places with a known answer on the two notebooks, for either kind
  of word.  Where the chain and the finished 1929/30 transcription have different words it chose the
  chain's word at 40 of 46, and a reader of the transcription's own rows preferred the chain's word at
  30 of 47; 21 places with both witnesses are listed as doubts about the transcription.  The other
  worker's reader of another make (gpt-6.2-sol), given the same sheets blind, passed the planted test
  too and chose the chain's word at 33 of 46, the same choice as the first judge at 37 of the 43 places
  both decided.  Extended on 26 Dec to every word difference on the 70 pages read blind (130 places): the
  first judge chose the chain's word at 93 and the transcription's at 26, the reader of another make at 77
  and 43, both together at 71 and 21.  The sample of 50 had flattered the chain (the other 81 places gave
  73 % and 60 %, not 87 % and 72 %), and the two makes differ in how strongly they prefer it; that they
  prefer it stands for both.  52 places of the finished transcription are now listed as doubts, 18 as the
  chain's errors.  Shown an outline that is neither of the two words, both judges mostly say so (a word
  chosen at 3 and at 6 of 32 such sheets, never at high certainty).  The firm part: at the 30 differences
  where both judges are sure (certainty 90 or over, where both are nearly always right on known answers)
  they never disagree: both choose the chain's word at 28 and the transcription's at 2 (a count of two
  machine judges' choices; whether they copy the paper is what the human check is for); the gap
  between the makes lies in their uncertain decisions.  On the held-back blocks of the 1927 notebook the judge preferred the chain's word in
  76 of 89 decisions; assuming one word is right and the planted rates carry over from places where
  the sources agree to places where they differ, the implied share right is 87 % (79 to 100 %, sampling
  error under those assumptions).  Endings and missing words are outside this test.  That figure rests on
  judges of one make: on the 1929/30 pages a reader of another make chose the chain's word 14 points less
  often than they did (64 % against 78 %), so the 76 of 89 is one make's observed preference and not a measure of
  what is right.  Its firm part, read as on 1929/30: where that judge was sure (certainty 90 or over, where
  it had 41 of 41 planted places and 12 of 13 controls of this notebook right) it chose the chain's word 35
  times and the draft's 3 times.
* **The 1934 manuscript, which nobody has transcribed** (`photos/PB-Lect34LogKalk`; 25 Dec 2026;
  `reports/ms1934_freeze.md`, `annotations/ms1934/`).  The same chain, frozen beforehand (gb1 chain v2,
  `config/chain.json`), on all 63 page images: 61 pages through every stage, 58 with a second reading
  of the formulas; 112 reader sessions, 10.7 million Opus and 3.0 million Sonnet tokens (225,000 a
  page), every reader log clean, no GPU.  **The reading itself is not in the repository yet:** it is
  frozen locally and fixed here by checksums until it has been compared with the second worker's
  independent reading.  No key exists, so nothing was measured against one.  One opening was
  photographed twice and read twice by different readers: the two readings differ at 7 % of the words
  and at 19 % of the formulas of four or more symbols, which puts each reading at least 3.4 % of its
  words and 8 % of its formulas from the paper (a lower bound from two pages; H14 in the notebook).
  Every results folder carries a `PROVENANCE.json` naming chain, models, date, tokens and the stages
  each page went through, so that readings by different chains can be compared later.
* Every machine-read word carries a probability that follows from its history (kept from the
  recogniser, changed by the first reader, confirmed or changed by the second), calibrated on
  transcribed pages read blind: 95 % of the words in class H are right, 80 % of M.  U words are
  never translated; L words are printed `[Wort?]`.
* On the untranscribed lines themselves nothing can be scored.  A review of a sample of the
  earlier chain's proposals (`reports/review.md`) showed its confidences slightly too high there;
  the same correction is applied to the new ones, which have not yet had a review of their own.
  Proposals: 595 lines, 3,260 words — H 1,764, M 1,444, L 52
  (`transcription/machine_readings.tsv`, with machine English for all 595 lines).  32 further lines
  are, according to the reader who checked the image, struck out in the manuscript or without ink
  of their own; they get no proposal and are listed on their page with what was read there.
  (Edition of 23 Dec, earlier chain: 588 lines, 3,082 words — H 936, M 1,309, L 520, U 317.)
* **Since 24 Dec 2026: a recogniser trained on two hands** (`reports/more_data.md`).  With 2,697
  lines of Cardinal Faulhaber's diaries (same shorthand, expert transcription with line breaks)
  added to the training data it makes 11–12 % fewer character errors on Bernays's test pages
  (decoded CER 0.162 → 0.143; word error 0.341 → 0.329, not secured by 778 tokens) and reads diary
  pages it has never seen at a character error of 0.31 instead of 0.80.
* **24 Dec 2026, later: a much better reader** (in the edition since 25 Dec)**.**  Three
  changes, measured on the four development pages (420 words; the test pages are read once, at the
  end): the decoder trusts the recogniser's certainty less and uses a correctly normalised language
  model (word error 28.5 % → 23.0 %, averaged over three recognisers), and the recogniser is first
  trained on 49,275 lines of Faulhaber's diaries and then on the manuscript (→ 17.4 %; raw
  character error 16.3 % → 10.0 %).  This morning's chain stood at 30.0 % before and 26.2 % after
  re-ranking on the same pages.  **Caveat (22:53):** those four pages are easier than the
  manuscript.  Cross-validation over the other pages (two of five folds in, 351 lines, each read by
  a model that never saw it) gives about 29 % word error for the new reader; the old chain cannot
  be measured that way, so old against new is settled by one reading of the test pages (old:
  34.1 %).  Details: `reports/more_data.md`.
* **25 Dec 2026: a reader with knowledge after the recogniser** (`reports/corrector.md`).  The
  recogniser's letter-by-letter reading still shows most of the words its decoder loses.  A large
  language model that is given only the text of the readings (no image, no transcription) and knows
  German and logic restores them: cross-validated word error 29.3 % → 19.4 % on three folds (3,247
  words, each page read by a model that never saw it; instructions fixed on the first fold, 28.7 % →
  19.6 % on the other two), and words the recogniser never met in training are right in 73 % instead
  of 43 %.  A second reader that checks the doubtful places against the row images, with a gallery of
  this hand's known outlines, brings the folds to 15.1 %.  No additional training data is involved.
  **The six test pages, read once with this chain fixed beforehand: 10.9 % word error, where the chain
  of 23 Dec had 34.1 %** (new recogniser alone 23.4 %, text pass 13.4 %).  The test pages are easier
  than the average page; the fold figure is the level to expect elsewhere.  The edition's
  untranscribed lines were read with this chain on 25 Dec (1.96 million tokens of the larger
  language model for 84 pages).
* **25 Dec 2026: how much of the reading needs training on this hand?**  A reader that was never trained on
  it and gets only the row images of a page and about a thousand labelled outlines reads at 17 % word error
  (punctuation ignored) on two sets of pages; the trained recogniser has 31 % and 26 % there, and the two
  make different mistakes.  The labelled outlines of eight transcribed pages are enough for that (19 % on
  three pages; 37 % with two pages; 81 % with none).  As a second witness it helps the text pass (−2 to −5 points) but adds little
  once the look-again pass is there, so the edition keeps the two-pass chain (`reports/corrector.md`,
  section "A reader without training on this hand").  A case study of the method on one word:
  the transcription's *evident* on pages 37–40 is Hertz's *abundant* (`reports/investigation.md`).
* The recogniser knows Bernays's vocabulary, not Gabelsberger's system: a word
  it has not met in the transcribed lines is right about one time in four.
  The machine readings are proposals for a reader who knows shorthand, not a
  finished transcription.

* **26 Dec 2026: the scholar loop** (`reports/scholar_loop.md`, products in `annotations/scholar_loop/`, every
  folder with a `PROVENANCE.json`).  Readers who follow the argument of the pages, go back to the ink where
  argument and reading do not fit, and compute what can be computed; every stage has a brief in `config/`, a
  builder and a scorer in `scripts/scholar_loop.py`, and where it applies a control.  What it is measured to
  do: it does not repair wrong words (this family of readers is one witness for the shorthand, however
  often it is drawn), but a calculation finds 26 of 26 planted one-sign errors in formulas, and the open
  matters of a lecture come back as proofs with programs, two referees' reports (one Opus, one Sonnet) and the
  proof again after its writer has answered every marked step.  On 1929/30 no planted error and at most one of
  22 marks comes back after mending; on 1927 and 1934 five of 35 do, and there the proofs stay as handed in.  A
  second round settles 8 of 10 proofs (26 of 29 marks; the three that come back are in two proofs of 1934),
  one mark more than the bound set for adopting it; three draws of one referee on the same four proofs
  mark 10, 5 and 3 steps, so counts like these carry that much play.
  The matters of a lecture that no program decides (is the calculus complete, are the two definitions of
  infinity equivalent, what do the class axioms achieve) are argued step by step by one reader each, with a
  table that says for every step whether it is on the page or supplied, and refereed by two readers, one of
  each model: on 1929/30 seven matters, 121 steps (51 on the page, 61 supplied), no proof falls, 7 of 12
  reports name a gap, and twice both referees name the same step (`annotations/scholar_loop/ms2930/argue/`).
* **27 Dec 2026: the tables settled, and single signs checked blind** (`reports/scholar_loop.md`, stages 8d
  to 8f).  The three tables of results have 727 lines (294, 237, 196); after a sweep by Sonnet readers with
  Opus referees and a blind question "laid down or claimed?", 6 are still *tested only* or *not checked* (5 of
  1927, 1 of 1934).  1929/30: 104 proved on the page, 88 with a repair, 82 with a proof supplied by a reader,
  12 fail as written, 6 left open by the page, 2 laid down.  Where a verdict turns on a single sign, the sign
  goes before readers who know nothing of the argument: two locators see the typed row with its letters
  blanked and say only where each stands; the signs are cut out, in grey, and shown with labelled examples of
  the same hand and hidden controls to two judges who see no formula, no row and no page.  So far, on
  1929/30: 21 signs in 13 rows of 10 pages are read against the transcription (14 as two blind typings had
  them, 7 as a reader of the loop had argued from the mathematics), 7 signs on which a failure rests are read
  as typed, and each judge names every hidden control (69 a model).  Twice the locators, who know no letter,
  also said that a row is not built as typed, at places the loop had found.  Files:
  `annotations/letter_locate/`, `annotations/letter_check/`; the rows are in `notes/transcription_doubts.md`.
  The same signs wait on two sheets for a human reader (`reports/human_check_letters/README.md`).
  The same day the formula marks that our own second pass had left unread (15) went before readers without the
  argument, in two rounds with hidden controls; in the second the readers also had the typed rows above and
  below, and controls with a mark put where nothing stands (all answered `nothing`).  The five marks a reader
  of the loop had read with the ink were each typed the same by at least one blind reader, two by both.  Of
  the 15 marks, 2 are now printed, 7 printed as doubtful, 3 taken out, 3 left (`reports/gaps2930.md`, last
  section).
* **27 Dec 2026: the 1927 notebook in English** (`edition/ms1927/notebook_en.md`, one file a page in
  `edition/ms1927/en/` and `edition/ms1927/earlier_pages/en/`).  The notebook had a German reading and no
  English; the pipeline's translator is a local model that needs the GPU.  The step was built again as a reader
  stage without one (`scripts/ms1927/english.py`, brief `config/translate_reading.md`): one `claude-sonnet-5-6`
  reader a batch of about twenty pages, text only, under the edition's translation guide, with one rule,
  *translate what stands there, supply nothing, mend nothing*.  A page is accepted by a program: every formula
  character for character, the same numbers of unread places, unread formulas, doubtful readings and struck
  passages.  All 110 pages pass (22,166 English words, five readers, 371,630 tokens).  Hidden among the pages
  were four pages of the 1929/30 lecture, each twice: as transcribed, where the English is nearer to the
  reviewed English than the local model's was (chrF 0.90, 0.90, 0.93, 0.97 against 0.83, 0.82, 0.83, 0.88), and
  with five technical terms taken out and replaced by the mark for an unread word; of those 20 terms, each all
  but dictated by its sentence, the translators supplied none.  A second reader (`claude-opus-5-6`) then compared
  twenty of the pages with the German, ten of them with one fault planted by program (a negation taken out, a
  term exchanged, four words taken out, a word put in): it found all ten, and none of its own that changes the
  meaning (three doubtful blemishes, listed in `edition/ms1927/english_review.md`, not applied).  It is a
  machine translation of a machine reading: every error of the reading is in it, and no person has read it
  against the German.
  The same stage then ran on the 1934 manuscript, whose text is kept out of this repository: 61 of 61 pages
  accepted, none of 20 planted terms supplied, chrF 0.91 to 0.95 on the four control pages; the English is
  on the machine that made it (`data/ms1934/english/en/`), not here.
- **28 Dec 2026: the straightened page cuts through writing.**  The other worker found that the page picture
  of page 28 of 1929/30 ends inside the last line while the photograph has the rest.  An audit of all four
  edges of every page (`scripts/edge_audit.py`, tables in `annotations/edges/`) finds all 14 edges they had
  marked by eye, and more at the sides, which nobody had looked at: ends of formulas cut at the right edge,
  and lines of a left leaf that run across the fold.  Flagged: 70 edges on 54 of 119 pages of 1929/30, 29
  edges on 27 of 117 page pictures of the 1927 notebook, 59 edges on 45 of 63 of 1934.  Every reading here
  was made from the cut pages.  A first pass of two readers over the 37 flagged side edges of 1929/30 (H89,
  `annotations/edges/h89/`, 0.2 million tokens) found that the cut had cost our rows nothing there: at all
  12 cut ends of second-pass rows where both typed a sign, both typed the end we have.  Against the
  transcription it found a closing bracket at two row ends and one piece of a line that no layer has
  (`notes/transcription_doubts.md`).  Both readers got all 15 sound hidden controls; 3 of 18 controls were
  built on rows whose typed text and line of ink do not match, which is a finding of its own.  Top and bottom
  edges, and the two notebooks, are not done.
- **28 Dec 2026: the unread formula marks of the 1927 notebook before two blind readers** (H90,
  `annotations/ms1927/unread_marks_h90/`, `scripts/ms1927/marks.py`; 0.26 million tokens).  The stage that
  had run on 1929/30 now runs on a second manuscript, with one picture a place cut from the page built
  wider.  Both readers had all 14 hidden controls right and typed the same at 11 of the 28 marks; at 2 both
  found only shorthand.  **Nothing was taken into the edition**: the check fixed beforehand (the formula
  score against the held-back transcription, in sums) does not confirm the readings, and on those pages
  it can judge very little.  The readings are a list.  The rule that two answers count only if the readers
  looked at the same place was written this day and corrected the same morning by the other worker
  (`advice/adviser/99-same-ink`): the comparison of places now comes before any decision.
- **28 Dec 2026: the same marks before a reader who has the argument and no ink** (H91,
  `annotations/ms1927/unread_marks_h91/`, `scripts/ms1927/marks_argument.py`; 65,298 tokens).  The loop's
  rule is that the mathematics may choose among readings the ink allows; here the two were asked apart.
  A reader got the typed pages without photographs and said what the sentence and the argument fix at 64
  numbered places.  At 28 typed formulas taken out it named a formula at 24 and the right one at 20; at 8
  places set between words it never named one.  **Of the 11 formulas the two readers of the ink had agreed
  on, the argument alone named the same at 3, another at 3, and did not fix one at 5.**  The 3 are now
  printed as doubtful formulas in `edition/ms1927`, 2 marks that all three found empty are taken out, 23
  stay with the candidates listed in the page files.  The held-back transcription cannot check any of the
  five places.  The English followed: three pages changed at the mark by program, one translated anew
  (38,105 tokens).
- **28 Dec 2026: two typed formulas at one place, and the argument as arbiter** (H92,
  `scripts/ms1927/arbiter.py`, record `annotations/ms1927/arbiter_h92/`).  At 127 places of the 1927 notebook
  the collator and the second formula reader typed different formulas.  One reader with the typed pages and
  no photograph was shown both, in random order and in one uniform typing, with 40 hidden controls cut from
  the two readers' real differences.  Where it decided, it sided with the collator 63 times and with the
  second reader once; at 63 places the argument does not decide (17 of them differ only in brackets, commas
  or dots).  On sound controls it took the true formula 24 times of 24.  **Nothing changed in the edition:**
  one condition of the rule fixed beforehand failed, and it failed because five of six controls of that kind
  were broken by the builder (a letter command without its letter), which is corrected.  What the round
  shows: a reader of the argument after a collator who had the argument ranks and hardly corrects; a second
  opinion that can correct has to come from the ink.  135,529 tokens.
- **28 Dec 2026: the same stage tried where the answer is known** (H93, `scripts/arbiter2930.py`, record
  `annotations/gaps2930/arbiter_h93/`).  On 1929/30 there are 15 formulas where two blind readers of two models
  and the photograph stand against the transcription.  A reader with the typed pages and no photograph, not
  told that a transcription is involved, was given the transcription's formula and the readers' in random
  order, and beside them 15 formulas all three typed alike with one real change put in.  It chose at 28 of the
  30 places and chose the ink's formula at 27: against the transcription 12 times of 13 where the
  transcription is wrong, with it 15 times of 15 where it is right; where two typings are the same ink it said
  so at 11 of 12.  The rule fixed beforehand is met: **the argument can choose between two typed formulas**,
  and it does not simply follow the typist of the surrounding text.  Its verdicts stand as a third witness in
  `notes/transcription_doubts.md`; at 4 of the 6 places the photograph had not decided it requires the readers'
  formula.  Nothing changed in the edition or the transcription.  70,983 tokens.
- **29 Dec 2026: the same signs, divided differently** (H107, no reader; found by the other worker,
  `advice/adviser/126-borders`).  Two longer formula readings that H100 had printed and H103 confirmed (1927
  notebook, page 80 row 15 and page 89 row 11) repeated ink the row already had: the two typists had typed the
  same signs, one with a comma or a list label outside the formula and the other with it inside.  Both readers
  of the ink answered rightly that the longer typing covers what is there; the fault was the question.  The
  comparison of two typings now joins a formula with a comma, a label or a formula of the reader's own next to
  it (`formula_check.joined`): six places of the notebook become one reading, the two double prints are gone,
  doubtful formulas in the running text 159 → 153.  Keyed sums over the held-back blocks unchanged.  The same
  rule on the untranscribed rows of 1929/30 (H108): 15 places become one reading (eight of them the labelled
  axioms of page 55), doubtful formulas 59 → 56, six pages rebuilt.  Two earlier counts are corrected by it: H100's
  "the longer typing is in the ink" is 19 of 21 real end differences (was 23 of 25), and H102's "a third typing
  has the shorter" was mostly these label places (on the 22 real ones: longer 8, shorter 11, neither 3).
- **29 Dec 2026: the same signs over a row, and one written token for one join** (H111, no reader).  Before
  building a photograph round for the "22 end disputes" of the untranscribed rows of 1929/30 I read them one by
  one: 5 are a difference at an end; 6 are a line under the whole formula that one reader typed; 6 are the same
  signs with a boundary placed differently (between two formulas of a row, or where a formula written over two
  rows breaks); the rest a bar, a brace, a second reader who typed something else.  The round was not built.  The
  comparison now calls a row, or two rows that follow each other, one reading where the signs of all their
  formulas in order are the same for both readers and nothing but punctuation stands between
  (`formula_check.same_over_rows`): seven stretches in 1929/30, **doubtful formulas 56 → 48**, five pages rebuilt;
  one place in the 1927 notebook (a place an ink round had already decided for the first reading; text
  unchanged).  The other worker showed (`advice/adviser/130-occurrences`) that the joined rule of H107 could use
  one written token for two formulas; joins are now proposed first and none is made that shares a token.  No
  natural case in either manuscript (0 joins held).  Two further counts with no reader (H112, H113): one "agreed"
  formula in both manuscripts hides a comma inside an argument list, and its page now says so
  (`annotations/gaps2930/kinds_h112`); and the doubt mark of a first reader who was unsure stays also where the
  second reader typed the same formula (38 formulas of the 1927 notebook, 15 of the 1929/30 rows): only one such
  formula pairs with the draft, too few for a rule.
- **28/29 Dec 2026: one capital letter, asked with no typing shown** (H105, H106;
  [`script_groups_h105`](annotations/ms1927/script_groups_h105/README.md),
  [`script_groups_h106`](annotations/ms1927/script_groups_h106/README.md); design after the other worker's
  note 125).  The six rows on which the two makes had disagreed about the alphabet of one name went before one
  reader of each make as cuttings to sort by shape, among known Latin and known German capitals and hidden
  repeats, no typed candidate in sight.  Both pass their known items (16 of 17 each, the same miss).  **Both,
  unprompted, set the same four of the six capitals apart from both plain shapes** (the Opus reader: one
  script written over the other); asked to name a script there, Opus says German and Sonnet Latin, as each
  had with typings in front of it.  So neither typing was a slip, the two makes each name one layer, and
  which layer is the writer's last is a question for a person.  The rows stay marked.  94,075 tokens of Opus
  and 102,041 of Sonnet.  A side finding: one formula that both typists have in Latin letters has the German
  capital for both readers of the shape; no stage looks at the letter style of a formula the typists agree on.
- **28 Dec 2026, late: the other make checks the decisions** (H103,
  [`annotations/ms1927/arbiter_ink_h103`](annotations/ms1927/arbiter_ink_h103/README.md)).  A Sonnet reader
  got the 35 places that the Opus reader of H99 and H100 had decided, in the same way, with fresh controls
  (19 of 20, the one miss a control built wrongly) and no trace of the first answers.  **26 confirmed, 2
  undecided, 7 contradicted and taken back.**  At a sign and at an end the two makes agree at 26 of 27.
  At the alphabet of one name on six rows they differ on every row, each seeing the letter its own make had
  typed; H99 had printed those rows plain, and they are doubtful again.  Two keyless counts stand beside it
  (H101, H102): against the 1929/30 transcription blind readers stop short at a formula's end and never
  type past the ink (0 in 381 formulas), and a majority among typings is no evidence at an end.  Open long
  formula disputes 36 → 43; doubt marks on formulas 152 → 159.  260,550 tokens of Sonnet.
- **28 Dec 2026, night: where does a formula end?** (H100,
  [`annotations/ms1927/arbiter_ink_h100`](annotations/ms1927/arbiter_ink_h100/README.md)).  The stage of H99
  on the 28 long formulas of the 1927 notebook whose two typings differ only at an end, with what H99 taught:
  each sitting gated by its own controls, controls in both directions (a run that is not in the ink, a run
  cut off), a last check of the chosen candidate sign by sign.  Controls 20 of 20.  **9 formulas printed
  plain, 8 print the second, longer reading as doubtful, 11 stay.  The longer typing was the one in the ink
  at 23 of 25 places decided**, whichever reader typed it: these readers leave ink off, they seldom add any,
  and 8 of the 15 runs the first reader had left off stand at the edge of a row.  Two longer readings were
  not printed because their extra run already stands in the text as the next formula (a check by program,
  added after scoring, on the cautious side).  Open long formula disputes 45 → 36; doubt marks on formulas
  in the text 161 → 152.  Limits: the controls test ink that is absent, not ink that belongs to something
  else; one keyed place (it agrees).  Checked by the other make in H103 (above): 16 of 17 decisions confirmed.  226,942 tokens.
- **28 Dec 2026, evening: the argument and the ink together, on the formula disputes of the 1927 notebook**
  (H99, [`annotations/ms1927/arbiter_ink_h99`](annotations/ms1927/arbiter_ink_h99/README.md)).  The 29 long
  formulas whose two typings differ in a sign (23) or in the alphabet of one name (6 rows) went before one
  reader (`claude-opus-5-6`, two sittings) who had both typings in an order drawn at random, the typed pages
  and enlarged photographs of each place, with the order of work fixed: where exactly do the two differ, which
  stroke would tell them apart, is it there.  Hidden controls: the true formula at 16 of 16 chosen among 17,
  the true alphabet at 4 of 4, a wrong formula taken at 1 of 3 where both were wrong; the rule fixed beforehand
  is met.  **12 formulas are now printed plain (the first reading found in the ink with certainty 80 or
  more; six of them one name, which is in German letters), 6 print the second reading, as doubtful, 11 stay
  as they were.**  At a sign the second reader's formula was in the ink at 6 of 16 places decided; the
  argument alone (H92) had sided with the collator 63 to 1.  So the correcting opinion comes from the ink, and
  the argument's part is to say where to look.  Open long formula disputes 57 → 45 (26 of them only about
  where the formula ends, not asked yet); doubt marks on formulas in the text 172 → 161.  Limits: no key
  reaches these places, the reader is of the first reader's make, the second sitting never answered
  `either` and made the one real control fault.  Checked by the other make in H103 (above): 10 of the 12 sign decisions confirmed, 2 undecided; the six rows of the one name taken back.  257,777 tokens.
- **28 Dec 2026, later: a defect of the formula comparison, found by the other worker, repaired** (H98,
  `src/formulas.py`; their note `advice/adviser/117-signs`).  A name in German letters typed as one group
  (`\mathfrak{Eind}`) was taken apart into invented signs, so it never matched the same name typed letter by
  letter or in Latin letters.  No reader was asked; with the old forms both chains give every stored file byte
  for byte.  Effects: of the 29 long formulas of the 1927 notebook counted as differing in a sign, 6 differ
  only in the alphabet of one name (23 sign places are left; no doubt mark moves, and those six keep their
  mark until the name is read in the ink, because one name repeated on six rows is one decision, not six);
  the sums against the notebook's draft are unchanged in all 435 cells; on 1929/30 three "formulas two
  readers typed otherwise than the transcription" on page 123 were the same formula and are off the list
  (42 places, not 45); the untranscribed rows are unchanged.
- **28 Dec 2026: the lecture's machine-read rows, the comparison of two typings and the English** (H96, H97;
  `reports/gaps2930.md`, last two sections).  *Without a reader:* whether two readers "typed a formula alike" is
  decided by a program, and it had counted four ways of typing the same ink as two readings (a formula and its
  label as one formula or two, two formulas in the other order, two commands for one triangle, a word inside a
  text command).  Corrected on both manuscripts: ten doubt marks off in the rows of 1929/30 that have no
  transcription (doubtful formulas 69 to 59), none new, no row's text changed otherwise; nothing further on the
  1927 notebook.  A build of all 125 pages showed eight published pages out of date; they are rebuilt.
  *With two translators (`claude-sonnet-5-6`, 118,921 tokens):* the 562 machine-read rows with words, on 77
  pages, were the last English made by the local model.  They are translated anew under the notebooks' brief
  and controls: 77 of 77 pages accepted by the program (the older English: 45 of 77, because it lost doubt
  marks and printed doubtful formulas as `¤`), none of 20 planted words supplied, chrF 0.91 to 0.96 on the four
  control pages against 0.82 to 0.88.  A row's new English is printed only while its German is unchanged
  (`annotations/gaps2930/english_h97/`).
- **28 Dec 2026: the formula disputes of the 1927 notebook against its draft, and the bullet below corrected**
  (H95, no reader; `annotations/ms1927/keyed_h95/`, `scripts/ms1927/keyed.py`, `style_rule.py`).  Fifteen
  blocks of the notebook have a draft transcription that is held back from all development.  At the 31 places
  there where the second reader typed another formula than the first, the draft has the first reader's
  formula sign for sign at **25**, the second reader's at **none**, and is nearer the first at 30.  Of 35
  letters the two typed in different alphabets the draft has the first reader's at 34.  None of the 31 differs
  in a sign: 26 differ in letter style alone, 5 in where the formula ends.  So the blind third typing of the
  next bullet, made by a reader of the second reader's make, was the weaker witness, and its conclusion
  against the collator's formulas is withdrawn.  Two rules follow, both registered before the count: a second
  reading with the same signs in another alphabet no longer marks a long formula as doubtful, and two
  typings with the same signs in the same order, divided into formulas differently, are one reading (ten
  places, found by the other worker's replay of the readers' edits and by this repository's code apart from
  it, with the same figures).  Long formulas still open: 57 of 652 (26 where the formula ends, 29 in a sign,
  2 both); for the sign places there is no key.
- **28 Dec 2026: the ink read a third time, blind, at the 35 long formulas of the 1927 notebook where the argument
  had required one of two typings** (H94, `scripts/ms1927/third.py`, record `annotations/ms1927/third_h94/`).
  The reader had the row's words with every formula taken out and enlarged pictures; 9 of 12 hidden controls
  typed sign for sign, German and Latin letters kept apart.  It typed the printed formula at **10 of 34**
  places where the argument had required it (expected 19 to 26), the second reader's at 5, another formula at
  19.  By the rule fixed beforehand 10 formulas are cleared (9 doubt marks gone from the text); and the
  argument's preference for the collator's formula on this notebook is **not** borne out by the ink.  The
  reason shows in the sums: of the 119 places where two typed formulas differed, 46 differ only in where the
  formula ends, 30 only in German or Latin letters, 4 in both, and only 39 in a sign.  Where the collator typed
  a run more, the blind reader has the whole of it at 9 of 15; where the style differs, it goes with the Latin
  typing at 5 of 8, against the argument's choice at all 8.  220,677 tokens.
- **28 Dec 2026: braces that print nothing are no second reading.**  Two typings such as `{A \to B} \vee C` and
  `A \to B \vee C` counted as two readings of a formula; they print the same signs.  The comparison now sees
  that (`formulas.fprinted`): 7 doubt marks of the 1927 notebook came off by program, on two pages, and the
  English followed by program.  On 1929/30 the rule changes nothing.

## Ground rules of the edition

1. Nothing is translated that has not been read.  Unread spans stay `⟨…⟩`.
2. The expert transcription is the base text and is reproduced unchanged
   (German: `transcription/de/`).  Machine readings are a separate, labelled
   layer; where they disagree with the expert they are reported as a doubt
   (`notes/transcription_doubts.md`), not applied.
3. Context (grammar, mathematics) may rank readings that the signs support; it
   may not create a reading.  The decoder keeps the optical score and the
   language-model score apart, and the evidence log reports the optical
   support separately (`src/htr/evidence.py`).
4. The original photographs and the supplied files are never modified
   (`SOURCES.sha256`, checked by `scripts/check_sources.py`); everything
   derived is regenerated by code.

## Layout

```
edition/pages/pNNN.md        the edition, one file per manuscript page (blocks A–G of HANDOFF.md §4)
edition/outlines/            contact sheets: Bernays's outlines of the most frequent words
transcription/de/, en/       expert transcription as marked-up German; English translation
transcription/TRANSLATION_GUIDE.md   rules + glossary of the translation
transcription/review/        log of the second-pass review of the translation
transcription/lexicon.tsv, occurrences.tsv   cumulative outline lexicon (crop ids Hs973-212_pNNN_lLL_wKK)
transcription/unresolved.tsv gaps, doubtful words, untranscribed lines, with machine proposals
annotations/                 page manifest; line alignments (hand: align/ — all 119 transcribed pages; independent second pass of the dev/test pages: align2/;
                             automatic: align_auto/); formulas read from images (formulas/)
pipeline.py                  photographs → pages → lines → readings → report (any manuscript)
src/                         all code (see below)
notes/NOTEBOOK.md            lab notebook
notes/alignment_findings.md  what the line alignment showed: untranscribed text, places where ink and transcription differ
notes/transcription_doubts.md  doubts about the expert transcription raised by the translation review
transcription/machine_readings.tsv   machine proposals for the untranscribed lines: reading, classes, alternatives, English
annotations/gaps2930/                 the untranscribed rows after the second pass against the photographs (per page), readers' answers, PROVENANCE.json
annotations/review/          brief and verdicts of the visual review of machine readings
annotations/row_boxes.json   the row boxes behind every page.row number (2,954 rows); `scripts/row_boxes.py check` compares an installation with them
annotations/examine/         lines whose wording is in question, and alternative wordings to weigh (reports/conjectures.md, doubtful_words.md)
config/                      decoder and re-ranking settings (chosen on the dev pages); the readers' briefs; chain.json: the reading chain
                             by name (gb1 chain v3.1; v2 = its stages 1 to 9), stage by stage with its model
*/PROVENANCE.json            in every folder of results (scripts/provenance.py): which chain and models made it, when, at what cost,
                             and the stages each page went through, so that results of other chains can be compared with it
reports/                     results: recogniser.md, more_data.md (second hand, books, sign-level targets), calibration.md, review.md, pipeline.md, scholar_loop.md, alignment.md,
                             translation_review.md, doubtful_words.md, conjectures.md; numbers behind them in reports/data/
scripts/                     final_sequence.sh (the steps from the trained model to the edition), validators and
                             viewers (check_align.py, align_agreement.py, review_check.py, review_score.py, run_tests.py, …)
tests/                       unit tests of parser, decoder and the confidence chain
```

`data/` and `models/` are derived and not in git; `SOURCES.sha256` pins the inputs.

## Pipeline stages

The chain at a glance, what each part is worth and what needs a GPU: `reports/pipeline.md`, first
section.  The readers' briefs: `config/reader_briefs.md`.

| stage | code | what it does |
|---|---|---|
| pages | `src/pages.py`, `src/build_pages.py` | find the sheet in the photograph, remove perspective, split the spread at the gutter |
| ink + lines | `src/ink.py`, `src/segment.py`, `src/lines.py` | ink extraction on blue-ink/grey paper, ridge-based line segmentation, deskewed line images at a fixed text scale |
| transcription | `src/texparse.py` | parse the expert's LaTeX into page blocks of tokens (words, formulas, gaps, doubtful/cancelled marks) |
| alignment | `src/alignfmt.py`, `src/autoalign.py`, `annotations/align/` | which words stand on which manuscript line: all 119 transcribed pages by hand (`reports/alignment.md`); `src/autoalign.py` does the same automatically by dynamic programming over CTC span likelihoods, for new material |
| dictionary | `src/ruess*.py` | 14.6k entries of the Ruess shorthand dictionary → (outline image, German word) pairs, headwords read by a local vision-language model and checked against alphabetical order |
| recogniser | `src/htr/` | CNN + Conformer-style encoder + CTC on line images; formulas are a single placeholder class |
| language model | `src/lm/`, `src/lmtext.py`, `src/fetch_dewiki.py` | Kneser–Ney trigram on Bernays's own prose + German logic/mathematics text; lexicon |
| decoding | `src/htr/decode.py`, `src/htr/read_pages.py`, `src/htr/tune.py` | lexicon + LM prefix beam search, n-best, per-word alternatives with posteriors |
| re-ranking | `src/htr/rescore.py` | a local large language model chooses among the 20 readings the recogniser found for a line |
| evidence | `src/htr/evidence.py`, `src/htr/forced.py`, `src/htr/wordbank.py` | forced alignment → word crops; LM-free optical support of a given word |
| confidence | `src/htr/calibrate.py`, `src/htr/score.py` | calibrated probability per word from posterior, optical support and training frequency; held-out scoring |
| visual review | `src/edition/review.py`, `src/htr/review_cal.py` | sheets that put the ink of each word next to known outlines; verdicts move the confidence |
| examination | `src/htr/compare.py`, `src/edition/doubtful.py` | likelihood of alternative wordings of a line; optical evidence for the transcriber's doubtful words |
| translation | `src/mt.py`, `scripts/check_translation.py` | German → English with glossary; structural check that formulas/gaps/doubt marks survive |
| edition | `src/edition/` | page files, lexicon, unresolved table |

## Use on new photographs

```
python pipeline.py read --photos FOLDER --out OUT [--translate]
```

writes `OUT/<photo>_{L,R}.md` per page (line-by-line reading, alternatives,
confidence classes H/M/L/U, running German text and, with `--translate`, a
machine translation in which unreliable words are left out, not guessed).
The recogniser is trained on one writer; for another hand, align a few
transcribed pages (`annotations/align/README.md`) and fine-tune
(`src/htr/train.py --init`).  What has to be redone for other material is
described in `reports/pipeline.md`.

## Reproducing

Environment: Python 3.12 venv with PyTorch (ROCm build for the AMD GPU used
here; nothing is AMD-specific except that MIOpen is switched off in
`src/htr/model.py`), OpenCV, PyMuPDF, transformers.  The order of the steps
and the exact commands of every run are recorded in `notes/NOTEBOOK.md`;
`scripts/final_sequence.sh` holds the steps from the trained model to the
edition.  Dev pages 30, 53, 89, 118 and test pages 25, 45, 64, 85, 91, 113 were
fixed before the first model was trained; the test pages were scored once.
`python scripts/run_tests.py` runs the unit tests.

## Sources

* Manuscript photographs `PB-Lect29–30/` (125 pages; four spreads re-shot), expert
  transcription `PB-MathLog27-30.tex` (working state 25.4.26).
* A. Ruess, shorthand dictionary (`RuessBuchScans.pdf`); J. Schiff,
  *Stenographisches Wörterbuch, System Gabelsberger, mit Wiener und Dresdener
  Schreibweisen*, Wien: Braumüller 1888 (`Schiff/`, 130 PDFs — present, contrary
  to HANDOFF.md §3; not yet used); Gabelsberger 1834; Weizmann 1915.
* German Wikipedia articles on logic and mathematics (language-model text only),
  a German word-frequency list (lexicon only).
* For the two-hand recogniser: the Kritische Online-Edition der Tagebücher Michael Kardinal von
  Faulhabers (1911–1952), https://www.faulhaber-edition.de (scans and transcriptions CC BY-SA 4.0;
  `faulhaber/`, not in the repository); printed Gabelsberger books 1824–1925 (`gbres1/`);
  public-domain German prose from Project Gutenberg (general language model only).
