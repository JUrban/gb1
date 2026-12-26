# Commentary on images 86-90 (notebook pp. 89-91, 93, 94)

## What it is
A finite consistency proof for quantifier-free arithmetic: propositional logic, equality with substitution, successor and predecessor, then primitive recursion and the induction schema. It is the elementary part of the proof that Hilbert-Bernays I (1934), §§ 6-7 gives in print. At the end the extension to (a), (Ea) is announced; a first draft of it is crossed out and replaced on image 91.

## Definitions
- **Functional** (term) in the narrower sense: a, b, ...; 0, 1, 2; these with strokes; function signs with their empty places filled by functionals (86 r01-r07). In the wider sense: everything got from a, b, 0, 1, 2, φ and the stroke by putting into one another (86 r15-r16).
- **Prime formula**: equation, or formula variable with functionals (86 r06, r08); with Z also Z𝔞 (86 r17). **Formula**: composed from these by the logical signs (86 r09).
- **Proof**: finite sequence, each formula a) propositional formula or axiom or instance of one, b) conclusion of S, S→T / T, c) repetition or instance of an earlier conclusion (86 r10-r14).
- **Substitution**: for A𝔞 one substitutes for the nominal form Aa and then 𝔞 for a, the same formula for all occurrences of A; a must be free (86 r18 - 87 r01).
- **Axioms**: 1. elementary logical formulas, 2. equality, 3. a'≠0, δa'=a (87 r03-r04).
- **Numerical formula**: only numerals 0, 0', 0'' ... and equations. **Richtig/falsch**: decidable by the truth tables (87 r08-r13).

## Theorem
A numerical end formula of a proof is richtig (87 r14-r15). As 0≠0 is falsch, it is not provable; by p. 81 the system is consistent.

## Proof
1. *Threads* (87 r16-r22, 88 r02). Backwards from the end formula every formula has one predecessor (repetition, substitution), two (inference), or none (axiom instance). The regress is finite; result: a tree with instances of axioms at the top. Possibly some formulas of the proof are not used.
2. *Removal of the variables* (88 r03-r10), from below upwards. Repetition/substitution: the upper formula is made equal to the lower. Inference: 𝔗 is already closed; its values are taken over into 𝔖→𝔗, then into 𝔖; variables only in 𝔖 get any numeral. [Mine: formula variables only in 𝔖 get any numerical formula; the text does not say so.] The tops remain instances of axioms.
3. *Removal of δ* (88 r11-r14). Innermost δ stand before numerals: δ0→0, δ𝔨'→𝔨. All formulas become numerical.
4. *Tops are richtig* (88 r15-r18, continued on image 115). They need no longer be instances, namely possibly not for the equality axiom. Tautologies stay tautologies. 𝔨=𝔨, 𝔨'≠0 are true. Equality axiom: equal numerals give the same formula on both sides of the inner implication; unequal ones a false antecedent.
5. *Conclusion* (image 115). S, S→T / T preserves richtig; the end formula was not altered. QED.

**Variant with Z** (89 r02-r08). The axioms are made conditional on Za. δ0 then has no value; only δ(𝔞') with numeral 𝔞 is reduced. The figure contains also non-numerical closed formulas, yet all are richtig when 𝔞=𝔟 is counted true only for the same numeral and Z𝔞 only for numerals. The lecture then goes on without Z (89 r09-r10).

**Recursion** (89 r11-r17). Only step 3 changes. The recursive functions are removed in the order of their introduction. Given a procedure for all functions before ψ: the innermost ψ get numerals as arguments and can be computed; the greatest nesting number of ψ goes down; iterate. [Mine: ψ(𝔷) itself is computed by 𝔷 steps, using the earlier procedure for 𝔟.]

**Induction schema** (89 r19 - 90 r03).
1. Form the tree and carry out steps 2 and 3 from the end upwards as far as a last (lowest) conclusion of the schema.
2. There stands 𝔎0, 𝔎a→𝔎a' / 𝔎𝔷 with a numeral 𝔷.
3. Replace it by 𝔎0, 𝔎0→𝔎0' / 𝔎1; ...; 𝔎(𝔷-1), 𝔎(𝔷-1)→𝔎𝔷 / 𝔎𝔷.
4. The premises are proved by copies of the proof of 𝔎a→𝔎a' with 0, 1, ..., 𝔷-1 for a.
5. Go on backwards. There are more formulas, but the greatest length of a thread not yet reduced has become smaller. Hence the process ends. This is a finite termination argument by the maximal height of the unreduced part, not by the number of inductions, which may grow. [The last remark is mine.]

It works because the conclusion below is quantifier-free: one numeral 𝔷 settles each use of induction.

**Quantifiers** (90 r04-r06): the signs shall be removed from a proof of 0≠0. The draft r07-r21 (crossed out) replaces (a), (Ea) by & and ∨ over all functionals 𝔟1...𝔟n from the instances of (a)Aa→Ab, Ab→(Ea)Aa in the whole proof. The difficulty (my reconstruction): these may still contain variables. Image 91 does it piecewise, after removal of the free variables, with the same measure of thread length.

## Dependence
Used: truth tables (75), inference schema (112), 0≠0 as normal form of contradiction (81), δ and recursion (82-83), Z (82). Used later: the treatment of the quantifiers (91-92), the epsilon-elimination by reduction to numerals (99, 117).

## What the ink changed in the argument
- 87 r22.11 and 88 r16.1 are the same sign, "eventuell". The second is important: the text does not say that the initial formulas cease to be instances, only that they possibly do.
- 86 r04: "leerstellen" makes the inset the recursive clause of the definition of functional.
- 86 r00: "bisher nur heuristische ansätze. nun genauere bestimmung ..." marks the beginning of the strict part.
- 89 r21: "letzten" for "ersten". 90 r01: "und gehen" for "es geht".
- 89 r22-r24: one letter 𝔎 for the induction formula on both pages.
- 87 r20 and 88 r04.13 are drawings of threads, not formulas.
- 90 r07-r21: the four words left over by the chain are cancelled with the rest.

## Open
- 89 r25 "genauer bezeichnen | beschreiben": a note to himself; a sample of the word "bezeichnen" of this writer would settle it.
- 87 r14.7: the tiny sign after "wir" (wollen | nun); no consequence.
- 89 r21.8: "letzten" (70 %); a sure sample of "letzte" would settle it.
- 𝔎 or 𝔄 in the induction schema (82 %): compare with images 84-85, 95.
- No slip of the writer that touches the mathematics was found. Omission: formula variables that occur only in 𝔖.
