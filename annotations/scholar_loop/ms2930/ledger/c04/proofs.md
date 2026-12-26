# Proofs of pages 13–16

¬ stands for his bar. "v closer" = he binds ∨ closer than &, and & closer than →.

## 1. Contraposition: infinitely many primes (13 r02–r15)
**Statement.** S: there are only finitely many primes. T: the sum of the reciprocals of the whole numbers converges. From S→T and ¬T follows ¬S.
1. S→T (r02–r04). L01: checked for the first one to four primes; the proof (finite product of geometric series, Euler) is not on the page.
2. ¬T (r05). L02.
3. Conclusion ¬S, i.e. infinitely many primes (r07; in letters r08, r10, r11). L03.
4. The inference is carried by (A→B) & ¬B → ¬A (r12–r13). L04.
5. = (¬A∨B) & ¬B → ¬A (r14). L05 fails as typed, L06 holds with the opening bracket.
6. = ¬A & ¬B → ¬A (r15). L07. Left out by him: (¬A∨B)&¬B = (¬A&¬B)∨(B&¬B), second member always false.
7. This has the form X&Y→X.

**Verdict:** complete with the changes of L01, L02 (word) and L05 (bracket). S→T is used as a known theorem.

## 2. Proof by cases: altitudes of a triangle (13 r16–r24; 14 r01–r09)
**Statement.** S₁→T, S₂→T, S₃→T, S₁∨S₂∨S₃ give T.
1. The three implications (r16–r18). L08: the altitudes meet in every triangle; proved by an identity.
2. The disjunction (r19). L09 fails with the two cases transcribed, L10 holds with three.
3. Conclusion (r20; figure r21–r24). L11, L12.
4. Formula: ((A→D)&(B→D)&(C→D)&(A∨B∨C))→D (14 r01–r03). L13.
5. Implications written out (r04). L14.
6. ((¬A&¬B&¬C)∨D) & (A∨B∨C) → D (r05). L15; v closer.
7. (¬(A∨B∨C)&(A∨B∨C)) ∨ (D&(A∨B∨C)) → D (r06–r07). L16.
8. D&(A∨B∨C)→D, identically true (r08–r09). L17.

**Verdict:** complete with the change of L09. The inference is valid even with the transcribed two-case premise (L11): what fails then is the truth of that premise, and r17 stands idle. `lecture/lecture.md` (Examples) says the inference by cases fails; the calculation contradicts this.

## 3. Importation and exportation (14 r10–r17)
**Statement.** A→(B→C) and A&B→C are the same truth function.
1. The two formulas (r11, half row untranscribed). L18, L19.
2. Both are ¬A∨¬B∨C (r12). L18. The two directions are import and export (r10).
3. (A→B)&¬B→¬A (r13, L20) becomes (A→B)→(¬B→¬A) (r14, L21).
4. The formula of section 2 (r15, L22) becomes (A→D)&(B→D)&(C→D)→(A∨B∨C→D) (r16, L23).
5. In r14 and r16 ~ may stand for the main arrow (r17). L24; not in r13 and r15.

**Verdict:** complete with the change of L18.

## 4. Normal form by coefficients (15 r01–r11)
**Statement.** Every φ(A,B,C) is (α∨A∨B∨C)&(β∨A∨¬B∨C)&…&(ζ∨¬A∨¬B∨¬C), the coefficients being the values of φ.
1. The form (r01–r03). L52, L25: all 256 functions.
2. α=φ(f,f,f), β=φ(f,w,f), …, ζ=φ(w,w,w) (r04–r06). L26. At each place exactly one clause is decided by its coefficient; this reason is not on the page.
3. Only the members with coefficient f remain (r05–r07). L28.
4. One variable: φ=(ψ₁∨A)&(ψ₂∨¬A), ψ₁=φ(f,B,C), ψ₂=φ(w,B,C) (r08–r10). L29, L30; v closer. Repeated for B and C this proves step 1.
5. Dually for the disjunctive form (r11). L31.

**Verdict:** complete as read (with φ(A,B,C) in the gap of r01; the reason in step 2 is ours). L27: eight coefficients end at ζ, the sixth letter; loose naming on the paper, without consequence.

## 5. The inference carried out formally (15 r13–r18)
1. (A→B)→(¬B→¬A), identical (r15). L32.
2. Substitution: (S→T)→(¬T→¬S) (r16). L33.
3. S→T / ¬T→¬S (r17), major premise step 2. L34.
4. ¬T / ¬S (r18), major premise the result of step 3. L35.

**Verdict:** complete as read.

## 6. Frege's system (16 r05–r11)
1. A→(B→A); 2. (A→(B→C))→((A→B)→(A→C)); 3. (A→(B→C))→(B→(A→C)); 4. (A→B)→(¬B→¬A); 5. A→¬¬A; 6. ¬¬A→A. L36.

**(a) The third is dispensable (r10).** L38: proof from 1 and 2 by substitution and detachment. "Necessity" is refuted (L37). It is the only dispensable one (L42).
**(b) The three last can be replaced by N = (¬B→¬A)→(A→B) (r10–r11).** L43, L39: from 1, 2, N, in the order 6, 5, 4. L40: N follows in turn from 1, 2, 4, 5, 6. "The three first" is excluded (L41).

**Verdict:** both are only stated here ("later"). They hold with the changes of L37 and L39; the proofs are in `checks/p16.py` (class `Sys`).

## 7. The other systems (16 r12–r22)
Formulas given, nothing proved. All are identical: Łukasiewicz L44, L46 (bracket, L45), L47; Whitehead–Russell L49; Nicod L48 (the only one of 20 bracketings that is identical); the long formula L50, L51.

**Verdict:** identical, with the change of L45. That each system suffices to derive everything is not asserted on the page and was not computed.
