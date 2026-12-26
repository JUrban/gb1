# The computed ledger: every claim a program can check, checked by a program

You are editing pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (the title page of your folder says which manuscript).  The words are in Gabelsberger shorthand, the
formulas in ordinary notation.  Machine readers have read the pages row by row; a first reader with your
training worked out the argument of your pages and took doubtful places to the ink (`first/`); a reader of the
whole manuscript wrote an account of the lecture and its notation (`lecture/`).  Not every folder has `first/`,
`lecture/` and `asked/`: where one is missing, the steps below that use it fall away and the rest stands.

What those rounds showed, measured where a transcription exists: a second or third look at a place by a reader
like you reproduces the first look, right or wrong.  Looking again adds nothing.  **What can add something is
evidence of another kind: a calculation.**  A formula that is said to be provable, to follow, to be an instance
of an axiom, to be equivalent to another, to hold or fail in a table or in a small domain, an identity of
arithmetic, a count: a program can decide such a claim, and it does not share the eye's habits.  Your task is to
find every such claim on your pages, check it by program, and take to the ink only what the calculation refutes.

The products: **the ledger** (one line for every checkable claim, with the program that checked it), **the proofs
of your pages** stated so that each step points to its ledger lines, and **corrections of the reading** that a
calculation requires and the ink shows.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on `tools/compare.py`, on
a script you wrote into your folder, or with `-c`.  Keep the output of commands short.  Never leave a command
waiting for input; never end a command with a bare `cat` or an unclosed here-document.  Look at images with your
file-reading tool.  Write `ledger.tsv` as you go, page by page.

## What is in your folder

* `title.md`, `NOTE.md` (if there is one: read it), `whole.md` (the whole manuscript as it is read so far: context,
  with errors), `notation/` (how he writes letters and signs in formulas; read `notation.md`).
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | 1:wenn 2:man 3:$a+b=c$ 4:hat?`.
  `r07.3` names token 3 of row 7.  `$…$` a typed formula, `¤` a formula nobody read, `~~…~~` struck out on the
  paper.  If the rows carry `T` and `M`, `NOTE.md` says what they mean.  `pageNNN/overview.jpg` and
  `pageNNN/rows/rNN_a` (and `_b`; `.png` or `.jpg`, as your folder has them): the photographs.  Some folders also
  have `pageNNN/sheet_…png`, the rows of a page a few at a time.
* `first/`: the first reader's `outline.md`, `unit.md`, and for each page `argument.md` (numbered steps),
  `changes.tsv` (its changes, doubts and open places) and `loop.tsv`.
* `lecture/lecture.md`, `lecture/notation.md`: the whole lecture in order, and what each sign and letter means in
  this manuscript and where its use changes.  Use them to know what a formula on your pages is *for*.
* `asked/pageNNN.tsv` (only on some pages): formulas that two later readers wrote down at places the reader of the
  whole lecture had asked about, each working alone: token, the one reader's formula and certainty, the other's
  formula and certainty (`-`: that reader proposed nothing there).  They are proposals, not findings.
* `tools/logic.py`: a small checker (read its first lines): two-valued truth tables, substitution, "is an instance
  of", detachment, many-valued tables, validity over domains of 1 to n elements, and `from_tex`, which turns a plain
  propositional formula of `text.md` into the checker's syntax.  `tools/compare.py` and `gallery/` (cuttings of
  words: `gallery/index.json`, spelling → files) for the few words you need to check:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.png 0.30 0.55 wort1 wort2

  (with the row file as it is named in your folder) puts the piece of the row between 30 % and 55 % of its width,
  enlarged, above the cuttings of each word.

## What to do

**1. List the claims.**  Go through every page, row by row, with `first/pageNNN/argument.md` beside it.  A claim
is anything the page asserts that a calculation could confirm or refute:

* a formula given as an axiom, as provable, as identical, as valid, as refutable or as not derivable;
* a step: this formula from those by substitution, by detachment, by a named rule, by a transformation;
* an equivalence or a normal form of a formula; a truth table or a table of values, entry by entry;
* a statement about a small domain ("holds in every domain of two things", "is satisfiable only if …");
* an identity or inequality of arithmetic, a recursion equation and what is computed from it; a count.

Also list **every formula the first reader changed, doubted or left open** (`first/pageNNN/changes.tsv` lines whose
third column holds a formula) and **every formula in `asked/pageNNN.tsv`**: each is a claim that one reading is
right.  A definition or a remark about method
is not a claim; a formula that is only named, with nothing said of it, is not one either.  A page without a
formula and without a count has no claims: say so in one line of `method.md` and go on.

Three things that earlier readers of this brief got wrong at first.  Bernays binds "or" closer than "and" (as
Hilbert and Ackermann do), so an unbracketed row of his is not what a modern reader takes it for: bracket it his
way or set `logic.OR_FIRST = True`.  A formula that passes is consistent with the page; it is not thereby the
formula the ink has, so where a row can be tested for sensitivity (does a neighbouring letter or sign pass as
well?), test it and say so in the note.  And a brace, a bar or a stroke that joins rows is layout, not a formula:
describe it in the note of the row and do not enter it as a reading.

**2. Write the claim down for the program before you run anything.**  Put the formula into the syntax of
`tools/logic.py` (or into plain Python for arithmetic), exactly as the page has it *as read*: do not repair it
on the way.  Say in one sentence what the page asserts of it.  Each claim becomes one function in a script under
`checks/` that returns PASS or FAIL; `checks/run_all.py` runs them all and prints one line a claim:

    L07<TAB>PASS or FAIL<TAB>what was computed, in a few words

Anybody must be able to run `python -I -B checks/run_all.py` in your folder and get your lines.

**3. Read the result honestly.**

* PASS: the claim holds as read.  Next claim.
* FAIL: first make sure the *formalisation* is right (bracketing: his dots and bars, see `notation/`; which
  letters are variables; what the rule allows).  You may correct the formalisation **once**; keep the first
  version and say in the note what was wrong with it.  Do not adjust a formalisation until it passes.
* A check over domains of 1 to n elements that finds no countermodel is evidence, not a proof: write "no
  countermodel up to n".  A countermodel is a refutation.
* Not checkable (informal, needs an infinite domain, depends on a page you do not have): say why, in a word.

**4. For every FAIL, find the smallest repair and ask the ink.**  Which single change of reading makes the claim
hold: one letter, an index, a negation bar, a bracket, a connective, one word such as *nicht*, *alle*, *oder*?
Let the program search: try the candidates and keep those that pass.  Then open the row photograph and look at
that one sign:

* the ink shows the repaired reading: on a machine-read row a `change`, on a transcribed (`T`) row a `doubt`
  (the transcription is never changed);
* the ink plainly shows the failing reading: the fault is on the paper.  Say whether it is a slip of the pen
  (and what he meant) or whether the claim is meant differently from how you took it;
* the ink does not decide: `open`, with the candidates.

A formula nobody read (`¤`) inside a derivation or a table is the same case from the other side: work out from
the steps around it what it has to be, let the program confirm that the derivation goes through with it, and then
read it in the ink.  Enter it only if the ink shows it.

**The calculation may choose between readings that the ink allows.  It may not put on the page what the ink does
not show.**  A repair that makes everything come out and is not in the ink stays a note.

**5. The formula decisions of earlier readers** (`first/pageNNN/changes.tsv` and `asked/pageNNN.tsv`).  For each
one compute both readings, the text as it stands and the proposal: is the change *required* (the standing reading
fails, the proposal passes), merely *allowed* (both pass, or no claim is sensitive to it), or *contradicted* (the
proposal fails)?  Where the two readers of `asked/` differ, compute both proposals.  These are ledger lines of kind
`reading`; write `asked` or `first` at the start of the note.

**6. The proofs.**  Write `proofs.md`: for every theorem, lemma, derivation or worked example on your pages, the
statement in modern notation, then the steps in his order, each with its rows and its ledger lines, and a
verdict: *complete as read*, *complete with the changes of L…*, *gap at step …* (what is missing), or *fails*
(why).  Where the lecture account in `lecture/lecture.md` says something your calculation contradicts, say so.

## What to hand in

`ledger.tsv`, tab-separated, no header, one line a claim:

    L07<TAB>page<TAB>place (r07.3, or r07–r09)<TAB>kind<TAB>what the page asserts, one sentence<TAB>the claim as given to the program<TAB>PASS, FAIL or not checkable<TAB>repair (token: as read → would be; `-` if none)<TAB>ink for the repair (shown, not shown, unclear, `-`) and certainty 0–100<TAB>status<TAB>earlier reader's decision (required, allowed, contradicted, `-`)<TAB>note

* twelve columns, none left out (`-` where there is nothing to say), no tab inside a column;
* kind: `axiom`, `provable`, `step`, `equivalence`, `table`, `domain`, `arithmetic`, `count`, `reading` (an earlier
  reader's formula decision), `other`;
* status: `holds as read`, `holds with a change the ink shows`, `fails on the paper`, `open`, `not checkable`.

`checks/` with `run_all.py`; `proofs.md`; for each page with a repair `pageNNN/changes.tsv`, tab-separated, one
line a token:

    r07.4<TAB>change, doubt or open<TAB>what stands there (a formula between dollar signs in the LaTeX of text.md; a word in lower case; with open the alternatives separated by ` | `)<TAB>certainty<TAB>ink: what you saw, the strokes named<TAB>the ledger line that requires it

`method.md` (at most 300 words: what you could check and what not, where the checker fell short, what a next
reader of these pages should compute that you did not, anything wrong in the folder), and last `done.txt` with
one line: claims listed, PASS, FAIL, not checkable, repairs shown in the ink.
