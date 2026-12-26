# Proofs of pages 78-81

Signs: ¬ his bar, ∀a his (a), ∃a his (Ea). F, G stand for his Gothic letters. The axioms ∀a Aa → Ab and Ab → ∃a Aa, the two rules and renaming are those of pages 76/77; Sol and the use of ε are those of page 113 (both read in `whole.md`).
"Mine" marks steps that are not on the page. "Exact" means: decided for all domains, not only small ones.

## Page 78

**1. Monotony.** From Fa → Ga follow ∀a Fa → ∀a Ga and ∃a Fa → ∃a Ga.
- ∀a Fa → Fb, Fb → Gb, so ∀a Fa → Gb and ∀a Fa → ∀b Gb (page 77); rename b: r02-r03, L01.
- Gb → ∃a Ga: r10, L08, L09. Fb → ∃a Ga: r11, L10. ∃b Fb → ∃a Ga: r11, L11. Rename: r12, L12.
- Verdict: *complete as read*.

**2. ∀a(Aa & Ba) ⇄ ∀a Aa & ∀a Ba.**
- Aa & Ba → Aa: r02, L02. ∀a(Aa & Ba) → ∀a Aa: r03, L03. The same with Ba: r05, L04 (fails as read), L05 (repaired). Joined: r07, L06.
- Converse: only stated, r08; derivation mine, L07.
- Verdict: *complete with the change of L04/L05*; the converse is a gap on the page that closes in five steps.

**3. ∃a(Aa ∨ Ba) ⇄ ∃a Aa ∨ ∃a Ba.** r13, L13. Stated as dual of 2. Verdict: *gap: no steps on the page*; derivation mine, by 1.

**4. ∀a(Aa & Bb) ⇄ ∀a Aa & Bb.**
- Two tautologies: r14-r15, L14. ∀a(Aa & Bb) → ∀a Aa: L15; → Bb: L16; joined: r17-r18, L17.
- Converse stated, r19; derivation mine, L18.
- The same for ∃ and for ∨: r20, L19-L21, only decided (exact), not derived.
- Verdict: *complete as read* from left to right; the rest is only stated.

**5. Exercise.** ∀a(F → Ga) ⇄ (F → ∀a Ga), a not in F: r21-r22, L22; the condition is needed, L23. Verdict: *true as read*, no proof on the page, derivation mine.

**6. Exercise.** As written ∀a(Ga → F) ⇄ ∃a(Ga → F): r23, L24.
- Left to right holds. Right to left has a countermodel: two things, G true of one only, F false.
- Verdict: *fails*, by a slip of the pen: the bracket stands after ∃a and not before it. The law meant is ∀a(Ga → F) ⇄ (∃a Ga → F), derived in L25.
- The search in L25 finds one other law at one change: ∃a(Ga → F) ⇄ (∀a Ga → F). The rule for ∃ on page 77 and the parallel with r21 speak for the first.

**7. ¬∀a Aa → ∃a ¬Aa.** r24, L26, L27. It is enough to have ¬∃a ¬Aa → ∀a Aa: r25, L28. Proof in 8.

## Page 79

**8. ¬∃a ¬Aa → ∀a Aa.**
- ¬Ab → ∃a ¬Aa: r01, L29. ¬∃a ¬Aa → ¬¬Ab → Ab: r03, L31. Rule for ∀, renaming: r03, L32.
- Verdict: *complete as read*; with L28 it finishes 7.

**9. Converse: ∃a ¬Aa → ¬∀a Aa.**
- ∀a Aa → Ab: r01/r10, L30. ¬Ab → ¬∀a Aa: r08, L33. Rule for ∃: r06, L34.
- Verdict: *complete as read*. The bars are where they must be, L38.
- The struck lines r02, r04, r05, r12 are all valid (L39). They were not cancelled for misplaced bars, as the last line of `first/page079/argument.md` has it.

**10. ¬∃a Aa → ∀a ¬Aa.** ∀a Aa ⇄ ∀a ¬¬Aa: r11, L35. ∃a Aa ⇄ ∃a ¬¬Aa: r12, L36. From 8 with ¬A for A, and r12: r13, L37. Verdict: *complete as read*; the reference to 8 is left unsaid, and r11 is not needed.

**11. ∀a∀b A(a,b) → ∀b∀a A(a,b).**
- ∀b A(a,b) → A(a,c): r16, L40. By 1: r17, L41. ∀c in front: r18, L42. Rename c to b: r18, L43.
- Verdict: *complete as read*.

**12. ∃a∃b A(a,b) → ∃b∃a A(a,b).** r20, L44. Said to go in the same way; it does, step for step. Verdict: *true, steps left out*.

**13. ∀ and ∃ cannot be interchanged.** r21-r22, L45: ∀a∃b → ∃b∀a fails with two things, for instance for a = b. The other direction is provable, L46. Verdict: *holds*, but the announced example is not on the page.

**14. ∃a Fa as abbreviation of ¬∀a ¬Fa.** r23-r24. Formula: L47; rule: L48; both expressions equivalent: L49. Verdict: *true*; the proof is not given, derivation mine.

## Page 80

**15. ∀a(Aa ⇄ Ba) & Sol(A) → Sol(B).** r02-r03, L50 (exact). Verdict: *true*; the page calls it easy and gives no steps.

**16. Formula (1): Sol(A) & ∀a(Aa ⇄ Ba) → ε_a Aa = ε_a Ba.** r04-r06, L54, L55.
- B(ε_a Ba) → A(ε_a Ba): r07, L51. A(ε_a Ba) & A(ε_a Aa): r08, L52, with 15 for the right to use ε_a Ba. Equality by uniqueness: r09, L53.
- Verdict: *complete as read*.

**17. For any statement F: Sol(G), Ga := (F → a = 0) & (¬F → a = 1).** r12-r14, L56.
- Existence: F → G0 → ∃a Ga: r15-r16, L57, L58. ¬F → G1, ¬F → ∃a Ga: r16-r17, L59. Both cases: r17, L60.
- Uniqueness: F → (Gb → b = 0), the same with c: r19, r21, L61. F → (Gb & Gc → b = c): r20, L62. Under ¬F: r22, L63. ∀b∀c: r23, L64. Sol G: r23, L65.
- Verdict: *complete as read*. That 0 and 1 differ is not used.

**18. F → εG = 0, ¬F → εG = 1.** G(εG): r25, L66. Both members: r26-r27, L67. β(F) names the same term: r28-r29, L68. Verdict: *complete as read*.

## Page 81

**19. Values of β.** β(Fa), β(∀a Fa), β(∃a Fa): r03-r06, L69-L71. They hold for every predicate on two to four things. Here 0 and 1 must differ if the value is to decide the statement. Verdict: *holds as read*.

**20. A contradiction occurs exactly if 0 ≠ 0 is provable.** From F and ¬F everything: r09, L72. 0 = 0 from a = a: r10, L73. With 0 ≠ 0 everything, so F and ¬F: r10-r11, L74. Joined: r12-r13, L75. Verdict: *complete as read*.

**21. ε without the condition.**
- The condition dropped is Sol: r15, L76. Uniqueness is not asked: r17, L77. A(ε_a Aa) only if some thing has A: r19-r20, L78.
- ∃a Aa → A(ε_a Aa) and Ab → A(ε_a Aa) are interderivable: r23, L79.
- ∀a(Aa ⇄ Ba) → ε_a Aa = ε_a Ba no longer follows, so an axiom is needed: r27-r28, L80. Both axioms hold together under every choice function up to three things: L81.
- Verdict: *complete with the change of L76*.
