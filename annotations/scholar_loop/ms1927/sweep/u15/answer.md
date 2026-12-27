# Item 15: proofs for R147 and R148

**Item.** Carry out the proof of the two result lines of unit n12, page 67 (R147, R148), or show that they fail.

**What was done.** Read the two pages' text (066 r23 to 067 r02; 067 r13) and the unit's ledger and proofs. R147 is proved by hand with its calculations checked; R148 is derived in natural deduction and the derivation is checked by program. No reading is at stake, so there is no `changes.tsv`. The photographs were not re-examined.

**Outcome.** Both hold.

## R147. The laws of finite sums do not pass to infinite sums without proof (066 r23 - 067 r02)

Meaning: with sum = limit of the partial sums, a law of finite sums cannot be taken over unproved, because some laws are false for series; those that are true get their proof from the limit method.

**1. Removing brackets fails.** The partial sums of 1-1+1-1+... are 1, 0, 1, 0, ...: no limit (K01). Bracketed as (1-1)+(1-1)+... the sum is 0; bracketed as 1+(-1+1)+(-1+1)+... it is 1 (K02). If brackets could be moved as in finite sums, 0 = 1.

**2. Reordering fails, even for a convergent series.** Let h_n = (-1)^(n+1)/n, with partial sums S_N.
- S_2m is a sum of the positive terms 1/(2k-1) - 1/(2k), so it increases and S_2m >= 1/2. Regrouped, S_2m = 1 - (positive terms) - 1/(2m) < 1. So S_2m tends to some L with 1/2 <= L <= 1. Since h_(2m+1) tends to 0, S_N tends to L.
- Reorder in blocks k = 1, 2, ...: the terms with index 2k-1, 4k-2, 4k. Every index occurs exactly once: an odd n = 2k-1 in block k; n = 2j with j = 2k-1 odd is 4k-2; with j = 2k even it is 4k (K04).
- Block k equals 1/(2k-1) - 1/(4k-2) - 1/(4k) = (1/(2k-1) - 1/(2k))/2 (K03: multiplied by 4k(2k-1) both sides are 1).
- So the reordered partial sums satisfy T_3m = S_2m/2, which tends to L/2; T_(3m+1) and T_(3m+2) differ from T_3m by terms tending to 0 (K05).
- The reordered series therefore has sum L/2, and L/2 is not L because L >= 1/2 > 0.

**3. Laws that do hold, by the limit method.** If a_1+a_2+... = A and b_1+b_2+... = B, the partial sums of the series with terms c·a_n + b_n are c·s_N + t_N, which tend to cA + B. Inserting brackets into a convergent series gives partial sums that form a subsequence of s_N, so the sum stays A. (Step 1 shows the converse direction is false.)

Steps 1-3 rest on the hand argument and the standard limit laws (monotone bounded sequences converge); the programs check the identities and finite instances. The judgement that something is "not self-evident" is methodological; what is proved is that the unrestricted transfer is false.

## R148. "All S are P" as "there is no S that is not P" (067 r13)

The page reports the reduction of judgements to existential judgements in words; the predicate-logic form is the readers'.

**Claim.** (all x)(Sx -> Px) <-> not (ex x)(Sx and not Px); likewise (all x)(Sx -> not Px) <-> not (ex x)(Sx and Px).

**Proof of the first.** Left to right: assume the universal statement, and for some a: Sa and not Pa. Instantiation and detachment give Pa, a contradiction; by existential elimination and negation introduction, no such thing exists. Right to left: assume there is none; take an arbitrary a with Sa. If not Pa, then a would be such a thing; so not not Pa, hence Pa. Generalise. The second is the same, without the double negation.

Both derivations are checked line by line by a checker that admits only the rules of natural deduction, with the eigenvariable conditions (K06, K07; K08 shows it rejects violations). Cross-check: all models with 0 to 4 things (K09). The particular judgements ("some S is P", "some S is not P") are existential as they stand.

**Condition.** This is the reading without existential import. If "all S are P" also asserts that there is an S, the equivalence fails exactly when nothing is S, the empty domain included (K10).

## Status

R147 and R148: from *stated, tested only* to *stated, proof supplied by a reader*.

## Open

Nothing for the two lines. The programs do not test whether the report about Brentano is historically right. The first reader's change at r13.11 does not affect the formula proved here; I did not judge it.
