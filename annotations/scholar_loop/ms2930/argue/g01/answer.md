# Completeness of the predicate calculus (pp. 90, 92, 103, 120)

**Verdict: posed as a question**, in two forms. Both answers are yes; the first can be proved mostly with means the lecture has by p. 100.

## 1. What is asked

* **Q1** (p. 90 r25; p. 103 r05–r06). Are our rules complete; is every valid formula derivable in the predicate calculus? "Valid": true for all logical functions over every non-empty domain (pp. 88–89).
* **Q2** (p. 120 r04–r08). If a first-stage formula with free formula variables is provable on the second stage, is it provable on the first?

Only p. 92 r19–r21 has a claiming tone: dependence = validity. In the "wider sense" of p. 90 r19 this is a definition; for derivability it would be Q1. No row asserts Q1.

## 2. The page's own argument

None for the general statement. The pages give:

1. 𝔖 is derivable from closed axioms iff 𝔄₁&…&𝔄ₖ→𝔖 is derivable (90 r15–r18, 92 r15–r18; no proof).
2. The other notion: validity after replacing the basic relations by variables (90 r19–r23).
3. Are the two the same? "Only tried out empirically": elementary geometry can be done in the calculus (90 r25–r26). Evidence, not argument.
4. With validity, "categorical" means 𝔄→𝔉 or 𝔄→¬𝔉 valid; "there then remains the question" Q1 (103 r02–r06).
5. Validity is now rendered by provability of the closure with bound formula variables (118), so the "former problem" is "made precise" as Q2 (120 r04–r08).

Cases the lecture settles, each by *deriving* the formulas that meet the criterion: ∀…∀, ∃…∃ (92–93), ∀…∀∃…∃ (94), one-place predicates (97, and 100 in so many words). The converse of Q1 (derivable, hence valid) is shown for finite domains on p. 84 and used for the numbers on p. 87.

## 3. Proof of Q1, close to the lecture's route (supplied)

**(a) Reduction.** Bind free individual variables (92 r01). By Skolem's theorem (95–96) 𝔉 is deductively equal to
𝔉* = (Ex₁…x_r)(y₁…y_s)𝔄, 𝔄 without quantifiers; r, s ≥ 1 by vacuous members. The rules preserve validity, so if 𝔉 is valid, 𝔉* is; if 𝔉* is derivable, 𝔉 is.

**(b) Numbering.** Order the r-tuples of numbers as on p. 98: by highest number, then lexicographically. For the n-th tuple tₙ let 𝔄ₙ be 𝔄 with tₙ for the x and the s new numbers (n−1)s+2,…,ns+1 for the y. The entries of tₙ are ≤ n ≤ (n−1)s+1, so they are already in use, and the y-numbers are fresh. Put Dₙ = 𝔄₁∨…∨𝔄ₙ, prime formulas counting as propositional variables.

**(c) If some Dₙ is an identity, 𝔉* is derivable.** Write free variables for the numbers. Those for the y of 𝔄ₙ occur only in 𝔄ₙ, so the schema for the all-sign gives Dₙ₋₁∨(y…)𝔄(tₙ,y…), and A(a)→(Ex)A(x) gives Dₙ₋₁∨𝔉*. Repeat; contract. (P. 94's "disjunctive schema", with a new binding between the steps.)

**(d) If no Dₙ is an identity, 𝔉* is not valid.** Every Dₙ is falsified by some valuation. List the prime formulas P₁, P₂,…. Choose for P₁ a value such that for infinitely many n some valuation falsifying Dₙ has it; then for P₂ likewise among these; and so on. This fixes logical functions on the numbers. Each 𝔄ₙ has finitely many prime formulas, so some falsifying valuation of a D_m, m ≥ n, agrees with them: 𝔄ₙ is false. Every r-tuple is some tₙ; hence for all x there are y with 𝔄 false, and 𝔉* is false in the domain of the numbers.

By (a), (c), (d): 𝔉 valid ⇒ 𝔉* valid ⇒ some Dₙ is an identity ⇒ 𝔉* derivable ⇒ 𝔉 derivable. ∎

*With identity:* 𝔉(=) is valid iff the implication from the equality conditions to 𝔉(I) is (p. 102, dualised). Derive that, put = for I and detach the axioms of equality.

## 4. Q2

**Yes, from Q1.** Let a first-stage 𝔉 be provable on the second stage. Interpret (X) over *all* logical functions of a domain. The rules of p. 114 and substitution, also of formulas that themselves bind (X), then preserve truth in every domain. So 𝔉 is valid, and by Q1 derivable on the first stage. ∎

**"Making precise" is not mere rewording.** Q1 implies Q2 as shown. Q2 gives Q1 back only if every valid first-stage formula is provable on the second stage, which the page does not say. P. 118 only puts provability "in place of" validity.

**Q2 cannot be answered by finitary means** (argument mine; theorems from memory). Let 𝔇 be the conjunction of the axioms of p. 117 without induction. ¬𝔇 is not provable on the first stage; this has a finitary proof. If Q2 holds, ¬𝔇 is not provable on the second, so the second stage with 𝔇 is consistent. With unrestricted substitution, and the number concept of p. 117, that system contains arithmetic with bound predicates. By Gödel's second theorem (1931) its consistency, hence Q2, is not provable within it. This depends on the substitution rule being unrestricted, which the lecture does not say (p. 113 is held back).

## 5. What the proof needs that the pages do not name

| needed | in the lecture? | to be had 1929/30? |
|---|---|---|
| step (c): instances whose y are fresh | half: p. 94 has disjunctions of instances, not with ∀ inside | yes: Herbrand, Gödel (from memory) |
| step (d): infinite selection from finite stages (König's lemma) | no; pp. 98–100 number things in the same order but *start* from satisfying functions and select by choice | yes: Skolem 1922, König 1926/27 (from memory) |
| "infinitely many n or not" for an infinite totality | tacitly: logical functions have determinate values, p. 88 | yes, not finitary |
| rules preserve validity in infinite domains | used p. 87; proved only for finite ones, p. 84 | yes |
| deduction theorem (92 r18) | stated p. 90, no proof | yes |
| for Q2: all sets of an infinite domain as range of (X) | the "standpoint of set theory", p. 116 | yes |

Really missing is only (d). Skolem form, enumeration and derivation from a disjunction of instances were all there. Gödel's proof (dissertation 1929, printed 1930; from memory) has the same parts. Hilbert and Ackermann (1928) likewise call completeness unsolved, with purely empirical confirmation (from memory). The pages show no knowledge of Gödel's result.

## 6. What was computed

Nine checks. K01: the numbering. K02: derivation (c), variable conditions tested on syntax trees. K03: prefix (Ex)(y), one two-place letter, all 65,536 matrices: valid on 4 things iff D₂ is an identity; on 3 things this fails, in agreement with the bound four of p. 101. K04: for a sample of the others one periodic function falsifies the first 59 links. K05: an example needing D₂. K06: for the formula of p. 86, < falsifies every Dₙ up to 3000. K07: Skolem's step. K08: impredicative substitution is safe over all sets, unsafe over a restricted family. K09: 𝔇 has no model with 1–4 things. (a) and (d) are hand proofs.

## 7. Rounds between argument and ink

1. *Does p. 103 assert or ask?* r05: after struck outlines, "es bleibt dann noch die Frage, ob jede"; r06 ends with dot and long hooked stroke, the outline of "Ableitbarkeit" in 90 r17 and 92 r18, and "ist". A question; nothing changed.
2. *Q2 with "no free formula variables" would exclude the very formulas concerned.* 120 r05.12: after "(mit" stands a word crossed by slanting strokes. Under them: a long stem from below the line, rising into an arch that bends down at the right. "keine" (90 r18, 92 r02) is a flat wave without stem. Stem and arch are those of "Formel" in r04, r05 and r06. So he began "(mit Formelvariablen", cancelled, and wrote "freien Formelvariablen". Q2 is about formulas *with* free formula variables. That identification is probable; that it is not "keine", nearly certain. (I knew the earlier readers' opinion.)
3. *Is 90 r25 a claim?* "Frage der Vollständigkeit unserer Regeln." and, after the stop, a short sentence beginning with "nur". The last outlines fit "empirisch ausprobiert"; I have no cutting for them. No change.

## 8. Open

P. 91, directly after the first question, and p. 113 are held back. R236 and R276 keep the status "left open by the page"; their notes may say that a reader has supplied proofs.
