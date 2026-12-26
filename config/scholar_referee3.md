# Referee one proof (third brief: every step against what it cites, and what rests on it)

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
2. **The steps, one by one, in a table.**  Go through `proof/answer.md` step by step and write `steps.tsv` as you
   go (one line a step, see below).  For every step ask two separate questions.
   *Is what it claims true?*  And: *does it follow from exactly what it cites?*  A step can claim something true
   and still be no step of a proof, because the reason it gives does not give it: a lemma cited that is too weak,
   a condition used but not named, "by (3)" where (3) alone does not suffice, "a case of the lemma" where the
   lemma's hypothesis is not met.  Test the second question on its own: take only what the step cites (the
   earlier lines it names, the hypothesis it names, the rule it names) and look for a situation in which all of
   that holds and the claim of the step fails.  If there is one, the step does not follow from what it cites,
   whatever else is true; say what further premise it needs and whether the proof has that premise available.
   Then a third question, also on its own: *does the result of the item rest on this step?*  The result is the
   statement that `ITEM.md` asks about.  A step carries it if the proof of that statement, as written, uses the
   step (directly or through a later step that does).  A remark, a supplement, a sharper form, a second proof,
   an aside about the page: the result does not rest on these, however interesting they are.
   A step that cites nothing ("clearly", "so", "hence") cites the line before it.  Note also every case that is
   left out, every appeal to something not proved and not standard, every place where "similarly" covers a case
   that is not similar.
3. **The programs.**  Run `proof/checks/run_all.py` (from inside `proof/`).  Then read the programs: does each
   check test what `answer.md` says it tests, or something weaker (a sample called complete, a tautology test
   where a derivation is claimed, an assertion that cannot fail)?
4. **Your own attempt to break it.**  Write your own program, not using the first reader's code, that tests the
   statement itself on all small cases you can reach, and at least one lemma the proof leans on.  A
   counterexample ends the matter; say so.
5. **Decide.**  `stands`: the statement is the page's, every step follows from what it cites, the programs test
   what they claim.
   `stands, with a gap`: the result is right as far as you can tell, and a step **on which the result rests** is
   missing or does not follow from what it cites; say which step and whether you can close it (if you can, close
   it in your report).  A step that does not follow but on which the result does not rest makes no gap: it goes
   into the table and the report, and the verdict is `stands` if nothing else is wrong.  `does not stand`: a step is wrong and you cannot mend it, or the statement is false, or what is
   proved is not what the page says.

Do not be polite and do not be contrary: a referee who waves a wrong step through has failed, and so has one who
invents a gap.  If you call a step wrong, show why (a counterexample to the step, or the case it misses).

## What to hand in

* `report.md`, at most 700 words: the statement and whether it is the page's; the steps you checked and what
  you found at each doubtful one; what the programs really test; what your own program tested.
* `checks/run_all.py`: your own checks, one line each, `J01 PASS …` or `J01 FAIL …`; under a minute.
* `referee.tsv`, tab-separated, no header, exactly one line with seven columns:

      verdict (stands; stands, with a gap; does not stand)<TAB>certainty 0 to 100<TAB>the first step on which the result rests and that does not follow, or the gap, by the label it has in answer.md (`-` if none)<TAB>is the statement proved the statement of the page (yes; in part; no)<TAB>checks of the first reader that test less than claimed (number)<TAB>your own checks (number)<TAB>one sentence

* `steps.tsv`, tab-separated, no header, one line for every step of `answer.md` in its order, five columns:

      the step's label in answer.md<TAB>is its claim true (yes; no; not decided)<TAB>what it cites as its reason, in a few words<TAB>does the claim follow from exactly that (yes; no: what else is needed)<TAB>does the result of the item rest on this step (yes; no)

* last, `done.txt` with one line: the verdict.
