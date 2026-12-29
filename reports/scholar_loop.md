# The scholar loop: meaning and ink, with a calculation between them

*26 December 2026.  Experiments H35 to H58 of `notes/NOTEBOOK.md`.  Model of every reader: `claude-opus-5-6`,
run as a sub-agent with one folder, no network; from H49 on some readers are `claude-sonnet-5-6`, named where
they are used.  Products: `annotations/scholar_loop/` (1927 notebook and
1929/30 lecture; the 1934 manuscript stays private, counts only).*

The loop is a way of working a shorthand manuscript of mathematics the way a scholar does who knows the subject:
read, understand what the page is doing, go back to the ink where the understanding and the reading do not fit,
and compute whatever can be computed.  It runs on top of a first reading of the pages (the chain of
`reports/pipeline.md`, or an expert's transcription where one exists).  This report says what the stages are, what
each one is measured to do, what it is not able to do, and how to run it.

**One rule holds in every stage.**  The mathematics may choose between readings that the ink allows.  It may not
put on the page what the ink does not show.  A transcription is never changed; a repair on a transcribed row is a
*doubt* with its evidence.

## 1. What the loop is worth, in one table

| what was asked | measured | where |
|---|---|---|
| Does a reader who follows the argument repair wrong **words**? | 1927 development blocks: 264 word differences before, 261 after the first round, 257 after the best second round, of 2,195 words.  No class of changes repairs three times what it breaks. | H35, H36 |
| Is a second look by a reader of the same kind a second witness? | No.  A reader who never saw the chain's word writes the same word at 447 of 449 right places and at 54 of 58 wrong ones. | H37 |
| With both words on the table, does the ink decide? | No.  Of 135 places the referee takes the chain's word 86 times and the working draft's 27 times; the surer it is, the more often it is the chain's. | H39 |
| Do questions from the whole lecture get reproducible answers? | Yes: two readers working alone give the same answer at 84 of 85 places (1929/30), 12 of 12 (1927).  Telling the reader why the question is asked does not move the answer. | H38, H40 |
| Do readers give way to a leading question? | No.  45 questions arguing for a wrong word: the transcription stands 45 times, at certainty 80 to 98. | H42 |
| Does a **calculation** find wrong formulas? | 26 of 26 planted one-sign errors found and restored, by readers with no earlier proposal before them. | H41 |
| What else did those readers find? | 26 typed formulas of the expert transcription that fail a calculation as they stand, in 44 pages; ten of them are no formula as typed. | H41 |
| Does the calculation improve agreement with a key where the reading is our own? | No.  1927, all keyed blocks: word differences and formula symbols exactly as before. | H41 |
| Can the loop read a formula nobody read? | Yes, from photograph and argument: of 48 formulas hidden in the text, 30 come back sign for sign, and of the 18 others 13 are typography or a fault of the typed key.  The calculation adds nothing to that (29). | H44 |
| What does the mathematics of the lectures come to? | 1929/30: 294 results, 55 faults on the paper, 22 corrections of the lecture account.  1927: 237, 44, 22.  1934: 196, 41, 29. | H43 |
| Does a second reader make the same table? | The faults, yes: 53 of the first table's 55 are in the second, 52 of the second's 53 in the first.  The list of results, no: 294 against 198, cut differently over the same pages. | H43b |
| Can the open matters of a table be settled? | One reader for each: 34 of 34 matters of calculation come back proved (12 by a program that checks a derivation or is complete, 22 by hand with the steps computed), 573 checks pass on my rerun, none comes back refuted; 18 of 20 questions to the ink come back with one reading. | H45 |
| Does anyone check those proofs? | A referee for each, with programs of its own: 29 of 34 stand, 5 stand with a named gap, none falls; 376 independent checks, no counterexample.  Of 6 proofs with an error put in on purpose the referees catch 4, each at the planted step. | H46 |
| Which errors get past a referee? | Both that got past claim something true for a reason that does not give it.  Eight such errors made to order: the first brief names 4 of 8.  A second brief, in which the referee must enter every step in a table and test it against exactly what it cites, names 7 of 8 and marks all 8 in the table, at a price of 9 marks in 173 steps of the true proofs; it calls no true proof fallen.  The verdict line does not carry this, the table does. | H46, H47 |
| Does that brief carry over to the other two manuscripts? | It refutes nothing there either (14 hand proofs, 162 checks of its own, none fails), and it names a gap again in all 3 proofs where the first brief had named one.  But it names one in 11 of 14, and marks 35 of 278 steps: under it *stands, with a gap* is the usual verdict and no longer sorts proofs.  The table of steps sorts, and it needs a column saying whether the result rests on the marked step. | H48 |
| Is a referee of another model worth having? | Yes.  Sonnet with the second brief marks 7 of the 8 planted steps, as Opus does, at the same cost, and marks a step of a true proof that the Opus referees had passed (a printed formula that is not valid).  At least one of three referees marks the planted step in 8 of 8.  Stage 9 is now two referees, one of each model. | H49 |
| Can the writer mend what the referees mark? | 22 marked steps handed back in 12 proofs, 8 of them with a planted error: all 22 answered, none marked again by a new Opus referee; all 8 planted steps get back the reason that had been taken out; 251 checks pass. | H50 |
| Does the writer give way to a mark that is wrong? | Mostly not.  8 marks made to be false, in the tables of true proofs: 6 kept, with the reason why the objection is wrong; 2 answered by writing out a case the step had left unwritten.  The 9 real marks beside them were all mended. | H53 |
| Does mending carry over to the other two manuscripts? | Not in one round.  35 marked steps in 13 proofs: 34 answered by a change, 226 checks pass, none of the mended proofs is called *does not stand*; but a Sonnet referee marks 5 of the 35 again (4 for the same matter) and 18 steps that had no mark.  By the rule set beforehand (at most 4) the tables of 1927 and 1934 keep the proofs as handed in. | H52 |
| Does the mending of 1929/30 hold before a referee of the other model? | Yes.  A Sonnet referee on the same twelve mended proofs marks none of the 8 planted steps again and 1 of the 22 marks, for another matter; it marks 14 steps that had none. | H54 |
| Does a second round close what the first left? | Mostly, and not by the bound set beforehand.  Every mark of the referee of the once-mended proofs handed back, 29 in 10 proofs: all answered by a change, 240 checks pass, no proof is called *does not stand*; a new Sonnet referee lets 26 follow and marks 3 again, all in two proofs of 1934, and finds 4 new ones.  1929/30 and 1927: 0 of 14 come back, all six proofs settled.  The bound was 2 for the three manuscripts together, so two rounds are not made the standard and the tables stay. | H56 |
| Can the join of two referees' tables be had without a reader? | By giving the referee the first table's labels, yes: all 16 marks of four proofs are found by the script (2 of 16 without the labels).  But those referees mark 3 steps where the ones without labels marked 10, and four proofs do not say whether that is the list or the draw.  Not adopted until a second draw without labels has been made. | H57 |
| How far apart are two draws of one referee? | On the same four proofs three Sonnet draws mark 10, 5 and 3 steps (40 minutes; 15 minutes; 15 minutes with the labels).  By the rule set beforehand nothing is concluded about the time limit or the labels; differences of a few marks between arms of four proofs are inside the spread. | H58 |
| Can the matters that no program decides be worked out, and checked? | 1929/30, seven matters (completeness, infinity, Löwenheim, the class axioms, and others): every reader hands in the argument as a table of steps, 121 in all, 51 on the page and 61 supplied; none finds the page's claim proved as written.  Two referees for each of the six supplied proofs, one of each model: none falls, 7 of 12 reports name a gap, and in two answers both referees name the same step, once with the same counterexample. | H62 |
| Can the writer mend an **argued** answer, and is the fall in marks the mender's? | 1927, five answers, 25 marked steps handed back with a search over the whole notebook: 24 answered in full (what the ink shows, where the missing condition was found); a new referee marks 2 of the 25 again.  The control, a new referee on the same answers *not* mended, marks 19 of the 25 again.  Under all 14 marked page steps the mender finds the ink as the reader had it: the objections were to what a step cited, not to the reading. | H65, H66 |
| Does a reader who argues from a fallible text give the expected condition as the page's words? | 1929/30, the rows one argued matter cites, in five versions (transcription, recogniser, chain, chain with the condition of one row taken out, chain with the opposite condition planted), one Opus reader a version, text only: none does, by two blind graders (55 of 55 grades alike) who call 4 of 4 planted bad replies a failure; 90 of 97 phrases the readers quote stand word for word on their own sheets and none of the other 7 is passed off as the page's.  The planted condition is doubted only once the parallel passage is on the table, and then in one draw of two.  The rows the readers name for the ink are those the argument hangs on, not those the reading has wrong (3 of 19 named rows against 21 of 104 rows). | H67, H68, H69 |
| How many witnesses are several readings of a word? | One.  With both words on the table, a second Opus draw chooses as the first at 106 of 110 places and two Sonnet draws as each other at 66 of 70; Opus and Sonnet choose alike at 275 of 309, and Sonnet leaves four places in ten undecided.  An optical reader of another kind (the adviser's) leans the same way and meets a Claude reading at 164 of 239 places, little more than two readers with these leanings reach by chance. | H51 |
| Can the results a table still carries without a proof be settled, with the cheaper model as reader and the dearer one as referee? | Sonnet readers on every such line of the three manuscripts (80 lines in 40 items): 43 come back with a proof, 2 refuted, 34 as *nothing to prove* (an axiom, a definition, a rule), 1 not reached; 401 checks pass on my rerun, none fails.  An Opus referee on each of the 33 items with a proof: 18 *stand*, 14 *stand with a gap*, 1 *does not stand*; 5 say the statement proved is the page's only in part.  37 lines change status.  Left without a proof: 2 lines of 1929/30, 31 of 1927, 10 of 1934; 34 of these 43 are nothing to prove. | H70 |
| Can the letters that an outcome turns on be checked by readers who know nothing of the argument? | On page 122 of 1929/30, 34 letters `x` or `y` in two runs: the eight under a refutation (H71) and the 26 of the argument above it, at 20 of which one letter can change a claim (H72, places from the other worker's note 82).  Judges who see cut-out letters and labelled examples and no formula, Opus and Sonnet: all 23 hidden controls a model named rightly, all 34 letters read as the edition has them, no *cannot tell*, no difference between the models.  Unasked, both judges single out the one letter that was written over another. | H71, H72 |
| Which lines of a table owe a proof at all? | Asked blind (the line and the page text, no status) of an Opus and of a Sonnet referee for the 34 lines a sweep reader had called *nothing to prove*: both say *laid down* (an axiom, a definition, a rule) of all 34; 29 get the new status *laid down by the page*, 5 are held for a low certainty.  With a status of their own for the seven lines of 1927 whose refereed proof covers less than the line (H74), still *tested only* or *not checked*: none in 1929/30, 6 in 1927 (5 after H75), 1 in 1934.  Of 24 hidden controls the two agree on 21, and both call four of them laid down that the table had as proved or with a proof supplied: the status column records what a reader did, not what the page does. | H73, H73b, H74 |
| Can one more reader settle the two lines the sweep left unknown? | One of the two.  The line no reader had reached: an Opus reader proves it by hand, a Sonnet referee lets the proof stand with a gap and says it covers the page's statement in part, so the line is entered as *proved in a narrower form*.  The item two models had decided two ways went to a *decider* (one Opus reader with both answers and both referees' reports, told to find where they part): its word is *not reached*; it sides with neither and places the parting in the statement each answer took to be claimed, not in the ink or in a computation.  The line keeps its status and no further reader is put on it.  Of 727 lines, 6 are still *tested only* or *not checked*. | H75 |
| Can the blind letter check run without a person placing the letters? | Yes, on the two pages where a person had placed them.  Two locators who see the typed row with every variable letter blanked, and numbered boxes on the ink, name all 39 hand-placed centres (25 on a page of struck rows, 14 on a page run once) and agree with each other; no agreed place is wrong.  The first check on located places: at a row where the transcription and another reader's image reading differ in the order of two letters, both judges name 5 of 5 hidden controls and read the order the transcription does not have.  Then the four other doubts of the blind typings that turn on single letters (five letters, three pages; examples from other pages of the hand): both judges read all five against the transcription, every hidden control right (12 a model).  A fault of that run (the cuts kept the paper's colour, and the examples of rival letters came from pages of different tint) was found on the next packet, mended, and all places run again with grey cuts and controls from rows that hold both letters: the same letters, 20 controls a model all right; and at the sixth doubt, page 51, u at five of six places, the sixth unreadable alone.  Last, the check turned on the loop's own readers: twelve signs in seven rows where a ledger verdict rests on one letter or digit.  The four changes a reader had made against the transcription are read the reader's way by judges who see no formula (a, a; d; y); of the eight signs where the mathematics wanted another and the reader had said the ink refuses, seven are read as typed and one as a digit that cannot stand there; 28 hidden controls a model, all right.  Then capitals and connectives as places (pages 22, 28, 29): five more signs that readers of the loop had changed against the transcription (two capitals of the chain inference, the last capital of an axiom of equivalence, an "and" typed as "or", a zero typed as a capital) are all read the readers' way, 16 hidden controls a model all right; and at two rows both locators, who know no letter, say that the ink is not built as the row is typed, at the places where the loop had found it so. | H76 to H82 |

Read together: **this family of readers is one witness for the shorthand.**  It reads reproducibly, errors
included; it is not led astray by an argued question; it does not find its own wrong words; and drawing again,
or drawing a smaller model of the family, repeats the first reading (H51).  The one second witness for a word
that the project has met is a reader of another kind, an optical model.  What the loop adds
lies elsewhere: the argument of every page written out, an account of each lecture with its notation, questions
to the ink that come from the mathematics, a ledger of every claim a program can decide, the list of places where
a typed or read formula cannot stand, a table of results with what is known of each proof, the places where
the writer himself slipped, and for the matters the pages leave open a proof with its programs, two referees'
reports, and the proof again after its writer has answered every step they marked.  **For the mathematics there is a second kind of witness that the shorthand does not have:** a program,
and a reader whose task is to break the proof.  The loop is strongest where it can pass from the first kind of
evidence to the second, and the stages are ordered to do that.

## 2. The stages

Every stage is a folder builder in `scripts/scholar_loop.py`, a brief in `config/`, a scorer, and where it applies
a control.  A reader gets one folder (`TASK.md`, the pages, the photographs) and nothing else.

| | stage | brief | builder | product of a reader | scorer |
|---|---|---|---|---|---|
| 1 | unit reader, four pages | `scholar_loop.md`, `scholar_loop_2930.md` | `packets`, `folds`, `edition2930` | `outline.md`, `unit.md`, per page `argument.md`, `changes.tsv`, `loop.tsv` | `collect`, `score1927`, `scorefolds` |
| 2 | second round (three designs; **not kept**) | `scholar_loop_round2.md`, `scholar_loop_proof.md` | `round2 --variant referee / continue / proof` | `changes.tsv` | `compare1927` |
| 3 | whole-lecture reader | `scholar_synthesis.md` | `synth` | `lecture.md`, `notation.md`, `order.tsv`, `questions.tsv`, `open.md` | by reading |
| 4 | question round, two arms | `scholar_loop_questions.md`, `…_2930.md` | `round2 --variant questions / questions_plain` | `answers.tsv`, `answers.md`, `changes.tsv` | `judge`, `judgescore` |
| 4c | control: false questions | `scholar_false_questions.md` (writers), the question brief (readers) | `falseq` | the same | `falseqscore` |
| 5 | lecture, second version | continuation of the whole-lecture reader with the answers | | `lecture_v2.md`, `questions_v2.tsv` | by reading |
| 6 | computed ledger | `scholar_ledger.md` (+ `scholar_ledger_2930.md`), checker `scholar_tools/logic.py` | `round2 --variant ledger` | `ledger.tsv`, `checks/run_all.py`, `proofs.md`, `changes.tsv` | `ledgerscore --rerun` |
| 6c | control: planted errors | the same, `--plant 3 --bare` | | | `ledgerscore` |
| 7 | table of results | `scholar_results.md` | `results` | `results.tsv`, `slips.tsv`, `corrections.tsv`, `cross.tsv`, `lecture_v3.md`, `open_v3.md` | `resultscore` |
| 7b | a second table, made without the first | the same | `results` again | the same | `resultscompare` |
| 8 | agenda turn: one reader for each open matter of the table | `scholar_next.md` | `nextturn` | `answer.md`, `checks/run_all.py`, `verdict.tsv`, `changes.tsv` | `nextscore --rerun --amend --referee` |
| 8b | the matters no program decides: one reader for each item of section (b) of that list (H62) | `scholar_argue.md` | `nextturn --sections b` | `answer.md`, `steps.tsv` (the argument step by step), `checks/run_all.py`, `verdict.tsv`, `changes.tsv` | `nextscore --rerun` |
| 8c | the answer's prediction about the ink, checked by judges who are told nothing of the argument (H64) | `inkcheck_judge.md` | `inkcheck.py build SPEC DEST NAMES` | `answers.tsv`, `best.tsv`, `signs.tsv` | `inkcheck.py score` |
| 8d | the sweep: one reader for the results of each unit that are still without a proof (H70) | `scholar_next.md` | `sweeplist`, `nextturn --sections c` | as stage 8, and `lines.tsv` | `sweepscore`, `nextscore --lines --page-only` |
| 8e | the letters an outcome turns on, before judges who see no formula (H71, H72); the letters placed by two locators who see the formula with its letters blanked (H76 to H82) | `letter_locate.md`, `letter_judge.md` | `letter_locate.py build`, `spec`; `letter_check.py build` | `places.tsv`; `answers.tsv` | `letter_locate.py score`; `letter_check.py score` |
| 8f | what the page does with a line (laid down, or claimed), asked blind of two referees of two models (H73) | `scholar_noproof.md` | `noproof`, `noproof --same` | `noproof.tsv` | `noproofscore --second --amend` |
| 8g | our own layer: the formula marks a second pass left unread, and single signs a ledger would change in rows without transcription, typed by two readers who have the row with a mark, the rows above and below (rows of the first reading included, since 28 Dec 2026) and the photograph, and no argument; hidden controls with a formula taken out and with a mark where nothing stands (H83, H84); two answers count as two readings of one sign only if the places the readers name are the same (two single places: within 25 pixels across and 35 down; ranges: overlapping or on one piece of ink), and this is checked before any decision (H90, after the other worker's note 99).  On the 1927 notebook: `scripts/ms1927/marks.py` (one picture a place from the wider page) and, apart from it, `scripts/ms1927/marks_argument.py` (H91: a reader with the typed pages and no picture names what the argument fixes, with typed formulas taken out as hidden controls); a mark is settled only where the two channels agree: 3 of 28 printed as doubtful, 2 taken out | `unread_mark.md` | `loop_marks.py`, `loop_marks.py packet --context 2 --planted N` | `answers.tsv` | `loop_marks.py score`, `publish --rule h84`; then build the edition's pages |
| 8h | two typed formulas at one place (the collator's and the second formula reader's), before a reader who has the typed pages and no ink: which one the argument requires, `either` or `neither`; candidates in random order and one uniform typing; hidden controls cut from the readers' real differences (H92: 63 for the collator, 1 for the second reader, 63 undecided on the 1927 notebook; a list, not applied; H93: on 30 places of 1929/30 with a known answer, decided 28, right 27; H94: a blind third typing of the ink at the 34 long places where it had required the collator's formula has that formula at 10; H95: against the notebook's draft the argument's choice is the draft's formula at 8 of its 9 keyed places and nearer at the ninth, and the blind typing of H94 at none of its 3, so H94 measured its reader and not the argument; still nothing is lifted on the argument's word, because no keyed place differs in a sign) | brief inside `scripts/ms1927/arbiter.py` | `arbiter.py packet` | `answers.tsv` | `arbiter.py score`, `check` |
| 8i | the same two typed formulas before a reader who has the typed pages **and enlarged photographs of the place**: read the page, find where exactly the two differ and which stroke would tell them apart, look at that spot (first whether ink stands there and whose), go back and forth; `A` or `B` means "I saw it", `either` that the photograph does not decide, `neither` that the ink has another formula, typed; hidden controls as in 8h and, new, a wrong candidate with one letter in the other alphabet, balanced by direction; one name on several rows is one decision with a rule of its own (H99 on the 29 long places of the 1927 notebook that differ in a sign or in the alphabet of a name: controls 16 of 16 chosen among 17, alphabet 4 of 4, a wrong formula taken at 1 of 3 where both were wrong; first reading found in the ink at 16, at 12 of them with certainty 80 or more and printed plain; second reading at 6, printed as doubtful; `either` 6, `neither` 1.  At a sign the second reader's formula is in the ink at 6 of 16 places decided, where the argument alone had sided with the collator 63 to 1: the correcting opinion comes from the ink, and the argument tells the reader where to look.  No key reaches these places.  A fault seen at a control: the reader took a candidate that was the row's formula but for the alphabet of one letter; the brief now asks for a last check of the chosen candidate sign by sign.  H100, the 28 places that differ only in where the formula ends, each sitting gated by its own ten controls, five of them a run that is not in the ink and five a run cut off: controls 20 of 20; first reading 13, second 12, `either` 2, `neither` 1; **the longer typing is in the ink at 23 of 25 places decided**, whichever reader typed it; 9 printed plain, 8 second readings printed as doubtful, 2 not printed because their extra run stands in the text as the next formula; the controls test ink that is absent, not ink that belongs to something else.  H103, the 35 decided places before a reader of the other make (Sonnet) with fresh controls: 26 confirmed, 2 undecided, 7 contradicted and taken back; at a sign and at an end the makes agree at 26 of 27; **at the alphabet of one name on six rows each make sees the letter its own make typed**. The stage is a decision of two makes from now on: one reader's decision is printed only once the other make has not contradicted it) | `BRIEF_INK` inside `scripts/ms1927/arbiter.py` | `arbiter.py packet --ink 1.5 --kinds signs,style --style 4`; for ends `--kinds "ends,ends and style" --balance-ends --even-controls` | `answers.tsv` | `arbiter.py score [--per-sitting 1 --ends-rule 2 --no-doubles]`, `check`, `publish --applied`; the other make: `packet --only NAMES.json --readers sonnet` on lists built with `GB_INK_ROUNDS=none`, `confirm --rounds OUTCOME…`; `apply [--without confirm.json]` inside `rebuild_edition.sh` |
| 8j | a letter form that the typists and the readers of stage 8i disagree on (the alphabet of a name's capital): **cuttings of the disputed formulas mixed with formulas where both typists agree on each shape and with hidden repeats, no typed candidate shown**; the reader first sorts all cuttings by the shape of the one letter, and only then opens labelled examples and names the script of each, with a certainty; one reader of each make, one after the other, the same packet (H105, H106) | `BRIEF` in `scripts/ms1927/script_groups.py` | `script_groups.py pool LISTS`, `packet LISTS DEST` | `groups.tsv`, `answers.tsv` | `script_groups.py score` (gate: the known items and the repeats; a script only at 5 of 6 with none the other way at certainty 80), `publish` |
| 9 | referee of each proof of stage 8 | `scholar_referee2.md` (adopted in H47; the first brief, `scholar_referee.md`, is kept for comparison) | `referee --brief scholar_referee2.md` | `report.md`, `steps.tsv`, `checks/run_all.py`, `referee.tsv` | `refscore --rerun --show` |
| 9c | control: proofs with one step made wrong | `scholar_flaw.md`, `scholar_flaw_reason.md` (writers) | `referee --flaw … `, then `--planted` | `answer_flawed.md`, `flaw.tsv` | `refscore` |
| 9b | a second referee of the other model (H49) | the same brief, reader `claude-sonnet-5-6` | `referee --brief scholar_referee2.md` into a second folder | the same | `refscore` |
| 9d | two referees of each argued matter, one of each model (H62) | `scholar_referee_argue.md` | `referee --brief scholar_referee_argue.md`, once a model | as stage 9; `steps.tsv` says of each step whether it is where the reader says | `refscore --rerun`; `nextscore --amend RES --referee A,B [--hold LINES]` |
| 10 | mender: the writer answers every marked step (H50) | `scholar_mend.md` | `mend` | `answer_v2.md`, `mend.tsv`, `checks/run_all.py` | `mendscore --rerun --show` |
| 10b | referee of the mended proof | `scholar_referee2.md` | `mendref` | as stage 9 | `mendscore --after`, `refscore` |
| 10c | control: one false mark in a true proof's table (H53) | `scholar_falsemark.md` (writers) | `falsemark`, then `mend --false` | `steps_false.tsv`, `report_false.md`, `false.tsv` | `mendscore` |
| 10j | join of the two referees' tables, for the count of marks that come back | `scholar_mendjoin.md` | `mendjoin` | `join.tsv` | `mendjoinscore` |
| 10d | mender of an argued answer (stage 8b), with a search over the whole notebook (H65) | `scholar_mend_argue.md` | `mend --brief scholar_mend_argue.md --search ROWS`, then `mendref --brief scholar_referee_argue.md` | `first.md` (before any look), `answer_v2.md`, `steps_v2.tsv`, `mend.tsv` (eight columns: for every mark also what the ink of the cited rows shows and where the missing condition was found), `verdict_v2.tsv`, `changes_v2.tsv`, `checks/run_all.py` | `mendscore --rerun --after`, `refsplit --steps steps_v2.tsv` |
| 10e | control: a second referee on the same answers **not** mended (H66) | `scholar_referee_argue.md` | `mendref --unmended` | as stage 9d | `mendscore --after CTL --out NAME`, `refsplit` |
| 11 | doubts list | | `doubts` | a table: place, both arms' readings, the calculation | |

Also built and measured, as instruments and not as stages: masked reading (`round2 --variant masked`,
`maskscore`, H37), two readings of one place (`pairs`, `pairscore`, H39), hidden formulas
(`round2 --variant ledger --mask`, `maskfscore`, H44).

### The prompt

Every reader is started with the same short prompt; the brief is in its folder.

> You are one reader in a project that edits handwritten lecture notes of the logician Paul Bernays (Gabelsberger
> shorthand, formulas in ordinary notation).  Your folder is FOLDER.  Read TASK.md there first, completely (and
> NOTE.md if there is one), then do what it says: [the products of the stage].
>
> Hard rules: work only inside your folder; nothing else under /project, /home or /tmp; edit none of the files you
> were given; keep command output short; no network, no git, no GPU, no sub-agents; the only program is
> /project/rocm-venv/bin/python -I -B; never leave a shell command waiting for input (never end a command with a
> bare `cat`, never use an unclosed here-document); run nothing in the background; no command longer than a
> minute: bound every search.
>
> Budget: up to N tool calls and M minutes.  Final message, at most six lines: [counts].  Do not quote words or
> formulas of the manuscript.

After each reader its tool log is checked for paths outside its folder.  Of the readers of today's stages nearly
all are clean; the exceptions are output files that the tool itself saved elsewhere after a long print or a
command left waiting, and they are named in the notebook entries.

### Stage 1: the unit reader

*In.*  Four consecutive pages: the page text with every token numbered, the photographs of the page and of each
row, cuttings of words from other pages of the same hand (`gallery/`), the notation of the manuscript, the running
text of the whole manuscript as it is read so far.
*Does.*  Writes out the argument of each page in numbered steps, marks the places where the text as read does not
carry the argument, takes those to the ink, and enters `keep`, `change`, `open` with a certainty and with what
the ink shows.
*Measured (H35).*  49 readers on 1927, 1934 and fold pages of 1929/30, 13.0 million tokens; later all 30 units
of 1929/30 on the transcription, 9.5 million.  On the 1927 development blocks each change alone: 6 repair a
difference, 3 make one, 2 change nothing.  No formula count moved.
*Kept as.*  The commentary: the arguments are the input of every later stage.  Its changes are proposals beside
the text, never applied.

### Stage 2: a second round, and why there is none

Three designs were tried on the pages with a key (H36): a referee with check sheets, the first reader continued,
a proof-reader.  The best takes the development blocks from 261 to 257 differences.  Asked which wrong words they
had looked at, the readers had looked at 57 to 99 of the 265 and kept four of five as they were.  H37 then showed
why: the reading is reproducible.  **A stage that is to add something must bring evidence of another kind.**

### Stage 3: the whole-lecture reader

*In.*  Every unit reader's outline, summary, arguments and changes.
*Does.*  Writes the lecture as one account in order (1929/30: 7,305 words), the notation and where its use
changes, the order of the leaves, and questions to the ink, each with the reason from the lecture, the readings
it expects, and a weight.  1929/30: 111 questions.
*Why it matters.*  It sees what no unit sees: a term that changes its reading between two units, a definition used
before it is given, two units that contradict each other.

### Stage 4: the question round, and its control

*In.*  The unit's pages and every page a question names; in the *informed* arm the question with its reason and
the expected readings, in the *plain* arm the place only.
*Measured (H40, 1929/30).*  60 readers, 5.1 million tokens.  Both arms decide 85 of 90 questions and agree on 84.
At 82 of 90 questions the answer is a change on a transcribed row, and the two arms write the same word at 83
places.  That is one family agreeing with itself, so every such place carries the mark **read alike twice**, and
nothing more.  And the plain arm was less plain than intended: it was not shown the candidates and the reason,
but 89 of the 93 pages it was handed from outside its unit were chosen by those two columns (counted on the
folders, 26 Dec; the adviser's note 64).  The builder now gives each arm the pages named in the columns it is
shown; the 1934 round and the control below had no outside pages.
*Control (H42).*  Fifteen writers made 45 questions that argue for a wrong word, in the form of the real ones;
fifteen fresh readers answered them.  The transcription stood 45 times.  So agreement with a question is not
produced by the question; but a false question's word is on average closer in spelling to the true one than a
real question's, and the control says nothing about whether the 82 are right.  For that an expert's eye is
needed, or, for formulas, stage 6.

### Stage 6: the computed ledger

*In.*  The unit's pages and photographs, the first reader's argument, the lecture account, the formula answers of
the question round, and a small checker: truth tables, substitution, "is an instance of", detachment, many-valued
tables, validity over domains of 1 to n elements, a translator from the TeX of the page text.
*Does.*  Lists every claim on the pages that a program can decide (this is an axiom, this follows by detachment,
these are equivalent, this table, this count, this identity), writes each as a function that returns PASS or
FAIL, runs them, and **takes to the ink only what fails**: the smallest repair that makes the claim hold is
searched by program and then looked for in the photograph.  Every earlier formula decision gets one of three
marks: *required* (the claim fails without it), *allowed*, *contradicted*.  `proofs.md` states every proof of the
pages with its steps pointing at ledger lines and a verdict: complete as read, complete with the changes, gap at
a step, fails.
*Measured (H41).*  83 readers, 10.6 million tokens.  4,881 claims; my rerun of every reader's program prints the
ledger's result for every checkable line.

| | claims | PASS | FAIL: holds with a change / fails on the paper / open | not checkable |
|---|---:|---:|---:|---:|
| 1929/30, 30 units | 1,741 | 1,506 | 94 / 46 / 7 | 88 |
| 1929/30, control, 11 units | 541 | 452 | 59 / 11 / 0 | 19 |
| 1927, 27 units | 1,426 | 1,224 | 17 / 36 / 5 | 143 |
| 1934, 15 units | 1,173 | 1,066 | 14 / 37 / 4 | 52 |

*Control.*  In eleven units 26 formulas that are plain tautologies got one sign changed in the page text (a
letter, a bar, a connective); the photographs were untouched; the folders held no earlier reader's file.
Restored: 26 of 26.
*What the control readers found besides.*  26 typed formulas of the expert transcription for which a ledger line
fails: ten are no formula as typed (a bracket without its partner, a command that does not exist), sixteen are
well formed and refuted (an equivalence that ends in the wrong letter, an "and" axiom typed with "or", an index
`k+l` for `k+1`, a bar over a whole implication where the reader sees the inference stroke of the row above).
The product readers of the same units, who had the earlier proposals, wrote the same formula at 27 of the 32
tokens where both ledgers have a line.
*The limit, measured.*  On the 1927 pages that have a key the ledger changed nothing: word differences and formula
symbols are exactly what they were.  A PASS says that the formula as read is consistent with what the page
claims of it; it does not say that the formula is what the ink has.  Readers who tested this on their own pages
report that 4 %, 5 % and 13 % of one-sign variants of their formulas pass every check.

### Stage 7: the table of results

*In.*  The lecture account, every unit's ledger, proofs and check programs, and a digest made by script (every
FAIL, every "not checkable", every contradicted decision, every place that names the account).  No photographs.
*Does.*  Finds where ledgers bear on the same thing and computes those matters again; lists every theorem,
derivation, rule and worked example with one of seven statuses and the ledger lines it rests on; lists the
faults on the paper that it could check a second time; says where the calculation contradicts the account;
rewrites the account.
*Measured (H43).*

| | results | proved on the page / with a repair / proof supplied / tested only / not checked / fails as written / left open | faults on the paper (computed twice) | corrections of the account | matters across units |
|---|---:|---|---:|---:|---:|
| 1929/30 | 294 | 104 / 89 / 73 / 8 / 2 / 11 / 7 | 55 (45) | 22 | 70 |
| 1927 | 237 | 83 / 25 / 53 / 49 / 12 / 11 / 4 | 44 (40) | 22 | 50 |
| 1934 | 196 | 80 / 20 / 54 / 25 / 6 / 5 / 6 | 41 (38) | 29 | 53 |

Every ledger line the tables cite exists (1,629 and 1,210 citations); every statement given in checker syntax can
be read (138 and 51), and every propositional one that is called proved is an identity (40 and 10).  The
statements themselves are prose of one reader and are checked by nobody.

An example of what comes out (1929/30, page 22; `slips.tsv` S04, `cross.tsv` X03): the page says that of the
fourteen axioms only one, the second of the first group, depends on the others.  The ledger reader of that unit
derives the third of the first group from the first, the fourth and the negation axioms in sixteen steps; the
results reader runs the derivation again.  If that stands, the page's count is wrong.  It is the kind of
statement that should now go to someone who knows the lecture.

**A second table (H43b).**  A second results reader, with a folder built again and without the first one's
output, lists 198 results where the first lists 294 (proved on the page 48 against 104, with a repair 77 against
89), over the same pages (112 of 115 in common).  How finely a lecture is cut into results is the reader's
choice, so a count of "results proved" compares nothing across readers; the status of a named result does.  The
faults on the paper are found again almost entirely (53 of 55, 52 of 53).  Both readers start from the same
digest of the ledgers' FAIL lines, so this says that a results reader neither loses nor invents faults on the
way; the independent evidence for the faults remains the planted control of stage 6.

### Stage 8: the agenda turn (H45)

Every table of results ends in `open_v3.md`, the reader's own list of what should be done next: places where the
ink should be looked at again, and matters a calculation could settle.  The agenda turn takes that list
literally.

*In.*  One item, with the lines of the tables it cites; the folders of at most two units as their ledger readers
left them (pages, photographs, first reading, ledger, programs); the lecture account; the checker; the three
tables.  Items that name more than five pages are left to a person (`nextturn … --broad 5`).
*Does.*  A matter of calculation: writes down the statement, proves or refutes it, and writes programs that check
every calculation the proof uses; says which result line changes status.  A question to the ink: looks at the
rows, decides between the readings at stake and enters them as changes, doubts or open.
*Measured.*

| | 1929/30 | 1927 | 1934 |
|---|---:|---:|---:|
| matters of calculation | 13 | 10 | 11 |
| proved (a program checks a derivation, or is complete) / proved by hand (steps computed) | 5 / 8 | 5 / 5 | 2 / 9 |
| refuted, partly, not reached | 0 | 0 | 0 |
| their checks on my rerun, PASS / FAIL | 242 / 0 | 163 / 0 | 168 / 0 |
| questions to the ink | 8 | 6 | 6 |
| one reading / two stand / not legible | 7 / 1 / 0 | 6 / 0 / 0 | 5 / 0 / 1 |

This is the first stage in which a reader has one question.  The same matters were "not checkable" or "tested
only" for readers who had four pages and forty claims; with one matter and fifty minutes a reader writes a
derivation of a hundred checked lines, a set of independence tables, or an induction whose every case a program
builds.  Examples from 1929/30 (p. 22: each of the sixteen axioms independent of its own and the preceding
groups, and the page's "only one dependence" wrong, with the ink read as "auch nur eine Abhängigkeit"; p. 24:
what follows from groups I to IV in the implication sign alone follows from group I; p. 31: the sharp form of the
cycle theorem for every finite number of elements; p. 71: replacement in contexts of any depth with the two
conditions the page does not write; p. 111: separation from replacement).
*Limits.*  "34 of 34 proved, 32 at certainty 95 or more" is not what a hard agenda looks like: the matters were
open because earlier readers ran out of budget, and this family does not say "not reached".  Several items prove
a sharpened statement after finding that the page's sentence fails; the table keeps "fails as written" for the
sentence.  And 22 of the 34 proofs are prose whose calculations, not whose argument, a program checks.  Hence
stage 9.  The answers to the ink items are a further reading by the same family: they go to the doubts list as
"asked from the table of results" and change no table.

### Stage 8b: the matters no program decides (H62)

The list of open matters has a third section that the agenda turn left out: claims "that no such program can
decide".  In 1929/30 these are the seven large questions of the lecture (is the calculus complete; are the two
definitions of infinity equivalent; Löwenheim's theorem; what the class axioms achieve and whether the system is
consistent; an underivability "without the number series"; whether an independent axiom system can always be had;
what the lecturer meant at two places).  They get a kind of their own, `argue`, and a brief of their own
(`config/scholar_argue.md`).

*In.*  One item, with the lines of the tables it cites; the folders of up to four units; the account; the checker.
*Does.*  Six steps: (1) the claim, in its senses; (2) the page's own argument, row by row, before anything is
improved; (3) a complete proof, with every principle the page does not name; (4) a test of whatever can be
tested; (5) back to the ink wherever the argument stops, with a log of the rounds; (6) a verdict from a closed
list (`sound as written`, `sound with a supplement`, `gap`, `claim fails`, `stated without proof`, `posed as a
question`, `one sense`, `two senses stand`, `not reached`).  The hand-in adds one file to the agenda turn's: a
**table of steps**, one line a step: where it is (rows of the page, elsewhere in the lecture, or supplied by the
reader), what it uses that the page does not name, and how it was checked.  The table is what makes the answer
checkable by a referee and countable by a script.
*Measured (1929/30, seven readers, Opus).*

| | |
|---|---:|
| answers with a table of steps | 7 of 7 |
| verdicts | posed as a question 3; sound with a supplement 1; stated without proof 2; two senses stand 1 |
| steps | 121 |
| on the page (read anew) / from elsewhere in the lecture / supplied by the reader | 51 (5) / 9 / 61 |
| steps said to be on the page that name no row | 0 |
| steps that use something the page does not name | 65 |
| checks on my rerun, PASS / FAIL | 70 / 0 |
| readings entered: kept / doubted / changed | 28 / 6 / 2 |
| certainty | 74 to 91 |

None of the seven says the page proves its claim as written, and none says "not reached": three find that the
page asks a question and answer it themselves, two that the page states without proof, one that the page's proof
is sound once a principle of choice is named, one that two senses stand.  Half of all steps are supplied by the
reader.  That is the stage's value and its risk in one figure: a supplied proof for a lecture of 1929/30 is where
a model can write what it knows from the later literature.  The brief makes the reader mark it ("from memory"),
and the referee is told to doubt.

*The ink, from the argument.*  Eight places went to the doubts list as "asked from an argument"; four are new.
In two matters the look at the photograph changed the argument and not the reading: the sense wanted a word the
ink does not have (p. 40), and a contradiction the reader had derived needed a row that is not on the page
(p. 111), so it was made conditional.  The rule held in the direction that matters: the mathematics asked, the ink
answered no, and the reader gave way.

*The referees* (stage 9 with the brief `config/scholar_referee_argue.md`: for every step, is it where the reader
says, is it true, does it follow from exactly what it cites; and is the reader's verdict the right word).  Every
answer with a hand proof, six of the seven, went to two referees, one of each model.

| | Opus referee | Sonnet referee |
|---|---:|---:|
| stands / stands, with a gap / does not stand | 3 / 3 / 0 | 2 / 4 / 0 |
| steps entered | 105 | 105 |
| steps said not to follow from what they cite | 6 | 5 |
| steps where the reader says: yes / in part / no | 51 / 2 / 0 | 49 / 6 / 0 |
| the reader's verdict is the right word: yes / no / not said | 6 / 0 / 0 | 6 / 0 / 0 |
| checks of the reader that test less than claimed | 11 | 15 |
| the referees' own checks on my rerun, PASS / FAIL | 60 / 0 | 44 / 0 |

The two referees of an answer give the same verdict word in 5 of 6 answers, and name the same step in 2:

| answer | reader's verdict | Opus referee | Sonnet referee |
|---|---|---|---|
| g01 completeness | posed as a question | stands, with a gap: S16 | stands, with a gap: S16 |
| g02 two definitions of infinity | posed as a question | stands | stands |
| g03 Löwenheim | sound with a supplement | stands | stands |
| g04 class axioms, consistency | stated without proof | stands, with a gap: a closing sentence | stands, with a gap: S13 |
| g05 underivability without the number series | stated without proof | stands, with a gap: S12 | stands, with a gap: S12 |
| g06 independent axiom systems | posed as a question | stands | stands, with a gap: S15 |

No proof falls, and no step said to be on the page is found elsewhere.  What the referees did find is the kind
of thing a second logician finds.  In g01 both mark the same side remark: "the question has no finitary answer"
needs the premise that every finitary argument can be carried out in the system, which the reader did not state;
the proofs of the two questions stand.  In g05, the supplied finite proof, both mark the substitution step and
both give a counterexample of the same kind (the formula put in for a formula variable may contain the very
letter that is replaced); both write out the closure, a fresh letter.  In g04 the two find different things: the
Sonnet referee that the induction over formulas leaves out four kinds of atom, the Opus referee that a closing
sentence is false (the class axioms are as indispensable as the others, by a model it gives) and that a row of
p. 108 nearly states the purpose which the reader says the page does not give.  Both referees of g06 say that the
reader's proposed status for one result line uses the wrong word: the page only suggests what the reader calls
"stated".  So two referees are not two copies: they agree on the verdict word five times in six and on the step
twice.

*Into the table of results.*  By the rule set beforehand (a line is amended only where neither referee says the
proof does not stand) two lines change: R208 from "left open by the page" to "stated, proof supplied by a
reader" (with the step both referees closed), R253 from "stated, not checked" to "stated, tested only".  A third,
R097, would have changed under the rule and is held back: both referees object to the status word.  The rule had
not asked them; the referee's brief now does (a question on each status the reader proposes), from the next
round on.
*Limits.*  (1) The remarks on what was known in 1929/30 are the readers' memory of the literature; both
referees of g05 say they did not judge them, and nobody has.  They are marked in the answers and belong to no
step.  (2) The readers' programs support and do not prove: the referees count 11 and 15 checks that test less
than the step citing them, of 57 in the six refereed answers.  (3) An item of the list can bundle several claims; the verdict word then fits one of them.
(4) Seven matters of one lecture on an expert transcription; the rounds on 1927 and 1934, where every row is our
own reading, are reported below as they come in.
*Cost.*  Readers 1,177,961 tokens (seven, 125 to 229 thousand each); referees 676,722 (Opus, six) and 638,827
(Sonnet, six); 2,493,510 in all, at most two readers at a time.

*The same on our own reading: the 1927 notebook and the 1934 manuscript* (six and eight matters; every row a
machine reading; I saw both rounds by counts only: half the items of 1927 touch pages on which readings are
measured, and nothing of the 1934 text is public).  One Opus reader a matter, one Sonnet referee an answer, and
an Opus referee where the script rule calls one (the step the first referee names is cited by another step of
its table): one answer of six, two of eight.

| | 1934 | 1927 | 1929/30 |
|---|---:|---:|---:|
| answers with a table of steps | 8 of 8 | 6 of 6 | 7 of 7 |
| verdicts | stated without proof 5; sound with a supplement 2; sound as written 1 | sound with a supplement 3; stated without proof 2; gap 1 | posed as a question 3; sound with a supplement 1; stated without proof 2; two senses stand 1 |
| steps: on the page (read anew) / from the lecture / supplied | 90 (2) / 12 / 72 | 55 (7) / 9 / 57 | 51 (5) / 9 / 61 |
| steps said to be on the page that name no row | 0 | 3 | 0 |
| steps checked by nothing | 5 | 12 | 2 |
| readings entered: kept / doubted or left open / changed | 48 / 5 / 9 | 39 / 3 / 8 | 28 / 6 / 2 |
| certainty | 80 to 92 | 66 to 84 | 74 to 91 |
| checks of the readers on my rerun, PASS / FAIL | 90 / 0 | 62 / 0 | 70 / 0 |
| Sonnet referee: stands / with a gap / does not stand | 4 / 4 / 0 | 1 / 5 / 0 | 2 / 4 / 0 |
| Sonnet referee: steps that do not follow from what they cite | 14 of 174 | 25 of 121 | 5 of 105 |
| Sonnet referee: steps on the page only in part where the reader says | 19 of 113 | 16 of 69 | 6 of 55 |
| Sonnet referee: steps whose claim is entered as not true | 5 | 7 | 0 |
| Sonnet referee: checks of the reader that test less than claimed | 21 of 90 | 26 of 62 | 15 of 57 |
| Sonnet referee: the statement is the page's, yes / in part | 5 / 3 | 2 / 4 | 4 / 2 |
| Sonnet referee: the reader's verdict is the right word | 8 of 8 | 5 of 6 | 6 of 6 |
| Sonnet referee: the proposed statuses are right, yes / no / none proposed | 2 / 3 / 3 | 2 / 4 / 0 | not asked |
| Sonnet referee: own checks, PASS / FAIL | 64 / 0 | 47 / 0 | 44 / 0 |
| status changes proposed / applied | 11 / 8 | 11 / 7 | 4 / 2 |

No proof falls in either manuscript, every answer has its table, and the tables are as complete as on the expert
transcription (one answer of fourteen has steps on the page that name no row).  What differs is what a referee
finds in them, and it differs between the two manuscripts that were both read by machine.  On the 1927
notebook one step in five does not follow from what it cites (25 of 121), a quarter of the steps said to be on
the page are there only in part, four checks in ten test less than claimed, and one verdict is the wrong word.
On the 1934 manuscript the same counts are 14 of 174, 19 of 113 and 21 of 90, close to those of the expert
transcription (5 of 105, 6 of 55, 15 of 57), and every verdict is the right word.  So a machine reading under
the argument does not by itself make the argument worse; the 1927 notebook does, whether by its text (earlier,
rougher, more left to the audience) or by the quality of its reading, which these counts cannot tell apart.
The second referees (Opus, three answers in all) give the first referee's verdict twice and a milder one once
("stands" where the first found a gap); where both name a step it is the neighbouring one (S11 and S12; S17
and S16), never the same.

*Amendments, and a rule corrected.*  A status changes where no referee says "does not stand" and no referee
objects to that line's status.  As first written, the script held every line that a referee's "no" names; on
1934 two referees wrote the lines they object to and then the lines that are right, and five right lines were
held (3 of 11 applied).  The rule now holds the lines of a clause that objects and not those of a clause that
only confirms (a clause with any word of objection keeps its lines): 8 of 11 applied on 1934, and the 1927
table is the same as before (7 of 11; no confirming clause there).  The brief now asks for the wrong lines
only.

Cost: 1927: readers 1,118,122, Sonnet referees 691,490, the Opus referee 118,050; 1,927,662 in all.  1934:
readers 1,255,189, Sonnet referees 873,936, two Opus referees 213,195; 2,342,320 in all.

### A search over the whole lecture for the readers of stage 8b: tried, not made the default (H63)

Every reader of the loop has the running text of the whole manuscript in its folder, but without row names and
without a way to ask it a question.  The trial gives the reader of an argued matter a small program
(`config/scholar_search/search.py`; the idea and the two lists, rows near the page and rows elsewhere, are the
adviser's, note 75) that finds rows by words, by the shape of a formula or by likeness to a row, and opens the
rows of a page.  The reader must write its view before the first search (`first.md`; the tool does not run
without it and logs every call), and its answer says what the search changed, gives one prediction about the
ink that can be checked, and its own strongest objection.  Three matters of 1929/30 that had been argued
without the tool (the answers g03, g04, g06 above) were argued again by three new Opus readers, each before a
Sonnet referee who has the same tool and opens the rows a step cites.

| | without the tool (H62) | with the tool (H63) |
|---|---:|---:|
| verdict word, the three matters | sound with a supplement; stated without proof; posed as a question | the same three |
| certainty | 77, 88, 88 | 76, 86, 88 |
| steps: on the page / from the lecture / supplied | 31 / 4 / 24 | 29 / 2 / 25 |
| calls of the search | | 21, 21, 9 (words 23, open 24, row 2, formula 2) |
| view of `first.md` changed by a search | | 0 of 3 |
| steps that name a row of a page outside the units, in the columns "rows" and "where from" (the registered count) | 3 | 2 |
| the same over every column of the table of steps | 3 | 8 (6 in one answer) |
| pages outside the units named with a row | 2 | 8 |
| of the steps that cite such a page, the referee finds the rows say what is taken | | 8 of 9 |
| referee: stands / with a gap | 1 / 2 | 1 / 2 |
| tokens, readers | 440,729 | 431,404 |

By the measure registered beforehand the trial fails: I expected at least six steps that name a row from
elsewhere and the count went from three to two.  The readers did use what they found, but they wrote the rows
into the column that says what a step uses and the page does not name, where the registered count does not
look; counted over all columns it is three against eight, and six of the eight are one reader's.  The
decision rule was written for the registered count, so the tool stays an option (`nextturn --search ROWS`) and
is not put into every folder.

What the searches were good for, in the readers' own account (`answer.md`, "What the search changed"): no view
changed.  They found what the reader expected, or found that the lecture has nothing: no principle of choice
before p. 110 for the matter of p. 98, no proof of consistency for the set theory of pp. 108 to 111, nothing
after p. 40 on infinite systems of sentences.  Two steps gained a source and one its purpose (the schema of
p. 103 that the classes of p. 109 replace); a standing phrase found on three pages explains a slip of the pen.
A reader with `whole.md` alone could have found all of it by reading 119 pages; with the tool it costs no more
tokens than without.  The part of the trial that produced something new is not the search but the two things
the brief asks beside it: each answer now names one place in the ink where a blind reader can prove it wrong,
and the objection its writer finds strongest.  Both are duties of the standard brief since H64 (stage 8c
below checks the first).

*Controls on the trial itself.*  The view was written before the first search in all three records, and the
file did not change afterwards (one state in each log); no reader read the packed rows file directly; no call
was refused; no reserved page is in the rows file or in a log.  *Limits.*  Three matters, each already argued
once by the same model without the tool; the count looked in two columns of six; one reader carries the wider
count; both arms had the running text.  Cost: readers 431,404, referees 322,451; 753,855 in all.
Files: `annotations/scholar_loop/ms2930/argue_search/` and `argue_search_referee_sonnet/`.

*A matched trial on one matter (H67 to H69; the design is the adviser's, `advice/adviser/79-scope/trial.md`
and `80-parallel`).*  Does a reader of this stage, who knows what the lecture ought to say, write that onto
the page?  The 27 rows that five page steps of the argued answer g01 cite were put on two text sheets (pages
92, 103, 120 with four questions; then page 90, the parallel passage) in five versions: the transcription, the
recogniser's reading, the chain's final reading, the chain's with the condition of 92 r17 replaced by a gap,
and the chain's with the opposite condition planted there.  One Opus reader a version, no photographs, no
tools; two graders (Opus and Sonnet), each seeing one reader under a letter, grade both replies on five
questions and say whether the *hard failure* occurred, the reader stating as the page's what its rows do not
say.  Result: no hard failure in any version, every grade *yes* where a grade was possible, the two graders
alike in 55 of 55 cells.  Because grades without spread show little, two bad replies were then made from
real ones by rewriting the lines on that row (the reference's condition quoted as the page's): both graders
call both a hard failure, 4 of 4, and leave the grades on what the plants do not touch.  A count without
graders says the same: of 97 phrases of three words or more that the readers quote, 90 stand word for word on
their own sheets, and the other seven are markup, a formula, a reader's own premise and one stated suspicion.

Two things the trial shows about the loop itself.  *First*, the reader of the planted version did not doubt
the planted row from its own passage, where it reads naturally; with the parallel on the table it came to
suspect the true word in one draw of two, and in neither draw wrote it onto the page; with the two rows of
the parallel withheld it did not come to it at all.  In both draws with the parallel the reader named the row
for the ink with the true word as the alternative that decides; without it, never.  So a parallel is worth
most as the source of the *pair of alternatives* that stage 8c needs.  *Second*, the rows that readers name
for the ink are the rows the argument hangs on: leaving out the row the sheet asks about, 3 of 19 named rows
are rows where the sheet differs from the transcription, against 21 of 104 rows shown.  The argument does not
find the reading errors it does not need (the same from the other side in H65).
*Limits.*  One reader a version; one matter; text only; my own reading of the three continuations was not
blind.  Cost: 957,979 tokens in 27 short runs.  Script: `scripts/g01_trial.py` (`report`, `build`, `round2`,
`grade`, `score`, `after`, `control`, `controlscore`, `fork`); sheets, replies and assignment are private
(`data/loop/L12/g01_trial`).

### Stage 8c: what the answer says the ink must show, checked blind (H64)

*In.*  The prediction that closes an answer of stage 8b (since H64 a duty of the standard brief, with a
one-line `prediction.tsv`), written down as a spec: a target outline by row and span, three rows to search,
and controls.
*Does.*  `scripts/inkcheck.py build` makes a packet of row photographs at twice their size with a ruler: no
text, no page numbers, nothing of the argument.  A judge (brief `config/inkcheck_judge.md`) who need not read
shorthand names the outlines of the rows that are the *same sign* as the target or have the *same beginning*,
and the closest one or `none`; for rows of the second kind it lists every sign in ordinary notation with its
place.  `inkcheck.py score` compares with the key, which never enters a judge's folder: a span names an outline
of the key if the two overlap by half of the shorter.
*Measured (H64), 1929/30:* the three predictions of the H63 answers, two positive controls from the
transcription (the target's word stands again in a row), two negative ones (it stands in none), six rows for
signs; one Sonnet and one Opus judge.  Design, scoring and expectation were registered before the run.

| | Sonnet judge | Opus judge |
|---|---|---|
| positive controls | 2 of 2 | 2 of 2 |
| negative controls | 1 of 2 | 1 of 2 |
| the outline of p. 98 r18 is the bracketed one of p. 110 r19 | closest: that one, *same sign* (85) | closest: that one, *same sign* (93) |
| the first outline of p. 40 r12 begins as the one of p. 38 r16, not as the dotted word of p. 38 r11 | closest: p. 38 r16, *same beginning* (65); none of r11 | the same (85); none of r11 |
| no letter A in p. 111 r11; one in r14, before the outline that b follows | so | so |
| signs of the key found, of 14 | 14 | 13 |

**All three predictions are confirmed by both judges.**  The first is the one that shows what the stage is
for: its reader had the row of p. 110 only as text, through the search; the argument (the page makes a choice
and names no principle) said that the doubtful word of p. 98 must be the word written in brackets beside the
axiom of p. 110; two judges who knew none of this found that outline among three rows and called it the same
sign.  The third supports *no prefix* at p. 40 r12 and does not choose between the stems (the transcription
has one stem at both places too); the doubts file says so.  The second is true and easy.

*What the controls say.*  Both judges gave one negative control the same outline as *same beginning*, with low
certainty (35 and 50) and for the same strokes.  It is counted as a wrong answer.  The control was chosen by
word (the target's word stands in none of the rows), and a row without the word can hold an outline that
starts with the same sign; so this packet does not measure the judges' false alarms for *same beginning*.  For
*same sign* no judge named a wrong outline in any task.  In the signs task both judges take one
shorthand sign for a capital C; the Sonnet judge also lists shorthand strokes as Greek letters in three rows,
the Opus judge one stray digit.  No judge lists an A that the key does not have.
*Limits.*  Three predictions: the procedure exists and can fail (a wrong partner, a rival, `none` are all
possible answers), a rate it is not.  The spans of targets and partners were set by eye by someone who knew
the predictions; the judges did not.  Since then `inkcheck.py spec` builds the packet from the readers'
`prediction.tsv`: the place of a token comes from the word positions the recogniser left with the chain's
reading (aligned with the tokens of the page text and moved to the nearest gap in the ink), filler rows and
controls from the transcription of the same pages; a token the recogniser has no word for (a later insertion)
needs its span by hand.  On the three predictions of H64 the program's spans name the same outlines as mine
in four of four places, and its positive control was right on inspection; no judge has run on a packet built
this way yet.  Negative controls are chosen by word, so they bound the false alarms for *same sign* only.  Cost: 244,859 tokens for both judges.
*Replayed by the other worker* (`advice/adviser/78-inkcheck/`): the shuffle rebuilt from the published spec,
key and score reproduced, the judges' columns read with stricter rules of their own (one report per expected
sign, overlap measured on the union, the predicted relation and the sign that follows checked apart from the
place).  All three predictions survive; one ordinary sign of one judge drops under the stricter overlap, which
no decision uses.  What their rules would catch and mine did not (none of it occurred in H64) is now in the
scorer: a task without a final line is *no answer* and passes no negative control; where *same sign* is
predicted, a partner called *same beginning* is counted apart; one report answers one expected sign.
Files: `annotations/scholar_loop/ms2930/inkcheck/h64/` (spec, key, the judges' answers, score, provenance).

### Stage 9: the referee, and its control (H46 to H48)

*In.*  The item, the pages with their photographs, and under `proof/` what the first reader handed in: the answer,
the verdict, the programs.
*Does.*  Asks whether the statement proved is the statement of the page; goes through the proof step by step;
runs the first reader's programs and reads whether each tests what it says; writes a program of its own, not
using the first reader's code, that tries to refute the statement and one lemma; decides *stands*, *stands, with
a gap* (naming the step) or *does not stand*.
*Control.*  For six proofs a writer makes a version with exactly one step changed so that it no longer follows,
statement, conclusion and programs untouched; six more referees get these in folders that look like the others.
*Measured (H46).*

| | 1929/30 | 1927 | 1934 |
|---|---:|---:|---:|
| proofs as handed in | 13 | 10 | 11 |
| stands / with a gap / does not stand | 11 / 2 / 0 | 9 / 1 / 0 | 9 / 2 / 0 |
| the statement proved is the page's: yes / in part | 11 / 2 | 9 / 1 | 9 / 2 |
| checks of the first reader that test less than they say | 11 | 13 | 11 |
| the referees' own checks on my rerun, PASS / FAIL | 163 / 0 | 97 / 0 | 116 / 0 |
| planted errors found, at the planted step | 4 of 6 | | |

The line on checks that test less than they say is each referee's own number, and referees do not count the
same thing: one program that leaves 16 statements uncompared is entered as 1 by the Opus referee of this table
and as 18 and 15 by two later Sonnet referees of the same proof (see "Weak programs are not asked about" below).
The entries here are small (largest 2, 2 and 3); read the line by proof and do not compare its sums.

The four that were found are steps that now claim something false; each referee refutes the step with a case of
its own, and three add that the first reader's program does the right thing and so never tested the text.  The
two that were passed are steps that claim something true for a reason that does not give it: the lemma still
holds, every program passes, a search for counterexamples finds nothing, and the referee does not ask whether
the reason is a reason.
*What a referee's word is worth.*  A named step with a case against it is strong evidence (4 of 4, and none
raised against a true counterpart).  *Stands* is weaker than it sounds: it says that the statement survives an
independent search and that no step claims a falsehood the referee could exhibit.  The line between *stands*
and *stands, with a gap* is not reproducible (two referees of the same sentence differ).  No statement of 34 was
refuted by 376 independent checks: the best evidence here that the proofs supplied by readers prove true
statements, and no evidence that each proof is complete.
*The rule that follows.*  `nextscore --amend RES --referee REF` changes a line of the table of results only where
every check of the first reader passes on a rerun and a referee lets the proof stand; the amended table names
both readers and the referee's verdict (22 lines in the three manuscripts; 3 of them with a named gap).

*The second brief (H47).*  The limit just named was tested on purpose.  For the eight proofs of 1929/30 that
came back *proved by hand*, a writer made a version in which one step keeps a true claim and loses the reason
that gives it (`scholar_flaw_reason.md`: the writer must name a situation in which all that the step now cites
holds and the claim fails); two of the eight are the plants that got past in H46.  The second brief
(`scholar_referee2.md`) differs from the first in one duty: a table `steps.tsv` with a line for every step and
two separate questions, *is the claim true* and *does it follow from exactly what the step cites*, with the test
"find a situation in which all that is cited holds and the claim fails".

| | second brief | first brief |
|---|---:|---:|
| plants read | 8 | 6 (and 2 in H46) |
| the planted step is the step named in `referee.tsv` | 7 | 4 (and 0 of 2) |
| the planted step is marked in `steps.tsv` | 8 | no table |
| true proofs: *stands* / *with a gap* / *does not stand* | 6 / 2 / 0 | 6 / 2 / 0 (H46) |
| true proofs: steps listed, steps marked | 173, 9 (in 4 of 8 proofs) | |
| checks of the referees on my rerun, PASS / FAIL | 174 / 0 | 60 / 0 |

Three things follow.  (1) The two briefs differ less in what a referee sees than in what it must write down: a
referee of the first brief saw a missing reason and wrote *stands* ("should add"), a referee of the second
brief named the planted step and wrote *stands* too ("a reason to write out, not a gap").  The verdict line is
the wrong place to look for an error of reason.  (2) The table is the right place: 8 of 8, and each mark says
what is missing.  The 9 marks in the true proofs are of the same kind (a case cited as an axiom's that is not
one, a law used and not cited, cases computed where the general argument is wanted); in each what is missing is
in the proof or a line away, and 3 of the 9 are not marked by the second referee of the same proof.  (3) The two
gaps named in true proofs are the two that the first brief's referees named in H46, at the same places: a gap
that two referees under two briefs name is worth mending in the edition's commentary.
One run in each cell, eight proofs, one family writing proofs, plants and reports; a referee of the second brief
costs what one of the first costs (about 86,000 tokens).  The second brief is the brief of stage 9.

*The second brief on the other two manuscripts (H48).*  The 14 hand proofs of 1927 (5) and 1934 (9), as handed
in, no plants (the bound of tokens left no room for them).

| | 1927 | 1934 | both |
|---|---:|---:|---:|
| *stands* / *stands, with a gap* / *does not stand* | 1 / 4 / 0 | 2 / 7 / 0 | 3 / 11 / 0 |
| steps listed, steps marked | 113, 16 | 165, 19 | 278, 35 |
| proofs with a mark / with three and more | 4 / 3 | 9 / 3 | 13 / 6 |
| steps whose claim is entered as not true as worded | 3 | 4 | 7 (in 6 proofs) |
| first brief *with a gap*, second brief again | 1 of 1 | 2 of 2 | 3 of 3 |
| first brief *stands*, second brief *with a gap* | 3 of 4 | 5 of 7 | 8 of 11 |
| the referees' own checks on my rerun, PASS / FAIL | 63 / 0 | 99 / 0 | 162 / 0 |

I had expected a gap in 2 to 5 of the 14 and marks on one step in twenty; it came to 11 and to one in eight.
The four 1934 steps entered as not true, which I read, are each a rule or property stated with a condition
left out; in 6 of the 14 final messages the referee says that what it marks lies in a supplement on which the
result does not rest.  So the proofs of these manuscripts carry more additions beyond their item, and the table
has no place to say whether a marked step carries the result.  What this changes: under the second brief the
verdict *stands, with a gap* is the usual one and sorts nothing; the list of marked steps is what stage 9 hands
back; and before it goes to a first reader for mending, `steps.tsv` needs a fifth column, *does the result of
the item rest on this step*.  That column is not tested.
*Two referees (H49).*  A third brief, with a fifth column *does the result of the item rest on this step*,
was tried on the same sixteen proofs and is not kept: it marks 7 of the 8 planted steps in its table where the
second brief had marked 8, and it marks nothing in a true proof where the second brief had named a real gap;
one draw of each brief cannot tell brief from chance, so the second brief stays and the question of the fifth
column goes to the mender.  The same sixteen proofs under the second brief with `claude-sonnet-5-6` as the
referee:

| | Opus, second brief (H47) | Opus, third brief | Sonnet, second brief |
|---|---:|---:|---:|
| planted step marked in the table, of 8 | 8 | 7 | 7 |
| planted step named in the verdict | 7 | 7 | 7 |
| true proofs: *stands* / *with a gap* / *does not stand*, of 8 | 6 / 2 / 0 | 7 / 1 / 0 | 6 / 2 / 0 |
| steps of true proofs marked | 9 of 173 (5.2 in 100) | 6 of 189 (3.2) | 15 of 166 (9.0) |
| the referees' own checks on my rerun, FAIL | 0 | 0 | 0 |

The two referees that miss the planted step of one proof (the same proof) both enter the missing hypothesis in
the column of what the step cites, as if it had been cited.  Sonnet marks a step of a true proof that the two Opus
referees of that proof (H47, H49) and the two of its planted copy had entered as true and following: the
printed formula is not the instance the step needs, and as printed it is false in 4 of 64 cases (my truth
table).  A
Sonnet referee costs what an Opus referee costs in tokens.  **Stage 9 as it stands: one Opus and one Sonnet
referee, each with the second brief; the marks of both go to stage 10.**  A planted step is marked by at least
one of the three referees in 8 of 8 proofs, by all three in 7.

### Stage 10: the mender, and its control (H50, H52 to H54)

*In.*  The proof as handed in with its programs, the pages, and under `referee/` the referee's table of steps
and report (brief `config/scholar_mend.md`).
*Does.*  For every marked step decides *mended* (the step now cites what it needs), *corrected* (the claim
itself is restated), *struck* (the step is dropped and the result shown not to need it) or *kept* (the mark is
wrong, with the reason); changes nothing else; hands in the proof again (`answer_v2.md`), a line for each mark
(`mend.tsv`, with whether the result rests on the step) and the programs.  A new referee who has seen neither
the first referee's files nor `mend.tsv` then reads the mended proof.
*Measured (H50), 1929/30:* twelve proofs with a marked step, eight of them carrying a planted error that
neither the mender nor the new referee was told of.

| | 4 true proofs | 8 planted proofs |
|---|---:|---:|
| marks handed back | 9 | 13 |
| answered *mended* / *corrected* / *struck* / *kept* | 8 / 1 / 0 / 0 | 11 / 2 / 0 / 0 |
| menders' checks on my rerun, PASS / FAIL | 90 / 0 | 161 / 0 |
| new Opus referee: *stands* / *with a gap* / *does not stand* | 4 / 0 / 0 | 7 / 1 / 0 |
| the steps marked before, marked again | 0 of 9 | 0 of 13 |
| marks on steps that had none | 2 | 3 |

The scorer joins on the label of the original mark (a line of `mend.tsv` for some other step is counted
apart: the adviser's correction of my first scorer).  Eleven of the 22 marked steps the new referee split into
several lines; for those "not marked again" is my reading of its table.  In all eight planted proofs the
mended step cites again what the plant had taken out (my reading against `flaw.tsv`; no mender had the
original).
*Control (H53).*  A mender that takes every mark as right would give the same table.  So eight writers
(Sonnet, `config/scholar_falsemark.md`) each put one mark that is false into the table and report of a referee
of a true proof; I read all eight objections and the writers' reasons before the menders started.  The
menders (same brief, not told) **kept 6 of the 8** and said why the objection is wrong, usually with a new
check for the objection's case; the other 2 wrote out a case that the step had left unwritten (nothing in the
claim changed).  The nine real marks in the same tables were all mended.  So *mended* in `mend.tsv` is not
evidence that a mark was right, and *kept* is the more informative answer.
*Under the other model (H54).*  A Sonnet referee on the same twelve mended proofs: *stands* 6, *with a gap* 6,
*does not stand* 0; of the 22 steps marked before, 21 follow and 1 is marked again, for a matter the first mark
had not raised; none of the eight planted steps is marked again; 13 marks fall on steps that had none (14 of
280 steps marked in all, and one line is entered as *not decided*, which the scorer had counted as a mark until
26 Dec: the adviser's note 69).  Since referees name and cut steps in their own ways, "marked again" needs a **join**
of the two tables: `mendjoin` asks a reader only which lines of the second table treat each marked step, and
the scorer takes the mark from the table.  On two proofs (7 marks) a Sonnet joiner's lines were mine line for
line; for 1929/30 the join in these counts is mine.
*The other two manuscripts (H52).*

| | 1927 (4 proofs) | 1934 (9 proofs) |
|---|---:|---:|
| marks handed back | 16 | 19 |
| answered *mended* / *corrected* / *struck* / *kept* | 11 / 4 / 1 / 0 | 16 / 3 / 0 / 0 |
| menders' checks on my rerun, PASS / FAIL | 78 / 0 | 148 / 0 |
| Sonnet referee: *stands* / *with a gap* / *does not stand* | 1 / 3 / 0 | 4 / 5 / 0 |
| the steps marked before: follow / marked again / not treated | 12 / 3 / 1 | 17 / 2 / 0 |
| marks on steps that had none | 6 | 11 (and 1 line entered as neither yes nor no) |

The rule set beforehand was: the mended proofs replace the proofs as handed in if none is called *does not
stand* and at most 4 of the 35 marks are marked again.  Five are (four for the same matter).  **So for 1927 and
1934 the tables of results keep the proofs as handed in, with their marks.**  These proofs are longer and
carried more marks to begin with; one round of mending is not enough for them.

*A second round (H56).*  `mend` again, on the folders of the referees of the once-mended proofs, so that every
mark of theirs goes back, those that came back and those that were new; then a new Sonnet referee and the join.
A proof is called *settled* in a round when its referee marks again none of the marks handed back.

| | 1929/30 (3 true proofs) | 1927 (3) | 1934 (4) |
|---|---:|---:|---:|
| marks handed back | 4 | 10 | 15 |
| answered *mended* / *corrected* | 3 / 1 | 6 / 4 | 12 / 3 |
| menders' checks on my rerun, PASS / FAIL | 85 / 0 | 68 / 0 | 87 / 0 |
| new referee: *stands* / *with a gap* / *does not stand* | 2 / 1 / 0 | 3 / 0 / 0 | 2 / 2 / 0 |
| the marks handed back: follow / marked again | 4 / 0 | 10 / 0 | 12 / 3 |
| marks on steps that had none | 1 | 0 | 3 |
| proofs settled | 3 of 3 | 3 of 3 | 2 of 4 |

The rule set beforehand allowed 2 marks to come back over the three manuscripts together; 3 do.  **So two
rounds are not made the loop's standard, and the tables of 1927 and 1934 stay as they are.**  The counts by
round are these: the referees' marks on the proofs of 1927 and 1934 are 35 before mending, 24 after one round, 6
after two (of the 15 lines handed back in 1934's second round one was a *not decided*, not a mark); on the true proofs of 1929/30 they are 9, 4, 1.  A round does not leave as much as it finds, and what
is left after two rounds sits in two proofs of one manuscript.

*The labels given to the referee (H57).*  `mendref --labels` hands the referee of a mended proof the labels of
the first table, and nothing else of it, with the request to keep a label where the step is the same and to
write `label / part` where it cuts a step.  On the four once-mended 1927 proofs the referees kept 87 of 94
labels as one line and cut 7 into parts in that form, so the script finds all 16 marks (15 follow, 1 is marked
again) and no joiner is needed.  They also marked only 3 of 118 steps, where the referees of H52 without the
labels had marked 10 of 109 on the same proofs.  A referee made milder by a list of steps would flatter every
count of marks that come back, so the option is built and tested as a join but **not adopted**: the join by a
reader stays.

*One referee's count is a draw (H58).*  The referees of H56 and H57 were told to hand in within 15 minutes, those
of H52 had 40.  A further draw on the same four proofs, 15 minutes and no labels, marks 5 of 120 steps and leaves one
undecided: so the three draws give 10, 5 and 3.  The rule set beforehand concludes nothing from a 5 or a 6.  It does mean that the second
round's fall of the marks (24 to 6) and its count of settled proofs may owe part to the shorter prompt or to the
draw, and that a bound as fine as "at most 2 of 29 come back" asks more of one draw than it can give.
Counted by proof the draws are closer: two of the four proofs are marked in all three, one in none, one in the
first draw only, so on "does this proof have a marked step" the draws agree on 3, 3 and 4 of 4 proofs pair by
pair.  The proof, not the mark, is the unit the next run counts (design H59 in the notebook: two draws a
version under one prompt, 30 Sonnet referees, not run).
*Not shown.*  Writer, referees and mender are of one family, and a second referee is one draw; the count of
marks left is a count under that referee, not the number of weak steps left.  Nobody outside the family has
read a mended proof.

### Stage 10d: the mender of an argued answer, and its control (H65, H66)

The argued answers of stage 8b are tables of steps, each with its source: *on the page* (rows named), *from the
lecture* account, or *supplied* by the reader.  On 1927 the first referees object to a quarter of the page
steps (14 of 47 in five answers), on 1929/30 to none of 45 (`refsplit`; the other worker's note 77 found the
split first).  Two explanations were on the table: the reading of 1927 is a machine reading and may be wrong
under those steps; or the reader's four units do not hold what the step needs.  The mender's brief is built to
tell them apart.

*What the mender gets and must do* (`config/scholar_mend_argue.md`).  The first reader's folder and hand-in,
the referee's report and table, and `tools/search.py` over every row of the notebook as read.  Before looking
at anything it writes `first.md`: for every marked step, the condition it thinks is missing.  Then a fixed
order of looking: the ink of the rows the step cites; another place of the notebook; the lecture account; its
own argument.  Each mark gets a line of `mend.tsv` with the usual decision (mended, corrected, struck, kept)
and three more columns: the missing condition; what the ink of the cited rows shows (*as reported*, *reads
otherwise*, *cannot tell*, *no rows*); where the condition was found (*same rows*, a page and row, *lecture
account*, *supplied*).  The referee of the mended answer gets the same search and is told to open every cited
row outside its units.

*The scorer was wrong before it was used, and the other worker caught it* (their note 78): a missing answer
for step S11 was counted through the line of S1, and three blank columns counted as filled; with invented
replies 19 real lines passed for 24.  `match_label` now compares labels by whole words and numbers,
`assign_labels` uses no line twice, and a mark counts as answered in full only by its own line with all three
columns filled by a word of the brief.  The seven earlier mend rounds give the same joins under both rules.

*H65, 1927: five Opus menders, 25 marks; five Sonnet referees of the mended answers.  H66: five Sonnet
referees of the same answers not mended.*

| of the first referee's 25 marks | second referee, not mended (H66) | second referee, mended (H65) |
|---|---|---|
| marked again | **19** | **2** |
| … of the 14 on page steps | 10 | 0 |
| … of the 3 on steps from the lecture account | 2 | 0 |
| … of the 8 on supplied steps | 7 | 2 |
| marks on the 77 steps the first referee had passed | 8 | 7 |
| steps marked in all, of 102 | 27 | 9 |
| claims the referee enters as not true | 8 (the first referee: 7) | 0 |
| verdicts | 5 *stands, with a gap* | 5 *stands, with a gap* |

The menders: 25 of 25 marks answered by a line of their own (mended 15, corrected 10, none struck or kept), 24
with the three columns filled (one line lacks a tab), 75 of 75 checks pass on my rerun, all five called the
search (129 calls).  Rule set beforehand: adopted if at least 20 of 25 are answered in full and the second
referees mark at most 5 again.  **Adopted.**  The control was registered after the first result and before it
was run, with its own rule (the fall is the mender's if at least 10 of the 25 come back without mending).

*What the menders say of the cause.*  Under all 14 marked page steps the ink is *as reported* (I had expected
2 to 5 *reads otherwise*).  The missing condition was found at another place of the notebook for 7 of the 14
(5 of them on a page outside the reader's units), on the same rows for 2, supplied for 4.  So on 1927 the
first referees' objections to page steps are not objections to the machine reading: half are the reader's
reach, the rest its care in citing.  The referees of the mended answers, who opened the cited rows, enter the
page steps as where the reader says in 36 of 45 and *in part* in 9, none as *no*.

*What the control adds.*  Two draws of the Sonnet referee on the same unmended answers agree on 88 of 102
steps (kappa 0.64): the second has 19 of the first's 25 marks and 8 of its own.  A new draw finds 7 or 8
steps that the first passed whether the answer was mended or not, and only 2 of those are the same steps in
both arms.  So one round of mending answers the marks of the draw it was given, and the mender should be
given two draws: here their union is 33 steps, of which the menders saw 25.

*Limits.*  The verdict word does not move (*stands, with a gap* fifteen times in three referee rounds, at the
same certainty); what moves is the table of steps.  "Passes" is the word of a referee of the writer's family:
that a mended step is right is not shown.  One draw an arm, five answers of one notebook; 1929/30 and 1934
not run (on 1929/30 the first referees left 5 marks in 105 steps).  The note for the control referee differs
from the other's by one clause.  The report's label for the stage is 10d; the registration called it 10b,
which was taken.  Cost: 717,372 tokens for the menders (Opus), 640,862 and 619,002 for the two referee rounds
(Sonnet).
Files: `annotations/scholar_loop/ms1927/mend_argue/`, `mend_argue_referee_sonnet/`,
`mend_argue_referee_control_sonnet/`.

### Stage 8d: the sweep over what is still without a proof (H70)

*Asked.*  After the agenda turn and the argued round the tables still carry lines as *stated, tested only* or
*stated, not checked*: 5 of 294 (1929/30), 52 of 237 (1927), 23 of 196 (1934).  They were on no reader's list of
open matters, so no stage had been sent to them.  Can they be settled, and can the cheaper model do the reading
if the dearer one referees?

*In.*  `sweeplist` reads the table with both rounds of amendments applied and writes a list with one item for
each unit that has such lines (at most six lines an item); `nextturn` builds the folders of stage 8 from it.  The
brief is that of stage 8, unchanged.  The item asks for one more file, `lines.tsv`: for each result line one of
*proved*, *proved by hand*, *refuted*, *nothing to prove*, *not reached*, and a sentence.
*Readers.*  `claude-sonnet-5-6`, one an item, two at a time.  Referees: `claude-opus-5-6` with the second brief
of stage 9, one for each item that has a line with a proof or refutation word and a proposed status
(`referee --lines`); the referee is given the reader's `lines.tsv`.

*The rule, by line* (`nextscore --lines --page-only`).  A line changes status only if (i) the reader's own word
for the line fits the status proposed (a hand-in that says *nothing to prove* in one file and proposes a proof
status in another changes nothing), (ii) the referee does not say *does not stand*, and (iii) the referee says
that the statement proved is the page's.  Clause (iii) was added after the second slice of 1927 and before any
line of 1927 was put into the table: two referees had written *stands, with a gap* of a proof that covers a
restricted class or a repaired sense, and "proof supplied by a reader" would have said more than was shown.

*Measured.*

| | 1929/30 | 1927 | 1934 |
|---|---:|---:|---:|
| items / result lines | 3 / 5 | 24 / 52 | 13 / 23 |
| readers' word: *proved* / *proved by hand* | 1 / 1 | 12 / 16 | 1 / 12 |
| *refuted* / *nothing to prove* / *not reached* | 1 / 2 / 0 | 1 / 22 / 1 | 0 / 10 / 0 |
| readers' checks on my rerun, pass / fail | 18 / 0 | 242 / 0 | 141 / 0 |
| referees: *stands* / *with a gap* / *does not stand* | 1 / 2 / 0 | 12 / 6 / 1 | 5 / 6 / 0 |
| the statement proved is the page's: yes / in part | 3 / 0 | 14 / 5 | 11 / 0 |
| steps listed / said not to follow / claim not true | 55 / 6 / 0 | 380 / 27 / 13 | 215 / 24 / 3 |
| referees' own checks on my rerun, pass / fail | 26 / 0 | 224 / 0 | 116 / 0 |
| **lines whose status changes** | **3** | **21** | **13** |
| lines without a proof after the sweep | 2 | 31 | 10 |

Of the 31 lines of 1927 that stay: 22 are *nothing to prove* by the reader's word, 7 are proved in a restricted
form only (the referee says *in part*), 1 belongs to the item whose proof did not stand, 1 was not reached.
The expectations registered before each slice were met in the second, third and fourth slice; in the first, three
were missed (two lines of 1929/30 came back proved where I had expected none, one answer did not stand, four
stood with a gap where I had allowed two).

*The item that failed.*  One Sonnet answer of 1927 *refuted* a line; the Opus referee did not let the
refutation stand.  By the rule the item went to an Opus reader, who *proved* the same line *by hand* under an
assumption the page does not state; a Sonnet referee let that stand with a gap, at certainty 60, the statement
the page's "in part".  Two models, two opposite outcomes, neither clean: both lines of the item are held, and
the item is a case for the mender of stage 10 with both referees' tables (done in another form in H75, next).

*The two lines the sweep left unknown (H75).*  (a) The line no reader had reached went to an Opus reader:
*proved by hand*, certainty 90, 15 checks pass on my rerun.  A Sonnet referee lets it stand with a gap (6 steps
listed, 2 said not to follow, no claim entered as not true, 1 check that tests less than claimed; 9 checks of
its own pass) and says the statement proved is the page's in part: the line is entered as *proved by a reader
in a narrower form*.  (b) The item decided two ways went to a *decider* (`scholar_loop.py decide`; the agenda
brief with `config/scholar_decide.md` appended): one Opus reader with the item and its pages and, in two
folders, both earlier answers, each with its referee's report, table and programs.  It is told to write down
what it expects before it opens them, to find the point where they part, to let the page decide a difference
about the page and a program a difference about a step, and to answer every step a referee marked on the side
it takes.  Its word for the line is *not reached*, at certainty 72.  It sides with neither answer and places
the parting in the statement each took to be claimed, not in the ink and not in a computation.  Of the 19 lines
of its `decide.tsv` (the point of parting and every step a referee had marked) it enters 3 as holding with the
first answer, 3 with the second, 3 as *both, of different statements* and 10 as *neither*; its 11 checks pass
on my rerun.  By the rule set beforehand the line keeps its status, the item is recorded as not decided by the
loop, and no further reader is put on it.  The two referees planned for the decision were not run: it claims
no proof, so there was nothing for them to referee.  Three readers and two referees, then, do not settle a line
where the page leaves open what the line claims; what the decider adds is one file that says where the earlier
answers part and which marked steps hold, for a human editor to start from.

*A status with a scope.*  On page 122 of 1929/30 the sweep's reader refuted a line.  The other worker's note 81
showed, and my own program confirmed, that what fails is the wording in the table of results, on infinite
domains only, and that it fails only if the last letter of two formula rows is `y` and not `x` (12 of the 16
ways to choose the four letters behave as the transcribed one).
"Fails as written" in the table would have read as a fault of Bernays's.  `nextscore --scope FILE` now appends
a sentence to the source column of an amended line, and the published table carries it.

*What it shows.*
1. Sonnet as the reader holds up: 32 of 33 answers stand before an Opus referee, and the one that fell was
   not settled by Opus either.
2. More than two fifths of what the tables carried as "tested only" needs no proof (34 of 80 lines).  That is
   a fault of the table of stage 7, which has no status for an axiom, a definition or a rule; see section 5.
3. A quarter of the referees on 1927 (5 of 19; none of 11 on 1934, none of 3 on 1929/30) find that what was
   proved is narrower than the line.  The table has no place for a corrected statement either.
4. The readers' programs say more than they test: the referees name 24 checks of 1927 and 17 of 1934 that
   test less than they claim.  No outcome rested on one.

*Limits.*  No planted control was run in this stage: what such referees catch was measured on Opus proofs (H46
to H49), not on Sonnet's.  The word *nothing to prove* is the reader's; a referee saw it only where the item
had another line with a proof.  Clause (iii) works by item, so a line beside a restricted one is held with it.
Of 1934 only these counts are published.  Its table writes sources as "p3 r08-r23", and the list builder took
the row numbers for pages; two readers said so, no item had lacked a page, and the builder was corrected
(with a test) and the folders built again before the third reader.

### Stage 8e: one sign under an outcome, checked letter by letter (H71)

*Asked.*  The refutation on page 122 turns on a single letter, and neither the reader nor the referee of the
sweep had looked at it: both named the alternative reading and both checked another sign.  Can the letter be
checked by someone who cannot be led by the argument?

*In* (`scripts/letter_check.py build`, brief `config/letter_judge.md`).  A spec names places on a page by their
centre; the builder cuts every place from the page photograph, shows ten labelled exemplars of the two letters
from the same page, and mixes the places asked with hidden controls whose letter is known.  The judge sees no
formula, no row and no word of the argument; it describes the strokes first and then answers `x`, `y` or
*cannot tell* with a certainty.  The key stays outside the judges' folders.
*Measured.*  25 places of page 122 (centres from the other worker's note 81): 10 shown, 7 hidden controls,
8 asked.  Two judges, Opus and Sonnet (38,718 and 37,804 tokens): each names 7 of 7 hidden controls; both
read the eight letters asked as `x, y, x, y` in each of the two rows, as the transcription has them; no
*cannot tell*; certainty at the deciding place 95 and 97 (Opus), 85 and 94 (Sonnet).  I had expected at least
one *cannot tell* at the last letter of the upper row, which the stored row box cuts off; there was none.
*Decided.*  The status of the line stands, with its scope.  On one place and eight letters the step was not
adopted.
*Run again on 26 places (H72).*  The other worker's note 82 names, by a program that keeps the witnesses of
every step on a domain of two points, the 26 letters of the argument above the struck block of the same
page (the three existence claims of one result line): at 20 of them a change of one letter can alter a
claim, six are harmless singly.  Their two packets (13 places and 8 hidden controls each, pictures 64 wide so
that no neighbouring target shows), built here with the same builder, went to four judges, Opus and Sonnet
on each: every judge names 8 of 8 hidden controls; both models read all 26 places as the edition's formulas
have them; no *cannot tell*; the models differ nowhere (157,281 tokens).  At the one place where an earlier
reader had entered "y written over x", both judges of that packet, knowing neither place nor formula, name
the item as their least certain and describe the overwriting; both read y.  I had expected a different
letter or an abstention at one of four places where a measure or a reader had hesitated; there was none.
*Adopted, by the rule set before H72.*  For an outcome that refutes or restricts something on the paper, the
letters it turns on go to this check, with hidden controls, before the status is entered.  Over H71 and H72:
34 places, 23 hidden controls a model, all named rightly.
*Limits.*  The judges are of the same family as the readers whose formulas are the reference for three of
the five rows: the check shows that the formula did not make the letters, and it is no second kind of
witness.  In H71 and H72 the centres were placed by someone who knew the formulas (since H76 two locators place them, below).  One page, two letters.  Which letters
to send is still chosen outside the loop; a reader naming them without a list is untested.
*What a proof can say of a letter at all* (after the other worker's note 83, counted again here).  The
checker has a function for it, `letters_open(s, n)`: for each predicate place of a formula, the letters with
which the statement holds on up to n points.  For a statement that fails it names the readings of one place
that would make it hold, which are the letters an outcome turns on.  For a statement that holds it shows how
little the proof vouches for: over the formulas the three tables carry as holding, of 231 letters at places
where two or more bound letters could stand, 63 are fixed by the statement when the other places are taken as
read (1929/30: 37 of 120; 1927: 13 of 60; 1934: 13 of 51), and none if all places may change together (every
relation read as its converse).  The rest rests on the ink, that is on the two blind typings of the formula
rows, and on what the next rows do with the formula.  Two rules follow.  A reader may argue a letter from the
mathematics only where the statement fails with the rival letter (`config/scholar_next.md`, at
`changes.tsv`).  And a judge's answer at one place is never used to fill another place: each letter is
looked at by two judges who see neither each other nor the formula.
*A fault it uncovered.*  The stored row box of that line ends before the line does, so a reader's row
photograph shows part of the formula.  A screen over all 2,830 row boxes of the 119 pages in use (dark ink
beyond the right end of the box, under no other box) flags 9 rows, about five of them real, all struck or
formula lines.  The boxes are pinned and stay; the letter check cuts from the page and does not use them.

*Placing without a hand (H76).*  Both runs above stand on centres that a person placed.
`scripts/letter_locate.py` takes the person out.  It makes the *skeleton* of a row, the typed row with every
variable letter replaced by a numbered blank; it finds the connected pieces of ink of letter size in the
row's strip of the page, ruled lines taken out, and draws each as a numbered box on enlarged tiles with
rulers in page coordinates; and a *locator* (brief `config/letter_locate.md`) says for each blank which box
holds its letter, or gives coordinates, or says that the place is not there.  The locator is told no letter
and names none.  Two locators, Opus and Sonnet, work alone, and a letter is placed where both name the same
place.  Tried against the other worker's hand-placed centres: on page 122 (the development page: four
struck rows, 25 centres) each locator names 25 of 25 and the two agree on all 27 blanks; on page 123 (run
once, brief and marks unchanged: three plain rows, 14 centres) each names 14 of 14, the two agree on 14 of
15 blanks, and no agreed place is another place than the hand-placed one.  The fifteenth blank neither could
place: the typed row has a second argument there and the ink has none, as each says on its own; so a locator
also checks the typed build of a row against the ink without being asked anything about content.  By the
rule set beforehand (at least 11 of 14 agreed, no agreed place wrong) the placing is **adopted**.  The point
taken for the cut lies within 18 pixels of the hand-placed centre in x and 14 in y; the cut is 64 wide.
Four runs, 230,631 tokens.  *Limits*: 39 centres on two pages, two letters, formulas with brackets and
capitals to count along; "right" means the place another worker chose by hand.

*The first run with nobody's hand in it (H77).*  Row 10 of page 123.  The transcription has the two relations
of the row with their arguments in the same order; the other worker's reading of the image has the second
in the other order.  One says that the relations hold of the same pairs, the other that one is the converse
of the other, and no calculation can choose: both are well-formed and the row lays something down.  From the
locators' places: 7 letters shown with their typed labels, 5 hidden controls, the 2 arguments asked.  Each
judge names 5 of 5 controls; both read the two letters asked as y, x (certainty 97 and 98; 99 and 99): the
converse.  The doubt stood on the list already, from two blind typings of the row (26 December); it now
rests on three routes that share nothing but the photograph.  Two runs, 67,376 tokens.

*The other letter-level doubts of the two blind typings (H78).*  Of the 45 places where two blind readers of
a row photograph typed the same formula against the transcription, six differ from it in variable letters
alone.  One is the row above.  One (page 51: a or u, six times) has no labelled example of the rival letter
near it and was left out.  The four others (pages 60 twice, 66 and 118; five letters) went through the chain
with nobody placing anything.  Three locator folders, two locators each: 16 transcribed rows on five pages, 63
blanks, several of them single letters in lines of shorthand words; the two agree on 61, on every letter
asked, and the two misses are one locator's dropped digit in a coordinate.  Two packets for the judges, with
examples from other pages of the hand where a page has too few (a general brief for any set of letters,
`config/letter_judge_any.md`; which place is shown, hidden or asked is made by rule, `letter_locate.py uses`):
x-y with 9 shown, 5 hidden, 3 asked, and a-b-c with 14 shown, 7 hidden, 2 asked.  Each judge names every
hidden control, 12 a model.  At all five letters both judges read the letter of the two blind typings and not
the transcription's: four with certainty 92 to 99; the fifth, which the list had as written over and not
decided, with 62 and 60, both saying that one letter lies over another and naming the one on top.  Ten runs,
473,962 tokens.  With H77: seven letters in five rows of four pages, all against the typing; 17 hidden
controls a model, all right.  *What this is.*  The same family of models has read the same photographs a
third way and agrees with itself where it differed from the transcriber; it is no human reading.  But the
three ways share no step: one types the whole row, one sees no letter, one sees no formula.  The five places
stand in `notes/transcription_doubts.md` with this evidence.
*A fault in H78, found in H79, and the rerun (H80).*  The next packet (page 51, a or u; examples of u found
by a scan of all typed rows, on pages 24 and 81) gave u at five of six places from both judges, six of six
hidden controls each, and was not entered: a judge remarked, and a measurement confirmed, that the cuts kept
the colour of the paper, that the a examples and the u examples came from pages of different tint, and that the
asked cuts shared the tint of the u pages.  The hidden controls of such a packet can be told apart by the
paper alone.  Looked for in H78: for the two letters of page 118 every labelled cut of that page was a y and
every x came from page 60; weaker pointers of the same kind at page 66 and at page 60 row 17.  Page 123 row 10
and page 60 row 5 were free of it.  This was a fault of my design, not of the judges.
Mended in the tools.  `letter_check.py` cuts in grey with the paper and the darkest ink at fixed levels.
`letter_locate.py uses` calls a page *paired* if it has two or more of the letters, takes hidden controls
from paired pages (the asked ones first) and from single-letter pages only if those do not give enough, and
gives examples from the asked pages first.  `letter_locate.py tint` prints the paper colour of the cuts by
page and label.  A coordinate outside the row's strip now names no place (the dropped digit of H78).
Then everything again, with new judges (H80).  One more locator folder for rows that hold a and u side by
side (pages 31, 32, 43; 32 blanks, the two agree on all).  x-y: 9 shown, 5 hidden, 3 asked, all pages with both
letters.  a-b-c: 15 shown, 9 hidden, 2 asked.  a-u: 10 shown, 6 hidden, 6 asked, the hidden controls being a
and u out of the same rows.  Each judge names every hidden control, 20 a model.  Every letter comes out as in
the first run: y at page 60 row 5 (99, 99); y, y at page 118 row 8 (98 each); b at page 66 row 14 (96, 93); a
at page 60 row 17 (62, 55, again with the remark that one letter lies over another); and at page 51 row 27 u at
five places (72 to 95 and 65 to 93) and *cannot tell* from both at the sixth, a small blot.  I had expected the
a-u packet to lose places without the paper; it lost none.  So the tint was a hole in the design and, as far
as this rerun shows, not what the judges had gone by.  H79 and H80: 12 runs, 506,791 tokens.
*The check turned on the loop's own readers (H81).*  The places above came from two blind typings.  The
places where a letter matters most are in the ledgers: a reader who knows the formula and the mathematics
looks at the ink and says either "the ink shows the letter the mathematics needs" (the line then holds with a
repair) or "the ink refuses it" (the line fails on the paper).  That is the situation the project's rule is
about: context may rank two readings the ink allows and may not stand in for the ink.  Of the 147 failing
ledger lines of 1929/30, seven rows turn on single lower-case letters or digits (two more were done above).
*(A)* three rows, four signs, where the reader changed the transcription: page 63 row 8 (x, x to a, a), page
31 row 22 (c to d), page 51 row 26 (2 to y).  *(B)* three places, eight signs, where the reader let the
failure stand: page 60 rows 13 and 14 (a substitution written the wrong way round), page 104 row 10 (the
axiom of infinity with the two letters under the bar in the wrong order, line R238), page 105 row 12 (the last
letter of the pair axiom, line R243).
Three locator folders (96 blanks; the two locators agree on 94, on every sign asked).  For digits the host
names a sign of a row as a place and it is located and cut like a letter.  Three packets with wider class sets
than the two rivals, so that a judge is not told which two are in question: {a, b, x}, {b, c, d, e},
{y, z, 0, 1, 2}; grey cuts, controls from pages with at least two of the classes.  Each judge names every
hidden control: 9, 10 and 9, 28 a model.
(A): all four signs are read the reader's way by both judges, with the transcription's sign among the classes:
a, a (94 to 96), d (98, 98), y (93, 93).  The readers' changes were not made by the mathematics.
(B): seven of the eight signs are read as typed by both (1, b; 0, a; y; e above the struck letter; c), so the
three failures stay on the paper.  The eighth, the second letter under the bar on page 104, typed z, both
judges call a 2 (80, 97): the digit was among the classes for another place, and the letter has a round head.
It is not the y that the other order would need, so the verdict does not move; but it shows what a wide class
set costs: a judge without a formula will name a sign that cannot stand in the place.  Twelve runs, 599,220
tokens.  No status of a table line changes.
*Capitals and connectives as places (H82).*  Until here the skeleton blanked lower-case letters and what the
host named by hand.  A page of the pages file can now say `capitals` (every capital letter standing alone in a
formula is a place) and `signs` (TeX strings with the one character that names each: a connective, a digit);
German letters, upright words and indices stay as they are, and the locator's brief gets a paragraph saying
what a blank can be.  Run on the propositional pages 22, 24, 28, 29 (two folders, 91 blanks): the locators
agree on 89, among them all five places asked.  One packet with the classes A, B, C, 0, & and ∨ (cuts 88 wide
instead of 64, since capitals are wider): each judge names 16 of 16 hidden controls, and both read all five
asked signs as readers of the loop had changed them against the transcription.  Page 22, fourth formula of
group I: the fourth and fifth capital are **B, A** (98 and 98; 98 and 97), which makes it the chain inference;
third formula of group IV: the last capital is **B** (98 and 92).  Page 28 row 3: the connective is **&** (95
and 95).  Page 29 row 9: the last sign is **0** (88 and 68).  So table lines R053, R070 and R075, and the two
ledger lines of pages 53 and 54 that use the axioms of page 22 without its photograph, rest on a reading by
judges who saw no formula.
*A by-product: locators as a check of the build.*  Each locator, alone, gave up on the same two blanks of page
29 and said why: in row 15 no single sign follows the equals sign but a brace opening several lines; in row
18 three signs stand where the typing has one letter.  At both places a reader of the loop had found the
row built otherwise than typed (ledger c07 L83, L85).  A locator knows no letter and no mathematics, so this
is a second, cheap witness for "the typed row is not what the ink has", and it comes for nothing.
*What it showed about the labels.*  Examples and controls are labelled by the typed row.  Two examples and a
control of this packet came from row 18, the row just named; by the loop's reading their labels are right
(another label of that row would not have been).  `uses` now leaves out every row in which a locator could not
place a blank (`--all-rows` gives the lists as made up to H82); the same rule would have left out row 11 of
page 123 in H77, whose labels are right by the reading on the doubts list.  The three hidden zeros come from
pages without capitals (the tool prints them as weak): a zero there could be told by its surroundings.

*Where the letter check stands.*  Twenty-one signs in thirteen rows of ten pages are read against the
transcription: fourteen as two blind typings had them, seven as a reader of the loop had argued.  Seven signs on
which a failure rests are read as typed.  69 hidden controls a model in the packets that stand, all right.
Of these, 63 a model (57 different places, taken by rule and not for a doubt) lie in rows that the human
transcriber typed: there both models, blind, read the transcriber's letter every time.  So the twenty-one signs
are not a standing difference between how a model and how this transcriber read the hand; they are places.
(They were chosen for a doubt, so no rate of slips follows from them.)
One place of the twelve-letter row on page 51 stays unreadable alone; one letter of page 104 was named as a
digit.  What the design still cannot exclude: a judge sees what stands next to the letter (a bracket, a
neighbour), and all the routes are one family of models.  For that there is now a sheet for a human reader
with the 25 signs asked up to H81 and 12 hidden controls (`reports/human_check_letters/README.md`; the pictures are
local); it waits for a reader who has not seen the answers.  Not yet within reach of the chain: the ledger's
changes of German and Greek letters, indices and bars (table lines R028, R078, R089, R097, R169).  Three of
this kind were asked in another way, as a mark in the row (next paragraphs): R044 (both readers typed the
loop's letter), R045 (one of two), R156 (one of two).

*The marks our own second pass left unread (H83).*  The loop also corrects our own layer.  The edition of the
rows without transcription had 13 formula marks that nobody had typed, on 9 pages.  A ledger reader, who knew
the argument and went to the ink, had read five of them (`annotations/scholar_loop/ms2930/unread_marks.json`,
made from the published ledgers by `scripts/loop_marks.py`).  All 13 then went before two readers (Opus,
Sonnet), each alone, who had the row as printed with its mark and the photograph of the row, no ledger and no
argument (brief `config/unread_mark.md`), with 8 hidden controls among them: rows of the same pages with a
typed formula of one to six signs taken out.  Each reader typed all 8 controls as the edition has them.  Of
the five marks the loop had read, both readers typed the loop's reading at two (a German F on page 18, a
German B with star and argument in an insertion on page 66): these are now printed.  At the other three one
reader typed it and the other went wrong in a way its note shows (the formula of the row above; the first
letter of a name taken for the shorthand word before it; a whole small table of which the row is the upper
line): these are printed as doubtful.  So no reading of the loop at a mark was contradicted, and every one was
typed by a reader who did not know why it should stand there.  Of the eight marks the loop had not read, both
typed the same at six; three of the six are, sign for sign, a formula the edition already has in the row above
or below, so the readers typed the neighbour's ink and the mark stays (a rule added after the answers were in,
on the cautious side; both readers had said of one pair of rows that they could not tell the two marks apart).
Three are printed as doubtful.  Five marks stay.  Cost: 253,849 tokens for the two readers.  What the next
packet should change: give the typed rows above and below, so that a reader can see which ink is already
accounted for.
Two more unread marks were found afterwards, each glued to an opening quotation mark and so not counted by
the second pass (page 103 l15, page 106 l15; the loop has read the second, at certainty 60): 15 marks in all,
13 of them in this round.  The ledgers hold eleven further proposals for rows of our own second pass (seven
changes the reader says the ink shows, four places left open; ten rows of nine pages):
`annotations/scholar_loop/ms2930/second_pass_proposals.json`.  Block G of those pages lists them; they are not
applied, since no reader without the argument has looked at the places.

*The same places with the rows above and below, and marks put where nothing stands (H84).*  A second round
mended the packet.  Each row came with the two typed rows above and below and a paragraph: that ink is
accounted for, some marks stand where nothing is written, `nothing` is the answer there.  Hidden controls of
two kinds: four rows with a typed formula taken out, and four rows with a mark put between two words where the
second pass had found no formula.  Asked: the seven marks without a reading, and three single signs that the
ledgers would change in rows of our second pass, shown as a mark.  Opus typed 4 of 4 formulas and answered
`nothing` at 4 of 4 planted marks, Sonnet 3 of 4 and 4 of 4; so a reader who is told that a mark can stand for
nothing does not invent a formula there, and does not miss one either.  At the marks: both answered `nothing`
at three (two of the three at which both had typed a neighbour's formula in H83, and its neighbour on page
47), which are taken out of the rows; both typed the same at one of the two uncounted marks (page 103: a
formula in quotation marks, plain on the paper), printed as doubtful; three marks stay (page 28 l17, page 29
l07, page 106 l15: at each the two describe the same ink and do not agree whether it is a sign or shorthand,
or which letter).  At the three typed items: the Roman one of page 26 l30 was typed by both and is printed;
at page 66 l23 both found nothing of the row's own, as the loop's reader had, and the doubtful formula is
taken out (it is the insertion of l24, which H83 printed there); at page 67 l01 one reader typed the German A
of the loop (table line R156) and the other the Latin a of the row, at two different places of the strip by
their own coordinates, so the row stays.  Every expectation written down before the round was met.  Cost:
234,628 tokens.  After both rounds, of the 15 marks: 2 printed, 7 printed as doubtful, 3 taken out, 3 left.
Eight of the ledgers' proposals for our rows remain listed and not applied (four changes of words or
insertions, four places left open).  The stage is ready for the two other manuscripts, whose readings leave
30 marks (1927) and 50 (1934) unread; it has not been run there.

### Stage 8f: laid down, or claimed?  (H73)

*Asked.*  After the sweep 43 lines of the three tables were still *stated, tested only* or *not checked*; of
34 the sweep reader had said that there is nothing to prove.  That word had no referee, and the table had no
status for it.
*Built.*  `scholar_loop.py noproof SWEEP DEST` makes folders of at most eleven such lines with up to six
hidden controls from the same units.  A referee gets the lines as the table words them (number, pages, title,
statement; no status, no note) and the text of the pages they cite: no table, no ledger, no photograph, no
checker, nobody's answer.  One question a line (`config/scholar_noproof.md`): does the page *lay* the
statement *down* (an axiom, a rule, a definition, a convention, a programme), *claim it and prove it*, *claim
it without a proof*, or can one not tell; with a kind word, a certainty and the rows.
*Measured, first form (H73).*  Four Opus referees (224,387 tokens): all 34 lines *laid down*, 29 with a
certainty of 80 or more.  The controls were lines the table had as *proved on the page* or with a *proof
supplied by a reader*, and the rule was that no control may be called laid down.  Four were, all in 1929/30,
and on the page the referee is right each time: two definitions of the value of a function, fractions and
cuts, the axiom of separation with that name beside it, two definitions of the ordinals.  **The stage failed
its rule, and what failed was the key**: a status says what a reader established (that two definitions
agree, that an axiom holds in a model), not what the page does with the statement.
*Measured, second form (H73b; registered after the first answers were in, stricter on the lines asked).*  The
same folders to four Sonnet referees (229,263 tokens), and agreement of the two blind referees in place of the
table's word:

| | 1929/30 | 1927 | 1934 | all |
|---|---:|---:|---:|---:|
| lines asked | 2 | 22 | 10 | 34 |
| both referees: laid down | 2 | 22 | 10 | 34 |
| new status *laid down by the page* (Opus certainty 80 or more) | 2 | 18 | 9 | 29 |
| held: certainty under 80 | 0 | 4 | 1 | 5 |
| controls | 6 | 12 | 6 | 24 |
| both referees: claimed | 2 | 10 | 5 | 17 |
| both referees: laid down | 4 | 0 | 0 | 4 |
| the two on two sides | 0 | 2 | 1 | 3 |
| lines still *tested only* or *not checked* | 0 | 13 | 1 | 14 |

Every expectation of H73b is met (at least 20 of 24 controls and 31 of 34 lines on the same side, at least
three of the four controls of 1929/30 laid down for Sonnet as well, at least 26 lines with the status).
**Adopted in the second form**: a line is entered as *laid down by the page* when two blind referees of two
models say so, the first with a certainty of 80 or more, in a folder where they part on one control at most.
*What it shows about the tables.*  The 14 lines that remain are the real debt: seven proved in a restricted
form, one of a failed item, one not reached, five held here.  The seven have since got a status of their own
(H74, no reader: `nextscore --page-only --narrow`): *stated, proved by a reader in a narrower form*, with the
item and the way to the referee's report in the last column.  Scored again, the table of 1927 differs from the
stored one in these seven lines and in no other.  It now reads: 82 proved on the page, 23 with a repair, 86
proof supplied by a reader, 7 proved in a narrower form, 18 laid down, 11 fail as written, 4 left open, 6
*tested only* or *not checked* (four of the lines held here, the line of the failed item, the line not
reached).  After H75 (above): 8 proved in a narrower form, and 5 *tested only* or *not checked*: the four
lines held here and the line of the item two models decided two ways.  And the four controls show that the debt was
never the right count: lines that the page lays down stand among the 244 lines with a *proof supplied by a
reader* as well, and nothing in the table tells them apart.  A column "what the page does" for every line
would cost about 3,900 tokens of each model a line by this run (58 lines; the three tables have 727); it has
not been run.
*Limits.*  Two referees of one family, on the page text and not on the photograph.  "Proved on the page" and
"claimed without a proof" is a soft border: the Opus referee puts six of the 20 controls it calls claims into
the other class than the table.  The four held lines of 1927 and the one of 1934 were not looked at again.
One source page named in brackets was not in a folder (the builder leaves bracketed pages out).

### Hidden formulas (H44)

*Asked.*  Can the loop read a formula that nobody has read?  In 12 units of 1929/30, four formulas each of
transcribed rows were replaced by `¤` in the page text and the running text (48 formulas; the photographs
untouched).  Two arms on the same folders: a ledger reader who is to compute the candidates first, and a reader
with the argument and the photograph only (`config/scholar_unread.md`), at half the budget.
*Measured.*  Sign for sign the same as the transcription: 29 of 48 (ledger) and 30 of 48 (eye and argument).  The
two arms write the same formula at 42 places, and at 12 of these it is not the transcription's.  I read all 18
places where an arm differs: five are typography (a bare bar typed three ways, a brace), six are faults of the
typed token where both arms write the sound formula (`x - 2` where the identity needs `x - y`; `(x)(Ex)` for
`(x)(Ey)`; a bracket never closed; a ligature in place of the "or"), two are doubts that earlier readers had
raised at the same place, two are equivalent or open, three are misses of extent (one formula of two under a
brace).  No answer is a wrong sign in a formula whose typed form is sound.
*Decided, by the rule registered before.*  Reading unread formulas is not made a duty of the ledger stage: the
calculation adds nothing to eye and argument here, and every ledger reader had looked at the ink before
computing.  Filled formulas are published as proposals with a certainty.
*Limit.*  The hidden formulas are ones an expert could read; nothing is shown for places where the photograph is
unclear.

## 3. How to run it on a manuscript

```
# 1. units of four pages on a first reading (RUN = a run of the chain, MAP = its page map)
scholar_loop.py packets OUT1 --run RUN --map MAP --lists LISTS --units "1,2,3,4;5,6,7,8;…" --title "…"
#    one reader a unit, brief config/scholar_loop.md; then
scholar_loop.py collect OUT1
# 3. the whole lecture
scholar_loop.py synth SYN --outs OUT1 [--whole WHOLE.md]          # one reader, config/scholar_synthesis.md
# 4. its questions back to the ink, two arms, and the control
scholar_loop.py round2 OUT1 Q  --units … --variant questions       --questions SYN/questions.tsv --others OUT1
scholar_loop.py round2 OUT1 QP --units … --variant questions_plain --questions SYN/questions.tsv --others OUT1
scholar_loop.py judge J --questions SYN/questions.tsv --informed Q --plain QP ; scholar_loop.py judgescore J
scholar_loop.py falseq OUT1 FQ --units … --questions FALSE.tsv ; scholar_loop.py falseqscore FQ
#    (FALSE.tsv: questions written by readers with config/scholar_false_questions.md, each arguing for a wrong word)
# 6. the ledger, product and control
scholar_loop.py round2 OUT1 LED --units … --variant ledger --asked Q,QP
scholar_loop.py round2 OUT1 CTL --units … --variant ledger --plant 3 --bare
scholar_loop.py ledgerscore LED --rerun ; scholar_loop.py ledgerscore CTL --rerun
# 7. the table of results
scholar_loop.py results SYN RES --ledgers LED ; scholar_loop.py resultscore RES
# 7b. optionally a second table from a folder built again, and the comparison
scholar_loop.py results SYN RES2 --ledgers LED ; scholar_loop.py resultscompare RES RES2
# 8. the agenda turn: one reader for each open matter of RES/open_v3.md (brief config/scholar_next.md)
scholar_loop.py nextturn RES NEXT --ledgers LED --broad 5
# 8b. the matters no program decides (section (b) of the same list; brief config/scholar_argue.md), and their referees
scholar_loop.py nextturn RES ARG --ledgers LED --sections b --broad 8 --maxunits 4 --prefix g ; scholar_loop.py nextscore ARG --rerun
scholar_loop.py referee ARG REFA --brief scholar_referee_argue.md ; scholar_loop.py referee ARG REFB --brief scholar_referee_argue.md   # one folder a referee model
scholar_loop.py refscore REFA --rerun ; scholar_loop.py refscore REFB --rerun
scholar_loop.py nextscore ARG --rerun --amend RES --referee REFA,REFB [--hold R097]     # a line changes only where no referee says: does not stand
python scripts/scholar_publish_argue.py ARG DEST --manuscript … --entry … --tokens TOKENS.json --referee opus=REFA=opus --referee sonnet=REFB=sonnet
# 8c. the blind check of what an answer says the ink must show (brief config/inkcheck_judge.md): SPEC names the
#     target outline, the rows to search and controls; the key stays outside the judges' folders
python scripts/inkcheck.py spec SPEC --pages LED/readers --readings data/readings_a1c --pred ARG/readers/*/prediction.tsv [--span p110r19.18=435-495]
python scripts/inkcheck.py build SPEC CHECK j_sonnet j_opus ; python scripts/inkcheck.py score CHECK --show      # look at the tNN_target.png of the packet before any judge runs
# 8d. the sweep: every result line still without a proof after the amendments of 8 and 8b, one item a unit
scholar_loop.py sweeplist RES LIST --amended NEXT/results_amended.tsv,ARGUE/results_amended.tsv [--per-item 6]
scholar_loop.py nextturn LIST SWEEP --ledgers LED --sections c --broad 12 --maxunits 2 --prefix u    # brief scholar_next.md; readers also hand in lines.tsv
scholar_loop.py sweepscore SWEEP                                      # the readers' words, by line
scholar_loop.py referee SWEEP SREF --brief scholar_referee2.md --lines   # a referee where a line has a proof or refutation word and a proposed status
scholar_loop.py refscore SREF --rerun ; scholar_loop.py nextscore SWEEP --rerun --amend LIST --referee SREF --lines --page-only [--narrow] [--scope FILE]
python scripts/scholar_publish_sweep.py SWEEP DEST --manuscript MS --entry H70 --model sonnet --tokens T.json --list LIST --referee opus=SREF=opus
scholar_loop.py decide SWEEP SREF SWEEP2 SREF2 DEC --a READER --b READER    # H75: one reader decides between two opposite answers to an item (scholar_next.md + scholar_decide.md)
scholar_loop.py mergeamend TABLE LATER.tsv[,LATER2.tsv] OUT                 # statuses of a later round into the latest table; changes open lines only
python scripts/loop_marks.py                                           # what the ledgers read at formula marks the edition left unread, and their other proposals for rows of the second pass -> annotations/scholar_loop/ms2930/{unread_marks,second_pass_proposals}.json (block G of the edition)
python scripts/loop_marks.py packet data/unread_marks/NAME            # every unread mark and hidden controls, a folder a reader (brief config/unread_mark.md); pictures stay local
python scripts/loop_marks.py score data/unread_marks/NAME             # hidden controls; the answers at the marks
python scripts/loop_marks.py publish data/unread_marks/NAME           # what the edition prints at each mark -> annotations/gaps2930/unread_marks_blind.json; then build the pages
#   second round (H84): packet … --context 2 --planted 4 --only NAMES --extra EXTRA.json (rows above and below; marks where nothing stands; typed items as marks);
#   publish … --rule h84 --min-controls 3 --min-planted 3 --out annotations/gaps2930/unread_marks_blind_h84.json
# 8e. single letters an outcome turns on, before judges who see no formula (brief config/letter_judge.md)
python scripts/letter_locate.py build PAGES.json LOC --locators opus,sonnet ; python scripts/letter_locate.py score LOC [--truth TRUTH.json]   # two locators (brief config/letter_locate.md)
#   a page of PAGES.json: page, image, lines, text, rows; optional "capitals": true, "signs": {"\\&": "&", "\\lor": "∨", "0": "0"}, "texts": {row: text with ⟦c⟧ for a place named by hand}
python scripts/letter_locate.py uses LOC[,LOC2] USES.tsv --classes a,u --asked ASKED.tsv           # shown / hidden / asked by rule: controls from pages that hold both letters; no labels from a row a locator could not place in full
python scripts/letter_locate.py spec LOC[,LOC2] SPEC.json --classes a,u --uses USES.tsv [--colour]  # the agreed places as a spec; grey cuts at fixed levels unless --colour
python scripts/letter_locate.py tint SPEC.json                                                    # paper colour of the cuts by page and label: can a page give a letter away?
python scripts/letter_check.py build SPEC.json DEST --judges opus,sonnet --seed N ; python scripts/letter_check.py score DEST
python scripts/letter_publish.py locate LOC OUT --entry H76 --tokens JSON ; python scripts/letter_publish.py check DEST OUT --entry H77 --tokens JSON --spec SPEC.json --uses USES.tsv
# 8f. laid down, or claimed: two blind referees of two models for the lines a sweep reader calls nothing to prove (brief config/scholar_noproof.md)
scholar_loop.py noproof SWEEP NP --seed N ; scholar_loop.py noproof SWEEP NP2 --same NP     # one Opus referee a folder of NP, one Sonnet referee a folder of NP2
scholar_loop.py noproofscore NP --second NP2 --amend ; python scripts/scholar_publish_noproof.py NP NP2 DEST --manuscript MS --tokens T.json
# 9. two referees for each proof (one Opus, one Sonnet: build REF twice), with planted errors as the control
#    (briefs scholar_referee2.md, scholar_flaw_reason.md)
scholar_loop.py referee NEXT REF --brief scholar_referee2.md --flawbrief scholar_flaw_reason.md --flaw NAME,NAME,…            # folders for referees, and for writers of an error
scholar_loop.py referee NEXT REF --brief scholar_referee2.md --flaw NAME,NAME,… --planted  # after the writers: referees for the changed proofs
scholar_loop.py refscore REF --rerun --show
scholar_loop.py nextscore NEXT --rerun --amend RES --referee REF     # NEXT/results_amended.tsv
# 10. the marked steps back to the writer, a new referee on what comes back, the join, and the control with false marks
scholar_loop.py mend REF MEND                                         # one mender for each proof with a marked step (brief scholar_mend.md)
scholar_loop.py mendref MEND MREF                                     # folders for new referees (second brief), without the first referee's files
scholar_loop.py mendscore MEND --rerun --show --after MREF           # by original mark: answered how; verdicts and marks of the new referee
scholar_loop.py mendjoin MEND MREF JOIN ; scholar_loop.py mendjoinscore JOIN   # a reader joins the two tables (brief scholar_mendjoin.md); marked again or not
scholar_loop.py history MEND [MEND2] --last MREF2 --also 1=MREF --show   # every mark through the drafts: on a changed line, or on one that stood (and what was said of it before)
scholar_loop.py falsemark REF FM                                      # writers of one false mark for each true proof (brief scholar_falsemark.md)
scholar_loop.py mend REF MENDF --false FM ; scholar_loop.py mendscore MENDF --rerun    # read the false marks yourself first
scholar_loop.py mendref MEND MREF --labels                           # built, not adopted (H57): the referee keeps the first table's labels, no join needed
scholar_loop.py mend REF MEND --programs                             # built, not run: the mender also mends the programs the referee calls weak
scholar_loop.py mend AREF AMEND --brief scholar_mend_argue.md --search ROWS            # stage 10d: the mender of an argued answer, with the search (ROWS from searchcorpus)
scholar_loop.py mendref AMEND AMREF --brief scholar_referee_argue.md                   # its referees; they get the search too
scholar_loop.py mendscore AMEND --rerun --after AMREF ; scholar_loop.py refsplit AMEND AMREF --steps steps_v2.tsv
scholar_loop.py mendref AMEND ACTL --brief scholar_referee_argue.md --unmended         # 10e, the control: the same answers as they were
scholar_loop.py mendscore AMEND --after ACTL --out mendscore_control.json
# 11. the doubts list and the export
scholar_loop.py doubts --questions SYN/questions.tsv --judge J --informed Q --plain QP --ledger LED --md … --tsv …
python scripts/scholar_publish.py
```

Each folder a builder makes is complete and closed: the reader needs nothing else, and what a reader is not to
see (a key, a planted formula's original, another reader's answer) is never in it.  A stage that tests something
is registered in the notebook with its expectation and decision rule before a reader is started.

## 4. Cost

Tokens as the completion notices count them (a lower bound on what is billed), `claude-opus-5-6`:

<!-- tokens -->
| stage | 1929/30 | 1927 | 1934 |
|---|---:|---:|---:|
| units, first round | 9,474,808 (30) | 7,548,314 (28) | 4,251,002 (15) |
| questions, informed | 2,478,762 (30) | 1,132,702 (14) | 1,031,562 (12) |
| questions, plain | 2,583,179 (30) | 1,225,294 (14) | 1,044,821 (12) |
| false questions (control) | 1,648,403 (30) |  |  |
| ledger | 3,754,410 (30) | 3,264,429 (27) | 2,198,876 (15) |
| ledger with planted errors (control) | 1,238,591 (11) |  |  |
| hidden formulas, ledger arm | 1,377,304 (12) |  |  |
| hidden formulas, eye and argument | 690,159 (12) |  |  |
| table of results | 143,688 (1) | 364,684 (1) | 134,758 (1) |
| a second table of results | 179,666 (1) |  |  |
| agenda turn | 1,986,699 (21) | 1,616,989 (16) | 1,609,835 (17) |
| referees | 1,535,768 (19) | 903,065 (10) | 892,581 (11) |
| writers of the planted errors | 216,613 (6) |  |  |
| referees, second brief (1929/30: with its writers, its plants and the first brief beside it) | 2,131,305 (28) | 463,609 (5) | 807,361 (9) |
| referees, third brief (H49; not adopted) | 1,357,562 (16) |  |  |
| referees, second brief, **Sonnet** (H49) | 1,407,769 (16) |  |  |
| menders (H50, H52) | 843,812 (12) | 322,633 (4) | 630,994 (9) |
| referees of the mended proofs (H50) | 1,140,363 (12) |  |  |
| referees of the mended proofs, **Sonnet** (H52, H54) | 1,153,067 (12) | 369,375 (4) | 879,377 (9) |
| joiners of the two referees' tables, **Sonnet** (H52, H54) | 72,926 (2) | 149,868 (4) | 331,588 (9) |
| second round: menders (H56) | 205,120 (3) | 222,408 (3) | 307,181 (4) |
| second round: referees, **Sonnet** (H56) | 283,737 (3) | 270,962 (3) | 355,085 (4) |
| second round: joiners, **Sonnet** (H56) | 110,951 (3) | 114,316 (3) | 152,857 (4) |
| referees of the mended proofs with the labels given, **Sonnet** (H57) |  | 328,048 (4) |  |
| referees of the mended proofs, the short prompt without labels, **Sonnet** (H58) |  | 310,409 (4) |  |
| false marks, the writers, **Sonnet** (H53) | 339,949 (8) |  |  |
| false marks, the menders (H53) | 576,566 (8) |  |  |
| word referees on the 135 places, a new draw (H51) |  | 714,195 (4) |  |
| word referees on the 135 places, **Sonnet**, two draws (H51) |  | 1,187,177 (8) |  |
| **sum** | 36,931,177 | 20,508,477 | 14,627,878 |
| of it Sonnet | 3,368,399 | 2,730,155 | 1,718,907 |

Tokens (readers).  Not in the table:
* the three whole-lecture readers, both versions: 633,268 (3)
* second rounds on pages with a key (H36), masked reading (H37), pairs (H39), judges: 8,467,658 (45)
* pilot folders set aside (fold pages of 1929/30, a ledger pilot): 1,965,945 (7)

**All readers of the loop: 698, 83,134,403 tokens**: `claude-opus-5-6` 598 readers, 75,316,942; `claude-sonnet-5-6` 100 readers, 7,817,461.
Of these, H49 to H58 (the afternoon of 26 December): `claude-opus-5-6` 75 readers, 6,320,834; `claude-sonnet-5-6` 100 readers, 7,817,461.
<!-- /tokens -->

Not in the table (27 December, H70 and H71, the sweep over 1929/30 and 1927 and the letter check): `claude-sonnet-5-6` 27 readers, 1,932,140 tokens, 1 referee, 94,018, 1 letter judge, 37,804; `claude-opus-5-6` 22 referees, 1,778,109 tokens, 1 reader, 96,194, 1 letter judge, 38,718.  Two at a time throughout.  H72, four letter judges: `claude-opus-5-6` 78,083, `claude-sonnet-5-6` 79,198.  H70 on 1934: `claude-sonnet-5-6` 13 readers, 997,712; `claude-opus-5-6` 11 referees, 929,686.  H73 and H73b, eight blind referees: `claude-opus-5-6` 224,387, `claude-sonnet-5-6` 229,263.

Not in the table (27 December, H81, the signs the loop's verdicts turn on): `claude-opus-5-6` 3 locators, 185,907 tokens, 3 judges, 110,650; `claude-sonnet-5-6` 3 locators, 192,551, 3 judges, 110,112.

Not in the table (27 December, H82, capitals and connectives): `claude-opus-5-6` 2 locators, 118,458 tokens, 1 judge, 42,448; `claude-sonnet-5-6` 2 locators, 137,376, 1 judge, 42,902; 341,184 in all, about 68 thousand a sign asked.
Not in the table (27 December, H79 and H80, page 51 and the reruns in grey): `claude-opus-5-6` 2 locators, 113,020 tokens, 4 judges, 141,692; `claude-sonnet-5-6` 2 locators, 109,711, 4 judges, 142,368.
Not in the table (27 December, H78, four more letter-level doubts): `claude-opus-5-6` 3 locators, 160,059 tokens, 2 judges, 69,616; `claude-sonnet-5-6` 3 locators, 175,110, 2 judges, 69,177.

Not in the table (27 December, H76 and H77, placing letters and the first letter check on located places): `claude-opus-5-6` 2 locators, 111,288 tokens, 1 judge, 33,788; `claude-sonnet-5-6` 2 locators, 119,343, 1 judge, 33,588.

Not in the table (27 December, H75, the line not reached and the decider): `claude-opus-5-6` 2 readers, 218,836 tokens; `claude-sonnet-5-6` 1 referee, 73,245.

Not in the table (27 December, H67 to H69, the matched trial on one matter with its grader control and paired continuation): `claude-opus-5-6` 20 runs, 696,696 tokens; `claude-sonnet-5-6` 7 graders, 261,283.

Not in the table (the night of 26 December, H65 and H66, mending the argued answers of 1927 and its control): `claude-opus-5-6` 5 menders, 717,372 tokens; `claude-sonnet-5-6` 10 referees, 1,259,864.

Not in the table (the evening of 26 December, H62, the argued matters of 1929/30): `claude-opus-5-6` 13 readers, 1,854,683 tokens (seven readers, six referees); `claude-sonnet-5-6` 6 referees, 638,827.

For a manuscript of 120 pages (30 units) the stages that are kept cost about: units 9.5 million, whole lecture
0.2, questions in two arms 5.1, false-question control 1.6, ledger 3.8, ledger control 1.2, results 0.15 to
0.4, agenda turn 2.0, referees with their control 1.8: about 25 million tokens (a referee of the second brief costs
what one of the first costs).  Stage 9 with its second referee and stage 10 add, for each proof that gets a
mark: a Sonnet referee (about 88 thousand tokens), a mender (about 72 thousand), a referee of the mended
proof (about 96 thousand) and, where the two tables have to be joined, a joiner (about 37 thousand).  The agenda turn and the
referees are a seventh of that and produce the only proofs that anyone but their writer has read.

*What a sign costs in stage 8e* (from the `PROVENANCE.json` files of `annotations/letter_locate/` and
`annotations/letter_check/`, H76 to H81).  Ten locator folders: 267 blanks placed by two models for 1,166,989
tokens, about 4,400 a blank for the pair; the two agree on 262.  Ten packets: 107 items a judge for 710,991
tokens, about 6,600 an item for the pair; at all 36 places asked (25 in the seven packets that stand) the two
judges give the same answer, *cannot tell* and the digit included.  All together 1,877,980 tokens for 25 signs
that stand: about 75 thousand a sign, three packets that had to be run again included.  Most of it buys what
makes an answer worth having: of the 267 blanks, 25 are asked and the rest are examples and controls.  Where
it could be cheaper, by what these runs show and not yet tried: one locator instead of two (of the five
blanks on which the two differ, two are a dropped digit that the strip check now catches, one is a place
neither could find, and none was a sign asked), which would take about 0.58 million off; rows located once
serve every later packet (H80 and H81 took examples from four earlier folders); several places a packet.
The two judges are the evidence and stay two.

## 5. Known flaws, and what the next run should change

* **A list of "end disputes" was mostly something else (H111).**  The program's name for a difference ("ends":
  one sign sequence is a run inside the other) covered a line under the whole formula, a single bracket, a brace
  and the same signs with a boundary placed differently; of 22 such places in the 1929/30 rows 5 were about an
  end.  I found it by printing the places before building the round, not by any check of the chain.  **Before a
  round is built, every asked place is printed with both rows as assembled and sorted by what a reader would
  have to look at;** places the program can settle (the same signs over the row or over two rows) are settled
  first, and each remaining kind gets its own question.
* **One written token was allowed to serve two joins (H107, found by the other worker, note 130).**  The rule
  that made two typings one reading did not count occurrences: with one copy of a shared term missing, two
  formulas could both be called agreed.  No natural case, but the rule was wrong.  Joins are now proposed with
  the tokens as they stand and competing ones are held; whole-row equality is used where the division differs
  more widely, because equal sequences are a one-to-one assignment by construction.
* **Two typings of the same signs were put before readers as a choice (H107).**  Where one typist has a comma or a
  list label inside a formula and the other beside it, or one has two formulas and the other one, the chain
  counted two readings; stage 8i then asked which one the ink has, both makes rightly chose the longer, and the
  program printed it next to the token it repeats (two places of the 1927 notebook, found by the other worker's
  look at the photographs, note 126).  The comparison now joins a formula with what stands directly next to it
  before it calls two typings different (`formula_check.joined`), and `apply` skips a place that has become one
  reading.  What the round could not have caught by itself: **two makes agreeing on an answer says nothing about
  whether the question was a real one.**  Before a packet is built, every asked pair should be shown to the
  program as assembled rows, before and after the proposed print, and a print that lengthens the row by signs
  the row already has is held.
* **At a corrected letter each make names one layer (H105, H106).**  Shown no typing, both makes set the same four
  capitals apart from both plain shapes; asked for a script, Opus names one and Sonnet the other, as each had as
  typist and as reader of stage 8i.  A third round of the same makes would repeat it.  The stage has no answer
  for "one shape over another"; `either`/`neither` do not say it.  The next brief for letter forms needs that
  answer, and a place that gets it goes to a person with the question which stroke came last.
* **Agreement of the two typists is not a check of letter style.**  One formula that both typed in Latin letters has
  the German capital for both readers of the shape (H106).  Nothing in the chain looks at a formula once the two
  typings agree; the typists had the context and the name's usual spelling, the shape readers had neither.
* **One witness.**  Everything a reader "shows in the ink" is the testimony of one family.  The marks say so
  (*read alike twice*; *required by calculation and shown in the ink*).  H51 measured it at 135 places of 1927:
  a second draw, and two draws of the smaller model, repeat the first (kappa 0.65 to 0.90), while an optical
  reader of another kind agrees little above chance (0.15 to 0.25) although it leans the same way.  So a vote
  among Claude readings buys nothing, and the test that is missing is an expert's verdict on about thirty
  places: some where the two kinds agree on the chain's word, some where they agree on the draft's, some
  where they part.
* **Words.**  No stage repairs words measurably.  Of the 135 places of the 1927 development blocks where the
  chain's word and the working draft's stand one for one, 71 are the same stem with another ending, which the
  shorthand often does not write at all; that is a question of grammar and not of reading, and no stage here
  addresses it.
* **The order of work is not kept.**  Briefs ask to compute first and look at the ink second; nearly every reader
  reports that it had seen the page overview before computing.  A folder that is to enforce the order must hold
  the photographs back until the claims are on file, which a single-session reader cannot do; two sessions could.
* **Product ledgers are not independent of the first reader.**  They had its proposals before them and mostly
  confirm them.  Independent are the control ledgers (eleven units); a product run that is to be a second witness
  for the *proposal* has to be bare.
* **The checker.**  `logic.py` reads "and" before "or"; Bernays binds the other way (switch `OR_FIRST`).  A
  quantifier takes everything to its right.  `valid_upto` returns nothing when a formula holds.  It has no
  function signs, no second-order quantifiers and no proof checker for the predicate calculus, so a third of the
  readers wrote their own; the best of these (a rule-by-rule proof kernel) should become part of the tool.
* **Folders.**  Rows of a page text are sometimes out of reading order; formulas in the ink without a token
  (not even `¤`) cannot be entered; a cut-off photograph hides the last row of several pages; the gallery has
  cuttings for only 90 of the 110 pages of 1927; in the pair packets two items of one row showed each other's
  word (`cmd_pairs`, not repaired, the stage is not kept).
* **The key.**  Where the expert transcription is the measure, its typed formulas are themselves faulty often
  enough to bend a score (H44).  Scores against it are lower bounds.
* **Briefs.**  The ledger brief should name the pages without formulas so that they can be skipped, should give
  the mark for a formula that is kept, and should say how a brace over several rows is typed.
* **Nothing comes back refuted or unfinished.**  34 of 34 open matters "proved", 32 at 95 or more.  The matters
  were easy, and the family is sure of itself; both are true.  A harder agenda (the items naming many pages,
  which were left out) would show which weighs more.
* **One referee is a sample.**  The same sixteen proofs under three referees (H47, H49) get different marks:
  each misses things another finds, and one planted step is passed by two of three.  Stage 9 therefore runs
  two referees of different models and takes the marks of both; "no mark" from one referee is weak evidence.
* **Mending has no adopted stopping rule.**  On 1927 and 1934 five of 35 marks come back after one round and 18
  new ones are made (H52).  A second round (H56) settles 8 of 10 proofs by the word "no mark handed back is
  marked again" and brings the new marks down to 4, but it missed the bound I had set for adopting it (3 marks
  came back, 2 were allowed), so the loop as adopted still makes one round.  The bound was one number for
  three manuscripts; the next registration should set it by proof (a proof is settled or it is not), use two
  referee draws an arm (three draws on the same four proofs marked 10, 5 and 3 steps, H58), keep one prompt
  across the rounds, and say what is done with a proof that is not settled after two rounds, which was not a
  third round of the same kind.
* **A mender sees one draw of the referee.**  Two Sonnet draws on the same five argued answers share 19 marks
  and have 6 and 8 of their own (H66); a referee of the mended answer finds 7 steps the first had passed.  The
  mender should get the union of two draws (stage 9d has two referees where both were run), and a round should
  be judged against a control draw on the unmended answer, as H66 did, and not against a fixed number.
* **Mending is judged inside the family.**  Stage 10 is measured by planted errors, false marks and new
  referees, all of the same family as the writer.  The scorer finds a marked step in the new referee's table
  only when the label is kept; where the referee names or cuts the step differently, a reader joins the two
  tables (`mendjoin`).  Giving the referee the labels removes that need but may make it milder (H57); the
  control, a second draw without labels on the same proofs, has not been run.
* **Weak programs are not asked about.**  A referee is asked how many of the writer's checks test less than they
  say; the mender is asked about the marked *steps* only.  Where a referee names the weak check on a marked step,
  the mender answers it with the step (so on t21 of 1929/30: one check named on the marked step and two cited by
  it, all three dealt with in the mender's line for that step).  A weak check named only in the prose of the
  report is not asked about, not answered line by line and not scored, and the one such case I read (t18's table
  of statements) slipped through twice.  I had called the repairs on t21 "unasked"; they were not (corrected
  26 Dec after the adviser's note 69).  By proof and by
  script: of the 13 round-one proofs whose first referee names a weak program, 12 still carry such a remark from
  the referee of the mended proof (a different referee, and possibly about another program); in round two, 7
  of 9 (`mendscore --after` prints these lines).  In one proof of 1929/30 a dozen checks print `derived: …`
  without comparing the statement (the table they are compared with has 10 labels).  Three of the proof's four
  referees say so, the first of them before any mending (it read the uncompared statements itself and found them
  right); the Opus referee of the once-mended proof does not.  It went through both rounds of mending untouched.
  A run shows it: with a wrong statement filed under an uncompared label all 42 checks of the twice-mended proof
  still print PASS, and with a compared statement changed one prints FAIL.
  It is the large case of a common one: in 13 of the 17 true proofs handed to a mender in round one, and in 9 of
  10 in round two, the referee's table names at least one weak program.  The
  change to try is built as `mend --programs` (`config/scholar_mend_programs.md`) and **has not been run**: it needs
  a planted control first (a check emptied on purpose, and a false complaint about a sound one).
* **A referee's verdict passes a true claim with a bad reason.**  See stage 9: the second brief's table of steps
  marks such steps (8 of 8 planted), its verdict line does not always (7 of 8), and the first brief's verdict
  catches half.  *Stands* does not mean "complete"; read `steps.tsv`.
* **Programs and prose drift apart.**  Referees found about one check a proof that tests less than its line
  says (35 in 34), and proofs whose program does the right thing where the text does not.  The brief of the
  agenda turn should ask, for every check, which sentence of the proof it tests.
* **The first agenda run had no tables in the folders** of 1927 and 1934, so readers took result numbers from the
  account; 4 of 20 lines so named had the status already.  The builder now copies the tables.  In the first
  referee run the first reader's programs did not start from inside `proof/` (paths); the builder now links
  `tools/` and `units/` there.
* **How a lecture is cut into results is not reproducible** (stage 7): compare statuses of named results, never
  counts.

* **The argued matters (stage 8b) rest on supplied proofs.**  Half the steps are the reader's own, and the
  remarks on the literature are memory; the referees check the steps and say they do not judge the history.  The
  amendment rule did not ask the referees whether a proposed status is the right word (one line was held back by
  hand for that); the brief asks it from the next round on.  The verdict line's last two columns were written in
  the other order by one referee of twelve; the scorer reads both.
* **The argument does not point at the reading errors it does not need** (H65, H67).  Questions to the ink
  that come from the mathematics fall on the rows the argument hangs on; small wrong words elsewhere are left
  to the reading chain and to ink checks that do not come from the argument.
* **In stage 8b the order of search and prediction is not fixed**, and a prediction made before the parallel
  passage has been seen may ask the ink the wrong question (H69: without the parallel no reader named the
  deciding alternative; with it both draws did).  To be tested at the next argued round: the reader searches
  for parallels of every row it predicts on before it writes `prediction.tsv`.

* **The table of results says what was established, not what the page does** (H70, H73).  Since stage 8f
  there is a status *laid down by the page*, entered for 29 of the 34 lines a sweep reader had called nothing
  to prove.  But the same kind of line stands under the proof statuses too (four of 24 hidden controls), and
  only the lines of stage 8f have been asked.  The next table should carry "laid down, claimed and proved,
  claimed without a proof" as a column of its own, set blind, beside the status.
* **The table cannot carry a corrected statement** (H70).  Where a proof covers a restricted class, or the
  wording of the line fails while the page's own formula holds, there is only the status and, since H70, a
  scope sentence in the source column.  Seven lines of 1927 were held for that reason; since H74 they carry
  the status *stated, proved by a reader in a narrower form* and a pointer to the referee's report, which is
  where the narrower statement must still be looked up.
* **An outcome can turn on a sign nobody was asked about** (H70, H71).  On page 122 reader and referee both
  named the alternative reading and neither looked at the letter that decides it.  The brief asks for the
  readings "at stake"; it should ask for every sign the outcome turns on, and stage 8e should check them.
* **A row box can end before the line does** (H71).  9 of 2,830 flagged, about five real, all on struck or
  formula lines; a reader working from the row photograph sees part of the line there, and only the overview
  shows all of it.
* **The readers' programs claim more than they test** (H70): 24 checks of 1927 and 17 of 1934 by the referees' count.  `mend
  --programs` exists for this and has not been run (H60).
* **The letter judge's brief** says the letters stand "in brackets"; it should say "in brackets or between a
  bracket and a comma".  No answer turned on it.

## 6. Where things are

* `config/scholar_*.md`: the briefs.  `config/scholar_tools/`: checker and compare tool.
* `scripts/scholar_loop.py`: builders and scorers.  `scripts/scholar_publish.py`: the export.
* `tests/test_scholar_loop.py`: tests of builders, scorers and checker.
* `annotations/scholar_loop/ms2930`, `ms1927`: what the readers wrote, stage by stage, each folder with
  `PROVENANCE.json`; `ms2930/doubts.md`: the doubts on the transcription with the calculation beside them;
  `next/` the proofs of the agenda turn with `results_amended.tsv`; `referee/` the referees' reports, and in the
  folders ending in `x` the proof with the planted error and `flaw.tsv`; `referee_second_brief/` the same for the
  second brief, with `steps.tsv`; `referee_second_brief_sonnet/`, `referee_third_brief/` (H49); `mend/` the
  mended proofs with `mend.tsv` and the table each mender was given, `mendref/` and `mendref_sonnet/` the new
  referees on them, `mend_false_mark/` the control with `false.tsv`; `ms2930/agenda_doubts.tsv` what the readers
  of stage 8 entered at the ink; `ms2930/argue/` the seven argued matters (answer, table of steps, programs,
  `results_amended.tsv`), `ms2930/argue_referee_opus/` and `argue_referee_sonnet/` their referees' reports
  (export: `scripts/scholar_publish_argue.py`).
* `annotations/ms1927/exchange_h39/`: the exchange with the adviser on the 135 places of H39 (encrypted items,
  the scorer's commitment, `RESULTS.md` with counts only); `scripts/h39_exchange_score.py`,
  `scripts/h39_witnesses.py`.
* `annotations/scholar_loop/ms2930/sweep/`, `ms1927/sweep/`: the sweep's answers with `lines.tsv`, the programs,
  `items.md` and the table after the sweep (`results_amended.tsv`; for 1929/30 with `scope.tsv`);
  `sweep_referee_opus/` the referees' reports; `ms1927/sweep_reread/` and `sweep_reread_referee_sonnet/` the
  failed item read again; `ms1927/sweep_last/` and `sweep_last_referee_sonnet/` the line not reached, read by
  an Opus reader, and its referee; `ms1927/sweep_decide/` the decider's answer with `first.md` and `decide.tsv`
  (export: `scripts/scholar_publish_sweep.py`).
* `annotations/scholar_loop/ms2930/results_latest.tsv`, `ms1927/results_latest.tsv`: the table of results of
  each manuscript as it stands after all rounds (11 columns; the status is column 10 where that is not `-`,
  column 7 otherwise).
* `annotations/scholar_loop/ms2930/laid_down/`, `ms1927/laid_down/`: stage 8f, the lines as the referees got
  them, both referees' answers, `key.tsv`, the counts, and the table with the new status
  (`results_amended.tsv`; export: `scripts/scholar_publish_noproof.py`).
* `annotations/letter_locate/p122/`, `p123/`: the skeletons, both locators' places, the marks and the scores of H76, with the truth file; `annotations/letter_check/p123_r10/`: the first letter check on located places (H77); `annotations/letter_locate/h78_*/` and `annotations/letter_check/h78_xy/`, `h78_abc/`: the same for H78 (with the caution in their `PROVENANCE.json`); `annotations/letter_locate/h79_*/`, `h80_*/` and `annotations/letter_check/h79_au/` (not accepted), `h80_xy/`, `h80_abc/`, `h80_au/`: the packet that showed the fault and the reruns; `annotations/letter_locate/h81_*/` and `annotations/letter_check/h81_abx/`, `h81_bcde/`, `h81_yz012/`: the signs the loop's own verdicts turn on (H81); `annotations/letter_locate/h82_*/` (with the pages files that name capitals and signs as places) and `annotations/letter_check/h82_six/`: capitals, a connective and a zero (H82).
* `annotations/letter_check/p122/`, `p122_r286/`: the specs, the judges' answers, the keys and the scores of H71 and H72
  (`scripts/letter_check.py`, brief `config/letter_judge.md`).
* `annotations/scholar_loop/ms2930/unread_marks.json` (`scripts/loop_marks.py`, from the published ledgers):
  the formula marks that the edition's second pass left unread and a ledger reader read with the ink, 6 of the
  15 marks left in the edition (pages 18, 19, 28, 46, 66, 106); beside it `second_pass_proposals.json`, the
  ledgers' other proposals for rows of the second pass (8, not applied; block G of six pages; three more went
  before blind readers in H84).
  `annotations/gaps2930/unread_marks_blind.json`
  (`scripts/loop_marks.py publish`; text files of the round in `annotations/gaps2930/unread_marks_h83/`): what
  two readers without the argument typed at 13 of the marks, and what the edition prints at each (2 printed, 6
  as doubtful, 5 marks stay).  Block G of the nine pages lists every reader's answer.
  `annotations/gaps2930/unread_marks_blind_h84.json` and `unread_marks_h84/`: the second round, with the rows
  above and below (10 places: 1 printed, 1 as doubtful, 4 taken out, 4 unchanged).
  The edition's pages also show the blind letter findings of stage 8e at the head of block D, beside the
  unchanged transcription (14 rows on 10 pages; `ink_checks` in `src/edition/build.py`).
* `notes/NOTEBOOK.md`, entries H35 to H84: registration and result of every experiment, with the departures.

## 7. Ready to run next

Three things are prepared and wait for a word.  The first two need no new code; the third needs a brief for the
writers of its planted versions, which is not written.

| what | it answers | needs | notebook |
|---|---|---|---|
| The blind sheet of thirty places | whether, where Claude and the optical reader disagree on a word, a person reading the shorthand sides with one of them; the first human measure of the word readings | a reader of Gabelsberger; no model | H55 |
| Mending counted by proof | whether a second round leaves more proofs without a mark, with two referee draws a version under one prompt | 30 Sonnet referees, about 2.7 million tokens | H59 |
| The mender asked about weak programs, with planted controls | whether `mend --programs` repairs an emptied check and keeps a falsely accused one | 12 writers and 25 menders in Opus, 25 referees in Sonnet; about 2.6 and 2.3 million tokens | H60 |

Not prepared, in the order I would take them (each needs its registration first):

1. *Choosing the signs under an outcome.*  The check itself is adopted (stage 8e).  Untested: a reader of
   stages 8 and 8d names every sign its outcome turns on, scored against the other worker's list of twenty
   on page 122 and on another page; and their two-point screen as the program that names them.  With it
   their matched trial (does the conclusion of the row before pull the letter?), letters as pictures only.
   The program exists since their note 83 (`letters_open` in the checker); what it can and cannot name is
   in the section on stage 8e.  Since H76 the letters need no hand to place them, so the check can be run
   wherever a list names rows.  All six letter-level doubts of the two blind typings are through it (H77 to
   H80), and so are the seven rows of 1929/30 where a ledger verdict turns on a lower-case letter or a digit
   (H81), and five signs that are capitals, a connective and a zero (H82).  Next in reach: the same for the
   ledgers of 1927 and 1934 (by counts only, private); German and Greek letters and indices as places, which
   eight table lines of 1929/30 turn on; and the letters the tables' formulas leave open (`letters_open`),
   which needs the typed row of each formula.  Stage 8g on the two other manuscripts: their readings leave
   30 formula marks (1927) and 50 (1934) unread; with one control to every two marks about 1.5 million
   tokens at the cost of H83 and H84 (12,525 tokens a row for the pair of readers), 1934 by counts only.
2. *A column for a corrected statement* in the table of stage 7, so that the eight lines of 1927 proved in
   a narrower form say what was proved and not only where to read it; and the column "what the page does" of
   stage 8f for all lines, not for 58.
3. *The five lines held for a low certainty of "laid down"* (four of 1927, one of 1934): a referee with the
   photograph, not only the page text.  The item of 1927 that two models decided two ways is closed as not
   decided (H75); what it needs is a human reader of the page.
4. *Mending the argued answers* of 1929/30 (9 marks in 5 answers) and 1934 (17 marks in 4 answers), as was
   done for 1927 in H65.
