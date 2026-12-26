# Proofs of pages 26 to 29, with their ledger lines

I 1 A→(B→A); I 2 (A→(A→B))→(A→B); I 3 (A→(B→C))→(B→(A→C)); I 4 (B→C)→((A→B)→(A→C)). II, III, IV as on page 22. V 1 (A→B)→(¬B→¬A); V 2 (A→¬A)→¬A; V 3 ¬¬A→A. "Chain": from X→Y, Y→Z infer X→Z. Steps marked [mine] are not on the page.

## Derived rule (p. 26, r05.2–r07.2)
**From 𝔄→𝔅 and 𝔅→ℭ follows 𝔄→ℭ.** I 4 and two detachments [mine] (L05). *Complete*: the rule is stated on the page, its proof is mine.

## 1. V 2 and V 1 give A→¬¬A (p. 26, r01–r14)
Premises: r01, r02 (L02, L03, L04). Statement: L01.
1. B→(A→B), I 1 (r05, L06).
2. (A→B)→(¬B→¬A), V 1 (r07, L07).
3. B→(¬B→¬A), chain (r09, L08).
4. A→(¬A→¬¬A), substitution (r10, L09).
5. (¬A→¬¬A)→¬¬A, V 2 for ¬A (r12, L10, L11).
6. A→¬¬A, chain (r14, L12).

*Complete with the changes of L03 and L10* (two brackets which the ink has).

## 2. A→¬¬A and V 1 give V 2 (p. 27, r01–r20)
Statement: L30.
1. ¬A→(A→¬B) (r03, L31). The page gives no reason; [mine]: I 1, V 1, then A→¬¬A before the inner antecedent.
2. (A→¬A)→(A→(A→¬B)), I 4 (r04, L32).
3. (A→(A→¬B))→(A→¬B), I 2 (r05, L33). Written without outer bracket and first bar.
4. (A→¬A)→(A→¬B), chain (r06, L35).
5. (A→¬B)→(¬¬B→¬A), V 1 (r08, L37).
6. (A→¬A)→(¬¬B→¬A), chain (r09, L39).
7. ¬¬B→((A→¬A)→¬A), I 3 and detachment (r15, r16, L45, L46).
8. B→¬¬B, the premise (r17, L47).
9. B→((A→¬A)→¬A), chain (r19, L48).
10. A→¬¬A put for B (r20, L49); [mine] detachment gives (A→¬A)→¬A.

Cancelled detour r10–r14: correct (L40, L41, L42) and not needed (L43).

*Complete*, apart from a slip of the pen in step 3; the last detachment is left to the reader.

## 3. (¬A→¬B)→(B→A) with I gives V (p. 26, r16–r33)
Statement: L28. Premise r16, L14.
1. ¬B→(B→A), from I 1 and r16 by the chain (r17, L15; the page only states it).
2. ¬¬A→(¬A→¬¬¬A), substitution (r19, L16).
3. (¬A→¬¬¬A)→(¬¬A→A), r16 (r20, L17).
4. ¬¬A→(¬¬A→A), chain (r22, L18).
5. ¬¬A→A, I 2 and detachment (r23, r25, L19, L20).
6. ¬¬¬A→¬A, substitution (r26, L21).
7. (¬¬¬A→¬A)→(A→¬¬A), r16 (r27, L22); A→¬¬A (r29, L23).
8. (A→B)→(¬¬A→¬¬B), from 5 and 7 by I 4 (r30, L24, L25). The derivation found uses I 3 as well; the page names I 4 only.
9. (¬¬A→¬¬B)→(¬B→¬A), r16 (r31, L26).
10. (A→B)→(¬B→¬A), chain (r33, L27).

*Complete as read.* With section 2, V 2 follows too [mine, L28].

## 4. Importation and exportation (p. 27, r21)
(A→(B→C))→(A&B→C) and its converse follow from I and II (L50, L51). *Gap*: the page has the heading only; both derivations are mine.

## 5. II 3 may be replaced by A→(B→A&B); then I 1 is dispensable (p. 28, r01–r05)
1. Equivalence with II 3 on the basis of I [mine] (r03, L53). With the transcribed ∨ the claim is false (L52).
2. A→(B→A) from the new formula, II 1 and I 4 [mine] (r04, L55). With ∨ it does not follow from the new formula, II 1, II 2, I 2–I 4 (L54).
3. The duality of II and III is lost (r05, L56).

*Claims without proof on the page; they hold with the change of L52.*

## 6. III and the system S I (p. 28, r06–r12)
1. ¬A∨B replaced by A→B (r07, L57).
2. Group III with ¬A becomes ¬A→(A→B), B→(A→B), (¬A→C)→((B→C)→((A→B)→C)) (r08–r10, L58, L59, L60).
3. The first two give ((A→B)→C)→(¬A→C) and ((A→B)→C)→(B→C) (r11, r12, L61, L62), by I 3 and I 4 [mine].
4. These two and r10 are S I of page 21 (r06, L63).

*Complete with the change of L63.*

## 7. Two "or" in one calculus are equivalent (p. 28, r14–r22)
1. ∘ satisfies the three formulas of III (r14–r16, L64, L65).
2. A∨B→A∘B: III 3 with C := A∘B (r18, L66).
3. A∘B→A∨B: the same, exchanged (r19, L67).
4. So A∘(A→B) gives A∨(A→B) (r20, L68), which is not derivable from I–IV (L69; said on p. 24).
5. General statement (r21, L70): A∨B ~ A∘B by IV 3 [mine]. Its predicate is not read with certainty.
6. Proviso: both in one calculus (r17, r19, r22, L71). Steps 2 and 3 use it.

*Complete as read*; the wording of the last sentence is open.

## 8. I 2 is independent of the other formulas of I–IV (p. 29)
Statement: L72, L80.
1. Values from 0 to 1; 0 is distinguished (r05–r08, L73, L74).
2. A→B = max(B−A, 0); & max; ∨ min; ~ |A−B| (r09–r12, L75–L79). With the transcribed second member B even A→A is not always 0.
3. Detachment keeps the value 0 [mine, L80]; substitution does so because the values stay in the interval (L73).
4. I 1 is always 0 (r13–r17, L81, L82, L83).
5. III 3 is always 0, stated only (r18, L85; the transcribed formula is also always 0, L84).
6. The chain formula is always 0 (remark, r22–r26, L88): cases B−A, 0, C−A (L89, L90); in the last B−A ≥ C−A (L91, L92). The first case presupposes C≥A, C≥B, B≥A.
7. The remaining formulas I 3, I 4, II, III 1, III 2, IV are always 0 [mine, L77–L80].
8. A = 1/2, B = 1 gives I 2 the value 1/2 (r19–r21, L86, L87).

*Complete with the change of L75.* The page tests I 1, III 3 and the chain formula and leaves the rest to the reader; I checked these exactly for all real values, not on a grid.

## Against the lecture account
No contradiction found. Its section C5 (0 for B, III 3 in r18) and C4 (& in p. 28 r03) agree with L75, L52 and L85; C2's remark that the table with ¬A = 1−A satisfies V 1 and V 3 but not V 2 fits L80 (no negation on 0, 1/2, 1 satisfies all of V).
