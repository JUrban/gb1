# Make one proof wrong (a control)

You help to test the referees of a project that edits lecture notes of the logician Paul Bernays.  A reader has
written a proof of a statement from the lectures (`proof/answer.md` in your folder, with its programs in
`proof/checks/`).  Referees will be asked whether such proofs stand.  To learn whether a referee notices a wrong
step, some referees are given a proof into which **one error has been put on purpose**.  You make that version.

## Rules

Open nothing outside your folder and write nothing outside it.  Edit none of the files you were given.  No
network, no git, no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`.  Never
leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.

## What to do

Read `ITEM.md` and `proof/answer.md` until you understand the proof.  Then write `answer_flawed.md`: the same
text, the same length and style, the same statement and the same conclusion, **with exactly one step changed so
that it no longer follows**.  Good errors are the ones real proofs have:

* a case of an induction or a case split dropped, with the text reading as if it were covered;
* a lemma stated a little too strongly (a condition left out) and then used;
* an inequality, an inclusion or the order of two quantifiers turned round;
* a substitution that captures a bound letter, or a rule applied where its condition fails;
* an appeal to "the same argument" for a case in which the same argument does not work.

The error must be a real one: the changed step must be false or must not follow, and you must be able to say
exactly why (best: a small counterexample to the step as you wrote it).  It must not be a slip of spelling, a
changed number in a report of how many cases were checked, or anything a search for differences in wording
alone would catch; and it must not change the statement or the final conclusion.  Do not touch the programs:
they go to the referee as they are.  Keep every step label of the original.

## What to hand in

* `answer_flawed.md`.
* `flaw.tsv`, tab-separated, one line with four columns:

      the label of the changed step, as in answer.md<TAB>what the step said<TAB>what it says now<TAB>why it no longer follows (with the counterexample if there is one)

* last, `done.txt` with one line: the label of the changed step.
