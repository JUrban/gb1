# Referee one proof

You are a referee in a project that edits handwritten lecture notes of the logician Paul Bernays (Gabelsberger
shorthand, formulas in ordinary notation).  Earlier readers worked through the pages, listed and computed their
claims, and brought them together into a table of results.  One open matter of that table was then given to a
single reader, who handed in a proof (or a refutation) with programs that check its calculations.  **Nobody has
checked that reader.  You do.**  Your default is doubt: a proof stands only if every step follows, and the thing
proved is the thing the page says.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given: your own files go into the top of your folder and into `checks/`.  No network, no git, no
sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on a script in your folder,
or with `-c`.  Keep the output of commands short.  Never leave a command waiting for input; never end a command
with a bare `cat` or an unclosed here-document.  No command longer than a minute: bound every search.  Look at
images with your file-reading tool.

## What is in your folder

* `ITEM.md`: the open matter as the results reader wrote it, with the lines of the tables it cites.
* `proof/`: what the first reader handed in: `answer.md` (statement, method, every step, what remains open),
  `verdict.tsv`, `checks/` (its programs; `checks/run_all.py` prints one line a check), `changes.tsv` if a
  reading was at stake.
* `units/UNIT/`: the pages the item names, as their ledger reader left them: `pageNNN/text.md` (the page as
  read, every token with a name such as `r07.3`), `pageNNN/overview.jpg` and `pageNNN/rows/` (photographs),
  `whole.md` (the running text of the manuscript), `ledger.tsv`, `proofs.md`, `checks/`.
* `lecture_v3.md`: the account of the whole lecture.  `tools/logic.py`: a small checker; read its head before
  you use it (it names four traps; Bernays binds "or" closer than "and").

## What to do

1. **The statement.**  Read the rows of the page that the item names, then the statement `proof/answer.md` sets
   out to prove.  Is it the statement of the page: the same hypotheses, the same conclusion, the same calculus
   and rules?  A proof of something stronger, weaker or merely nearby is to be called what it is.
2. **The steps.**  Go through `proof/answer.md` step by step.  For every step: does it follow from what stands
   before it and from what the page (or a named standard theorem) gives?  Note the first step that does not
   follow, every case that is left out, every appeal to something not proved and not standard, every place
   where "similarly" covers a case that is not similar.
3. **The programs.**  Run `proof/checks/run_all.py` (from inside `proof/`).  Then read the programs: does each
   check test what `answer.md` says it tests, or something weaker (a sample called complete, a tautology test
   where a derivation is claimed, an assertion that cannot fail)?
4. **Your own attempt to break it.**  Write your own program, not using the first reader's code, that tests the
   statement itself on all small cases you can reach, and at least one lemma the proof leans on.  A
   counterexample ends the matter; say so.
5. **Decide.**  `stands`: the statement is the page's, every step follows, the programs test what they claim.
   `stands, with a gap`: the result is right as far as you can tell, and a step is missing or rests on an
   argument that is not given; say which step and whether you can close it (if you can, close it in your
   report).  `does not stand`: a step is wrong and you cannot mend it, or the statement is false, or what is
   proved is not what the page says.

Do not be polite and do not be contrary: a referee who waves a wrong step through has failed, and so has one who
invents a gap.  If you call a step wrong, show why (a counterexample to the step, or the case it misses).

## What to hand in

* `report.md`, at most 700 words: the statement and whether it is the page's; the steps you checked and what
  you found at each doubtful one; what the programs really test; what your own program tested.
* `checks/run_all.py`: your own checks, one line each, `J01 PASS …` or `J01 FAIL …`; under a minute.
* `referee.tsv`, tab-separated, no header, exactly one line with seven columns:

      verdict (stands; stands, with a gap; does not stand)<TAB>certainty 0 to 100<TAB>the first step that does not follow or the gap, by the label it has in answer.md (`-` if none)<TAB>is the statement proved the statement of the page (yes; in part; no)<TAB>checks of the first reader that test less than claimed (number)<TAB>your own checks (number)<TAB>one sentence

* last, `done.txt` with one line: the verdict.
