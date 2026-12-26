# The arguments of pages 21 to 24

Rules throughout: substitution and detachment. "Derived" means that the program recomputes the formula from the axioms step by step.

## 1. Complete systems for implication and negation (page 21)

**Statement** (p21 r01–r08, r13–r15). Each of the systems S I, S II, S III allows the derivation of every identical formula in → and negation.

1. All formulas of the three systems are identities: L01–L03, L05, L07, L09–L11, and L49 (the second formula of S II, misread by the machine in r07, L06).
2. From each system the program derives A→(B→A), (A→(B→C))→((A→B)→(A→C)), A→A, A→¬¬A, ¬A→(A→B), A→(¬B→¬(A→B)), (A→B)→((¬A→B)→B): L04, L08, L12.
3. These are the lemmas of Kalmár's proof: for each assignment, a formula or its negation follows from the signed variables; then the variables are removed one at a time. This last, general step is a known argument, not computed.

The page gives no proof, only the remark that finitely many formulas are not obviously enough and that the same principle works (r09–r12, L54).
Verdict: *complete with the change of L06* (the proof is supplied, not his).

## 2. A complete system for implication alone (p21 r16–r19)

**Statement.** A→(B→A), (A→B)→((B→C)→(A→C)), ((A→B)→A)→A suffice for all identical formulas in →.

1. They are identities (L13).
2. I.2, I.3, I.4 and the lemmas of Kalmár's proof relative to a formula G ("true" is (X→G)→G, "false" is X→G) are derived (L14). Taking G to be the formula itself finishes the proof.

Verdict: *complete as read* (proof supplied).

## 3. The system in groups, and its dependencies (page 22)

1. Groups I–V consist of identities: L15–L17, L19–L22, L25, L26, and with the changes L50–L52. The transcription fails at r12 (L23) and r13 (L24). At r05, line 4 it is an identity but only an instance of the first axiom, and without the syllogism group I would be too weak (L18).
2. **Every axiom is independent of its own group and the earlier groups** (r18–r19): 16 of 16 separated by finite tables (L27).
3. **The second formula of I follows from the others** (r20–r21): derived (L28). Sketch: from A→(A→B), contraposition gives A→(¬B→¬A); exchange gives ¬B→(A→¬A), hence ¬B→¬A by the second formula of V; contraposition and double negation give A→B.
4. **"Only one dependency"** (r20): *fails* (L29). I.3 also follows, from I.1, I.4 and V:
   a. A→¬¬A and A→A by chains.
   b. For a theorem T, (T→W)→W: K gives ¬W→T, so ¬T→¬¬W; compose (T→W)→(¬W→¬T) with it and apply the second formula of V to ¬W.
   c. Hence from a theorem X→Y one gets (Y→Z)→(X→Z); with a. this gives ¬A→(A→B).
   d. If X→G and ¬X→G are theorems, so is G. Hence E→(Y→G) gives Y→(E→G); applied to A→A this yields A→((A→B)→B), and with I.4 the exchange formula.
   The other fourteen axioms are each independent of all the rest. The fault is in the statement, not in the reading.
5. With A→¬¬A for the second formula of V (r14) the system stays complete (L46), but I.2 is then independent (L30).

Verdict: *complete with the changes of L18, L23, L24*, except step 4, which *fails*.

## 4. The proper implication formulas (page 23, page 24 r02–r04)

**Definition.** Premises P1,…,Pk of the forms A, A→B, A→(B→C), …; E obtained from them by detachment; then P1→(…→(Pk→E)) is a proper implication formula.

**Statement.** The formulas derivable from I are the least domain closed under the rules that contains all of these.

1. The formulas of I are proper (r15, L31).
2. Every proper formula is derivable from I. If E is a premise: P1→(…→(Pk→Ph)) (r16, L34, L35), starting from Ph→(Pk→Ph) (r18, L36). If E comes by detachment from F and F→E, exchange, syllogism and contraction carry the k premises along; this step is not written on these pages. Checked on 5680 formulas (L32).
3. By 1 a closed domain containing the proper formulas contains everything derivable from I; by 2 the derivable formulas form such a domain (L53).
4. The proof of 2 never uses the special form of the premises; so further formulas are derivable, such as ((A→A)→B)→B (r20–r22, L37).

Verdict: *gap at step 2* on the page (the detachment case); it is filled above. With the change of L34. The brackets of r16 do not balance on the paper (L33).

## 5. What the other groups add for implication alone (p24 r05–r18)

1. II, III, IV add nothing (r05–r08): stated without proof. For all 550 formulas in two variables with up to four arrows, each is derived from I or refuted where I–IV hold (L48). Evidence, not a proof.
2. V adds something (r11–r12): ((A→B)→A)→A is derivable from I and V (L47), not from I (L42).
3. I–V give all identities in the five signs (r13–r15): eighteen lemmas derived (L45), then Kalmár's argument.

Verdict: *gap at step 1* (no proof on the page); the rest *complete as read*.

## 6. The three-valued table (p24 r19–r28)

**Statement.** ((A→B)→A)→A and A∨(A→B) are not derivable from I–IV.

1. The equations fix → completely (L38), and & and ∨ if commutativity is added (L39).
2. The formulas of I–IV take the value w, and detachment preserves it (L40). His definition of ~ is left blank in r26; (A→B)&(B→A) was used.
3. ((u→f)→u)→u = u (L41, L42).
4. u∨(u→f) = u (L44). The formula in r28 must be A∨(A→B): the transcribed A∨(A∨B) is no identity and does not have this instance (L43).

Verdict: *complete with the change of L43*.
