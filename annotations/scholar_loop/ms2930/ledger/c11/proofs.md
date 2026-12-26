# Proofs of pages 42, 43, 44, 46, with their ledger lines

Signs: ¬ for the bar; (&) is the schema "from 𝔄→𝔅 and 𝔄→ℭ infer 𝔄→𝔅&ℭ"; (∨) its counterpart for ∨. [R] = supplied by me.

## Page 42

**T1 (r01). The independence of II 3) survives when w, f and a negation with w→A∨¬A, A&¬A→f are added.**
1. Table of p. 41; ¬w=f, ¬f=w, ¬a=b, ¬b=c, ¬c=a (r01). The four added formulas are always w: L01.
2. I, II 1), 2), III stay w, the rules preserve w, II 3) does not stay w: L02.

Verdict: *complete as read* (table and claim on p. 41).

**T2 (r02, r03). I, II 1), 2), (&) and V give II 3).** The page gives no proof. [R] Put C := ¬(A→¬B).
1. ¬A→(A→¬B) and ¬B→(A→¬B), so by contraposition and ¬¬A→A: C→A and C→B.
2. (&) on these two *derived* formulas: C→A&B.
3. A→((A→¬B)→¬B); contraposition and B→¬¬B: A→(B→C). With 2: A→(B→A&B).
4. With I: II 3).

L03: a formal proof, every line checked, for both forms of V 2). L04: accordingly no negation table on the values satisfies V. Verdict: *gap on the page* (stated without proof); closed by L03.
Limit: with IV instead of V, II 3) is derivable too (L05). The independence result therefore holds only while IV is left out, which the page does not say.

**T3 (r04-r14). I, II 1), 2), III, (&), (∨) and the distributive formulas do not give II 3).**
1. Drop c; the four values are closed, axioms w, rules preserve w (r06-r08): L07.
2. The distributive formulas are always w (r08, r09): L08. II 3) is not (r09, r10): L09.
3. A=w, B=a, C=b (r11-r13): L10, L11. Then w→x = x gives a→(b→a&b) (r13): L12. This is a→(b→f) = a→f = f (r14): L13.

Verdict: *complete with the change of L06* (r06 "zeigt", on record; with "scheitert" the sentence denies what 1-3 show).

**T4 (r15-r19). III 3) is not refuted by the corresponding substitution; no duality in this respect.**
1. III 3) (r15) is always w: L14. The substitution A=f, B=a, C=b is the dual one (r16): L15; its result (r17): L16.
2. Evaluation f→(f→(w→f)) = f→(f→f) = f→w = w (r18): L17.
3. (∨) replaces III 3), while (&) does not replace II 3) (r19): L18.

Verdict: *complete as read*. The value w in one case proves nothing by itself; the positive half rests on pp. 40, 41, recomputed in L18.

**Remark on Lewis (r20-r24).** ∼p is stronger than −p: L19. Strict implication: L20 (as transcribed: refuted), L21 (∼(p&−q), the only one of four forms that passes). Material implication: L22. Verdict: *complete with the change of L20*.

## Pages 43 and 44, Hertz's calculus

Syllogism: from X₁→y₁, …, Xₙ→yₙ and y₁…yₙU→z infer X₁…XₙU→z; U are the accessory elements.

**T5 (43 r01-r03). Aristotelian form: every minor can have the left side of the sentence to be proved.** Recalled from pp. 33-36: L24. [R] By induction along the generation of the consequences of X. Verdict: *complete as a reminder*.

**T6 (43 r04-r09). In a Goclenian proof every major has the right element of the sentence to be proved.**
1. Major and conclusion agree in the right element (r06-r08). 2. Only majors are derived, minors are axioms (r08, r09). 3. Go up the single branch.

L25. Verdict: *complete as read*.

**T7 (43 r10-r12). Minors can be axioms only, majors trivial or already derived, if accessory elements are admitted.** Stated without proof; L26 no counterexample, L27 accessory elements are needed.
[R] General proof. Let z follow from X (z not in X). Generate new elements y₁, …, yₙ=z, yᵢ by an axiom Yᵢ→yᵢ with Yᵢ ⊆ X∪{y₁,…,yᵢ₋₁}. Start with the trivial sentence X y₁…yₙ→z and replace yₙ, then yₙ₋₁, …, y₁. After yᵢ is replaced the left side is X y₁…yᵢ₋₁, for Yᵢ brings in nothing else. The end is X→z.
Verdict: *gap on the page* (no reason given); closed by this proof.

**T8 (43 r13-r23, 44 r01-r17). From abc→u, gh→f, cd→v, gi→k, df→w, guvr→s, kuvw→r follows abcdghi→s.**
1. The axioms (43 r15-r18): two in each of rows 15 to 17, L29; letters L32. The sentence follows, and none of its seven left elements can be spared (43 r19): L28.
2. All right elements together: uvwrfks→s, trivial (43 r20, r21; 44 r03): L30. What is to remain on the left are the elements that are no right element (43 r22, r23): L31.
3. guvr→s gives guvwrfk→s (44 r02-r05): L33.
4. kuvw→r gives guvwfk→s (44 r06-r08): L34.
5. abc→u, cd→v, df→w, gi→k give abcdfgi→s (44 r09-r14): L35.
6. gh→f gives abcdghi→s (44 r15-r17): L36. Premises and goal are those of p. 43: L37; letters L39.
7. Struck-out beginning with kuvw→r (44 r01): with each axiom used once it cannot reach the goal, L38.

Verdict: *complete as read*, with the spacing of L29. The order is essential (L31: s first, r second), which he does not say.

**T9 (44 r19-r32). The calculus read as a calculus of predicates of one subject.** Chain rule (r23, r25, r27): L40; in words (r29, r31, r32): L45. Contraposition (r24, r26): L42. A→B / A&C→B&C (r30, r31): L44. Verdict: *complete with the changes of L41 and L43*: the long strokes are inference lines; taken as negation bars, as typed, both rules would be false. He gives examples, no proofs; the exhaustive check is a proof.

## Page 46

Assumption: a predicate standing alone is said of all things (p. 45 is not in the folder).

**T10 (r01-r09).** +(A) is the negation of ¬A: L46; +(¬A) that of A: L47. Rule A→B, +(A) / +(B): L49. Verdict: *complete as read*.

**T11 (r11-r17). The four forms.** a | e, i | o: L51, L52. Their formulas: L53, bars L54. Verdict: *complete with the changes of L51 and L52*.

**T12 (r18-r26). The nineteen moods in the four figures.** Count L55; validity by figures L56, L57, L58, L59; the scheme of the figures L62, the correction in the fourth L63; "feriso" L61; the names in brackets L60. Verdict: *complete as read* as a list. No reason for the brackets is given: they are exactly the listed moods that need non-empty terms.

## Compared with `lecture/lecture.md`

Nothing there is contradicted. Confirmed by calculation: the hidden presupposition about IV (L05), the derivability with V (L03), four values suffice with the distributive laws (L07-L09), and 15 against 19 moods (L60).
