# Method

Checked by program: the derivation of pp. 80/81 as a formal derivation (a small syntactic checker in
`checks/calc.py`: the two axioms with instances, the schema for (Ex), detachment, propositional consequence);
the geometrical axioms in two finite planes; the deletion of signs and arguments; the expansion over k things,
compared with the page sign for sign; the tables for k = 1, 2, 3. The deletion map and the expansion are my code.

Three claims failed, all on transcribed rows, and in all three the ink has the repaired reading. The first reader
had found the same three. The computation shows that they are required; it found no new fault. The first reader's
other decisions on formulas are allowed, none contradicted.

Not checkable: the bearing of the consistency proof, the heading on deductive strength, the heuristic passage to
the limit. The inductions over derivations are by hand. L34 and L36 were tested up to four things, not derived.
L29 rests on seven test formulas.

Where the checker fell short: `logic.py` has no constants for things, no derivations and no expansion. A formula
with a missing bracket is an error there, which is the right answer for L17. For L15 I supplied the last bracket
in order to be able to compute at all.

A next reader could derive L34 and L36 in the calculus with `calc.py`, and compute p. 84 r07 to r20 (from k+1 to k)
together with these pages.

In the folder: `lecture/lecture.md` ascribes to pp. 80/81 a derivation of irreflexivity that is not there and that
the axioms do not allow (L05). In `page081/text.md` the tokens of r11 and r12 are cut inside the LaTeX commands.
`checks/make_ledger.py` writes `ledger.tsv` with the verdicts of `run_all.py`.
