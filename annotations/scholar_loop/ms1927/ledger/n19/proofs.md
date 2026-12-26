# Proofs of pages 95–98, with the ledger lines

D is the German A of the restricted ε, Sol D says that exactly one thing has D. "¬" is his bar. P, Q are his Latin A, B on page 98.
Checks over domains go up to 2–4 elements, checks on numbers over all sets of numbers below 7: evidence, not proofs.

## 1. Removing the restricted ε, D without free variables (page 95)

**Statement.** Replace each formula F(ε) by (∃a)(D(a) ∧ F(a)). If Sol D is provable, each inference with ε goes over into a derivation without it.
Uniqueness is really used (L02).

**1a. Modus ponens** (S(ε), S(ε)→T(ε) / T(ε))
1. D(c) ∧ (S(c)→T(c)) → D(c) ∧ S(c) ∧ (S(c)→T(c)), r01: L01.
2. → D(c) ∧ T(c), r02: L03.
3. (∃c)(D(c) ∧ (S(c)→T(c))) → (∃c)(D(c) ∧ T(c)), r03: L04.
4. Conclusion, r04: the short form (∃a)T(a) follows (L05) but is not the replacement of T(ε) (L06); that is the long form (L07), which step 3 gives.
5. ε only in T, r05: L08. ε only in S, r06: L09.

*Complete as read*; the short form in r04, r05 is an abbreviation or slip.

**1b. Induction** (K(ε,0), K(ε,a)→K(ε,a') / K(ε,a))
1. Premisses, r08, r09: L10 (0 required, L12).
2. Their replacements, r10, r11, r13: L11, L13, L14.
3. (∃b)(D(b) ∧ K(b,a)) → (D(c) ∧ B(c) → D(c) ∧ K(c,a) ∧ B(c)), r14–r15: L16; one bracket is missing on the paper (L15).
4. → (D(c) ∧ B(c) → D(c) ∧ K(c,a')), r16: L17.
5. ∃ on both sides, r17: L18.
6. The replaced step, r18: L19. The schema gives r19: L20.

*Complete with the change of L10.*

**1c. Rule for "all"** (B(ε)→C(ε,a) / B(ε)→(∀a)C(ε,a))
1. The rule, r20–r21: L21. Replaced premiss, r22; both side conditions are needed: L24, L25.
2. D(c) → (B(c)→C(c,a)), r23: L22. Generalised, r24: L23. D(c) repeated, r25: L26.
3. With (∃c)D(c) the replaced conclusion, r23–r25 at the right: L27.

*Complete as read.*

## 2. The same with a parameter: ε(u) for D(a,u) (page 96)

**2a. Equality.** Aim: (∃a)(∃b)(D(a,u) ∧ D(b,v) ∧ (u=v → (P(a)→P(b)))), r03, r04: L28, L29.
Steps r05: L30; r06–r07: L31; r09: L32; r10: L33. The last step (existence of a and b from Sol) is not written.
*Complete as read* but for this routine step, which L29 covers.

**2b. Substitution** of a term for u, r11–r13: L34; script of the letter open, without effect (L35, L36). *Complete as read.*

**2c. Induction.** Aim: D(a,u) ∧ K(a,u) → (∃b)(D(b,u') ∧ K(b,u')), r19: L43.
1. Replaced step (1), r17: L37. Transfer formula (2), r18: L38.
2. r20 from (1): L39. r22 by (2): L40. r23: L41. r24, which is the aim: L42.
3. Not on the page: the induction itself, L44.

*Complete as read* for the aim; the closing induction is left out. That (1) is r17 and (2) is r18 is supported by L39, L40.

**2d. Rule for "all"**, from B(ε(u))→C(ε(u),ε(v),v) to B(ε(u))→(∀v)C(ε(u),ε(v),v), r25.
1. Replaced premiss, r26: with the missing bracket pair (L45) it is right (L46). Replaced conclusion, r26 and r28: L47.
2. r27 from the premiss: holds with v (L49), fails with c (L48).
3. Transfer formula and (∃c)D(c,u), r29: L50, L51. Generalisation over v and the end are not written: L52.

*Complete if r27.6 ends with v* (L49, ink open); the last step is left to the hearer.

## 3. The least number as selection function κ (page 97)

**Statement.** Let F(a) be P(a) ∧ (∀c)(c<a → ¬P(c)), and K_P(a) be ((∃b)P(b) → F(a)) ∧ (¬(∃b)P(b) → a=0). Then Sol K_P; κ := ε_a K_P(a)
satisfies P(b) → P(κ), and equivalent predicates have equal κ.
1. (∃k)(P(k) ∧ k≤b) → (∃a)F(a), r01–r03, by induction on b: L53, L54 (the induction is only named).
2. P(b) → (∃a)F(a), r04: L55. Then r06: L56.
3. At most one a has F, r07: L57 (uses comparability, page 116).
4. (∃a)K_P(a), r08, by two cases, r09: L58, L59; abbreviation r10: L60 (a bracket pair is missing on the paper), r11: L61.
5. Uniqueness, r12: L62. Sol K_P, r13: L63.
6. K_P(κ), r14: L64. (∃b)P(b) → F(κ), r15: L65. P(b) → P(κ), r16: L66.
7. For equivalent P, Q: r17–r18: L67; r19: L68; κ equal, r21: L69. Conclusion r22: L70 (κ is exactly the ε of page 98).

*Complete with the change of L63.*

## 4. Axioms for ε on the numbers (page 98)

(I) P(b)→P(ε); (II) P(b)→ε≤b; (III) ε≠0→P(ε), r03–r05. They fix the value: L71. The struck form of (II) is equivalent: L72.

**4a. Equality of choice** is provable, r07: L73. e, f are the ε of P, Q; assumption r12: P, Q equivalent.
1. ¬P(e)→¬P(b), r09 left: L74; →¬Q(b)→¬Q(f), r10–r11 left: L76.
2. ¬P(e)→e=0, r09 right: L75; ¬P(e)→¬Q(f)→f=0, r10–r11 right: L77. So ¬P(e)→e=f, r13: L78.
3. P(f)→e≤f, r15: L79; ¬P(f)→¬Q(f)→e=f, r14: L80. Q(e)→f≤e; ¬Q(e)→e=f, r16: L81.
4. P(f)∧Q(e)→e=f, r17: L82. All cases are covered: L83 (not said on the page).

*Complete as read.*

**4b. Induction is dispensable** if a≠0→a=(δa)' is added, r19: L84. Given P(0), P(a)→P(a'); e is the ε of ¬P.
1. e=0 or e=(δe)', r21–r22: L85.
2. First case: P(e)→P(b), r23: L86; P(0)→P(e), so P(b), r24: L87.
3. Second case: for a≠0, δ(a,δa)=δ((δa)',δa)=δ(1,0)=1≠0, r25–r26: true of the numbers, L88; so not a≤δa, r27: L92.
4. ¬P(e), r28: L93; ¬P(δe), r29: L94; e≤δe, r30: L95; contradiction with 3, so e=0. Given r27 the derivation is complete (L96), and r27 is needed (L97).

*Gap at step 3.* The second equation uses δ(a+c,b+c)=δ(a,b), which page 116 proves by induction. The recursion equations do not give it:
in the numbers with one further element w (w'=w, δw=w, δ(w,w)=δ(n,w)=0, δ(w,n)=w) the three axioms hold for all sets, as do the added axiom,
the recursions of δ, difference and sum, and δ(a',b')=δ(a,b), but the equation fails at w (L89) and so does induction (L90).
*Limit:* the general recursion schema excludes this model (L91). Whether induction is dispensable with that schema is open here.
The way of page 85 (ε=b' → ¬P(b) instead of (II)) avoids the difference and is complete: L98.

## Against the lecture account

`lecture/lecture.md` says that the three axioms yield equality of choice and induction. The first is confirmed. The second holds only
with the law of the difference used in r25. The first reader names δ(a',b')=δ(a,b) as an alternative support for r25; L89 refutes this.
