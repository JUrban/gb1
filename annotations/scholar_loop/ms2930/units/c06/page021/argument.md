# Page 21: initial formulas for → and ¯, and for → alone

Notation: rules are substitution and the Schlußschema (modus ponens). "K" = A→(B→A).

**S1 (r01).** Claim: *for the system of formulas with →, ¯* the following suffices as initial formulas. Status: `conflict` as transcribed ("Jedes System ... genügt" is false: e.g. A→A alone does not suffice); `holds` with the reading *Für das System* (doubt r01.1).

**S2 (r02–r04).** Definition of S I:
1. ((A→B)→C) → (Ā→C)
2. ((A→B)→C) → (B→C)
3. (Ā→C) → [(B→C) → ((A→B)→C)]
Meaning: A→B behaves towards every consequence C like the disjunction Ā∨B. Page 28 looks back to this: replace Ā∨B by A→B in group III. `holds` (all three are identical formulas).

**S3 (r01–r04).** S I suffices for all identical formulas in →, ¯. The text only asserts it. `holds`. *Reconstruction* (each line checked by a small program, condensed detachment):
- K: detach 2 (instance) from 2, since 2 itself has the form ((P→Q)→R)→D with D = Q→R: this gives R→(Q→R).
- A→A, A→A̿, A̿→A, (Ā→A)→A, A→(Ā→B), (A→(A→B))→(A→B) and Peirce's formula come out of 1–3 by detachment alone (found by machine; A→A in 27 lines, (Ā→A)→A in 37 lines counting the axioms; the proof of the latter also yields the lemmas used next).
- (a) (A→B)→(A→(C→B)); (b) (A→(B→C))→((B→A)→(B→C)); (c) A̿→((A→B)→B).
- (b) with (a): (B→C)→((A→B)→(A→C)). With A→A̿ and (c): A→((A→B)→B). From these two, exchange of antecedents, and then (A→B)→((B→C)→(A→C)).
- So all of S II is derivable, and S II is complete (S5).

**S4 (r05).** "Ferner auch": S II likewise suffices.

**S5 (r06–r08).** S II: (A→B)→((B→C)→(A→C)); A→(Ā→B); (Ā→A)→A. It is Lukasiewicz's system, already named on page 16. `holds` (known; not proved in the text).

**S6 (r09–r11).** Remark: it is not obvious that all identical formulas in →, ¯ are derivable from finitely many of them. `holds` as a warning: the preceding pages reduced finitely many formulas to one, they did not show a finite basis exists.

**S7 (r12).** It goes by the same principle but somewhat more laboriously. `gap`: the principle is the normal-form reduction of page 20 ("Überlegung, dass endlich viele Formeln ausreichen"), which there may use &, ∨, ∼. Without them the rules for replacing equivalents must be got from implications in both directions. The proof is not carried out.

**S8 (r13–r15).** S III: A→(B→A); (A→(B→C))→((A→B)→(A→C)); (Ā→B̄)→(B→A). `holds`; complete (known). It is Frege's system with one formula for his three on negation, as announced on page 16.

**S9 (r16–r19).** System for the identical formulas expressible with → alone: K; (A→B)→((B→C)→(A→C)); ((A→B)→A)→A. `holds` (known as the Tarski–Bernays axioms; not proved here). *Reconstruction* of one point needed for comparison with page 22: contraction follows. Syllogism instance: (A→(A→B)) → (((A→B)→B)→(A→B)); Peirce instance: (((A→B)→B)→(A→B)) → (A→B); compose.
