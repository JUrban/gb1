# Referee's report: item 12, page 118, r15–r18 (R270)

**Verdict: stands.** Every step of the lemma and of the theorem follows from what it cites.

## The statement

I read r15–r20 against the photograph. The page says: instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,·)" we now have the equivalence (X)(Y)(x)𝔄 ~ (X)(Y)(Z)(x)(y)𝔅. The answer proves "deductively equal if and only if the equivalence of the closures is derivable", for any number of free variables. That is the page's statement in general form, in the calculus of pages 063–067 and 114. "Deductively equal" is mutual derivability, as on pages 071–072.

The answer rightly says that "derivable" must mean the second stage on both sides. If the page meant first-stage deductive equality, only (⇒) would hold without restriction.

## The steps

* **Cases 1–3.** Identical formulas (J02).
* **Case 4.** The reason needed is that 𝔓 has no free variable of either kind. It is named. For open 𝔓 the step fails (J04).
* **Case 5.** The schema now has the antecedent 𝔓 & 𝔘, so the variable must be absent from both. Both reasons are named.
* **Case 6.** The consequent becomes 𝔓 → 𝔘, so again two conditions are needed. Both are named. With only "not in 𝔘" the step would fail (𝔓 = A(a), 𝔙 = ¬A(a), 𝔘 = C; J04).
* **Case 7.** For (X), importation, rule, exportation; for (EX), exchange, rule, exchange. The rules carry no condition on the other side, so nothing is missing.
* **Case 8.** Correct. The precaution about clashes is unnecessary: no quantifier is ever put in front of a part containing 𝔓.
* **Exhaustiveness.** The cases cover every rule in the answer's list, and renaming, which the list omits but case 8 treats.
* **(⇒).** Dropping the signs of cl𝔄 gives 𝔄 as a derived line, so the given derivation of 𝔅, substitutions included, may be appended. Binding gives cl𝔅. The premise cl𝔄 is closed, so the lemma's hypothesis is met; likewise for cl𝔅.
* **(⇐).** Bind, detach, drop; correct. Binding a derived formula without antecedent is the rule of page 067.

Two remarks on wording, neither a gap:

1. The answer's list of rules gives only "a is not in 𝔘". Pages 063 and 114 say more: the variable stands *only at the argument place* in 𝔙. (From 𝔘 → a = a one may not pass to 𝔘 → (x)(x = a).) Cases 5 and 6 leave 𝔙 untouched, so this condition carries over from the given step.
2. The side remark on arithmetic cites Gödel for the first stage. For "on the second it is" it names no theorem. What is needed is that the second stage, with formulas containing bound formula variables substitutable for A, defines truth for first-stage arithmetic and so proves its consistency. This is standard; the theorem does not use it.

## The first reader's programs

All 20 checks pass. K02–K10 and K14 really build derivations, and a separate pass re-checks each line by the rules. K15, K16, K18, K19 do fail at the named conditions.

One check tests less than its line says: K17 prints that A and A ∨ ¬A "are not deductively equal", but computes only that the equivalence of the closures is false. The other half is true, and nothing in the proof rests on it.

## My own programs

`checks/run_all.py`, no code of the first reader, six checks, all pass:

* J01: the statement on all 256 pairs of truth functions of A, B, with deductive consequence computed as closure under substitution and inference: no counterexample.
* J02: the propositional formulas.
* J03: 600 random derivations from closed premises, with *named* bound variables and with renaming as a rule, lifted by cases 1–8. All succeed. 441 end formulas were small enough to evaluate, and are true in one and two things.
* J04: six open premises, for cases 4, 5, 6 and both kinds of variable: the step fails and 𝔓 → 𝔊 is false.
* J05, J06: the page's example r19–r20 in both directions, and back from the equivalence.

J03 is a sample; the induction itself I checked by reading.
