# Referee's report: completeness of the predicate calculus (pp. 90, 92, 103, 120)

**Verdict: stands, with a gap.** The answers to both questions (S7–S15) stand without reservation. The gap is in S16, a remark added by the reader, on which nothing else rests.

## The statement

It is the page's. P. 90 r25 names "Frage der Vollständigkeit unserer Regeln", p. 103 r05–r06 spells it out, and p. 120 r04–r08 ends with a question mark. No row asserts completeness, so "posed as a question" is the right word. The reader rightly says that the pages give no argument and that the proof is supplied.

P. 120 r05.12: on the photograph the word after "(mit" is cancelled by slanting strokes, and a long stem goes below the line. So Q2 concerns formulas *with* free formula variables.

## The doubtful steps

* **S7, S8.** The lecture has the normal form (pp. 75–77) and Skolem's theorem (pp. 95–96). F* follows from F by the rules, and F from F* by substitution for the new variable. Soundness in infinite domains is routine and declared.
* **S9, S10.** The y-numbers of the last member occur nowhere else, so the schema of the all-sign applies. Freshness is essential: for (Ex)(y)(R(x,y)→R(y,x)), A(1,2)∨A(2,1) is an identity, yet a 3-cycle refutes the formula (J04).
* **S11.** Correct. A valuation falsifying D_m falsifies every earlier member, and the choice keeps infinitely many n at each step. The principle is needed: a valuation falsifying D₁ may have no continuation (J05), and there are formulas with a model on the numbers but no computable one (from memory). No axiom of choice is hidden.
* **S12.** Prime formulas that occur in no 𝔄ₙ may take any value. Unsaid, harmless.
* **S13.** The identity clause is p. 102 dualised, and it holds (J07).
* **S14, S15.** Correct for (X) over *all* logical functions, impredicative substitution included.
* **S16 does not follow from what it cites.** From Q2, the finitary underivability of ¬𝔇 on the first stage and Gödel's second theorem one gets: Q2 is not provable *in the second stage with 𝔇*. "A finitary answer is impossible" needs a further premise, that every finitary proof can be carried out in that system. Gödel himself left this open in 1931 (from memory). The proof does not have the premise and does not name it. Section 4 of answer.md ends with the correct weaker sentence, but its bold heading and S16 say more. **Mend:** write "not provable in the second stage with the axioms of p. 117", or name the premise.

## The principles

Those named for S11, S14 and S15 are needed. Two slips in section 5:

* The deduction theorem is listed as needed, but S7–S15 do not use it; only S16 does.
* "Really missing is only (d)" does not agree with the row for (c), nor with verdict.tsv, which also names the fresh variables.

## The reader's programs

All nine pass. K01–K06 test what they say (K04 openly a sample). Three test less than the steps that cite them:

* **K07** (for S7) compares validity on two things for one prefix. S7 claims deductive equality, which is about derivations.
* **K08** (for S14): the half "safe over all sets" cannot fail. If Z is among the sets, the instance follows for any property (J08).
* **K09** (for S16) shows only that 𝔇 has no small model. That bears on neither the underivability of ¬𝔇 nor S16.

## My own checks (8, all pass)

* J01: the order of p. 98 with its own examples; freshness for r ≤ 4, s ≤ 3.
* J02: the theorem itself for one one-place letter: valid iff some Dₙ (n up to 5–10) is an identity. All matrices for three prefixes, every seventh for a fourth.
* J03: (Ex)(y) with one two-place letter, all 65,536 matrices: D₂ is an identity (31), or one function falsifies 30 links.
* J04, J05: freshness and look-ahead cannot be dropped.
* J06: Skolem's step on three things, with the substitution back.
* J07: identity against I, 1,024 formulas, up to three things.

No counterexample was found. The general steps S8, S10–S15 were checked by hand.
