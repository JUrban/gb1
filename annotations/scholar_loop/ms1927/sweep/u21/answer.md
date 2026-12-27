# R208 (page 86): functionals, formulas, substitution for A

**Item.** Prove what R208 asserts, or show that it fails, or that there is nothing to prove.

**Outcome: proved by hand.** The definitions of functional and formula themselves (r01-r17) need no proof. The assertions attached to them (ledger L01-L05) hold, under the readings of the page stated below. No reading is at stake.

## Setting

Basic variables a, b, ...; basic signs 0, 1, 2; function signs (φ, δ); the stroke. A **functional** in the wider sense (r15-r16) is a tree built from variables and basic signs by the stroke and by filling function signs. A **prime formula** is s = t, a formula variable with functionals, or Zt (r06, r08, r17); a **formula** is built from prime formulas by the connectives (r09). I treat formulas without bound variables, apart from the example of r20. Expressions are taken as trees (unique reading is assumed).

For a map m from variables to functionals, E[m] replaces all occurrences of those variables in E at once.

## 1. A functional for a basic variable gives a functional or formula (r18)

Induction on the tree. A variable becomes itself or the inserted functional; a basic sign is unchanged; a stroke or function sign is applied to functionals by the induction hypothesis, and in the wider sense that is a functional. Prime formulas then stay prime formulas, and connectives are preserved. ∎

The wider sense is needed. In the narrower sense (r01-r07, strokes on basic signs only) a' with a := φ(b) gives φ(b)', which is not a narrow functional. Every narrow functional is a wide one (K03).

## 2. The example of r20

The free variables of ε_a(a = 0) are those of a = 0 without the bound a: none. So a does not occur free in it. ∎

## 3. Substitution lemma

Let m, n, k be such maps with (m(x))[n] = k(x) for every variable x of E. Then E[m][n] = E[k].
Proof by induction on E: for a variable this is the hypothesis; for a basic sign both sides equal it; every other node commutes with replacement. ∎

## 4. Substitution for A𝔞 in two steps (r21-r23, page 87 r00)

Let F be the formula chosen for Aa. At a place A𝔞 the page's procedure is: put F for Aa, then put 𝔞 for a. By §3 with k(a) = 𝔞 the result is F[a := 𝔞], and by §1 it is a formula. Doing this at every place A𝔞₁, A𝔞₂, ... of a formula H, with the same F, gives a formula: induction on H, the other parts of H being unchanged. ∎ This holds also if 𝔞 contains a.

**How the second step must be taken.** It acts on the inserted F only. Applied to the whole resulting formula it would also change other occurrences of a. For H = (A0 → a = 0) and F = (a = a), inserting at the place gives 0 = 0 → a = 0; setting a := 0 afterwards everywhere gives 0 = 0 → 0 = 0 (K08). With two places A0 and A0' no single later substitution for a could serve both. The page's wording is about what a substitution "for A𝔞" means, so I read it locally; this is not counted as a fault.

## 5. Another basic variable instead of a (page 87 r01)

Let c not occur in F (or be a), and F_c = F[a := c]. Take m: a ↦ c, n: c ↦ 𝔞, k: a ↦ 𝔞. On every variable x of F, (m(x))[n] = k(x), since x ≠ c unless c = a. So F_c[c := 𝔞] = F[a := 𝔞]. ∎
The proviso is needed: for F = (a = c) the detour gives 𝔞 = 𝔞 instead of 𝔞 = c (K06). The page does not state it.

## 6. The same formula at all places (page 87 r00)

This is a stipulation. It cannot be dropped: in A0 → A0, one formula at both places gives G → G, which is correct; 0 = 0 at the first and 0 = 1 at the second gives a false formula (K11).

## Remark beyond the page

For two argument places, A(a, b), the two arguments have to be put in at once, or through new variables c, d (§3). One after the other fails: F = (a = b) with arguments b, 0 gives 0 = 0 instead of b = 0 (K09). The text examined here describes one argument place, so nothing on the page is contradicted.

## Checks and limits

`checks/run_all.py`: 11 of 11 pass. They are bounded exhaustive tests of §§1, 4, 5 and the two-place case, and they confirm the counterexamples. The general statements rest on the inductions above, not on the tests. Not covered: formulas with quantifiers or ε inside F or H, where capture conditions would be needed; R208 as ledgered does not test them.

**Table.** R208: "stated, tested only" should become "stated, proof supplied by a reader".
