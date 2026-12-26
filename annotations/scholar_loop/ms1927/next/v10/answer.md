# Sum and product of arbitrary normal sets (page 13)

**Item.** For all normal sets M, N, and not only for nine sample values: the pairs (pn+qm, mn) and (pq, mn) with (p,m) in M, (q,n) in N (r02–r03, r05–r06), equal pairs taken as one, make up the sum and the product as page 12 defines them. I added the five properties of r14–r25, which had the same gap.

**Outcome.** Proved for arbitrary normal sets. `checks/proofs.py` contains the proofs; the small checker `checks/kernel.py` accepts each step only by a stated rule (conditions 1–4, definitions, case distinction, induction, exact rational arithmetic). Read literally, without "equal pairs as one", both descriptions are false for *all* M, N.

## Proof

Letters a, c, d, r, s, t, x, y, z are positive fractions (classes of equal pairs). This is allowed: if (p,m) is in M and (q,n) equals it, condition 3 gives a greater pair in M, which is also greater than (q,n), so (q,n) is in M by 4 (K21).

**Lemma A.** For d>0 some r∈M has r+d∉M. Otherwise r₀∈M gives r₀+kd∈M for all k by induction; this exceeds any c∉M, against 4 (K01).
**Lemma B.** For t>1 some r∈M has tr∉M: take r₀∈M, use A with d=(t−1)r₀, and choose the larger of r and r₀ (K02).

**Sum.** S={r+s : r∈M, s∈N}.
1. S is normal. With c∉M, d∉N, always r+s<c+d. If z<y=r+s, then z=rz/y+sz/y. A greater r gives a greater sum (K03).
2. Let M, N be the measures of β, γ in the unit α. S lies in the measure of β+γ, since (r+s)α=rα+sα<β+γ.
3. Conversely let zα<β+γ. By 3 some z′>z also has z′α<β+γ. Put d=z′−z; by A take r∈M, r+d∉M, so β≤(r+d)α. If r<z, then s=z−r has sα<γ. If r≥z, then z∈M; take s∈N with s<z, and z=(z−s)+s (K06).

**Product.** P={rs}.
1. P is normal, similarly (K04).
2. Let β have measure M in the unit α, and η measure N in the unit β. Then rsα<sβ<η.
3. Conversely let zα<η, z′>z, z′α<η. By B with t=z′/z take r∈M, tr∉M, so β≤trα. For s=z/r: sβ≤z′α<η, so s∈N (K07).

S and P mention no unit; this is the independence claimed in r01.

**Order.** If a∈M, a∉N, then N⊂M; and β<γ makes the measure of β a proper part of that of γ (K11).

**Properties r14–r25.**
- 1) Commutative and associative laws: K08. Distributive law: for rs+r′k with r≠r′ take the larger of r, r′ and condition 4 (K09). So the converse inclusion is not a calculation pair by pair.
- 2) By A with d∈N (K10).
- 3) If M≠N, one is a proper part of the other, say M of N. X={x : r+x∈N for some r∉M} is normal and M+X=N (K12, K13). Not both equations: with x∈X, y∈Y, lemma A gives r∈M, r+x+y∉M (K14).
- 4) M·E=M, E={r<1} (K16).
- 5) X={x : xt<1 for some t∉M} is normal, M·X=E (K17); it is unique (K18).
- Examples: (a)+(b)=(a+b), (a)(b)=(ab), hence r26–r28 (K15, K18); (a)<M iff a∈M (K19); the square of {r²<2} is (2) (K20).

## The literal reading fails always

A normal set contains all pairs equal to its members; the literal sets never do.

*Sum.* pn+qm≥2, so no pair (1,b) has the form, but for large b it belongs to M+N (K23).

*Product.* Choose a whole number K≥2 outside M and N. There is an interval of fractions u in P with: u∉N if 1∈M, and u∉M if 1∈N. (If 1 is in M only: t∈M, t>1, and lemma B for N. If 1 is in both and N⊂M: t∈N, t>1, and lemma B for M. If in neither: any u. Condition 3 widens the point to an interval.) For a large prime b it contains a/b with a≡1 mod K!. If (a,b)=(pq,mn), then m=1 or n=1, say m=1. So p∈M, p<K, and p divides both a and K!; hence p=1, 1∈M and a/b∈N, a contradiction. This argument is by hand; K24 confirms the pair by all factorisations for 81 pairs of sets.

The smallest true statement: M+N (M·N) is the set of all pairs *equal to* a pair of the given form. The ink of r02, r03, r05, r06 is clear and shows no such words; no reading is at stake.

## What rests on what

- By program, for arbitrary sets: K01–K21. By hand: the trivial assembly (M≠N gives a member of one outside the other; two inclusions give equality; the converse of the associative law from the commutative), and the literal product.
- That the measures are normal (K05) needs 6a) (Archimedes), which page 12 does not name. That every normal set *has* a magnitude, and so that η exists, is the theorem of page 12 by 6**); I use it, I did not prove it again. K03, K04, K08–K20 do not need it.
- The checker is my own; K25 shows that it refuses reversed and wrong steps. K22 is a separate test by samples. K26 shows that condition 3 is needed.

**Result lines.** `ITEM.md` cites none, and the table is not in the folder. From the account of the lecture I infer R031–R033 (sum, product, order) and R035, R036 (laws, order): `stated, proof supplied by a reader`, for equal pairs as one. A line worded literally stays `fails as written`. The numbers must be compared with the table.
