# Pages 84, 86, 87, 88: derivable, identical in the finite, and valid

## What is defined
* k-zählig identisch (pp. 82-83): the transform of a formula over the things 1, ..., k, with (x) as conjunction and (Ex) as disjunction, is an identical formula of the propositional calculus for every replacement of the free variables.
* Logical function Φ(a): an assignment of wahr or falsch to every thing of a domain; its set φ (p. 88, r09-r17).

## What is claimed
* **T1** Every derivable formula is k-zählig identical for every k (84 r01-r06).
* **T2** (k+1)-zählig identical implies k-zählig identical, but not conversely (84 r07-r12).
* **T3** The formula 𝔉: (x)¬A(x,x) & (x)(y)(z)(A(x,y) & A(y,z) → A(x,z)) → (Ex)(y)¬A(x,y) is k-zählig identical for every k (86 r03-r13, proof to 87 r15) and not derivable (87 r16-r29).
* **T4** So there are formulas generally valid only in the finite (88 r01), and the converse of T1 fails even when *all* k are taken together.

𝔉 is stated on p. 85, which was held back. I take it from its transform (86 r03-r13), from the application to < (87 r22-r27) and from the ink of p. 85 that shows through p. 86 in mirror writing (quantifiers, both atomic formulas of the premise and the conclusion legible, bars faint).

## Proof of T1 (text, details mine)
1. Identical formulas remain identical. (x)A(x) → A(a) becomes A_1 & ... & A_k → A_i (83; for k = 2 in the text).
2. The schema for (x): from 𝔄 → 𝔅(i) for all i follows 𝔄 → 𝔅(1) & ... & 𝔅(k) (83). Dually for (Ex): mine.
3. Substitution goes over into substitution (84 r01-r02), the Schlußschema into the Schlußschema (r03).
4. So by induction on the derivation, first for k = 2 (r04-r05), then for any k (r05-r06).

Taken for k = 1 this is the consistency proof of pp. 81-82.

## Proof of T2 (text, step 3 made explicit only in the example)
1. In the (k+1)-fold transform put for each variable with an index k+1 the one with index 1 instead (r10-r12).
2. An identical formula goes over into an identical one.
3. Every conjunction or disjunction now has its first member twice; drop the second (r19). What is left is the k-fold transform.
4. Example (r13-r20): (Ex)(A(x) & B(x)) & (Ex)(A(x) & ¬B(x)) → (x)A(x). With A_1 for A_2 and B_1 for B_2 the two-fold transform becomes the one-fold. The formula is identical for k = 1, 2 and for no k ≥ 3 (mine: let two of the things be A, one of them B). The page does not say this; it would also serve as example for the failing converse.

## Proof of T3, first part
Assume a distribution of values with the premise true and the consequent false (86 r14). Write i < j for "A_ij is true". Then < is irreflexive and transitive, and each i has some j with i < j.

1. A_{1 n} is true for some n; n ≠ 1; renumber so that n = 2 (86 r15-r20).
2. A_21 is false, by the clause ¬A_12 ∨ ¬A_21 ∨ A_11 (r09, r22).
3. A_{2 n} is true for some n ≠ 1, 2; renumber: n = 3 (r23). A_32 and A_31 are false (last line of the page), so A_{3 n} is true for some n ≠ 1, 2, 3 (r24).
4. In general let A_12, ..., A_{r-1,r} be true and A_r1, ..., A_rr false, r < k (87 r02-r03). Then A_rs is true for some s, necessarily > r; renumber: s = r+1 (r04-r05).
5. A_{r+1,r} is false, else A_rr were true (r06; reason mine).
6. A_{r+1,r-1} is false, else with A_{r-1,r} A_{r+1,r} were true (r07-r11). In the same way A_{r+1,r-2}, with A_{r-2,r-1} (r13), and so on to A_{r+1,1}.
7. A_{r+1,r+1} is false by irreflexivity (r14; reason mine). So the hypothesis holds for r+1.
8. For r = k: A_k1, ..., A_kk are all false, so the last member of the consequent is true: contradiction (r15).

The renumberings are harmless since the transform is symmetric in 1, ..., k and each one moves only the numbers above r. In other words: in a finite irreflexive transitive order a chain that always goes on would need more than k things. He proves it wholly in propositional variables, without speaking of an order. I checked the claim by calculating all distributions for k = 1, 2, 3, 4.

## Proof of T3, second part
1. If 𝔉 were derivable it could be applied to < among the numbers (87 r16-r21). This uses that the calculus is correct for a contentual interpretation in an infinite domain; T1 covers finite ones only.
2. (x)¬(x < x) and transitivity are satisfied there (r22-r24).
3. So there would be a number to which there is no greater one (r25-r29), which is false.

Bernays notes what is used: the number series, supposed free of contradiction (88 r02). He says the underivability can be shown without it (r03-r05) and calls this a proof, in a way, of the possibility of the infinite (r05-r06). The proof is not on these pages. What has to be shown (mine) is that irreflexivity, transitivity and (x)(Ey)R(x,y) do not contradict one another in the calculus.

## What depends on what
* From before: pp. 63 (rules), 81-83 (transform). Used later: "k-zählig identisch" on pp. 90, 94, 99, 101; the turn of T4 on p. 100 (for one-place predicates identical in the finite does imply valid) and in Löwenheim's theorem, pp. 97-100, where a formula satisfiable but not in the finite is supposed, as the negation of 𝔉 is; the negation of 𝔉 as definition of infinity on pp. 120 and 124.
* With p. 88 r07 a second notion begins: truth of a formula for logical functions over any domain. By p. 90 k-zählig identical is validity in a domain of k things.

## Known results
T1-T4 stand, to my knowledge, in much the same form in Hilbert-Bernays, Grundlagen I (1934). There too the finite is separated from the infinite by the three formulas (irreflexive, transitive, no last element). The lecture has the matter some years earlier and proves the finite case inside the propositional calculus. I had no text at hand to compare word for word.

## Slips of the writer
* 84 r15: outer brackets round the two disjunctions not written. 86 r09: brackets round the clause not written.
* 88 r11: "jeden" where "Dinge" asks for "jedes".
* No mathematical error found.

## Changes of sense made by the ink
* 84 r05 "jede *solche* Formel"; 84 r11-r12 "eingesetzt *wird* ... *der* Index 1"; 84 r17-r18 "für A_2 *ein* A_1, für B_2 *ein* B_1" (not an equivalence).
* 87 r23 "*erfüllt*" (not "erfüllbar"); 87 r16 "könnte".
* 88 r15 "hat *eindeutig* den Wert"; 88 r12 Φ(a).
* 86, lower edge: an unread line, "~~schließlich A_{k,n_k} wahr~~ A_32, A_31 falsch".

## Open
* 84 r11 "weil" or "wo", 84 r06 "wenn" or "wo": more dated cuttings of "wo" would settle them. The sense does not depend on them.
* 86 r15: whether the dots below the struck formula restore it: only the original can tell.
* Two short struck outlines (86 r20, 87 r25) are not read.
* p. 85: wording of the introduction of 𝔉, to be had from the page itself.
