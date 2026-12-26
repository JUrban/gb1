# Referee report: group III (pp. 109-110) and consistency of I-IV

**Verdict: stands, with a gap** (S13). "Stated without proof" is the right word.

## Statement
Pages 109-110 are a list of demands for classes. They argue nothing and do not mention consistency; the reader says so. The list in 1(a) agrees with p109 r25-r30 and p110 r03-r19, as read and on the photographs. What is proved (class theorem, relative consistency) is supplied, and the consistency result is for a repaired IV 2, not for the page's wording. So the statement is the page's only in part, and openly so. S1-S11, S15 and S17 are on the rows named. The brace on p108 r22-r23 does condition extensionality on A(a)&A(b).

## Doubtful steps
**S13, the gap.** The theorem allows parameters that are classes or A-things, and the atoms eps, =, Phi, eta. The induction treats only x eps a among parameter atoms. Missing: x = a, a eps x, Phi with a parameter in any place, and eta altogether. It closes easily:
- For an A-parameter a, put a new last variable in its place, intersect the class with V^n x {a} (1, 6, 2), and take the domain (5). Repeat for further parameters.
- x eta m is m with idle places added; a eta m is V^n or empty.
- eta with a variable in second place gives the empty class only if no thing is a class. No axiom listed here gives that class otherwise, so the premise should be stated (p108 r11-r16 supports it).

J01 and J02 confirm the closed version.

**S23.** "Separation and replacement for every formula about sets" needs quantifiers restricted to A-things. A(x) is not among S13's atoms. Use the class of all A-things from S12 as a parameter, then IV 1 and 2. S23 cites only S13. Closable.

**S18** follows: {(0,(0,0))} has domain (0), so IV 2 as worded gives A((0,0)), while II gives B((0,0)). It rests on disjoint sorts, as said.

**S19-S22** follow. For the variant with disjoint sorts, the reader never says what the B-things of these models are. Free iterated pairs, coded in the model, would serve.

**S14** follows. Choice is not forced for the satisfiability conclusion: a countable model of I and II gives an enumeration.

**Small overstatements.** S2's note "unpaired B-things get none" should be "need not have one". p108 r09 points to p111 in general, not to IV 2 in particular.

## The reader's programs (all 8 print PASS)
Five test less than claimed.
- **K01:** of the parameter atoms only x in M and x eps a are generated. This is why the gap did not show.
- **K03:** 4) intersected with 3) is empty for well-founded sets, so "Russell's class" is just V. "A-things = domain of 4)" is checked only as two inclusions that fall short of equality.
- **K06:** the IV 2 assertion is a code/decode round trip and cannot fail. IV 1 only checks that a submask has a subset of bits.
- **K07:** 300 sampled invariant classes; 9) is not tested. The automorphism argument itself is right (J05).
- **K08:** only the first half of 8) is compared (K01 does use the second).

K02 and K04 do what they say. K05 is an honest sample.

## My checks (checks/run_all.py, J01-J08, all pass)
- J01, J02: class theorem with the full atom list, parameters removed as above.
- J03, J04: the weakness of K03 and K06.
- J05: the swap commutes with each operation.
- J06: Russell's class is no set, in all relations on up to four things.
- J07: the S18 class, and injectivity of the p.111 pair.
- J08: the second half of 8).

The infinite models (S14, S19-S23) cannot be computed; I checked them by hand only.
