# Page 82 (Bernays's p. 85): the axioms of number theory as formulas

Notation: A formula variable (one argument place written without brackets, Aa); a, b free or bound individual variables; a' successor; (a) "for all a"; overline = negation; 𝔞, 𝔟 (German) stand for given terms or functions.

* **S1** (r03–r05) 0 is introduced as a sign for an individual. Axiom 2) (existence and uniqueness of a number that is no successor, lecture p. 5) shrinks to a' ≠ 0: existence is carried by the sign, uniqueness is provable by induction. **holds**. A struck beginning of the row announced replacing half of the second axiom.
* **S2** (r07, r06) a' ≠ 0 is only a way of writing ¬(a' = 0); back reference to p. 83. **holds**.
* **S3** (r08–r10) "As remarked earlier" the third axiom (different numbers have different successors, p. 5; p. 6: it gives the unique inversion of n') can be replaced by a function δ with δ(a') = a. **holds** after the unread word was read as the ordinal "third"; before that it was a gap (which axiom?).
* **S4** (r11) Then a' = b' → a = b is derivable from the equality axiom a = b → (Aa → Ab). Reconstruction: put a', b' for a, b and δ(a') = δ(c) for Ac; so a' = b' → (δ(a') = δ(a') → δ(a') = δ(b')); drop the true premise, replace δ(a') by a and δ(b') by b. **holds**; the text claims it, the derivation is mine.
* **S5** (r12–r13) Axiom of complete induction: A0 & (a)(Aa → Aa') → Ab, b free. **holds**.
* **S6** (r14–r15) No special sign for "being a number" is needed while nothing else comes up for substitution. **holds**.
* **S7** (r16–r20) Otherwise a predicate sign Z for individuals is introduced with Z0, Za → Za', and the axioms are relativised: Za → a' ≠ 0; Za → δ(a') = a; A0 & (a)(Aa → Aa') → (Zb → Ab). **holds**. Only the conclusion of induction has to be relativised for soundness here: the premise (a)(Aa → Aa') is stronger than its relativised form (one gets the relativised form by putting Za & Aa for Aa, using Z0 and Za → Za').
* **S8** (r21, right half) In the equality axiom, too, Za & Zb is to be presupposed. **holds** (the variant Za → (a = b → …) is on page 115 of the whole text).
* **S9** (r21 left – r25) Still missing: definition by recursion. Schema y0 = 𝔞, y(n') = 𝔟(y(n), n); with a parameter y(a,0) = 𝔞(a), y(a,n') = 𝔟(y(a,n), n, a); correspondingly for several parameters. **holds**, well formed, the indices match.
