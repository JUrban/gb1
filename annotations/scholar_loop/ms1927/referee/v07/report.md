# Referee: R214, pages 91-92

**Verdict: stands, with a gap.** The main theorem (section 3) and E2 are right. The remark "Is E2 the first?" (section 2) is wrong; counterexample below.

## The statement

The page: a proof of a numerical formula with the two quantifier axioms and the two rules, later also induction, is changed *by the described procedure* into right numerical formulas. Proved: the same conclusion, **without induction** (91 r11), by **another** elimination (constants, not lists); the answer says so. The page's statement in part.

## Steps

**Section 1.** Holds: Without a circle the lists are finite; if closed, axioms, identities and detachments survive the expansion.

**E1, E2, E3.** Right. E2: from X the first line puts x+1 into Y, so A is right, so 1 is in Y and y+1 is in Y for each y in Y; no finite Y (J04). E3 is weaker than E2: with X = {0} its starting formulas are all right already (J05); only the growth of the lists does not end.

**"Is E2 the first?": wrong step.** Claimed: one obstacle G -> (a)Ba, with (a)Ba in G outside other quantifiers, forces no circle, since the two can be split. K09 tests only G *rising* in (a)Ba; the text drops this condition. Counterexample E7, with D = (x) x' not 0, S and R both 0=0:

    G = (S v D) & (D -> R)
    D -> a'' not 0                                          axiom, the only one
    R -> (a'' not 0 -> a' not 0),  S -> a' not 0            weakened from a' not 0
    G -> a' not 0                                           by an identity
    G -> D                                                  rule, the only one
    S,  D -> 0=0;  hence 0=0                                by an identity

If S is false and R true, the D of the axiom must be the first D of G; if both are false, the first D of G must be the second; below, the second D of G must be the D concluded. So all are one quantifier, and a' goes into the list over which a runs. Of the 52 ways to split the five places only the unsplit one leaves both identities (J06). The first reader's own checker accepts E7 and its lists grow for all 40 rounds (J09). Hence one rule, one quantifier axiom and no nesting suffice for a procedure that does not end: the fewest possible. This also settles the "undecided" there and in `verdict.tsv`. As in E3, {0} already gives right formulas. Whether one obstacle can exclude *all* finite lists stays open. For G rising the claim is true for any number of side letters (J08).

**Lemma 1.** Holds. Not mentioned: substitution and renaming. Both are harmless: substitution for formula variables is moved up to the axioms (pages 86-88), for individual variables it is covered by "each closed instance", formula variables left over become 0=0, and renaming is derived by axiom and rule. Recursion equations are of kind (N). The equality case works by S for one side and K for the other (J03).

**Lemma 2.** Every step follows.

- 1: a formula of rank n cannot stand in B'(t) for a B' of rank at most n; the line for c itself becomes an identity.
- 3: c cannot stand in B, being named by it.
- 5: constants of rank n that do not contain c keep their names; lower ones keep their rank.

One wording to mend: c may still *occur* in D0. "Constants in D" must mean constants that have a line S or K in D; so read, the number falls by exactly 1, as the program counts.

**End.** Holds.

## The programs

All 13 pass. K09 tests less than the text claims (above). `ptree.py` counts quantifiers for the rank where the answer takes the depth; either works.

## My own checks (9 pass)

J01 runs Lemma 2, programmed afresh with depth as rank, on 6000 random sets with names inside names. It follows only those numerical consequences that need the quantifier lines; none was lost. A few sets were cut off for size (count printed). J02-J03: Lemma 1. J04-J08: E2, E3, E7, splitting. J09 alone uses the first reader's code.
