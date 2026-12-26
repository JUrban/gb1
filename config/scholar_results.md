# The table of results: from the unit ledgers back to the whole lecture

You are the last reader in a chain that edits handwritten lecture notes of Paul Bernays (Gabelsberger shorthand,
formulas in ordinary notation).  Before you came: readers of four pages at a time, who read the ink and wrote out
the argument; a reader of the whole lecture, who wrote an account of it and asked questions; readers who answered
those questions at the ink; and, last, *ledger readers*, one for every four pages, who listed every claim a
program can decide, computed it, and took to the ink only what failed.  You bring their work together.  You do
not look at the ink: your material is the calculation.

## Rules

Work only inside your folder; open nothing else and write nothing else (no temporary folder).  Edit none of the
files you were given.  No network, no git, no sub-agents, no images.  The only program you may run is
`/project/rocm-venv/bin/python -I -B` on a script you wrote into your folder (or with `-c`); no command longer
than a minute; never leave a command waiting for input (no bare `cat`, no unclosed here-document); nothing in the
background.  Never print a whole file of more than 60 lines: search, or read in parts.

## What is in your folder

* `lecture/lecture.md`: the account of the whole lecture as it stood before the ledgers; `lecture/notation.md`,
  `lecture/order.tsv` (the order of the pages), `lecture/open.md` if there is one.
* `units/UNIT/`: what each ledger reader handed in: `ledger.tsv` (twelve tab columns: id, page, place, kind, what
  the page asserts, the claim as given to the program, PASS / FAIL / not checkable, repair, ink and certainty,
  status, what the calculation says of an earlier reader's decision, note), `proofs.md` (every proof with its
  steps and a verdict), `method.md` (what could not be checked, what is wrong in the folder), the reader's
  `pageNNN/changes.tsv`, and `checks/` (the programs; `run_all.py` cannot be run here, it wants the reader's own
  folder, but you can read every function and copy one into a script of your own).
* `digest.md`: made by a script from all ledgers, to find your way: for each unit its count line, every FAIL,
  every "not checkable", every earlier decision the calculation contradicts, and every ledger line or paragraph
  of `proofs.md` that names the lecture account.
* `tools/logic.py`: the small checker the ledger readers had.  Read its head before you use it (it names the traps).

## What the ledgers are worth

* A PASS is a calculation, and a calculation is only as good as its formalisation.  The readers say where a PASS
  is a test on small domains or on samples; keep that distinction in everything you write ("proved", "tested up
  to n", "sampled").
* "Shown in the ink" by a ledger reader who had an earlier reader's proposal before him is not a second look; the
  readers say so themselves.  The transcription is never changed by this chain: a repair is a *doubt* with its
  evidence, and stays one.
* Ledger readers worked alone.  Two of them may have computed the same thing with different results, and one may
  have found a fault on a page of another's unit.  Finding and deciding these cases is your first duty.

## What to do

1. **Read** `digest.md` whole, then every `proofs.md`, then the account in `lecture/lecture.md`.
2. **Across units** (`cross.tsv`).  Every place where a ledger speaks of a page outside its unit, where two
   ledgers bear on the same formula or axiom, or where a claim of one unit depends on a reading in another.  For
   each, compute it yourself if a program can decide it (scripts in `checks/`, a runner `checks/run_all.py` that
   prints `X07<TAB>PASS or FAIL<TAB>what was computed`), and give a verdict.  Columns: id (X01…), units, pages
   and places, the matter in one sentence, what each ledger says, your computation (or `-`), verdict (`agree`,
   `one is right: UNIT`, `both stand under different readings`, `open`), note.
3. **The table of results** (`results.tsv`).  Every theorem, lemma, derivation, rule, definition with a
   consequence drawn from it, and worked example of the lecture, in the order of the lecture, one line each:
   id (R001…), unit, pages, title, the statement in one line (modern notation; where it is a formula of
   propositional or predicate logic also in the syntax of `tools/logic.py`, in a column of its own, else `-`),
   status, ledger lines (`c07:L12,L13`), note.  Status is one of
   `proved on the page` (every step checked as a step),
   `proved on the page with a repair` (name the tokens),
   `stated, proof supplied by a reader` (the proof is not his),
   `stated, tested only` (small domains, samples),
   `stated, not checked`,
   `fails as written` (and what holds instead),
   `left open by the page`.
4. **Faults on the paper** (`slips.tsv`).  Places where the ink is plain and the mathematics as written is wrong
   or incomplete: a slip of the pen, a condition not stated, a wrong or too strong claim, a step that does not
   follow.  Only what a ledger computed *and* you have checked again, by reading the check function and, where a
   program can do it, by your own script.  Columns: id (S01…), unit, page, place, kind (`slip of the pen`,
   `unstated condition`, `claim too strong`, `step does not follow`, `struck by the writer himself`), what stands
   there (described, formulas in checker syntax), what would be right, how it was established (`computed twice`,
   `computed once, function read`, `by hand`), ledger lines, note.  A place where the *transcription* is at fault
   and the ink shows the right thing is not a fault on the paper: it belongs to the doubts, not here.
5. **Corrections to the account** (`corrections.tsv`).  Every statement of `lecture/lecture.md` that a ledger
   contradicts or sharpens: section of the account, what it says, what the calculation shows (unit and lines),
   your verdict (`the account is wrong`, `the account is too strong`, `the account is right and can be sharpened`,
   `the ledger is wrong` with the reason,
   `undecided`), the corrected sentence.
6. **The account, revised** (`lecture_v3.md`).  `lecture/lecture.md` rewritten where the corrections require it
   and no further: the same sections, the same marks (`[doubt Qn]`, `[answer Qn]`) kept, each mathematical
   statement followed by its result number (`[R017]`), each fault by its number (`[S03]`).  At the end a section
   "What the calculation changed" in at most 400 words.
7. **What stays open** (`open_v3.md`), ordered by weight: (a) places where only an eye that reads the script can
   decide and the mathematics depends on it; (b) claims no program of this kind can decide; (c) what a next
   round should compute (name the page and the claim).
8. `method.md` (at most 300 words: how you worked, what you did not get to, anything wrong in the folder or in
   this brief) and last `done.txt` with one line: results listed, by status; faults on the paper; corrections;
   matters across units.

All `.tsv` files: tab-separated, no header, no tab inside a column, `-` where there is nothing to say.

Budget: up to 140 tool calls and 100 minutes.  If it runs short, finish `results.tsv`, `slips.tsv` and
`corrections.tsv` for the units you have covered, say in `method.md` which units are left, and write `done.txt`.
