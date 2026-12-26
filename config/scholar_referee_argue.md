# Referee one argument that no program decides (every step against what it cites, and against the page)

You are a referee in a project that edits handwritten lecture notes of the logician Paul Bernays (Gabelsberger
shorthand, formulas in ordinary notation).  Earlier readers worked through the pages, listed and computed their
claims, and brought them together into a table of results.  One hard matter of that table, a claim that no program decides, was then
given to a single reader.  That reader wrote down the page's own argument step by step, made a complete proof of
it as close to the page's route as it could, and says for every step whether it is on the page or supplied, and
what it uses that the page does not name.  **Nobody has checked that reader.  You do.**  Your default is doubt:
the account stands only if every step follows, the thing proved is the thing the page says, and what is said to
be on the page is on the page.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given: your own files go into the top of your folder and into `checks/`.  No network, no git, no
sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`: on a script in your folder,
or with `-c`.  Keep the output of commands short.  Never leave a command waiting for input; never end a command
with a bare `cat` or an unclosed here-document.  No command longer than a minute: bound every search.  Look at
images with your file-reading tool.

## What is in your folder

* `ITEM.md`: the open matter as the results reader wrote it, with the lines of the tables it cites.
* `proof/`: what the first reader handed in: `answer.md` (the claim, the page's argument, the complete proof,
  what it needs that the page does not name, a log of its rounds between argument and ink), `steps.tsv` (label;
  rows of the page; what the step says; where it is from: on the page, read anew, supplied, from the lecture;
  what it uses that the page does not name; how checked), `verdict.tsv`, `checks/` (its programs, if any;
  `checks/run_all.py` prints one line a check), `changes.tsv` if a reading was at stake.
* `units/UNIT/`: the pages the item names, as their ledger reader left them: `pageNNN/text.md` (the page as
  read, every token with a name such as `r07.3`), `pageNNN/overview.jpg` and `pageNNN/rows/` (photographs),
  `whole.md` (the running text of the manuscript), `ledger.tsv`, `proofs.md`, `checks/`.
* `lecture_v3.md`: the account of the whole lecture.  `tools/logic.py`: a small checker; read its head before
  you use it (it names four traps; Bernays binds "or" closer than "and").

## What to do

1. **The statement.**  Read the rows of the page that the item names, then the statement `proof/answer.md` sets
   out to prove.  Is it the statement of the page: the same hypotheses, the same conclusion, the same calculus
   and rules?  A proof of something stronger, weaker or merely nearby is to be called what it is.
2. **The steps, one by one, in a table.**  Go through `proof/steps.tsv` with `proof/answer.md` beside it, step by
   step, and write your own `steps.tsv` as you go (one line a step, see below).  For every step ask three
   separate questions.
   *Is it where the reader says it is?*  For a step said to be on the page, read the rows named (the text, and
   the photograph where the text is doubtful or the reader read it anew): does the page say this, say part of
   it, or not say it?  For a step said to be supplied: is it in truth on the page, or on another page of the
   lecture (`whole.md`)?
   *Is what it claims true?*  And: *does it follow from exactly what it cites?*  A step can claim something true
   and still be no step of a proof, because the reason it gives does not give it: a lemma cited that is too weak,
   a condition used but not named, "by (3)" where (3) alone does not suffice, "a case of the lemma" where the
   lemma's hypothesis is not met.  Test the second question on its own: take only what the step cites (the
   earlier lines it names, the hypothesis it names, the rule it names) and look for a situation in which all of
   that holds and the claim of the step fails.  If there is one, the step does not follow from what it cites,
   whatever else is true; say what further premise it needs and whether the proof has that premise available.
   A step that cites nothing ("clearly", "so", "hence") cites the line before it.  Note also every case that is
   left out, every appeal to something not proved and not standard, every place where "similarly" covers a case
   that is not similar.
   *The principles.*  Where the reader says a step uses something the page does not name (a choice of infinitely
   many things, an induction, compactness, a lemma): is it needed, or do the page's own means suffice?  And is
   there a step that uses such a thing without the reader saying so?
3. **The programs.**  If there are any, run `proof/checks/run_all.py` (from inside `proof/`).  Then read the programs: does each
   check test what `answer.md` says it tests, or something weaker (a sample called complete, a tautology test
   where a derivation is claimed, an assertion that cannot fail)?
4. **Your own attempt to break it.**  Where anything can be computed, write your own program, not using the
   first reader's code, that tests the statement on the small cases you can reach, and at least one lemma the
   proof leans on.  A counterexample ends the matter; say so.  Where nothing can be computed, try to break the
   argument by hand: the weakest structure in which the hypotheses hold.
5. **Decide.**  `stands`: the statement is the page's, every step follows from what it cites, what is said to be
   on the page is there, the principles named are the ones needed, and the reader's verdict in `proof/verdict.tsv`
   (`sound as written`, `sound with a supplement`, …) is the right word for it.
   `stands, with a gap`: the result is right as far as you can tell, and a step is missing or rests on an
   argument that is not given; say which step and whether you can close it (if you can, close it in your
   report).  `does not stand`: a step is wrong and you cannot mend it, or the statement is false, or what is
   proved is not what the page says, or the argument given as the page's is not the page's.

6. **The table of results.**  Column 5 of `proof/verdict.tsv` names lines of the table of results and the status
   the reader would give each.  For each: is that status the right word for what the page does and what the
   reader has shown?  (A statement the page only suggests is not `stated`; a proof with an open step is not
   `proved`.)  This question is separate from your verdict on the proof.

Do not be polite and do not be contrary: a referee who waves a wrong step through has failed, and so has one who
invents a gap.  If you call a step wrong, show why (a counterexample to the step, or the case it misses).

## What to hand in

* `report.md`, at most 700 words: the statement and whether it is the page's; the steps you checked and what
  you found at each doubtful one; what the programs really test; what your own program tested.
* `checks/run_all.py`: your own checks, one line each, `J01 PASS …` or `J01 FAIL …`; under a minute.
* `referee.tsv`, tab-separated, no header, exactly one line with nine columns, in this order:

      verdict (stands; stands, with a gap; does not stand)<TAB>certainty 0 to 100<TAB>the first step that does not follow or the gap, by its label (`-` if none)<TAB>is the statement proved the statement of the page (yes; in part; no)<TAB>checks of the first reader that test less than claimed (number)<TAB>your own checks (number)<TAB>one sentence<TAB>is the reader's verdict the right word (yes; no: which word is)<TAB>are the statuses the reader proposes for lines of the table the right ones (yes; no: then only the lines whose proposed status is wrong, each with the status it should have, as in `no: R097 stated, tested only; R102 left open by the page`, and no line that is right; `-` if none is proposed)

* `steps.tsv`, tab-separated, no header, one line for every step of `proof/steps.tsv` in its order, five columns:

      the step's label<TAB>is its claim true (yes; no; not decided)<TAB>what it cites as its reason, in a few words<TAB>does the claim follow from exactly that (yes; no: what else is needed)<TAB>is it where the reader says (yes; in part; no: where it is; `-` for a supplied step that is nowhere on the pages)

* last, `done.txt` with one line: the verdict.
