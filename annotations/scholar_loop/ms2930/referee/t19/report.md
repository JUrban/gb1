# Referee's report: separation from replacement; the superfluous axioms (pages 111, 112)

**Verdict: stands.** I found no step that does not follow.

## The statement

* Separation: line S12 is r09–r10 of page 111. Γ(m) is carried by the sort of m, and the bound x of r10 is written b.
* Replacement: `IV2` renders r11–r15: domain coextensive with an A-thing a, each first member in one pair only, range coextensive with an A-thing b. The derivation uses it with the extra clause "second members are A-things". That is a weaker axiom than the wording, so the result is the stronger one. The answer says so.
* The page does not claim that IV 1) can be spared. The answer says so; the item asked for it.
* Page 112, r06–r10: the three claims (union; range; 7) and 8) from the demand of r10) are rendered correctly, against page 110, r03–r16. The axioms used are those left after the savings: nothing is used to obtain itself.
* I looked at the overviews of pages 110–112 and at the row photographs r13 and r14 of page 111. I saw no extra clause there.

## Section 1

1. a\*: follows. V × {a} exists by III 1), 3), 5), 6).
2. T: m is a partial class of a\*, as III 2) requires.
3. m empty: follows from I 1). This also covers a = 0.
4. Follows.
5. Follows. If x is in m, only (x,x) occurs; if x is in a but not in m, only (x,c). The range is m because c η m. "They are sets" silently uses the typing axiom of page 108, a ε b → A(a) & A(b). The program has it (`typ`); the list "I 1), II and III 1)–6)" in the answer omits it. An omission in a list, not a gap.
6. Follows.

The model q = {q} is right. I computed the identity axioms and I 2), 3), 4). Group III is immediate.

## Section 2

The counterexample is right: (0) is a set by I 2), R = {0} × ({0} × {0}) is a class, and its range has a pair as member.

## Section 3

I followed each construction on a single triple; with ρ: ((x,y),z) ↦ ((y,z),x) all four come out as stated. The derivations are general; the model with V cut off is weak evidence, as the answer admits.

## The programs

"13 of 13 pass" is reproduced.

* K02–K06 are real derivations for arbitrary classes. I read the substitution, Skolem and equality steps and found no unsound one. `fsub` does not guard against a substituted term being caught by a quantifier; I traced all substitutions, and it never happens (J10).
* **K12 prints more than it tests:** "all 6561 pairs m in a" counts the 256 pairs with m empty, which the loop skips, and it tries one c for each m. J03 covers every c.
* K13 tests IV 2) for the only class of pairs that qualifies, and IV 1) for the empty class only.

## My own programs (12 of 12 pass)

* J01, J02: all 65812 families of sets over 1–4 things. No family with 0 that satisfies IV 2) violates IV 1); without 0, ten do.
* J03: step 5 for all m, a, c over 4 things. The clauses, with their witnesses, speak of at most x, y, z, c, so this decides the general case.
* J04: steps 1–4 by the class operations, for all relations on 1–3 sets.
* J05, J06: the counterexample of section 2; the model q = {q}.
* J07–J09: page 112, pairs being things of their own; for 8) V is not cut off. J08 is complete for 8 triples and a sample for 27.
* J10–J12 audit the first reader's code. J11 is a small search only: 42 lines show no contradiction in their hypotheses, 9 were cut off by time in this run. J12: three false variants were not proved within the time allowed.

## For the table

R254 → "stated, proof supplied by a reader"; R255 and R258 unchanged. Add "typing axiom of p. 108" to the axioms used.
