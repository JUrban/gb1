
## Programs the referee found weak

The referee's report (`referee/report.md`) may say of some of the proof's programs that they test less than
their line or the text claims: a comparison that is not made, a case that cannot fail, a constant.  Beside the
marked steps this is a duty of yours:

* For each such program: read it and decide whether the referee is right.  Where the referee is right, mend the
  program in your `checks/` so that it tests what its line says and would print FAIL if the statement it names
  were replaced by a false one, and say in its line what it tests now.  Where a program cannot test the claim
  at all, reword its line to say what it does test, and take it out of what `answer_v2.md` cites for the claim.
* Do not weaken a statement of the proof to fit a program, and do not change a step for this reason alone.
* Hand in `programs.tsv` as well, before `done.txt`: one line for each program the referee names,

      the check's label<TAB>mended; reworded; kept<TAB>what it tests now, in a few words (for kept: why the referee is wrong)

  If the report names no such program, hand in the file with the one line `-`.
