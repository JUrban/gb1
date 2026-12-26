# Proofs of pages 86-90

Signs: S, T, K formulas; k, z numerals; "richtig" as on page 87. "Sample" = random proofs, no proof of the general statement.

## Theorem 1 (87 r14-r15): a numerical end formula of a proof is richtig; so 0≠0 is not provable
System: propositional formulas, equality, a'≠0, δa'=a (87 r03-r04; L06-L09); substitution (86 r18 - 87 r01; L01-L05); S, S→T / T.

1. 0≠0 is falsch, and richtig/falsch is decidable (87 r08-r14): L10, L11.
2. Resolution into threads (87 r16-r22, 88 r02): L13, L14. Finite, because every step goes to an earlier formula. It is needed: a formula used twice may need two values (L15).
3. Removal of the variables, from below (88 r03-r08).
   - Repetition or substitution: the upper formula becomes the lower (r04): L16.
   - Inference: the values of T are carried into S→T, then into S (r05-r08): L17, L18.
   - Remaining variables: any special replacement (r08): fails as read (L19), holds as changed (L20).
4. The start formulas are still axiom instances (88 r09-r10): L21; substitutions compose.
5. Removal of δ, innermost first (88 r11-r14): L22-L24, L30, L31, L60.
6. The start formulas are possibly no longer instances, only because of the equality axiom (88 r15-r16): L25-L27.
7. They are richtig all the same (88 r17-r18): L28, L29. The cases other than the propositional one are on page 115.
8. S, S→T / T keeps richtig (page 115; L17); sample of the whole theorem: L12.

Verdict: **complete with the changes of L19 and L25** (with page 115 for steps 7 and 8). One silent point, no gap in substance: in the case r04 a variable of the upper formula may be missing in the lower one, because it stood only in the argument of a formula variable; it too gets any numeral (L16).

## Theorem 2 (89 r02-r08): the same with Z
1. Steps 1 and 2 as before (r02).
2. Only δ(k') is reduced; δ0 stays (r03-r05): L32.
3. The figure is not purely numerical, but all formulas are richtig (r06, r10): L33, L34.
4. So the end formula is richtig (r07-r08): L33.

Verdict: **complete as read**, with the definition of richtig on page 115.

## Theorem 3 (89 r11-r17): recursive functions can be removed
1. 1=0', 2=0'' (r11): L35.
2. Suppose a procedure for all functions before ψ. It turns the arguments of the innermost ψ into numerals (r14-r16): L37.
3. The value of ψ(z) is computed from the recursion equations (not written out on the page): L36.
4. The greatest nesting of ψ falls (r17); when it is 0, only earlier functions are left: L37.

Verdict: **complete as read**; the inner computation in step 3 is left to the reader. The account in `lecture/lecture.md` ("in reverse order of introduction") holds for the outer induction only: neither the order of introduction nor its reverse can be carried out one function at a time (L38).

## Theorem 4 (89 r19 - 90 r03): the induction schema can be removed
1. Going back, one carries out the steps down to a last end formula of the schema (89 r18-r21): L39, L40. There the number term is a numeral z.
2. The inference K0, Ka→Ka' / Kz (89 r24; L41) is replaced by the chain K0, K0→K1 / K1; ...; K(z-1), K(z-1)→Kz / Kz (89 r22-r24): L42-L44; one letter in all places: L45, L46, L61-L65.
3. The premises are proved by putting 0, ..., z-1 for a in the proof of Ka→Ka' (90 r00): L47, L48.
4. More formulas, but a smaller greatest unreduced thread length (90 r01-r03): L49, L50.

Verdict: **complete with the changes of L45**, if step 4 is understood of a round that treats all lowest inductions; for one replacement alone the greatest length need not fall (L51). The case z=0 (nothing but K0) is not mentioned.

## Announcement (90 r04-r06): (a), (Ea) can be removed
Not checkable here (L68); the proof is on pages 91-92.

## Struck draft (90 r07-r21)
1. Axioms (a)Aa→Ab, Ab→(Ea)Aa (r08-r10): L52, L53.
2. "All" becomes &, "there is" becomes ∨ over b1...bn; the axioms become propositional (r13-r16): L54, L55.
3. The rule A→Ba / A→(a)Ba (r17-r18; L56) becomes A~→B~a / A~→B~b1&...&B~bn (r19-r20): L57.

Verdict: **fails at step 3** when, as r11-r12 allow, a b contains variables: L58. For b without variables this obstacle is gone: L59. Page 91 removes the free variables first, which fits this.
