# Referee report

**Verdict: stands, with a gap.** Certainty 82.

## The statement
The four claims A-D are those of the page (p10 r01-r20 with the insertion on p11; p108 r17-r22; p56 r01-r02). "Divide" read as equivalence is declared, and 6a) has to be kept as a premise for 6b) to divide; the reader says so. The photographs confirm the long dash "1) - 6a)" (p10 r13) and the Skolem rows. I could not settle the new reading at p11 r04; no step depends on it. "Stated without proof" is the right word: p12 sketches the magnitude/normal-set correspondence, but no page offers it as a proof of these claims.

## Gaps
1. **S11, S15, S16: no magnitude is assumed to exist.** The empty system satisfies 1)-6), 6a), 6*), 6**) vacuously, and the positive reals extend it properly. So 6) does not give 6b), and it does not correspond to the positive reals. S11 takes a magnitude of S without saying so. The premise "there is a magnitude" closes all three. It is the usual convention, but the lecture states such an axiom only for sets, and the account does not name it.
2. **S12** argues only axioms 4, 5, 6 for the normal sets. 1, 2, 3, 6a are missing, and S13 uses 3. Closable: for M+N different from M, take p in M and r in N with p+r outside M. 6a follows from the Archimedean property of the fractions.
3. **S5** cites p9 r18-r21 for cancellation, which is not there. It follows from axioms 3 and 4.
4. **S10** does not say why the restricted cut has two non-empty classes. 6a and 6*) give it.
5. **S17**: p12 only says "proof by 6**)". Surjectivity needs 6a, 6*, or S14. All are available under 6).

S6-S9, S13, S14, S18, S19 and S22-S26 I checked by hand and found sound. S24 indeed needs no foundation. S19 needs the magnitude axioms derived from the real-number axioms, which is immediate but unsaid.

## Principles
The ones named are needed where used. Two remarks:
- D needs no satisfiability: it says every system read that way is uncountable. The reader's "conditional" is over-cautious there.
- C assumes satisfiability with full separation. Plain satisfiability in the formula sense would do, through compactness (upward Löwenheim-Skolem): countable and uncountable models both exist. This is not an error.

## The reader's programs
K01-K11 all pass. Six test less than claimed:
- K01: the "no half" assertion cannot fail, and 6**) is not tested.
- K03: 6**) is not tested, so "only 6a) lacks" is not shown.
- K05: only one inclusion is tested generally.
- K06: only axiom 4 of S12.
- K07: close to a tautology about a sample of Q(√2).
- K08: tests rational approximation, not preservation of products.

K09 and K10 do what they say. K11 is small (few formulas), but not vacuous.

## My checks (checks/run_all.py, J01-J08, all pass)
- J01, J02: the normal-set map (well defined, closed, proper, both inclusions of the sum, injective) on random exact magnitudes.
- J03: density with irrational units.
- J04: illustrates the empty-system counterexample; the argument is the hand one above.
- J05: the iterates of x+(x) in all extensional relations on up to 4 things.
- J06: the diagonal with repeating enumerations.
- J07: non-vacuity of K11.
- J08: the Z[√2] countermodel.

These are samples and small cases. Nothing about all extensions or all models can be computed.

## Table of results
- R023, R119: "stated, proof supplied by a reader" is right, with non-empty systems understood.
- R121: right.
- **R120: not right as written.** The existence of two non-corresponding models, one countable, is proved only if the axioms can be satisfied. answer.md says this, but the status in verdict.tsv drops it. It should read "stated, proof supplied by a reader on condition that the axioms can be satisfied".
