# Pages 5-8: truth functions, their laws, and the normal forms

Quoted: what the pages say, in modern dress. Marked [R]: my reconstruction. 1 = wahr, 0 = falsch; bars are written as ¬.

## 1. End of the introduction (p. 5, r01-r18)
Aristotelian logic has systematised inference only for a narrow domain, predicates with one subject. Taking the problem further leads to the foundations of mathematics and to set theory. Theoretical logic also stimulates philosophy: it throws new light on the relation of logic and mathematics, giving insight about logic on the one hand and into the nature of mathematical method on the other. Literature: Couturat, Behmann, Carnap, Hilbert-Ackermann. No previous knowledge is needed, only a capacity for mathematical thinking.

## 2. Definitions
* **D1** (p. 5 r22). &, ∨, →, ¬ are introduced as truth functions. The tables of &, ∨, ¬ are taken as known.
* **D2** (p. 5 r23 - p. 6 r01). → is to be a truth function such that A and A→B are both true only if B is true. That is: 1→0 = 0; otherwise A→B = 1.
  [R] The requirement is equivalent to 1→0 = 0. The clause "otherwise 1" is an additional stipulation: of the 8 functions that satisfy the requirement he takes the one true in the most cases.
* **Example** (p. 6 r07-r09). "Every horse has 5 feet → two horses have together 11 feet", and the same with 8 feet, are both true, because the antecedent is false. The consequent is false in the first and true in the second; no arithmetical connection is asserted. He first drafted both in words ("Wenn … so"), struck this out and wrote them with the arrow.
* **D3** (p. 7 r08-r15; p. 8 r20). Conjunctive and disjunctive normal form, explained by the way they are produced, not by a formal definition.
* ~ is not defined in words; p. 7 r13-r14 rewrites A~B as (A→B)&(B→A).

## 3. Laws of calculation (p. 6 r10 - p. 7 r07)
1. Associativity and commutativity of &, correspondingly of ∨ (r10-r11). Stated.
2. (A&B)∨C = (A∨C)&(B∨C) (r12). Proved.
3. (A∨B)&C = (A&C)∨(B&C) (r15). Stated.
4. A&1 = A, A&0 = 0, A∨0 = A, A∨1 = 1 (r16-r17). Stated.
5. A&A = A, A∨A = A (p. 7 r00-r01). Stated.
6. (A∨B)&B = B, (A&B)∨B = B (p. 7 r05-r06). Stated.
7. A&¬A = 0, A∨¬A = 1 (p. 7 r09). Stated.

**Proof of 2** (r13-r14, his): (i) if C = 1, both sides are 1; (ii) if C = 0, both sides have the value of A&B. The rules in 4 are what is used. [R] For 3 in the same way: C = 1 gives A∨B on both sides, C = 0 gives 0. [R] For 6: (A∨B)&B = (A∨B)&(0∨B) = (A&0)∨B = B by 2 and 4; the second dually by 3.

**Remark** (r19): "Two distributive laws! Double kind of analogy to +, ·." Since both 2 and 3 hold, & may be compared with · and ∨ with +, or the other way round. In arithmetic only the analogue of 3 holds. The transcription has here "Zwei Darstellungen für Gesetze!", which hides the point.

## 4. Multiplying out and shortening (p. 7 r02-r07)
1. Given (A&B&C)∨(B&C&D) (r02).
2. By law 2: (A∨B)&B&(C∨B)&(C∨A)&C&(D∨A)&(D∨B)&(D∨C) (r03-r04). [R] Nine products; B∨B = B and C∨C = C by law 5; B∨C coincides with C∨B; eight remain.
3. By law 6 the five underlined members fall away beside B or C (r05-r06).
4. Result: B&C&(A∨D) (r07).

## 5. Production of the normal forms (p. 7 r08-r18)
Steps (his): 1) remove →, ~; 2) shift negation on to the single variables; 3) apply the laws of calculation for &, ∨.
[R] Step 1 uses A→B = ¬A∨B, applied in r15 but never stated on these pages; step 2 uses De Morgan (section 7, p. 8) and double negation (not stated); step 3 uses law 2 to reach the conjunctive, law 3 to reach the disjunctive form.

Example: A~B
 = (A→B)&(B→A) (r14)
 = (¬A∨B)&(¬B∨A), conjunctive normal form (r15)
 = (¬A&¬B)∨(B&¬B)∨(¬A&A)∨(B&A) (r16), the middle members being 0 (r17)
 = (A&B)∨(¬A&¬B): "A, B both true or both false" (r18).

## 6. Theorem: representability (p. 8 r01-r20)
**Claim.** Every truth function of A, B is a disjunction of some of K1 = A&B, K2 = ¬A&B, K3 = A&¬B, K4 = ¬A&¬B.
**Proof.**
1. The four pairs of values are the fields 1-4 of a square (r01-r02).
2. K_i is true in field i (r04-r07); [R] and only there.
3. Given f, take as members those K_i in whose field f is true (r10-r14).
4. [R] In field j the disjunction is true iff K_j was taken, i.e. iff f is true in j. So it is the same truth function as f.
5. Exception dealt with in an insertion (r03-r05 right): for the always false f no K_i is taken; f "appears here as a disjunction with no members"; another representation is A&¬A.
**Three variables** (r13, r16-r20): eight conjunctions, "8 Felder", same proof. This is called the disjunctive normal form; on p. 9 and 11 "ausgezeichnete disjunktive Normalform", from which p. 9 gets the decision whether two expressions represent the same truth function.
With n variables there would be 2^n fields and 2^(2^n) functions [R]; the count is not in the text.

## 7. Negation, duality (p. 8 r21-r26)
* ¬(A&B&C) = ¬(A&B)∨¬C = ¬A∨¬B∨¬C; ¬(A∨B∨C) = ¬(A∨B)&¬C = ¬A&¬B&¬C. Shown by two applications of the two-member law, which is taken for granted.
* **Derivation of the one distributive law from the other**: announced only. [R] Replace A, B, C in law 2 by ¬A, ¬B, ¬C and negate: ¬((¬A&¬B)∨¬C) = (A∨B)&C and ¬((¬A∨¬C)&(¬B∨¬C)) = (A&C)∨(B&C): law 3.
* **Transition from the disjunctive to the conjunctive normal form**: announced only. [R] Either multiply out by law 2, or form the disjunctive normal form of ¬f from the fields where f is false and negate it. Page 10 (complementary members) uses the second idea.

## 8. Dependence
Independent of earlier pages except for p. 3 (analogy with +, ·). Later use: p. 9 (expression through fewer connectives, Sheffer, decision of identity), p. 10-11 (distinguished normal forms, complement), p. 15 (coefficients of the normal form), p. 30 (every added non-derivable formula makes everything derivable), p. 40-42 (the distributive laws and schemata), p. 65 (rules), pp. 92-97 (decision problem).

## 9. Known results and departures
All results are standard, in the manner of Hilbert and Ackermann 1928, ch. I. Characteristic of this lecture: truth functions as a separate theory before any axioms; → characterised by what modus ponens needs; explicit treatment of the empty disjunction.

## 10. Slips of the writer
* p. 8 r13: "die darstellende Wahrheitsfunktion" for the function to be represented.
* p. 5 r10: "Deutung" where the sentence asks for "Bedeutung".
* p. 6 r13: the verb after "wahr" is a sign that does not look like his "hat".
* The four neutral-element rules stand after the proof that uses them; a line with an arrow may be meant to move them.

## 11. Main doubts about the transcription (all seen in the ink)
p. 6 r15 (A&C)∨(B&C); p. 6 r12 without the extra bracket; p. 6 r19 "Zwei distributive Gesetze!"; p. 7 r07 B&C&(A∨D); p. 7 r12 "Rechengesetze"; p. 7 r00 "wie"; p. 7 r08 dividing stroke, not "für"; p. 8 r19 "8 Felder."; p. 8 r11 "die"; p. 5 "Die aristotelische Logik", "verschafft".

## 12. Open
* p. 5 r04 "Urteile … Form": middle two signs. More cuttings of "zur", "dieser", "zweier", or a reader of Gabelsberger, would settle it.
* p. 6 r13 sign after "wahr"; p. 6 r03 struck correction; p. 7 r08 blot at the beginning.
* Purpose of the arrow on p. 6 and of the dots under the letters on p. 7 r05.

All equivalences of these pages were also checked by a short program running through all values (check_tt.py).
