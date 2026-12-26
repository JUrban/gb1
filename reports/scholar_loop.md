# The scholar loop: meaning and ink, with a calculation between them

*26 December 2026.  Experiments H35 to H44 of `notes/NOTEBOOK.md`.  Model of every reader: `claude-opus-5-6`,
run as a sub-agent with one folder, no network.  Products: `annotations/scholar_loop/` (1927 notebook and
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

Read together: **this family of readers is one witness for the shorthand.**  It reads reproducibly, errors
included; it is not led astray by an argued question; it does not find its own wrong words.  What the loop adds
lies elsewhere: the argument of every page written out, an account of each lecture with its notation, questions
to the ink that come from the mathematics, a ledger of every claim a program can decide, the list of places where
a typed or read formula cannot stand, a table of results with what is known of each proof, and the places where
the writer himself slipped.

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
| 8 | doubts list | | `doubts` | a table: place, both arms' readings, the calculation | |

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
nothing more.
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
# 8. the doubts list and the export
scholar_loop.py doubts --questions SYN/questions.tsv --judge J --informed Q --plain QP --ledger LED --md … --tsv …
python scripts/scholar_publish.py
```

Each folder a builder makes is complete and closed: the reader needs nothing else, and what a reader is not to
see (a key, a planted formula's original, another reader's answer) is never in it.  A stage that tests something
is registered in the notebook with its expectation and decision rule before a reader is started.

## 4. Cost

Tokens as the completion notices count them (a lower bound on what is billed), `claude-opus-5-6`:

@@TOKENS@@

For a manuscript of 120 pages (30 units) the stages that are kept cost about: units 9.5 million, whole lecture
0.2, questions in two arms 5.1, false-question control 1.6, ledger 3.8, ledger control 1.2, results 0.15 to
0.4: about 21 million tokens.

## 5. Known flaws, and what the next run should change

* **One witness.**  Everything a reader "shows in the ink" is the testimony of one family.  The marks say so
  (*read alike twice*; *required by calculation and shown in the ink*).  A sample of the marked places should go
  to someone who reads the script.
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

## 6. Where things are

* `config/scholar_*.md`: the briefs.  `config/scholar_tools/`: checker and compare tool.
* `scripts/scholar_loop.py`: builders and scorers.  `scripts/scholar_publish.py`: the export.
* `tests/test_scholar_loop.py`: tests of builders, scorers and checker.
* `annotations/scholar_loop/ms2930`, `ms1927`: what the readers wrote, stage by stage, each folder with
  `PROVENANCE.json`; `ms2930/doubts.md`: the doubts on the transcription with the calculation beside them.
* `notes/NOTEBOOK.md`, entries H35 to H44: registration and result of every experiment, with the departures.
