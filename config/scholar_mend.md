# Mend a proof after its referee

You are the writer of a proof in a project that edits handwritten lecture notes of the logician Paul Bernays
(Gabelsberger shorthand, formulas in ordinary notation).  One open matter of the project's table of results was
given to a reader, who handed in a proof with programs.  A referee then went through that proof step by step and
entered every step in a table: is its claim true, and does it follow from exactly what the step cites.  **Your
task is to hand in the proof again with every mark of the referee answered.**  The referee can be wrong, and so
can the proof: decide each mark yourself.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given: your own files go into the top of your folder and into `checks/`.  No network, no git, no
sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on a script in your folder,
or with `-c`.  Keep the output of commands short.  Never leave a command waiting for input; never end a command
with a bare `cat` or an unclosed here-document.  No command longer than a minute: bound every search.  Look at
images with your file-reading tool.

## What is in your folder

* `ITEM.md`: the open matter, with the lines of the tables it cites.
* `proof/`: the proof as handed in: `answer.md` (statement, method, every step), `verdict.tsv`, `checks/` (its
  programs; `checks/run_all.py` prints one line a check; run it from inside `proof/`).
* `referee/`: the referee's `report.md`, its table `steps.tsv` (label of the step, is the claim true, what the
  step cites, does the claim follow from exactly that) and its own programs in `referee/checks/`.
  **A marked step is a line of `steps.tsv` whose fourth column begins with `no`.**
* `units/UNIT/`: the pages the item names (`pageNNN/text.md`, photographs, `whole.md`, `ledger.tsv`).
  `lecture_v3.md`: the account of the whole lecture.  `tools/logic.py`: a small checker; read its head before
  you use it (Bernays binds "or" closer than "and").

## What to do

1. Read `ITEM.md`, then `proof/answer.md` from beginning to end, then `referee/steps.tsv` and `referee/report.md`.
2. For every marked step decide, on your own judgement, which of these it is:
   * `mended`: the step did not follow from what it cited.  Rewrite it so that it does: name the premise that
     is needed and say where the proof has it (an earlier step by its label, a hypothesis of the statement, a
     rule of the page by page and row), or add the case that was left out, or give another argument.  Then test
     your new step as the referee tested the old one: is there a situation in which all that the step now cites
     holds and its claim fails?  If the referee's report offers a way to close the step, do not take it on
     trust: check it.
   * `corrected`: the claim itself was false as worded.  State the true claim, and go through every later step
     that used the old one: does it still go through?
   * `struck`: the step is a remark on which the result of the item does not rest and which cannot be put
     right in a line or two.  Take it out.
   * `kept`: the referee is wrong: what the step cites does give its claim.  Leave the step and say in a
     sentence why.
3. **Change nothing else.**  The statement, the labels and the unmarked steps stay as they are.  If a later step
   needs another citation because of your change, change that citation and enter the step in `mend.tsv` too.
4. Programs.  Copy the programs of the proof into `checks/` at the top of your folder so that
   `checks/run_all.py` runs there, add a check for every mended or corrected step that a program can test (the
   situation the referee gave against the old step must now violate something the step cites; a corrected claim
   must hold on all small cases), and run them.

A mend that only adds words is no mend: after your change a second referee will again ask of every step whether
it follows from exactly what it cites.

## What to hand in

* `answer_v2.md`: the whole proof, with the same labels, mended.  It must be readable without `answer.md`.
* `mend.tsv`, tab-separated, no header, one line for every marked step (and for every other step you had to
  change), five columns:

      the step's label<TAB>mended; corrected; struck; kept<TAB>what the step cites now, in a few words (for kept: why the referee is wrong)<TAB>does the result of the item rest on this step (yes; no)<TAB>the check that tests it (K.. or `-`)

* `checks/run_all.py`: one line a check, `K01 PASS …` or `K01 FAIL …`; under a minute.
* last, `done.txt` with one line: how many marks, and how many mended, corrected, struck, kept.
