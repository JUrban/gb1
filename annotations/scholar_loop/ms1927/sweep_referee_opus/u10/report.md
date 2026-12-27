# Referee's report, R093-R097

**Verdict: stands.** No step of the two proofs fails. There are three inaccurate remarks around them, listed below.

## The statements

I compared p. 46 r10, r14, r21, p. 47 r13-r22, p. 51 r21 and p. 52 r03, r06 with the photographs. The formulas are as the answer uses them.

- **R094** is the page's statement. Page 46 gives no definition of <, so the answer supplies one, x<y as (Em)(y = x+m), and calls it a reader's. It is the lecture's own. The running text of pages 6 and 7 (`units/n07/whole.md`) has a+1 = a', a+n' = (a+n)', associativity by induction on c, "a+c = b for some c" for a<b, and then the claim that transitivity is proved.- **R096**: same extension and one-ness are the page's formulas. Two-ness is set there as an exercise; the answer says its formula is a reader's.
- **R093, R095, R097**: "nothing to prove" is right. They are explanations, axioms and a struck stipulation.

## The steps

- **R094, 1-3.** Each equation is one use of the two equations for +, or of the induction assumption. J03 finds no exception in any structure on 3 things that satisfies the two equations.
- **R094, 4.** The step uses associativity without naming it; it is the line just before. It is needed: J02 finds operation tables on 1-3 things where the claim fails without it, and none where it fails with it. The witness for x<z is m+n.
- **R093, the sign for "there is".** The argument is sound for formulas with every (x) in front, and the answer states that restriction. J07 confirms it separately for all 256 matrices in A(x), A(y), x=y behind (x)(y).
- **R095, no finite model.** The pigeonhole argument is right. Uniqueness of the successor is not needed for it: choose one successor for each thing; by injectivity the choice is one-one, hence onto. J08 tests all relations on 1-4 things without that clause.
- **R096.** The three implications for one-ness form a circle, and two-ness has both directions, so all the equivalences are proved.

## Three remarks to correct

1. "Each derivation step made by a program's rules" is too much for R094. The steps with (Em) and the passage to (x)(y)(z) are by hand, as the answer says itself further down. J01 closes this: it derives the whole closed formula, these steps included, from the two equations and induction.
2. "Page 7 is not in my folder" holds for the photograph only. Its text is in `whole.md` and bears out the table's note, except that the page says "one proves" and does not write the proof out. The text of page 68 is there too; it gives the two-thing model of K13.
3. The clauses added in R095 are not on page 46, but they are not only a reader's: axioms 1) and 3) of page 5 state them in words.

## The first reader's programs

`proof/checks/run_all.py` prints 13 passes. The kernel `nd.py` makes theorems only by its rules in the derivations used. I read the side conditions and tried four forbidden uses; all four were refused. K01-K06 derive the formulas they name, without hypotheses.

One check tests less than its label: K09 derives z = x+(m+n) from two equations, not the implication between the statements with <. The answer discloses this. K07, K10 and K12 are finite checks and give their ranges.

## My own program

`checks/run_all.py` uses none of the first reader's code; 10 of 10 checks pass.

- J01 is the full derivation of R094 in a separate small checker.
- J02 and J03 test the lemma and its steps.
- J04-J06 evaluate the formulas of R096 as data. One-ness and two-ness are run on every case up to 7 things. This decides them for all sizes, since three nested quantifiers and one predicate cannot tell more than three things of a kind apart.
- J07 belongs to R093, J08 and J09 to R095, J10 to R097. J09 shows that the two-thing model satisfies the page's induction axiom as well, so the page's three formulas together still have a finite model.

I found no counterexample.
