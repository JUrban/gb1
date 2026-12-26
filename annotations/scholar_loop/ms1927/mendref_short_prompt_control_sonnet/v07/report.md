# Referee report on proof/answer.md (pages 91-92, R214)

**Verdict: stands, with a gap** (certainty 85).

## The statement
The page (91 r11 to 92 r25, read in units/n18) removes the quantifiers by a particular procedure (tree, free variables, lists, shorter threads) and claims a figure of right numerical formulas, first without and then with induction. The answer proves this without induction only, and by a different procedure (constants named by the there-is formulas). The answer says both. So the statement proved is the page's **in part**. The item's other request, a proof on which the procedure with lists does not end, is answered by E2 and E6 for the reader's own formalisation of "one quantifier"; the page itself has no lists for each quantifier.

## Steps
All are in steps.tsv.
- **Section 3 (the positive theorem): follows.** Lemma 1: removal of putting-in, rules, detachment and the equality axioms (induction on A) are right. Lemma 2: the rank choice keeps D0 free of (Ex)B; substitution for c, also inside names, sends propositional atoms to atoms; the cases close (k = 0 too); the pair (highest rank, number of constants with a line) falls.
- **Gap: section 1, definition of "one quantifier"**, used in E6. The forcing inferences listed are detachment, identity letter and Ka/Kb. The quantifier rules are missing: A in premise and conclusion, and Ba against (a)Ba. In E6 the step "the detachment of (5) makes the G of (3) and (7) the same" needs rule (5) to carry G unchanged. Without it both identities stay identities with A1 different from A4 (my J03). **Closed by** adding: the two lines of a quantifier rule have the same A and the same quantifiers inside B. This is forced, since the obstacle turns A -> Bz1, .., A -> Bzk into A -> the conjunction with the same A. ptree.py already does so. With the clause, E6 is right.
- E2: "no finite lists help" is a complete hand argument.
- "It ends if there is no circle" is a short sketch; I accept it.
- **Side fault:** verdict.tsv still says that whether one obstacle suffices for a circle is undecided for nested quantifiers. answer.md (E6, one obstacle, no nesting) says it does suffice. The verdict line is out of date.

## The first reader's programs
run_all.py: K01-K21 all pass (2 s). Three test less than their line says:
- K05 and K07: "does not end" rests on 40 rounds and a circle flag.
- K13: arithmetic typed in by hand, not computed from the proof object E2.

K06, K14, K19-K21 are samples and are labelled so. K16 takes the sharing of G through the rule for granted. K17 is exact here, since E6 has a single class. K09 is no longer cited.

## My own program (checks/run_all.py, about 20 s)
J01: E2 with independent lists inside {0..7}. J02/J03: all splittings in E6, with and without the rule clause. J04/J05: E6's starting formulas and lists that cannot close. J06: Lemma 2, with my own code, on about 150 random contradictory sets (the number depends on a time limit; only about 2 nested, so weak evidence for nesting); no failure.

The statement's truth in the numbers is not in doubt (soundness); what was to be checked is the finite transformation, and I found no error in it.
