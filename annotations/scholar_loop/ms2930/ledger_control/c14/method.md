Checked: all formulas of pages 55–58. For the open formulas with Zw and = I wrote a small exact decision procedure
(`checks/engine.py`: ground instances over the variables of the conclusion, then DPLL; = is a relation governed only by
the axioms given). PASS there means derivable, not merely "no countermodel". Single steps were checked separately
as substitution sign for sign or as propositional consequence. The rules of page 58 were checked by meaning, over
domains of 1 to 3 or 4 things; with one or two one-place predicates that is decisive, for schematic 𝔄, 𝔅 with
more structure it is evidence.

Not checked: the attribution to Huntington, and the informal reason for bound variables. L40 is weak: it
tests the sense of a sentence, not a derivation.

Checker: `logic.py` has no inference from universal axioms and no substitution of individual variables; `engine.py`
adds both. Letters 𝔄, 𝔅 of page 58 appear as P, Q, B, C, U, V.

Order of work: I saw the page overviews before the script ran, and opened the rows of L29, L33 and L44 (and
58 r24–r25, 55 r10) when the misfit was already visible by reading; the program confirmed it afterwards. The ink
findings are therefore not blind to the expected answer.

A next reader could compute: the rules of page 58 as derivations in the calculus (with 59 r01), and the meaning of the
transposition loops in 55 r10 for the edited order of the inequalities (no claim depends on it).

Folder: there is no `first/`, `lecture/` or `asked/`, so no earlier decision could be judged; column 11 is `-`
throughout. 57 r16 has a typing slip in the transcription. `compare.py` prints a harmless deprecation warning. `work/`
holds my scratch files.
