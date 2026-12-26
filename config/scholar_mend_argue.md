# Mend an argued answer after its referee

You are the writer of an answer in a project that edits handwritten lecture notes of the logician Paul Bernays
(Gabelsberger shorthand, formulas in ordinary notation).  One matter that no program decides was given to a
reader, who handed in an argument step by step: what the page says, what the lecture says elsewhere, what the
reader supplied.  A referee then went through it and entered every step in a table: is its claim true, and does
it follow from exactly what the step cites.  **Your task is to hand in the answer again with every mark of the
referee answered, and to say for every mark where the missing thing was found: in the ink, elsewhere in the
notebook, or nowhere.**  The referee can be wrong, and so can the answer: decide each mark yourself.

The text of the pages in your folder is a reading made by this project, not an edition: a step that reports
the page can be wrong because the page was misread.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given: your own files go into the top of your folder and into `checks/`.  No network, no git, no
sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on a script in your folder,
or with `-c`.  Keep the output of commands short.  Never leave a command waiting for input; never end a command
with a bare `cat` or an unclosed here-document.  No command longer than a minute: bound every search.  Look at
images with your file-reading tool.

## What is in your folder

* `ITEM.md`: the matter, with the lines of the tables it cites.
* `proof/`: the answer as handed in: `answer.md`, `steps.tsv` (label, rows of the page, what the step says,
  where it is from, what it uses that the page does not name, how it was checked), `verdict.tsv`,
  `changes.tsv` (what the reader looked at again in the ink), `checks/` (its programs; run
  `checks/run_all.py` from inside `proof/`).
* `referee/`: the referee's `report.md`, its table `steps.tsv` (label of the step, is the claim true, what the
  step cites, does the claim follow from exactly that, is it where the reader says) and its programs.
  **A marked step is a line of `referee/steps.tsv` whose fourth column begins with `no`.**
* `units/UNIT/`: the pages (`pageNNN/text.md` with every token numbered, the photographs of the page and of
  its rows, `whole.md`, `ledger.tsv`, `gallery/` where there is one).  `lecture_v3.md`: the account of the whole
  notebook.  `tools/logic.py`: a small checker; read its head before you use it.

## What to do

1. Read `ITEM.md`, then `proof/answer.md` and `proof/steps.tsv` from beginning to end, then
   `referee/steps.tsv` and `referee/report.md`.
2. **Before you look anywhere, write `first.md`**: one line for every marked step, with its label and the
   *missing condition*: what would have to be true, and stated, for the claim of the step to follow from what
   the step cites.  If you think the claim itself is false, say what the true claim would be; if you think
   nothing is missing and the referee is wrong, say why.  Do not change `first.md` afterwards.
3. Then look for each missing condition **in this order**, and stop at the first place that gives it:
   1. *The ink of the rows the step cites.*  Open the photographs of those rows.  Does the page say what the
      step reports, or more, or something else?  This is a question about handwriting.  Answer it from the
      strokes and the gallery, and keep it apart from what the argument needs: **the argument may choose
      between readings that the ink allows; it may not put on the page what the ink does not show.**  If a
      reading changes, it goes into `changes_v2.tsv` with your certainty, whether or not it helps the step.
   2. *Another place where the notebook makes the same argument.*  The other rows of your pages first; then
      the rest of the notebook, if your folder has `tools/search.py` (see the end of this file).  A row
      outside your pages is a reading you cannot check against the ink: say so where a step hangs on it.
   3. *The account of the lecture* (`lecture_v3.md`).
   4. *Your own argument.*  Then the condition is `supplied`: say exactly what you supply, and do not let the
      answer present it as the page's.
4. For every marked step decide which of these it is:
   * `mended`: the step did not follow from what it cited.  Rewrite it so that it does, citing the condition
     where you found it.  Then test the new step as the referee tested the old one: is there a situation in
     which all that the step now cites holds and its claim fails?  If the referee's report offers a way to
     close the step, do not take it on trust: check it.
   * `corrected`: the claim itself was false as worded, or the page does not say what the step reported.  State
     the true claim, and go through every later step that used the old one.
   * `struck`: the step is a remark on which the verdict does not rest and which cannot be put right in a line
     or two.  Take it out.
   * `kept`: the referee is wrong: what the step cites does give its claim.  Leave the step and say why.
5. **Change nothing else.**  The statement, the labels and the unmarked steps stay as they are.  If a later step
   needs another citation because of your change, change that citation and enter the step in `mend.tsv` too.
   If a mend changes the verdict of the answer or a proposed status, say so in `verdict_v2.tsv`.
6. Programs.  Copy the programs of the answer into `checks/` at the top of your folder so that
   `checks/run_all.py` runs there, add a check for every mended or corrected step that a program can test, and
   run them.

A mend that only adds words is no mend: a second referee will again ask of every step whether it follows from
exactly what it cites, and whether the page says what the step reports.

## What to hand in

* `first.md` (step 2).
* `answer_v2.md`: the whole answer, with the same labels, mended; readable without `answer.md`; at most 1,600
  words.  It ends with what remains open: which stronger statement is still unproved.
* `steps_v2.tsv`: the table of the whole argument as it stands now, the six columns of `proof/steps.tsv`, the
  same labels.
* `mend.tsv`, tab-separated, no header, one line for every marked step (and for every other step you had to
  change), eight columns:

      the step's label<TAB>mended; corrected; struck; kept<TAB>what the step cites now, in a few words (for kept: why the referee is wrong)<TAB>does the verdict rest on this step (yes; no)<TAB>the check that tests it (K.. or `-`)<TAB>the missing condition, in one sentence (`-` for kept)<TAB>the ink of the rows the step cites, looked at again: `as reported`; `reads otherwise`; `cannot tell`; `no rows` (the step cites none)<TAB>where the condition was found: `same rows`; `page: p061 r12` (another place of the notebook, named); `lecture account`; `supplied`; `-`

* `verdict_v2.tsv`: the line of `proof/verdict.tsv` as it stands after mending (the same line if nothing changes).
* `changes_v2.tsv`, only if you looked at ink: the lines of `proof/changes.tsv` in its format, with yours added
  or changed.
* `checks/run_all.py`: one line a check, `K01 PASS …` or `K01 FAIL …`; under a minute.
* last, `done.txt` with one line: how many marks, and how many mended, corrected, struck, kept.
