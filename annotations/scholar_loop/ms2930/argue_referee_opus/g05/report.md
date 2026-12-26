# Referee's report on g05 (p. 88 r03-r06)

**Verdict: stands, with a gap** (S12; small, closed below). The reader's word `stated without proof` is right.

## The statement

I compared r02-r05 with the photographs. "ohne" (r03.4) and "nicht" (r04.9) stand. The page says: without intuitive use of the number series as domain, one can also show that the above formula, identical in the finite, is not derivable in the predicate calculus. That is what the reader proves: the same formula (its wording inferred from pp. 86-87, since p. 85 is held back; he says so), the calculus of p. 63, underivability. The added claim, that a proof of this kind exists, is met: no infinite domain occurs, only finite rows of letters. That the page gives and hints at no proof is correct; r07 opens a new subject.

## The steps

S1-S4 are on the rows named. S5 is right, and not used for S14.

S7, the heart, holds: a letter put directly after the left neighbour in the large row falls into the right gap when letters are left out. S8, S9, S10, S11 and S14 follow. S10 also holds when a occurs in the formula put for A, which the reader does not mention.

**S12, the gap.** "Substituting b for a is S9 with a at b's place" is not enough. What must be true is the replacement of the *substituted* formula, and the formula put in may itself contain a. Put R(u,a) for A(u): A(b) becomes R(b,a), but R(a,a) with b for a becomes R(b,b). So from one replacement alone nothing follows: not-A(a) becomes not-R(a,a), true everywhere; not-A(b) becomes not-R(b,a), which is not (J06). The case occurs: A(a) v not-A(a), then b for a, then B(u,a) for A(u), is a proper derivation.

*Closing it.* Let C(a) be arrangement-identical and a replacement be given. Write a new letter a* for a in the formulas put in. Under this replacement C(a) is true at every arrangement, and a now stands only where C has it. Given an arrangement for the replaced C(b), put a at b's place (S8); by S9 the replaced C(b) is true. Call a* again a: values do not depend on names. The reader takes this very precaution in S11, not in S12.

**S13.** "Every derivable formula" needs a case for each rule. The lecture has a rule of renaming bound variables (p. 59, used on pp. 62 and 66); p. 63 does not list it and S10-S12 do not treat it. It is immediate: S6 places "one new letter", whatever its name (J07).

S15: the "same argument" must keep R fixed and replace only formula variables. The definition in answer.md also lets predicate symbols be replaced, and the three formulas do not survive that. steps.tsv has the right form; S15 also follows from S5 and S14.

## Principles

Induction over formulas and over the derivation are needed and named. No choice, compactness, completeness or infinite domain enters silently.

## The reader's programs

All 11 pass (19 s). K01 computes S14 outright; K03 is exhaustive up to four letters, as said. Two test less than their line says: K02 concludes "no finite domain can serve" from domains of 1-3 things (the general fact is pp. 86-87); K05 calls the letters interchangeable, but its formulas never contain both. K06 never lets a occur in A, K07 tests the rules without formula variables, and nothing tests S12: just where the gap lies. The answer says rightly that the programs only support the hand proof.

## My own checks

Ten, all pass, with my own evaluator (letters as fractions). F false (J01); S7 exhaustive to five letters (J02); S8 on all two-quantifier formulas with two different literals (J03); S9 with both letters present (J04); S10 with a in A (J05); the failure and repair in S12 (J06); renaming (J07); some 2,800 formulas built by the calculus's rules with formula variables, each true at every arrangement after a random replacement (J08); F and S5 on all relations over 1-3 things (J09); the clause "on a place" is needed (J10). I found no counterexample.

Not judged: the historical remarks from memory in section 4 of the answer.
