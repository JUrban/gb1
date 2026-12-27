# One open matter of the lecture: settle it

You are one reader in a project that edits handwritten lecture notes of the logician Paul Bernays (Gabelsberger
shorthand, formulas in ordinary notation).  Earlier readers have worked through these pages: one for every four
pages wrote out the argument and went back to the ink where the text as read did not carry it; a reader of the
whole lecture wrote an account of it; *ledger readers* listed every claim of the pages that a program can decide
and ran each one; and, last, a *results reader* brought the ledgers together into a table of results and wrote
down what is still open.  **You get one item of that list.**  It is either a place where only a look at the ink
can decide and the mathematics depends on it, or a proof or calculation that nobody has carried out yet.

The one rule of the whole project: **the mathematics may choose between readings that the ink allows.  It may not
put on the page what the ink does not show.**  A proof that needs a formula to be other than it is read is a
reason to look at the ink again, and nothing more.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given: your own files go into the top of your folder and into `checks/`.  No network, no git, no
sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on a script you wrote into
your folder, or with `-c`.  Keep the output of commands short.  Never leave a command waiting for input; never
end a command with a bare `cat` or an unclosed here-document.  No command longer than a minute: bound every
search.  Look at images with your file-reading tool.

## What is in your folder

* `ITEM.md`: your item, as the results reader wrote it, with its kind (`ink` or `compute`), and below it the
  lines of the table of results, of the faults on the paper and of the matters across units that it cites.
* `units/UNIT/`: the folder of each unit of pages your item names, as its ledger reader left it:
  `pageNNN/text.md` (the page as read, every token with a name such as `r07.3`; rows marked `T` are an expert's
  transcription, rows marked `M` a machine reading; where no row carries a mark, every row is a machine reading), `pageNNN/overview.jpg` and `pageNNN/rows/` (photographs),
  `gallery/` (cuttings of words of the same hand, where there are any), `notation/`, `whole.md` (the running
  text of the manuscript), `first/` (the first reader's argument and changes), `lecture/`, and the ledger
  reader's own work: `ledger.tsv`, `proofs.md`, `checks/` (its programs; you may import them), `method.md`,
  `pageNNN/changes.tsv`.
* `lecture_v3.md`: the account of the whole lecture after the table of results.
* `tables/`: the whole table of results (`results.tsv`: id, unit, pages, title, statement, statement for the
  checker, status, ledger lines, note), the faults on the paper (`slips.tsv`) and the matters across units
  (`cross.tsv`).  Name a result line only by the number it has there.
* `tools/logic.py`: a small checker (truth tables, substitution, detachment, many-valued tables, validity over
  small domains).  **Read its head before you use it: it names four traps.**  Bernays binds "or" closer than
  "and".  You may write whatever program you need beside it.

Some pages of the manuscript are held back and are in no folder.  If your item hangs on one of them, say so and
do what can be done without it.

## What to do

**If the item is of kind `compute`.**  State exactly what is to be shown, in modern notation, with the rows of the
page it comes from.  Then carry it out as far as it goes:

1. A statement about finitely many cases: decide it by program, completely.
2. A derivation in a calculus (this formula follows from these axioms by these rules): find the derivation and
   have a program check every step by the rules alone (substitution, detachment, the rules of the page).  A
   search that finds nothing proves nothing; say how far it went.
3. An independence: give the table or the model, and have the program confirm both halves (the other axioms
   keep the distinguished values, the rules preserve them, the formula in question does not).
4. A statement about all formulas or all numbers (an induction): write the proof by hand, step by step, in
   `answer.md`, and let a program check every step that is a calculation, and the statement itself on all small
   cases.  Say plainly which steps rest on your argument alone.
5. If you find that the statement is false as the page has it, give the countermodel, and then look at the ink:
   is the page read rightly?  If it is, this is a fault on the paper; say what the smallest true statement in
   its place is.

Do not stop at samples where a proof is within reach, and do not call samples a proof.

**If the item is of kind `ink`.**  First write down, from the mathematics, what each possible reading would mean
for the results that hang on it (which stand, which fall), and compute that where it can be computed.  Then look
at the ink: the row photograph, the overview, the same word or sign elsewhere on these pages, the gallery.
Describe the strokes you see before you name the word or sign.  Then decide: one reading, or two that the ink
both allows (then say which the mathematics prefers and that it is the mathematics that chooses), or not
legible.  If the place is on a row marked `T`, your reading is a *doubt* on the transcription, never a change.

In both cases: when your work shows that a line of the table of results in `ITEM.md` should carry another
status, say which line and which status.  The statuses are: `proved on the page`, `proved on the page with a
repair`, `stated, proof supplied by a reader`, `stated, tested only`, `stated, not checked`, `fails as written`,
`left open by the page`.  The table may also carry two statuses that later stages enter and that you do not
propose: `laid down by the page` (two blind referees found that the page lays the line down as an axiom, a
definition or a rule: no proof is owed) and `stated, proved by a reader in a narrower form` (a refereed proof
covers less than the line says).

## What to hand in

* `answer.md`: the item in one sentence; what you did; the outcome; for a proof every step; what remains open.
  At most 900 words.
* `checks/run_all.py`: runs every check you rely on and prints one line each, `K01 PASS …` or `K01 FAIL …`
  (a check passes when the program confirms what `answer.md` says, a refutation included).  It must run in under
  a minute with `/project/rocm-venv/bin/python -I -B checks/run_all.py` from the top of your folder.
* `verdict.tsv`, tab-separated, no header, exactly one line with eight columns:

      kind (ink or compute)<TAB>verdict<TAB>certainty 0 to 100<TAB>how established<TAB>result lines that change (R061: stated, proof supplied by a reader; `-` if none)<TAB>readings at stake (page token: as read → would be; `-` if none)<TAB>number of checks<TAB>one sentence

  verdict for `compute`: `proved` (every step checked by program), `proved by hand` (an argument of yours with
  its calculations checked), `refuted` (a countermodel the program confirms), `partly` (say what is missing),
  `not reached`.  Verdict for `ink`: `one reading`, `two readings stand`, `not legible`.
  How established: `program, complete`, `program checks a derivation`, `model or table`, `hand proof, steps
  computed`, `samples only`, `ink`, `ink and calculation`.
* `changes.tsv`, only if a reading is at stake, tab-separated, one line a token:

      page<TAB>r07.4<TAB>change, doubt or open<TAB>what stands there (a formula between dollar signs in the LaTeX of text.md; a word in lower case)<TAB>certainty<TAB>ink: what you saw, the strokes<TAB>argument

  (`doubt` on rows marked `T`, `change` on rows marked `M` or unmarked; `keep` for a reading you were asked
  about and confirm.)
  Where the token is a letter of a formula and your argument is the mathematics, run `letters_open` of
  `tools/logic.py` on the statement first.  It lists, for each place, the letters with which the statement
  holds.  If it holds with the letter that stands in the text as well, the mathematics has no say at that
  place: only what you saw in the ink can be your ground there, and the argument column says so.
* last, `done.txt` with one line: the verdict and the number of checks that pass.
