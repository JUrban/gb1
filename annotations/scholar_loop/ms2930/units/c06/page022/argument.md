# Page 22: the system divided into groups

**S1 (r01–r06).** Group I, implication: I1 A→(B→A); I2 (A→(A→B))→(A→B); I3 (A→(B→C))→(B→(A→C)); I4 (B→C)→((A→B)→(A→C)). `holds`. The transcription of the fourth line, (B→C)→((A→C)→(B→C)), is only an instance of I1: `conflict`, removed by the ink (doubt r05.1; r06 has it right). The same four formulas are the implication axioms of Hilbert's lecture "Die Grundlagen der Mathematik" (Hamburg 1927); this I state from memory.

**S2 (r07–r09, left).** Group II, conjunction: A&B→A; A&B→B; (A→B)→((A→C)→(A→B&C)). `holds`.

**S3 (r07–r09, right).** Group III, disjunction: A→A∨B; B→A∨B; (B→A)→((C→A)→(B∨C→A)). `holds`; dual to II.

**S4 (r10–r12).** Group IV, equivalence: (A∼B)→(A→B); (A∼B)→(B→A); (A→B)→((B→A)→(A∼B)). `conflict` as transcribed (A∼C; false for A=B true, C false); ink has B (doubt r12.1).

**S5 (r13–r15).** Group V, negation: V1 (A→B)→(B̄→Ā); V2 (A→Ā)→Ā, *or also* A→A̿; V3 A̿→A. `holds`.

**S6 (r16–r19).** Heading *Fragen* (not *Folgen*) of the systematic arrangement; requirement: each axiom is to be independent of the others of its group and of those of the preceding groups. `holds` as a programme. *Checked by me* with small tables (2 or 3 values, for I4 five values): every formula of groups I to IV satisfies the requirement, and V1, V2, V3 satisfy it for both forms of V2.

**S7 (r20–r21).** On the whole there is only one dependence: the second formula of I can be proved from the others, of course now including V. `holds`, for the first form of V2. *Reconstruction:*
1. (A→(A→B)) → (A→(B̄→Ā)) by I4 from V1
2. → (B̄→(A→Ā)) by I3
3. → (B̄→Ā) by I4 from V2
4. → (A̿→B̿) by V1
5. A→A̿ (page 26): from B→(A→B) (I1) and V1 by I4: B→(B̄→Ā); put A for B and Ā for A: A→(Ā→A̿); then V2 and I4
6. with 5 before and V3 after (I3, I4): → (A→B). I2 is nowhere used.
If V2 is replaced by A→A̿, the dependence disappears: Łukasiewicz's three-valued tables (page 29: values 0, ½, 1; negation 1−A) satisfy I1, I3, I4, II–IV, V1, A→A̿ and V3, but not I2. So "oder auch" is equivalent only while I2 is there; that is why page 27 uses I2 to derive (A→Ā)→Ā. Page 22 does not say this: `gap` in the wording, not in the mathematics.
