# Referee report, item g01

**Verdict: stands, with a gap** (certainty 78). The gap is a citation slip in S10 that I can close. It does not touch the page-116 result.

## The statement

- **Page 116, r02-r05.** The page asserts that all epsilons can be removed one after another and that this at once gives the consistency proof for the unrestricted epsilon. The reader proves only a relative consistency and says so. So what is proved is the page's statement in part. Rows r02-r05 agree with the photograph. The page is ms 101, between ms 100 (p. 96) and ms 102 (p. 97), which supports taking "the given procedure" to be pp. 93-96.
- **Page 52 r19.** An assertion without proof, correctly reported.
- **Page 14, r27-r30.** Correctly reported. The page has no word for consistency.

## Steps

- **S10 does not follow from what it cites.** For the ordinals it names restriction 1), uniqueness and "no other axiom". Restriction 1) as worded (p. 52 r20 to p. 53 r01) only forbids. It yields neither {x}, {x,y,z}, α−d, α∩b nor the set W. J05 gives an extensional world with a set holding all its ordinals and no set of exactly these. **Closure:** cite axiom 2) of p. 54 (separation), which gives all of these, and Russell's r as well. The ordinal argument itself (transitivity, comparability, W an ordinal) is correct.
- **S2** is on the page only in part: p. 14 shows 6) and 7), while 1)-5) are claimed on p. 13.
- **S3.** I checked the proof of 1)-7) for normal sets by hand: sums, the difference set, the reciprocal set and the lemma all hold.
- **S15-S19, S21.** Sound. Uniqueness in S15 also uses trichotomy (S14, the line before). The unfolding in S17 is rightly marked as supplied, and it commutes with substitution. The condition that recursion equations contain no epsilon is named.
- **S20.** The counterexample to pp. 91-92 is right. I computed the end piece from the proof tree: its only term is 0, and the formula that must replace the obstacle, 0=0 → 0'=0, is false.
- **S22** is from memory and unchecked. The Presburger remark holds only if the general recursion schema is dropped.
- **Principles not named.** Apart from separation in S10, I found none used silently that matters.

## The reader's programs

All 18 lines pass. Three test less than their text says:

- **K03** announces "all sets united". Its third formula is again the set of all things, and no union occurs.
- **K11** asserts that no y in 0..n equals n+1. It cannot fail and tests no derivation or translation.
- **K17.** The positive half ("holds") restates its own premise with b = k(v), so it cannot fail. Only the negative half tests something.

The others are finite instances, as the file says. K05 is trivial.

## My checks (checks/run_all.py, all pass)

- J01: the page-92 counterexample, with the end piece computed.
- J02: a longer list repairs that example, but not the second one.
- J03: the solutions of M+X=N and M·X=E, with rational and square-root bounds.
- J04: a nested epsilon with a bound parameter, where unfolding agrees with κ.
- J05: the S10 gap.
- J06: the one-thing world of S11 violates 1b). It bears only on the restrictions read as permissions, which is all S11 claims.

## Verdict word and table

The reader's "gap" is the right word for page 116. The proposed statuses are right:

- **R225, fails as written.** The claim rests on the step of pp. 91-92 that fails.
- **R040, stated, proof supplied by a reader.**
- **R106, stated, tested only.** The four known paradoxes are treated, and the strong sense stays unproved.

I had no photographs of pp. 91-97, so what rests on them hangs on the machine reading.
