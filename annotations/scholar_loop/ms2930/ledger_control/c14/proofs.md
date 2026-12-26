# Proofs of pages 55–58

E stands for the four equality axioms (55 r12–r15). "Decided exactly": the formulas have no quantifiers and no
function signs, so putting the variables of the conclusion for those of the axioms settles derivability; it is not
only a search for countermodels.

## 1. The axioms of betweenness (page 55)

Zw(a,b,c): b lies between a and c. With this meaning (A)–(9) hold in every linear order; with a or c as the
middle one (A) already fails (55 r03–r11; L01–L07). E is true of identity (r12–r15; L08) and is enough: symmetry,
transitivity, and replacement in the third place of Zw, for which (A) is needed (L09).
Verdict: *complete as read*. The page only states the axioms.

## 2. The simplified system is equivalent to the first one (page 55, r16–r26)

Statement: with E, {A, B, C, D, 9} and {A, B', C', D', 9'} derive each other. The page asserts this by its heading
and gives no proof; the steps below are the checker's.

1. (B') ⇔ (B): by (A) each disjunct is equivalent to its reverse (r18–r19; L10).
2. (C'), without the inequalities, from (C) and (D); (C) from (C') directly (r22; L11). (D) is needed here.
3. (D') from (D) (r24; L12). (D) from (A), (C'), (D'): (C') with b = c excludes Zw(a,b,b), (A) then excludes
   Zw(b,b,a), (D') excludes Zw(a,b,a) (L13).
4. (9') from (9) and (D), which supplies the three missing inequalities; (9) from (9') directly (r25–r26; L14).
5. Together (L15).

Verdict: *complete as read* (proof not on the page). Beyond the page (`checks/extra.py`): none of the five simplified
axioms follows from the other four and E.

## 3. Theorem: Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d) (56 r00 – 57 r05)

The theorem follows from the simplified system, decided exactly (56 r01; L16). It needs (A), (C'), (D'), (9');
(B') is not used. His proof:

1. (A) twice: Zw(a,b,c) → Zw(c,b,a), Zw(b,a,d) → Zw(d,a,b) (56 r02, r03; L17, L18).
2. If Zw(c,b,a) & Zw(d,a,b) → c ≠ d can be derived, so can Zw(a,b,c) & Zw(b,a,d) → c ≠ d (r04–r07; L19).
3. The auxiliary formula:
   - c = d → (Zw(c,b,a) → Zw(d,b,a)), equality axiom (r10; L20);
   - Zw(d,b,a) → ¬Zw(d,a,b), from (C') (r11–r12; L21);
   - premises of r10 joined (r13; L22); chain inference (r14–r15; L23);
   - contraposition (r16; L24), as implication (r17; L25), premises joined: the formula of step 2 (r18; L26).
4. Zw(a,b,c) & Zw(b,a,d) → a, b, c, d all different: (D) twice for five inequalities, step 2 for c ≠ d
   (r20–r21; L27). (D) belongs to the first system; in the simplified one it is derived (L13).
5. Zw(a,b,c) → ¬Zw(b,a,c) by (A), (C'), (A) (r22, r24; L28).
6. All different & Zw(b,a,d) → Zw(b,a,c) ∨ Zw(c,a,d), from (9) (57 r01–r02; L30). The remark in 56 r19 names only
   the exchange of c and d; that gives Zw(a,b,d) → Zw(a,b,c) ∨ Zw(c,b,d) (L29, FAIL). a and b must be exchanged
   as well. The ink shows c, d and (9) plainly: the remark on the paper is incomplete, the formula is right.
7. Zw(b,a,c) goes negated into the premise (57 r03; L31).
8. The theorem from steps 4, 5, 7 (57 r04–r05; L32).

Verdict: *complete as read*; every formula is right. Only the reason given for step 6 is incomplete on the paper.

## 4. Simplified equality axioms (57 r12–r21)

Statement: a = a and a = b → (A(a) → A(b)) (r13, r14; L38) give all of E. Put r = c, Zw(r,c,d), Zw(c,r,d) for A(r):
rows 17, 19, 21, sign for sign the axioms of page 55 (L34, L35, L36, L37). Symmetry comes with r = a, the third
place of Zw with Zw(c,d,r) (L37).
Verdict: *complete with the change of L33* (r16: the transcription has a wrong bracket, the paper has A(r)).

## 5. Free variables, the general judgement and its rules (page 58)

𝔄, 𝔅, 𝔘, 𝔙 are arbitrary formulas.

1. 𝔄(a) → 𝔅, a not in 𝔅: if 𝔄(a) for any a, then 𝔅; that is (Ex)𝔄(x) → 𝔅, not (x)𝔄(x) → 𝔅 (r04–r06; L39).
2. 𝔄(a) → 𝔅(a): the same a on both sides (r07–r09; L40). Negated 𝔄(a): for no a (r10; L41). So negation of a
   formula with a free variable is not negation of the general judgement; this is why (x) is needed (r12–r13; L51).
3. Rule: 𝔄(a), standing alone, may be replaced by (x)𝔄(x) and conversely (r14–r18; L42). "Alone" matters:
   𝔄(a) → (x)𝔄(x) is refuted with two things.
4. Basic formula (x)A(x) → A(a) (r23; L45), analogous to A & B → A (r22; L44, FAIL as machine-read with ∨; the ink
   has &).
5. Rule: from 𝔄 → 𝔅(a) to 𝔄 → (x)𝔅(x) (r24–r25 left; L46). It is sound only if a does not occur in 𝔄; these rows
   do not state that.
6. From 𝔄(a) → 𝔅(a) to (x)𝔄(x) → (x)𝔅(x) (r20–r21; L43). The steps are not written out: r23 and chain inference
   give (x)𝔄(x) → 𝔅(a), then rule 5.
7. The rule under two premises (r24–r27 right): 𝔘 → 𝔙 → 𝔅(a), to be grouped to the right (L47); 𝔘 & 𝔙 → 𝔅(a);
   𝔘 & 𝔙 → (x)𝔅(x) by rule 5 (L48); 𝔘 → (𝔙 → (x)𝔅(x)) (L49).

Verdict: item 4 *complete with the change of L44*; items 1–3 and 7 *complete as read*; item 5 *complete as read,
condition on a unstated*; item 6 *gap*: the intermediate steps are not on the page, but its own formulas supply them.
