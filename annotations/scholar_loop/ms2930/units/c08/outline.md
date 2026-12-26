# Outline: the lecture and the place of pages 30-33

1. pp. 1-5: purpose, history and literature of mathematical logic (Leibniz, Boole, Schröder, Frege, Peano, Russell, Hilbert-Ackermann).
2. pp. 5-15: propositional logic as theory of truth functions: normal forms, identical formulas, inferences as identical formulas.
3. pp. 16-21: deductive form: substitution and Schlußschema; systems of Frege, Lukasiewicz, Whitehead-Russell, Nicod; reduction to one axiom.
4. pp. 22-24: the grouped system: I implication, II conjunction, III disjunction, IV equivalence, V negation.
   I-V yields all identical formulas (stated p. 24). Group I alone is tied to the "eigentliche Implikationsformeln".
5. pp. 24-30: independence by valuations (Wertungen): Peirce's formula is not derivable from I-IV; the contraction formula
   (A->(A->B))->(A->B) is independent of the rest of I-IV (values in [0,1], 0 distinguished, p. 29).
6. **p. 30 (mine)**: three values suffice; no finite valuation characterizes I-IV; I-V cannot be properly extended.
7. **pp. 31-33 (mine)**: "Problemstellung von Hertz": sentences a->b, then ab...->c; chain rule, closed systems,
   axiom systems, immediate inference, syllogism; removal of superfluous inferences and premises.
8. pp. 34-37: normal forms of a proof (all minor premises with the same antecedent; or all minor premises axioms);
   comparison with positive propositional logic; notion of Satzsystem, evident sentences.
9. pp. 38-40: infinite systems, existence of independent axiom systems. pp. 40-42: II 3), III 3) as schemata, valuations.
10. pp. 43-44: supplements on Hertz: Aristotelian and Goclenian proofs. pp. 44-51: calculus of predicates, the syllogistic figures.
11. pp. 51-81: predicate calculus: formulas, rules, derived rules, prenex form, theories.
12. pp. 82-101: finite identity, set-theoretic meaning, decision problem, Skolem, Löwenheim, Ackermann.
13. pp. 102-112: identity, axioms of set theory. pp. 113-125: second order.

## Notation and rules in force on p. 30
* A, B, C ... formula variables; Fraktur letters for arbitrary formulas; -> (typed \seq), &, v, ~, overline for negation.
* Rules: substitution for variables and Schlußschema (modus ponens). Groups I-V as on p. 22.
* "Identische Formel" = tautology; "Wertung" = valuation in a matrix with one distinguished value ("ausgezeichneter Wert").

## Notation from p. 31
* small letters a, b, ..., r, s, t, u, v, w: "Elemente" (say events). a b c -> d is a sentence, not a formula of the
  propositional calculus. The left side is a "Komplex": order and repetition do not count (p. 32).
* The arrow is the main sign of a sentence and is never nested.

## Sources
* pp. 22-30: the system of positive logic with negation added, as known from Hilbert and Bernays (Grundlagen I, 1934).
  Hilbert and Ackermann 1928 use another system (v and negation, after Whitehead and Russell).
* pp. 31-40: Paul Hertz, "Über Axiomensysteme für beliebige Satzsysteme" (Math. Ann., in several parts, 1922-1929).
  Bernays keeps Hertz's terms (Satz, Element, Syllogismus, Obersatz, Untersatz, tautological = "trivial" sentences).
  The attribution is on the page (title p. 31); the comparison with the papers is from memory, no copy is in the folder.
* This is the stock from which Gentzen (1932, on Hertz; 1934) took his structural rules: trivial sentence, immediate inference = thinning, syllogism = cut.
