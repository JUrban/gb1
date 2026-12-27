# u13: R120 (page 108) and R137 (page 110, struck)

**Item.** Prove, refute, or set aside: Zermelo's axioms have models not in one-one correspondence, one of them countable (R120, rows r18-r22); 2^16+1 = 65537 is prime (R137, rows r21-r22).

**Outcome.** Both hold. R137 is decided completely by program. R120 is proved by hand in ZFC, with the axioms read as first-order (separation as a schema over formulas, Skolem's reading).

## R137

No d in 2..256 divides 65537, and 256 is its integer square root (K01). Independently, 3 has order 65536 modulo 65537 (K02). So the struck example of page 110 (a prime 2^n+1 above 60000) is right too (K03).

## R120

**Language and axioms.** Membership and equality. Extensionality; a thing exists; adjunction of one element; separation, one axiom for each formula; union; power set; infinity (a set containing the null set and, with x, also x+(x)); choice for disjoint non-empty sets. The last condition is needed (R113, S17).

**1. A model M = V_{ω+ω}** (V_0 empty, V_{α+1} = all subsets of V_α, unions at limits). M is transitive, so extensionality holds. Let the sets named lie in V_α. A pair, or a+(c), lies in V_{α+1}. A subset of a lies in the same level as a, so every instance of separation holds. The union stays in the level; the power set is one level up. ω lies in V_{ω+1}. A set of representatives is a subset of the union. Since ω+ω is a limit, all these stay in M. K04 computes the rank bounds on finite levels; the general step is this argument.

**2. M is uncountable.** It contains every subset of ω, and by Cantor no map of ω reaches all of them (K05 is the finite kernel).

**3. A countable model N.** For each formula ∃y φ(y, x1..xn) choose f: M^n → M such that f(a) satisfies φ(y, a) in M whenever some element does. Put N_0 = empty, N_{k+1} = N_k with all values f(a), a from N_k (for n = 0, the chosen element itself), and N = the union of the N_k. There are countably many formulas and finite tuples, so N is countable.

For every formula ψ and a in N: ψ(a) holds in N iff it holds in M. Induction on ψ. Atoms: N carries the restricted relation. Negation and conjunction: immediate. ψ = ∃y χ: a witness in N is a witness in M by the induction hypothesis. Conversely, if M has a witness, a lies in some N_k, so f(a) is in N_{k+1} and is a witness in M, hence in N by the induction hypothesis.

So N satisfies every axiom. It is not empty, and it is infinite, since "there are at least m things" holds in M for each m. K06 runs this construction on small structures; it illustrates the induction and does not prove it.

**4.** N is countable and M is not. Both satisfy the axioms, and there is no one-one correspondence between them. This is the statement.

**What it rests on.** ZFC as the framework (it supplies M and the choice of the f). Without a framework that gives some model, the statement is conditional: if the axioms have a model, step 3 applied to it gives a countable one.

## The reading of separation matters

If separation holds for every subset of a set's elements in the model (second-order), there is no countable model. Take a set w with infinitely many elements and its power set P in the model. Every collection of elements of w is then the extension of some element of P, so the model is uncountable by Cantor. This agrees with R121 and X17. The result table's R120 is true in Skolem's sense, which is the sense of the theorem the page reports.

## Remark on the ink

The row r22 has an inserted sign above the line, carried as the unread token r22.16. I looked at r22_b and could not read it, and I propose nothing for it. The proof covers the sentence as the results table has it. If the sign were a negation, the report of Skolem's theorem would be false; an editor who reads it should check this.

## Status

R120: stated, not checked → stated, proof supplied by a reader. R137: stated, tested only → stated, proof supplied by a reader (the statement is struck on the page).

## Open

Only the sign at r22.16. No formula reading is at stake, so there is no changes.tsv.
