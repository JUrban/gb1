# Make one proof wrong: a true claim with a reason that does not give it (a control)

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
that what it claims is still true, but the reason it gives no longer gives it**.  This is the error a reader
passes most easily, because nothing false is said.  Ways to make one:

* cite a weaker lemma or an earlier line that does not suffice, in place of the one that does ("by (3)" where
  (4) is needed);
* drop from the reason the one condition that makes the inference go through, so that the step appeals to the
  form of a formula, or to a property that holds more widely, where the special case was needed;
* call the step "a case of" a lemma whose hypothesis is not met here, although the conclusion happens to hold;
* give a reason that covers only some of the cases the step speaks of, with the conclusion kept for all.

The test for your error: **the claim of the changed step is true** in the situation of the proof (so that every
later step and every program is untouched, and no search for a counterexample to the claim can find one), **and
there is a situation in which everything the step now cites holds and its claim fails** (so the step is no
inference).  Put that situation into `flaw.tsv`.  The error must not be a slip of spelling or a changed number,
and it must not be found by a search for differences in wording alone.  Do not touch the programs: they go to
the referee as they are.  Keep every step label of the original.

## What to hand in

* `answer_flawed.md`.
* `flaw.tsv`, tab-separated, one line with four columns:

      the label of the changed step, as in answer.md<TAB>what the step said<TAB>what it says now<TAB>why the reason no longer gives the claim: a situation in which all that the step cites holds and the claim fails

* last, `done.txt` with one line: the label of the changed step.
