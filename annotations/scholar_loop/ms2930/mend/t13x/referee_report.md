# Referee's report: the long formula and Nicod's formula as full systems (page 16)

**Verdict: stands, with a gap (step 4(a)). The gap can be closed, and I close it below.**

## The statement

It is the page's. I compared r12–r14 and r17–r22 with the photographs: formulas and brackets agree, including the opening bracket in r13. Page 16 r01–r02 poses the problem of deriving all identical formulas from a few. Page 17 lists substitution and the detachment scheme as rules, asks which formulas suffice, and gives Nicod's scheme as X, X/(Y/Z) : Z. The page asks and does not assert sufficiency; `answer.md` says so.

## The steps

**Section 1 (long formula).** Steps 1–5 follow exactly as stated (J05). In step 6 the wording is wrong: A→t is not "a case of K". It comes from t→(A→t) by one detachment with t. The step names t as a theorem, so nothing is missing (J06).

**Section 2 (Nicod).** Steps 1–4 follow. Step 5 calls (Σ₁/π(D₁))/π(D) "a case of 3" after step 4 allowed any Σ₁. With any Σ₁ that is false; the formula is then not even identical (J08). Line 3 with P := π(D) gives it only for Σ₁ = (E/D)/((D/E)/(D/E)). Since step 4 leaves Σ₁ free, this choice is available, and π(D) then comes out (J07). The condition is only unnamed. In step 8 the three stroke facts are stated without a reason; they rest on the program, whose derivations I read.

**Section 3.** Only the order of the derivations is given; the proofs are in `proofs.txt`, which I replayed (J03, J04).

**Section 4(a), the gap.** "Deduction theorem, by induction on the length of the derivation, from K and S." The rules named at the head are substitution and detachment, and for Nicod his own rule. Two cases of the induction are not covered.

1. *Substitution.* From the hypothesis A follows B by substitution, but A→B is not identical (J10). As worded the theorem is false. It needs the proviso that no substitution touches a letter of a hypothesis.
2. *Nicod's rule with Y different from Z.* One needs that H→X and H→(X/(Y/Z)) give H→Z. K and S do not give this: a table of four values satisfies K, S and the rule and refutes (A/(B/C))→(A→C) (J11). Step 6 gives the passage from X/(Y/Z) to X→Z only for theorems, not under a hypothesis.

**Closing it.** State (a) so: *if φ is obtained from hypotheses and theorems (substitutions already made in the theorems) by the step X, X→Y : Y alone, then H→φ is obtained from the remaining hypotheses in the same way.* The cases are then φ = H (H→H, from K and S), φ a theorem or another hypothesis (K), and detachment (S). Steps (b)–(d) need no more: they put ready-made instances of the table lemmas, of X→¬¬X and of proof by cases to the literals, and detach. In Nicod's system those lemmas are all of the form X→Y = X/(Y/Y). The first reader's program works in just this way, but `answer.md` does not say so.

## The programs

All 20 checks pass. The kernel makes theorems only by axiom, substitution and rule, and `replay` rechecks every line with separate code, so K03–K19 are real derivations and not tautology tests. The lists in K13–K17 are complete (J16). One check tests less than its line says: K02 announces "brackets by stroke length", but the bracketing is typed in by hand and only letters, strokes and identity are compared. Harmless: with the long strokes as main strokes four bracketings remain, and only the one used is identical (J02).

## My own program

Sixteen checks, all pass; no code of the first reader:

* the 505 lines of `proofs.txt`, read as text and replayed from axioms I typed from the photographs;
* sections 1 and 2 (steps 1–5) rebuilt step by step, steps 6–8 checked for form and identity;
* attempts to break the result: of all three-valued tables closed under the rule, 34 satisfy Nicod's formula and 264 the long formula, and every one of them satisfies K, S and N;
* section 4 with (a) repaired, carried out from K, S, N for 111 identical formulas.

No counterexample.
