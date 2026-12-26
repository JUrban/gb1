# One hard matter of the lecture: work out what the page proves

You are one reader in a project that edits handwritten lecture notes of the logician Paul Bernays (Gabelsberger
shorthand, formulas in ordinary notation).  Earlier readers have worked through these pages: one for every four
pages wrote out the argument and went back to the ink where the text as read did not carry it; a reader of the
whole lecture wrote an account of it; *ledger readers* listed every claim of the pages that a program can decide
and ran each one; and, last, a *results reader* brought the ledgers together into a table of results and wrote
down what is still open.  **You get one item of that list**, from the part the results reader headed
"claims that no such program can decide": a theorem about all models or all formulas, a consistency, an
underivability, or a question of what the lecturer meant.  Nobody has worked on it yet.  You have the whole
budget for this one matter: take the time to understand it.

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

* `ITEM.md`: your item, as the results reader wrote it (kind `argue`), and below it the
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

Work in this order, and write as you go (the files are listed below).

**1. The claim.**  State exactly what the page claims, in modern notation, with the rows it stands on.  If the
wording allows two senses, state both and keep both until something decides.

**2. The page's own argument.**  Write out the argument the page gives, row by row, as a list of steps
(`steps.tsv`).  If the page gives none, say so, and say where the lecture uses the claim.  Do not improve the
argument at this point: a step that is on the page is entered as the page has it.

**3. What a proof needs.**  Now try to make a complete proof, as close to the page's route as you can.  Enter
every step you had to add.  For every principle a step uses that the page does not name (a choice of
infinitely many things, induction over formulas or derivations, König's lemma or compactness, completeness,
the law of the excluded middle for an infinite totality, a lemma) say whether the lecture has it at this point
(where: page and rows, from `whole.md` or the account), whether it was to be had in 1929/30 at all (say "from
memory" when you rely on what you know of the literature; you have no network), or neither.

**4. Test what can be tested.**  A claim of this kind is not decided by a program, but its steps often are:
every finite instance, every step that is a calculation, every statement about small structures.  Look for a
counterexample to each step in small structures before you believe it.  A program that finds nothing proves
nothing; say how far it went.

**5. Go back to the ink where the argument stops.**  When a step as read fails, or the argument has a hole,
do not yet call it a gap.  List the tokens of the rows the step hangs on.  For each, say which reading would
make the step right.  Then look at the ink: the row photograph, the overview, the same word or sign elsewhere
on these pages, the gallery.  Describe the strokes before you name the word or sign.  Only a reading the ink
allows counts.  Then go back to the argument with what you saw.  Go round as often as it helps, and keep a
short log of the rounds in `answer.md`: what the argument asked, what the ink showed, what that changed.
A hole that stands when the page is read rightly is the lecturer's (a step left to the audience, a tacit
principle, or an error): say which you think it is and why.

**6. The verdict.**  One of:

* `sound as written`: the page's argument is a proof with what the lecture has at this point;
* `sound with a supplement`: it becomes a proof when one named thing is added (the principle or lemma; the
  proof with it is in `answer.md`);
* `gap`: the argument does not prove the claim and you could not close it; say exactly at which step;
* `claim fails`: a countermodel (then look at the ink: is the page read rightly?);
* `stated without proof`: the page states or announces the claim and does not argue for it; say where the
  lecture, or the literature as you remember it, proves it;
* `posed as a question`: the page asks and does not claim; say exactly what is asked, what the lecture has
  towards an answer at this point (which cases it settles, and by which argument: enter those steps), and what
  the answer is as known later (from memory);
* for a question of what the lecturer meant: `one sense` or `two senses stand`;
* `not reached`.

Be exact about your certainty.  It is the probability that a logician who checks your `answer.md` and the page
agrees with the verdict.  A verdict that rests on a principle you could not find in the lecture, or on a
reading you are not sure of, is not at 95.

When your work shows that a line of the table of results in `ITEM.md` should carry another status, say which
line and which status.  The statuses are: `proved on the page`, `proved on the page with a repair`, `stated,
proof supplied by a reader`, `stated, tested only`, `stated, not checked`, `fails as written`, `left open by the
page`.

## What to hand in

* `answer.md`: the claim; the page's argument in your words; the complete proof (or where it stops); what it
  needs that the page does not name; the log of your rounds between argument and ink; what remains open.  At
  most 1,400 words.  Two closing items belong to them:
  **Prediction about the ink**: one thing that the photographs must show if your answer is right, and that
  can turn out false: that an outline of your pages is the same sign as an outline elsewhere, or begins as it
  does and not as a third one; or that a sign in ordinary notation stands, or does not stand, at a place.
  A judge who knows nothing of your argument and does not read shorthand will be shown the rows and asked a
  neutral question.
  **Strongest objection**: the best case against your own verdict, and your answer to it in a sentence.
* `prediction.tsv`, tab-separated, no header, the prediction once more as one line:

      same sign; same beginning; sign stands; sign absent<TAB>the place (p098 r18.6: the sixth token of the row as `text.md` numbers them)<TAB>the place it is to be compared with (p110 r19.18), or the sign (`A`)<TAB>a place it must NOT match, if your claim sets one against another (`-` if none)<TAB>what in your answer falls if the prediction fails
* `steps.tsv`, tab-separated, no header, one line a step of the complete argument, in order:

      label (S1, S2, …)<TAB>rows of the page (p103 r07-r09; `-` if none)<TAB>what the step says, in one sentence<TAB>where it is from<TAB>what it uses that the page does not name (`-` if nothing)<TAB>how you checked it

  where it is from: `on the page`, `on the page, read anew` (after a look at the ink; the token is in
  `changes.tsv`), `supplied` (yours), `from the lecture` (another page: say which).  How checked: `program K03`,
  `by hand`, `small cases K05`, `not checked`.
* `checks/run_all.py`: runs every check you rely on and prints one line each, `K01 PASS …` or `K01 FAIL …`
  (a check passes when the program confirms what `answer.md` says).  It must run in under a minute with
  `/project/rocm-venv/bin/python -I -B checks/run_all.py` from the top of your folder.  If nothing in your item
  can be computed, it prints nothing; say so in `answer.md`.
* `verdict.tsv`, tab-separated, no header, exactly one line with eight columns:

      argue<TAB>verdict<TAB>certainty 0 to 100<TAB>how established<TAB>result lines that change (R236: stated, proof supplied by a reader; `-` if none)<TAB>readings at stake (page token: as read → would be; `-` if none)<TAB>number of checks<TAB>one sentence

  How established: `hand proof, steps computed`, `hand proof`, `finite cases only`, `ink and argument`,
  `argument only`.
* `changes.tsv`, only if a reading is at stake, tab-separated, one line a token:

      page<TAB>r07.4<TAB>change, doubt or open<TAB>what stands there (a formula between dollar signs in the LaTeX of text.md; a word in lower case)<TAB>certainty<TAB>ink: what you saw, the strokes<TAB>argument

  (`doubt` on rows marked `T`, `change` on rows marked `M` or unmarked; `keep` for a reading you looked at and
  confirm.)
* last, `done.txt` with one line: the verdict, the number of steps on the page and supplied, and the number of
  checks that pass.
