# Proofs of pages 21–24, with their ledger lines

A bar is written ¬. "Derived" means: by substitution and detachment, checked by `checks/kernel.py`. Derivations not on the page are marked *(rec.)*.

## Page 21

**Three systems for → and ¬** (r01–r08, r13–r15).
Statement: from S I, from S II, from S III every identical formula in →, ¬ is derivable.
1. The formulas are identical: L02, L04, L06.
2. Sufficiency is asserted, not proved, in the text (r09–r12 say it is not obvious: L10). *(rec.)*
   a. K = A→(B→A), S = (A→(B→C))→((A→B)→(A→C)) and (¬A→¬B)→(B→A) are derived from S I (L03, 49 detachments in `s1_steps.txt`) and from S II (L05).
   b. With K and S one may argue from premises. For a fixed identical F call X *true* if (X→F)→F, *false* if X→F is at hand. For every row of the truth tables of → and ¬ the value of the compound follows from the values of the parts (step lemmas `imp_1, imp_0, imp10, not0, not1` in `deriv.py`).
   c. So for each assignment F is true, that is (F→F)→F, hence F, follows from the values of the variables; from u: ((A→F)→F)→F and v: (A→F)→F one gets F, and the variables disappear one by one.
Verdict: **gap in the text** (no proof given), closed by the reconstruction; with the change of L01 in r01. As transcribed the first sentence is false.

**System for → alone** (r16–r19).
1. Identical; contraction, exchange and S derived; the step lemmas for → need only Peirce's formula besides (L07, *rec.*).
2. Peirce's formula is indispensable (L08).
Verdict: gap in the text, closed.

## Page 22

**The system in groups** (r01–r15): all formulas identical (L11, L14, L16, L18) after two changes: fourth formula of I (L12, L13, L47), third of IV (L17, L48). II and III dual (L15). The two forms of V 2 can be exchanged (L19).

**Independence** (r18–r21).
1. Each axiom is independent of its own group and the earlier ones: L20. *Holds.* (Stated as a demand on the page.)
2. I 2 is provable from the others: L21. *Holds* for V 2 = (A→¬A)→¬A. *(rec.)*
   (A→(A→B)) → (A→(¬B→¬A)) [V 1, I 4] → (¬B→(A→¬A)) [I 3] → (¬B→¬A) [V 2, I 4] → (¬¬A→¬¬B) [V 1] → (¬¬A→B) [V 3, I 4] → (A→B) [A→¬¬A, I 3, I 4]. With A→¬¬A as V 2 it is not provable: L23.
3. This is the *only* dependence: L22. **Fails.** I 3 (exchange) is derivable from I 1, I 4, V 1, V 2, V 3, without I 2 *(rec., mine)*:
   a. A→¬¬A from I 1, V 1, V 2, I 4; (¬A→A)→A from V 1, V 2, V 3, I 4; A→(¬A→B) from I 1, V 1, V 3, I 4.
   b. Rule R: from P and X→(P→Q) follows X→Q. For X→(¬Q→¬P) by V 1; ¬P→Q by (a) from P; so X→(¬Q→Q), so X→Q.
   c. R with P = [A→¬¬A] applied to I 4, (¬¬A→B)→((A→¬¬A)→(A→B)): (¬¬A→B)→(A→B).
   d. A→((¬B→¬A)→(¬B→B)) by (a) and I 4, so A→((¬B→¬A)→B); R with P = V 1: ((¬B→¬A)→B)→((A→B)→B). Hence A→((A→B)→B).
   e. From (d) and I 4: h = B→((A→(B→C))→(A→C)). Write X = A→(B→C), Y = B→(X→(A→C)), so h is Y. From (d), I 4: X→(Y→(B→(A→C))). As h holds, (d) gives (Y→Z)→Z; hence X→(B→(A→C)), which is I 3.
   Then I 2 follows by 2. So I 2 and I 3 can both be left out; the other fourteen are independent of all the rest. With A→¬¬A as V 2, I 3 is again dependent (now with I 2): L24.
Verdict: 1 and 2 complete with reconstruction; 3 **fails on the paper**.
`lecture/lecture.md` C2 and `first/page022` S7 repeat the count; the calculation contradicts them. They are right on the two forms of V 2 (L23).

## Page 23

**Genuine implication formulas** (definitions r05–r14). Statement: the formulas I are such formulas, and from I all such formulas are derivable.
1. r15: L25. Holds.
2. r16, r18, premises: P_h→(P_k→P_h) is I 1 (L29); so P₁→(…→(P_k→P_h)) for h = 1..k (L26, L27, L49). The brackets do not balance on the paper (L28).
3. Repetition: nothing to do.
4. Detachment: not on the page. *(rec.)* S from I 2, I 3, I 4 carries Γ→Y and Γ→(Y→X) to Γ→X (L30).
Verdict: **complete with the changes of L26 and L30, but for a gap at the step for detachment**, closed by reconstruction.
**Other derivable formulas** (r20, r22): exist (L31). With 1) arbitrary →-premises and 2) dropped premises, every formula up to 4 arrows is reached; 2) is needed (L32). In general: carry substitutions back to the axioms; the instances of I are formulas of kind 1), used as premises and then dropped.

## Page 24

1. Range of I = smallest closed range containing the genuine formulas (r02–r04): L34, from L25 and L30. Complete.
2. II, III, IV add nothing in → alone (r05–r11): L35, no counterexample up to 4 arrows; **gap** (no proof on the page).
3. V adds something (r11–r12): L36. Complete from 5 below.
4. I–V complete for all five signs (r13–r15): L37; **gap in the text**, closed as on page 21.
5. Peirce's formula is identical (L38) but not derivable from I (r16–r27): table of → fixed by the equations (L39); detachment keeps w (L40); & and ∨ (L41); ~ forced (L42); I–IV always w (L43); value u at A = u, B = f (L44). **Complete as read**; only the table of ~ is not written out.
6. A∨(A→B) likewise (r28): L45. Complete as read. No bar table can be added that also satisfies V (L46).
