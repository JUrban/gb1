# Proofs of pages 108-112, with their ledger lines

Notation: ¬ for the bar. K, W, C, B: the arrow axioms r20-21, r23, r24.1, r25.1 of page 112. E, M: r22.1, r24.2. R, N: r25.2, r26.1.
"Reconstruction" marks what is not on the page. The derivations are run in `checks/deriv.py`.

## Page 108

**1. Correspondence of two systems satisfying the number axioms** (r14-r17). For any two such systems there is a bijection a ↦ a' with Seq(a,b) ⇔ Seq(a',b').
Steps: statement only (L01; L02, L03 for its wording). Reconstruction: first to first, successor to successor; induction gives that it is total, one-one and onto.
Verdict: *gap at the proof*, which the page does not give; the calculation covers finite initial segments only. The wording leaves out the second pair b, b' (L02 fails, L03 passes; slip on the paper).

**2. Magnitudes, reals; Zermelo's axioms; Skolem** (r17-r22). Reported, not proved. L46-L49: not checkable.

## Page 109

**3. Bounded or tending to infinity** (r05-r08). For an increasing sequence: (∃n)(ν) r_ν < n, or for every n from some place on r_ν > n.
Steps: if no n is a bound, each n is reached at some place, and by monotony from there on (L04).
Verdict: *complete as read* as a classical statement (the short proof is a reconstruction). That it has no finite sense is a remark on method (L50).

**4. Euler: infinitely many primes** (r15-r23). Suppose p_1..p_k are all the primes.
1. ∏ 1/(1-1/p_ν) = ∏(1+1/p_ν+1/p_ν²+...) (r18; L05).
2. = Σ 1/n (r21; L06), as every n is a product of the p_ν in one way only: here the supposition is used.
3. The left side is finite, so the series would converge (r22); it diverges (r23; L07). Contradiction.
Verdict: *complete as read*, unique factorisation and the multiplication of absolutely convergent series being taken as known.

**5. The finite version** (r24-r29). Only the product of the finite factors is on this page (L08). Verdict: *gap*: the proof goes on on page 60 (each factor < 2, the harmonic sum up to 2^(2^(k+1)) > 2^k), and L08 bears out its two estimates in the cases computed.

## Page 110

**6. Struck example** (r21-r24). 2^16+1 = 65537 is prime (L09); so there is a prime 2^n+1 > 60000 (L10). Verdict: *complete as read*.

## Page 111

**7. The chain inference as a sentence** (r11-r18). A→B, B→C give A→C (L11); hence (A→B)&(B→C)→(A→C) (L13), correct for all A, B, C (L12).
Verdict: *complete as read*.

**8. Predicates for propositions** (r19-r20). The same with predicates and relations, the arguments kept fixed (L14); without that condition there is a countermodel. Verdict: *complete as read*.

## Page 112

**9. Detaching the premises** (r04-r10). A&B&...&K→S can be replaced by A→(B→(C→...→(K→S)...)) (L16; brackets L17).
1. A&B→S is (¬A∨¬B)∨S (r08; L18).
2. This is ¬A∨(¬B∨S) (r09; L19).
3. This is A→(B→S) (r09; L20). For more premises, repeat (L16).
4. By the schema S, S→T / T (L15) the premises go one after the other and S is left (r10; L21).
Verdict: *complete as read*.

**10. All correct formulas from finitely many** (r11-r13). Verdict: *gap*: asserted without proof; reconstruction: from K, W, C, B, E, M one derives (A→(B→C))→((A→B)→(A→C)), ¬A→(A→B), A→(¬B→¬(A→B)), A→¬¬A, (A→B)→((¬A→B)→B) (L22). With these the usual induction on the formula (Kalmár) proves every tautology in → and ¬.

**11. Russell's five formulas, one dispensable** (r14-r19). A∨A→A, A→B∨A, A∨B→B∨A, (B→C)→((A∨B)→(A∨C)) (L27-L32), and the rule replacing A→B by ¬A∨B (L25).
The dispensable one is A∨(B∨C)→B∨(A∨C) (reconstruction, L23):
1. C→A∨C, so B∨C→B∨(A∨C), so A∨(B∨C)→A∨(B∨(A∨C)).
2. A→A∨C→B∨(A∨C). Write X for B∨(A∨C); from A→X follows A∨X→X∨A→X∨X→X.
3. Chain 1 and 2.
None of the other four can be spared (L24). The rule is needed (L26); with it K, W, C, B, E, M follow, so the system is complete.
Verdict: *complete as read* for the statements, the proof being a reconstruction. The outer bracket of the last formula is missing on the paper; grouped to the left the formula is false (L31).

**12. Arrow and bar alone** (r16 right to r26). Axioms K, W, C, B (L34-L37), with E, M (L38, L39) or alternatively R, N (L40, L41).
1. & and ∨ can be spared (L33): A∨B is ¬A→B, A&B is ¬(A→¬B). This uses the bar; premises joined by & go by 9.
2. The pairs are interchangeable (L42, reconstruction).
   From E, M: N, since ¬¬A gives ¬A→A by E, then A by M; R, since from A→B, A→¬B and ¬¬A follow A, B, ¬B, hence ¬A, so ¬¬A→¬A, and ¬A by M.
   From R, N: E, since A and ¬A give ¬B→A, ¬B→¬A, hence ¬¬B, B; M, since ¬A→A and ¬A→¬A give ¬¬A, A.
3. One formula from each pair is not enough, in any of the four mixtures (L43).
4. No rule of replaceability is needed (L44).
5. The arrow axioms do not give ((A→B)→A)→A (L45); with E, M it is derivable.
Verdict: *complete with the changes of L33, L42, L44* (words, not formulas).

## Against the lecture account

Nothing in `lecture/lecture.md` on these pages is contradicted. Its inference that each pair suffices is confirmed (L22, L42). `lecture/notation.md` 5.5 reports a unit that took one formula from each pair: L43 shows that such a choice is not sufficient.
