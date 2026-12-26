# Proofs on pages 42, 43, 44, 46

## A. The schema for & does not replace II 3) (p. 41 end, p. 42 r01-r19)

Base: groups I, II 1-2, III, detachment, and the schema "from A→B and A→C infer A→B&C" in place of II 3).

1. *With negation as in r01 the five-valued table still refutes the distributive laws.* The table gives w to the base and to the four added formulas, not to the two distributive formulas (r01; L01, L02). **Complete as read.**
2. *Adding V makes II 3) derivable* (r02-r03; L03, L04). The page gives no proof. One that the program checks: let D = ¬(¬A∨¬B). By III 1-2 and V, D→A and D→B; the schema gives D→A&B. By I and V, A→(¬A→X), so by III 3) A→(B→(¬A∨¬B→X)); with X the negation of a provable formula, contraposition gives A→(B→D). Hence A→(B→A&B), and II 3) by I. **Statement true; proof not on the page.**
3. *Adding the distributive laws does not suffice for II 3)* (r04-r14).
   - Drop the value c: base and rules still give w (r06-r08; L05), and so do the distributive formulas (r08-r09; L06).
   - II 3) does not (r09-r10; L07; formula of r10 with the change of L08).
   - A=w, B=a, C=b gives (w→a)→((w→b)→(w→a&b)) (r12, change of L09) = a→(b→a&b) (r13; L10) = a→(b→f) = a→f = f (r14; L11).
   - **Complete with the changes of L08, L09.**
4. *No duality* (r15-r19). III 3) always gives w (L12); its dual substitution A=f, B=a, C=b gives (a→f)→((b→f)→(a∨b→f)) (r17, change of L13) = f→(f→(w→f)) = f→(f→f) = f→w = w (r18; L14, L15). **Complete with the change of L13.**

Limit of the result: it holds for the base without group IV. With IV, II 3) is derivable: D = (A→B)~A gives D→A and D→B, the schema gives D→A&B, and IV 3) gives A→(B→D) (L50). In the table no value for a~b satisfies IV. The page does not name IV; a commentary should.

## B. Lewis (p. 42 r20-r24)

Two negations: −p ordinary, ~p impossibility (L18). Material implication −(p&−q) is p→q (L17). Strict implication is ~(p&−q), that is, p&−q is impossible (L16). With the transcribed second ~ the formula would only say that p with impossible q is impossible; detachment would fail. **Complete with the doubt of L16.**

## C. Normal forms of the proof in Hertz's systems (p. 43 r01-r12)

1. Aristotelian proof: all minors can be given the antecedent of the goal (r02-r03; L19). **Stated without proof; true for the example, no exception in random systems.** Proof in a line: start from the trivial X→x and apply the axioms in the order of the closure of X.
2. Goclenian proof: all majors have the consequent of the goal (r04-r05), because major and conclusion share it (r06-r07) and only majors are derived (r08-r09); L20-L22. **Complete as read.**
3. It can be specialised: minors only axioms, majors trivial or already derived (r10-r12; L23), if accessory elements are admitted (r12; L24: without them the goal of r19 is not reached). **Stated without proof; tested.**

## D. Worked example (p. 43 r13-r23, p. 44 r01-r17)

Axioms: abc→u, gh→f, cd→v, gi→k, df→w, guvr→s, kuvw→r. To derive: abcdghi→s (L25; the axioms on p. 44 agree with p. 43, L28).

1. Trivial start uvwrfks→s from all consequents (p. 43 r20-r21; L26); what remains to be reached are the elements that are no consequent (r22; L27).
2. With guvr→s: guvwrfk→s (p. 44 r02-r05; L29).
3. With kuvw→r: guvwfk→s (r06-r08; L30).
4. With abc→u, cd→v, df→w, gi→k: abcdfgi→s (r09-r14; L31).
5. With gh→f: abcdghi→s (r15-r17; L32).

**Complete as read.**

## E. The calculus read as a calculus of predicates (p. 44 r19-r32)

The rules stay valid (L33). Chain inference (r23, r25, r27 and in words r29-r32; L34, L37): **complete as read.** Contraposition (r24, r26; L35) and adding a conjunct on both sides (r30-r31; L36): **complete with the doubts of L35, L36** (the long bar is the inference stroke).

## F. Existence and the syllogisms (p. 46)

1. +(A) is the negation of the general sentence non-A, +(non-A) that of A (r03-r04; L38, L39). **Complete as read.**
2. Rule: A→B, +(A), hence +(B) (r06-r09; L40). **Complete as read.**
3. Square: a A→B, e A→non-B, i +(A&B), o +(A&non-B); diagonals contradictory (r12, r14, r16-r17; L41, L42). **Complete with the change of L42.**
4. The 19 modes in four figures (r18-r26; L43-L46, L49). Fifteen are valid outright, the four in brackets need a non-empty term (L47); nothing else is valid except weakened conclusions (L48). **Complete as read.** The derivation of the modes is on later pages.

The folder has no `lecture/`, so there is no account to compare with.
