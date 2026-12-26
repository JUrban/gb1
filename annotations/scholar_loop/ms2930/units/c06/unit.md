# Pages 21–24: axiom systems for the propositional calculus, and what the implication group says

Status marks: **text** = said on the page; **rec.** = my reconstruction; **checked** = verified by a small program (tables, or condensed detachment).

## 1. What is defined
- S I, S II, S III, and a system for → alone (page 21).
- The system in five groups I–V (page 22). I: A→(B→A); (A→(A→B))→(A→B); (A→(B→C))→(B→(A→C)); (B→C)→((A→B)→(A→C)). II, III, IV: two elimination (introduction) formulas and one gathering formula each. V: contraposition, (A→Ā)→Ā or also A→A̿, and A̿→A.
- *Normal proof* (page 23, r10–r11): initial formulas are premises, and only repetition and Schlußschema are used. Premises are A, A→B, A→(B→C), … nested to the right only (r05–r09).
- *Genuine implication formula* (r12–r14): 𝔓₁→(𝔓₂→…→(𝔓_k→𝔈)), where 𝔈 is the end formula of a normal proof from 𝔓₁…𝔓_k.
- A valuation with w, u, f; distinguished value w (page 24, r19–r26).

## 2. What is claimed
1. S I, and S II, and S III each suffice for all identical formulas in →, ¯ (page 21).
2. The three formulas of r17–r19 suffice for those in → alone.
3. In the grouped system each axiom should be independent of its group and of the preceding ones; there is one dependence in the whole: I 2 follows from the others (page 22).
4. From I exactly the closure of the genuine implication formulas is derivable (pages 23–24).
5. II, III, IV add no pure implication formula; V does (page 24).
6. I–V are complete for →, &, ∨, ∼, ¯.
7. ((A→B)→A)→A is not derivable from I; neither it nor A∨(A→B) from I–IV.

## 3. The proofs

**7 (in the text; page 24, r19–r28).** The only proof carried out.
1. Table: A→w=w, w→A=A, A→A=w, f→A=w, u→f=f. & and ∨ are minimum and maximum for f<u<w (r23–r25).
2. ∼ is only announced (r26). Rec.: IV forces A∼B = (A→B)&(B→A). Checked.
3. All formulas I–IV always take the value w (text: r25–r26; checked).
4. The rules preserve w: if w→B = w, then B = w, because w→B = B (rec.).
5. ((u→f)→u)→u = (f→u)→u = w→u = u (r27); u∨(u→f) = u∨f = u (r28). Hence neither formula is derivable.

**4 (partly in the text; page 23, r15–r20, page 24, r02–r04).**
1. The formulas I are genuine implication formulas (text; the four normal proofs are rec., page 23 S6).
2. For each premise, 𝔓₁→(…→(𝔓_k→𝔓_h)) is derivable from I, by 𝔓_h→(𝔓_k→𝔓_h) (text, r16, r18).
3. Rec.: if Γ→Y and Γ→(Y→X) are derivable from I, so is Γ→X. For one premise D: I 3 turns D→(Y→X) into Y→(D→X); I 4 gives (D→Y)→(D→(D→X)); I 2 contracts. For several, repeat under prefixes.
4. By induction along the normal proof every genuine implication formula is derivable from I. With 1, the range of I is the smallest closed range containing them (text, page 24).
5. The range is larger than the genuine formulas themselves (r20): (1) arbitrary →-formulas may serve as premises; (2) premises that are themselves such formulas may be dropped. The line for (2) is on the paper but not in the transcription.
Step 3 is what we call the deduction theorem. Bernays has here, in 1929/30, the notion of proof from premises and its internalisation, stated for the implication group. Herbrand and Tarski published on the theorem about the same time (from memory).

**3 (claimed on page 22; material on pages 26–27, 29).** Rec., checked:
1. (A→(A→B)) → (A→(B̄→Ā)): V 1, I 4.
2. → (B̄→(A→Ā)): I 3.
3. → (B̄→Ā): V 2, I 4.
4. → (A̿→B̿): V 1; and A→A̿ from I 1, V 1, V 2, I 4 (page 26); A̿→A is V 3; hence → (A→B).
I 2 is not used. This needs the form (A→Ā)→Ā. With "oder auch A→A̿" the dependence is lost: the tables of page 29 restricted to 0, ½, 1 with Ā = 1−A satisfy everything except I 2 (checked). So the two forms of V 2 are interchangeable only in the presence of I 2, and the sentence "only one dependence" belongs to the first form. The page does not say so.
All other axioms satisfy the independence requirement (checked by tables with two or three values, I 4 with five).

**1.** Not proved in the text; r09–r12 say only that a finite basis is not obvious and that the proof follows "the same principle" as on page 20 with more labour. S II and S III are known complete systems. For S I, I derived S II from it by detachment (page 21 S3): so S I is sufficient too. Its idea is explained on page 28: write A→B for Ā∨B in group III and add the two converses.

**2.** Not proved in the text; known result. Contraction from it in two steps: page 21 S9.

**5.** Not proved on these pages (page 25 is missing). The negative half (V adds something) follows from 7 and 6. The positive half: rec. by interpreting formulas as upward closed families of theories of I (page 24 S2).

**6.** Not proved here; page 20 indicates the way through replacement and normal forms.

## 4. What depends on what
Used from before: rules (page 17), Frege's and Lukasiewicz's systems (page 16), finite bases (pages 18–20). Used later: numbering I 1–4 and V 1–3 (pages 26–27), II 3 and III 3 (pages 40–42), S I (page 28), the valuation method (pages 29–30, 41–42), "positive Aussagenlogik" as measure for Hertz's syllogism (page 35, where the genuine implication formula and normal proof return).

## 5. Text and sources
Group I as in Hilbert's 1927 lecture; the grouping is what Hilbert and Bernays print in 1934, § 3 (from memory). The Hilbert and Ackermann book of 1928 has no such division.

## 6. Slips of the writer
- Page 22, r02–r03: first wrote A→(B→C), corrected to A.
- Page 23, r16: three brackets open, one closes.
- Page 23, r22: Ausgangsformeln replaced by Prämissen.
- Page 24, r26: definition of ∼ announced, not given.

## 7. The transcription
Substantial doubts, all shown in the ink: page 21 r01 *Für das* System (not *Jedes*); page 22 r05 fourth line of I, r12 A∼B, r18 *von den übrigen*, r14 *oder auch*; page 23 r12 *Endformel*, r16 𝔓_k→𝔓_h and *aus* I, r22 *Ausgangsformeln* (deleted word) and the missing last line; page 24 r13 *unserer* Zeichen. The machine-read rows (all formulas) agree with the ink.

## 8. Open
- Page 23, r04.1: one word before "Charakterisierung" is unread. An index of long outlines with r- at the start, or Bernays's own word list, would settle it.
- Whether page 25 proves claim 5. The page itself would settle it.
- The last line of page 23 is cut at the lower edge; a better photograph would confirm *im Sinne*.
