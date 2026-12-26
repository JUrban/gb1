# Referee report: lists for each quantifier (R214)

**Verdict: stands, with a gap.** The first failing step is E3; E6 has the same fault. Both can be closed.

## The statement

The page (91 r11 to 92 r25) changes a proof of a numerical formula with quantifiers into a figure of correct numerical formulas, first without induction and then with it, by copying the proof above each obstacle. `answer.md` proves it **in part**: without induction only, and by another elimination (constants and ranks), not by the page's procedure. It says both. The lists procedure is shown not to end. No "first" such proof is established, only small numbers of rules and axioms.

## Doubtful steps

**E3 (does not follow).** C is 0=0 and the end formula is 0=0, so the two letters of the main identity are one formula. With that, the identity remains an identity when the D concluded by the second rule is told apart from the D of the first axiom. The lists then close: D of the axiom {2}, B {1}, D of the rule {0} (J08). So E3 as written does not show endlessness. **Repair:** take another right formula, say 0'=0', as end formula. Then no place of D or B can be told apart (J09) and the lists grow without end.

**E6 (same fault).** F, E and N are all 0=0. The argument that A2 and A3 cannot be told apart assigns "F right, E wrong" to one formula. With the splitting A1=A2 apart from A3=A4=A5, (3) and (7) remain identities, the lists close ({1} and {0}) and no starting formula is wrong (J01, J02). So "A1 to A4 are one" is false as written. **Repair:** F: 0=0, E: 0'=0', N: 0''=0''. Then A1 to A4 are forced to be one (J03). E different from F is what matters (J04).

The answer's conclusions survive with these repairs. E2 is unaffected (J05).

**Section 1, equality axioms (wording).** "By the definition above" At and Au have the same quantifiers, but the definition's list (detachment, identity letter, Ka/Kb) does not name them, nor premise and conclusion of a rule. Add them.

**Section 3.** I found no gap in Lemma 1, Lemma 2 or the end. "Give each eigenvariable a new name" must mean above its rule, as the program does. The list of quantifier-free axioms in section 1 omits recursion equations; section 3's class (N) covers them.

`verdict.tsv` says it is undecided for nested quantifiers whether one obstacle suffices; `answer.md` does not put it that way. E6 (repaired) settles one obstacle without nesting.

## The programs

K01 to K21 all print PASS. Five test less than they are cited for:

- **K07, K15:** the trees build in one letter for places that the printed formulas allow to be told apart, so "does not end" holds only for that choice of identity.
- **K08, K16:** they test schemas with distinct letters, not the formulas filled in (E3, E6).
- **K13:** hand-coded arithmetic on fixed sets; E2's starting formulas are not expanded.

K06 does cover E2 (it has two quantifier classes). K19 to K21 are random samples and are described as such. K09 is not cited.

## My own checks (`checks/run_all.py`, J01 to J09, all PASS)

- J01 to J04: splittings and lists for E6.
- J05: E2, no non-empty X, Y inside {0..7}.
- J06: own implementation of Lemma 2 on 150 random contradictory sets, 218 rounds: consequence kept, the count falls.
- J07: Lemma 1, equality axiom with quantified A, 240 cases.
- J08, J09: E3 as written and repaired.

The end statement itself cannot be refuted by small cases (a numerical end formula that is proved is right); the content is the figure, which J06 and J07 probe. These are samples, not a proof.
