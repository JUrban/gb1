# Page 98 (manuscript p. 103): axioms for the selection function on the numbers, two consequences

- S1 (r00, r03–r05). Axioms: (I) Ab → A(ε_a Aa); (II) Ab → ε_a Aa ≤ b; (III) ε_a Aa ≠ 0 → A(ε_a Aa). holds. So ε_a Aa is the least number with A, and 0 if there is none; κ of the page before satisfies all three. A first form of (II), b < ε_a Aa → Āb, is struck.

**1) Extensionality is provable** (r07)
- S2 (r07, r12). Claim (a)(Aa⇄Ba) → ε_a Aa = ε_a Ba; assumption for the proof (a)(Aa⇄Ba). holds
- S3 (r09 left). Ā(ε_a Aa) → Āb: contraposition of (I). holds
- S4 (r10, r11 left). → B̄b → B̄(ε_a Ba). holds by the assumption, then b := ε_a Ba
- S5 (r09 right). Ā(ε_a Aa) → ε_a Aa = 0: contraposition of (III). holds
- S6 (r10, r11 right). Ā(ε_a Aa) → B̄(ε_a Ba) → ε_a Ba = 0. holds: (III) for B
- S7 (r13). Ā(ε_a Aa) → ε_a Aa = ε_a Ba. holds: both 0
- S8 (r15 left). A(ε_a Ba) → ε_a Aa ≤ ε_a Ba: (II) with b := ε_a Ba. holds
- S9 (r14, r15 right). Ā(ε_a Ba) → B̄(ε_a Ba) → ε_a Aa = ε_a Ba. holds: S7 with A, B exchanged
- S10 (r16). B(ε_a Aa) → ε_a Ba ≤ ε_a Aa; B̄(ε_a Aa) → ε_a Aa = ε_a Ba. holds: (II) for B; S7 with Ā(ε_a Aa) by the assumption
- S11 (r17). A(ε_a Ba) & B(ε_a Aa) → ε_a Aa = ε_a Ba. holds by antisymmetry of ≤; with S9, S10 all cases are covered, claim proved. The whole proof stands in one large bracket opened in r09/r10 and closed in r17; the remark behind it says that this is an exercise (first word open)

**2) The induction schema can be dispensed with** if a≠0 → a=(δa)' is added (r19, r20)
- S12 (r20). Let A0 and Aa→Aa' be given. holds
- S13 (r21, r22). Two cases: ε_a Āa = 0, or ε_a Āa = (δ(ε_a Āa))'. holds: this is the added axiom for a := ε_a Āa. r21 only begins the list; r22 writes it again complete, therefore "= 0" stands twice and is right both times
- S14 (r23). First case: A(ε_a Āa) → Ab: contraposition of (I) for Ā. holds
- S15 (r24). A0 → A(ε_a Āa) as ε_a Āa = 0; so Ab. holds
- S16 (r25, r26). Second case: a≠0 → δ(a,δa) = δ((δa)',δa) = δ(1,0) = 1 ≠ 0. holds, but see the note
- S17 (r27). Hence not a ≤ δa. holds: a≤b is δ(a,b)=0
- S18 (r28). ε_a Āa ≠ 0 → Ā(ε_a Āa): (III) for Ā. holds
- S19 (r29). → Ā(δ(ε_a Āa)): from Aa→Aa' by contraposition, with ε_a Āa = (δ(ε_a Āa))'. holds
- S20 (r30). → ε_a Āa ≤ δ(ε_a Āa): (II) for Ā. Contradiction to S17; so ε_a Āa = 0 and we are back in the first case. holds

Note (gap, mine): δ((δa)',δa) = δ(1,0) rests on δ(a+c,b+c)=δ(a,b) or δ(a',b')=δ(a,b), which manuscript p. 101 proves by induction. To dispense with induction altogether these facts would have to be had otherwise. The page does not mention it.
