# Page 35: Hertz's syllogism is an "eigentliche Implikationsformel"

* **S1** (r02–r04) Claim: the principle of every syllogism admitted by Hertz is represented by an *eigentliche*
  Implikationsformel (transcription: "evidente"; doubt on record, confirmed here: r24 repeats the outline and p. 23 defines
  the term). `holds` with that reading and "dar" for "das"; as transcribed `conflict` (no "evidente Implikationsformel" is defined).
* **S2** (recalled from p. 23) P_1 → (P_2 → … → (P_k → E)) is an eigentliche Implikationsformel if E is derivable from the
  premises P_i by repetition and the inference schema (modus ponens) alone, *without substitution*, each P_i
  being a variable or a right-bracketed implication A_1 → (A_2 → … → (A_n → B)) of variables.
* **S3** (r05–r10) Example: abef → t, bcd → s, ab → r; rstu → v ⊢ abcdefu → v (u accessory). `holds`; the figure of p. 32
  after its first improvement. Union: {a,b,e,f} ∪ {b,c,d} ∪ {a,b} ∪ {u}.
* **S4** (r11–r14) Translation, antecedent elements becoming nested premises:
  P1 = A→(B→(E→(F→T))), P2 = B→(C→(D→S)), P3 = A→(B→R), P4 = R→(S→(T→(U→V))),
  K = A→(B→(C→(D→(E→(F→(U→V)))))). `holds`.
* **S5** (r15–r16) P5 = A, P6 = B, P7 = C, P8 = D, P9 = E, P10 = F, P11 = U: the antecedents of K as further premises. `holds`.
* **S6** (r17–r19) From P1, …, P11 the variable V is derivable by the inference schema alone. `holds` by S7–S10.
* **S7** (r19) T from P1, P5, P6, P9, P10: detach A, B, E, F. `holds`.
* **S8** (r20) S from "P2, P7, P8, P9". `conflict`: S needs B, C, D = P6, P7, P8. The ink has 7, 8, 9: slip of the writer for 6, 7, 8.
* **S9** (r21) R from P3, P5, P6: detach A, B. `holds`.
* **S10** (r22) V from P4, R, S, T, P11: detach R, S, T, U. `holds`.
* **S11** (r23–r24) Hence P1→(P2→ … →(P11→V)) is an eigentliche Implikationsformel, i.e. P1→(P2→(P3→(P4→K))): the two are
  literally the same formula, because P5→(…→(P11→V)) with P5..P11 = A,B,C,D,E,F,U in this order *is* K. `holds`.
* **S12** *Reconstruction, general case.* For minors U_i → r_i and major r_1…r_m Z → v take the minors, the major and the
  elements of ∪U_i ∪ Z as premises; n_i detachments give r_i, m + |Z| detachments give v. Nothing in the example is
  special. With p. 23 (all these formulas are derivable from group I) every Hertz syllogism is
  derivable in positive implicational logic. `holds`.
* **S13** (foot, struck out) P1→{P2→[P3→P4]} written out at length; it lacks the conclusion K. Cancelled.
