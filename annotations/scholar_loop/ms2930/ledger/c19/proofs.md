# Proofs of pages 76-79, each step with its ledger lines

⊢ derivable; 𝔓 ⊢ 𝔔: 𝔔 derivable from the starting formula 𝔓. (∀): from 𝔓 → 𝔅(a) to 𝔓 → (x)𝔅(x), or from 𝔅(a) to (x)𝔅(x); (∃): from 𝔅(a) → 𝔓 to (Ex)𝔅(x) → 𝔓; a not in 𝔓. "Derived" means that `checks/kernel.py` built the formula from identical formulas, (x)A(x) → A(a), A(a) → (Ex)A(x), detachment, substitution, renaming and these two schemes; it is a proof, not a test in small domains. "Refuted": a countermodel with at most two things. R: step supplied here, not on the page.

## Page 76

**1. One-sided passages** (r04-r12)
* 𝔄(a,b,c) ⊢ (x)(Ey)(z)𝔄(x,y,z) [r06; L02]. R: (∀) on c, (Ex)-formula for b, (∀) on a. No way back [L04]; under this heading at least one (E·) is needed, since only the prefix of three universal signs can be undone [L03].
  Verdict: *complete with the change of L03* (the target formula is on the paper and has no token).
* 𝔄(a,b) → 𝔅(a,b) ⊢ (Ex)(y)𝔄(x,y) → (Ex)(y)𝔅(x,y) [r07-r08; L05]; no way back [L06]. R: (y)𝔄(a,y) → 𝔄(a,b), chain, (∀) on b; 𝔅-side into (Ex), chain, (∃) on a. The same for ~ [r10-r11; L07].
* Example: A(a) ~ ¬¬A(a) [r09; L08], hence (x)A(x) ~ (x)¬¬A(x) [r12; L09] and with (Ex) [L10].
  Verdict: *complete as read*.

**2. Deduction-equality** (r13-r14): 𝔄(a,b,c) and (x)(y)(z)𝔄(x,y,z) derive each other [L11], yet their equivalence is refuted [L12]. *Complete as read.*

**3. Transformations** (r15-r29; stated on the page, proved here by the kernel)
* like signs exchanged: L13, L14
* (x) and (Ex) over → and ∨, first member without x: L15, L17, L18, L19; over &: L20
* the underlined warning: with x in the first member the transformations fail: L16
* (x) over &, (Ex) over ∨, x in both members: L21, L22
* ¬(x)𝔄 ~ (Ex)¬𝔄, ¬(Ex)𝔄 ~ (x)¬𝔄: L23, L24

R for the least obvious, (Ex)(A → 𝔅(x)) ~ (A → (Ex)𝔅(x)): forward, 𝔅(a) → (Ex)𝔅(x) behind A, then (∃). Back: from (A → 𝔅(a)) → (Ex)(…) come both 𝔅(a) → (Ex)(…), hence by (∃) (Ex)𝔅(x) → (Ex)(…), and ¬A → (Ex)(…).
Verdict: *complete as read*.

## Page 77

**4. The example of a normal form** (r02-r13)
1. (x)(Ey)𝔅(x,y) → (Ex)(z)ℭ(x,z) [r03]
2. (Ex)(y)¬𝔅(x,y) ∨ (Ex)(z)ℭ(x,z) [r04; L25]

First way:

3. (Ex)(y)¬𝔅(x,y) ∨ (Eu)(z)ℭ(u,z) [r06; renaming, L26]
4. (Ex)(y)(Eu)(z)(¬𝔅(x,y) ∨ ℭ(u,z)) [r07; L27]

Second way, from 2:

5. (Ex)((y)¬𝔅(x,y) ∨ (z)ℭ(x,z)) [r11; L30]
6. (Ex)(y)(z)(¬𝔅(x,y) ∨ ℭ(x,z)) [r12; L31]; with the implication again: (Ex)(y)(z)(𝔅(x,y) → ℭ(x,z)) [L33]. The arrow he struck would have been wrong under the bar [L34].

Both are normal forms of 1 [L32].

*The remark on the order* (r08-r09) is right in both halves. Sufficient: the 6 orders with (Ex) before (y) and (Eu) before (z) are transformable into one another [L28]. Necessary: each of the other 18 orders is refuted as an equivalent [L29]. The second half ("only this is necessary") the page asserts without proof.
Verdict: *complete as read*.

**5. (Ex)(y)A(x,y) → (y)(Ex)A(x,y)** (r15-r19)
1. A(a,b) → (Ex)A(x,b) [r19; L39]
2. (y)A(a,y) → (y)(Ex)A(x,y) [r17, r18; L38]. R: chain with (y)A(a,y) → A(a,b), then (∀) on b.
3. (∃) on a [r16; L37]: the theorem [r15; L35].

The signs first written after the arrow, (x)(Ey), give a refutable formula [L36]. *Complete as read.*

## Page 78

**6. (x)(y)A(x,y) → (x)A(x,x)** (r02-r05): r03 [L41], substitution of a for b [r04; L42], (∀) [r05; L43]; result r02 [L40]. *Complete as read.*

**7. (x)(A(x) → B(x)) → ((x)A(x) → (x)B(x))** (r06, r08-r15)
1. (x)(A(x) → B(x)) → (A(a) → B(a)) [r08; L47]
2. A(a) → ((x)(A(x) → B(x)) → B(a)) [r10; L49]; the struck r09 is not provable [L48]
3. (x)A(x) → A(a) [r11; L50]
4. (x)A(x) → ((x)(A(x) → B(x)) → B(a)) [r12-r13; L51]
5. (x)A(x) → ((x)(A(x) → B(x)) → (x)B(x)) [r14; L52]. The scheme stands behind two antecedents; R: importation, (∀), exportation.
6. Exchange [r15; L53]: r06 [L44].

*Complete as read.*

**8. The companion with (Ex)** (r07, r15; "correspondingly") [L45, L54]. R: from 7.2 and B(a) → (Ex)B(x), (∃) on a, exchange. 7.3 is not needed. With (x) in the last place, over which he wrote (Ex), it fails [L46]. *Complete as read, the steps being left to the reader.*

**9. Formulas for the figures of inference** (r16-r20): L55, L56. No proof on the page. R for the second: (x)(A → B) → (A(a) → B(a)) and B(a) & C(a) → (Ex)(B & C) give A(a) & C(a) → ((x)(A → B) → (Ex)(B & C)); (∃), exchange, importation. *Statements hold; proofs supplied.*

**10. (x)(A(x) → B) ~ ((Ex)A(x) → B) and (Ex)(A(x) → B) ~ ((x)A(x) → B)** (r21-r24): L57, L58. By his method:
* first: left (x)(¬A(x) ∨ B); right ¬(Ex)A(x) ∨ B, (x)¬A(x) ∨ B, (x)(¬A(x) ∨ B) [L59];
* second: left (Ex)(¬A(x) ∨ B); right ¬(x)A(x) ∨ B, (Ex)¬A(x) ∨ B, (Ex)(¬A(x) ∨ B) [L60].

The two sides come out sign for sign the same. *Complete as read.*

## Page 79

**11. The rules** (the wording of rules 2-6 is the first reader's, from the ink; `text.md` has only the numbers)
* Rule 1 [L61]; it can be undone exactly when all prefixed signs are universal (all 14 prefixes up to length 3) [L62, L63]. R, for any length: if some sign is (E·), take two things and let 𝔄 say that every argument at an existential place is the first thing: the prefixed formula holds, 𝔄 does not hold for all values.
* Rule 2 [L64], a rule and not a formula [L65]; its corollary [L66].
* Rules 3-5 [L67, L68, L69], with their limits: unlike signs do not commute [L67], the crossed distributions fail [L70]. They are equivalences, as the brace says; 1 and 2 are not [L71].
* Rule 6 [L72].

Verdict: *hold as read*.

**12. "With these, setting up of the normal form"** (r17) [L74]. Asserted, not proved. R, by induction on the number of logical signs:
1. Elementary formulas are normal forms. → and ~ are replaced by ¬, ∨, & (corollary of rule 2).
2. (x)𝔉, (Ex)𝔉: normal form of 𝔉, by the corollary.
3. ¬𝔉: normal form of 𝔉, then rule 6 once for each sign of the prefix, behind the earlier signs.
4. 𝔉 & 𝔊, 𝔉 ∨ 𝔊: normal forms of both; rename so that no bound variable occurs in both; take the signs out one by one (rule 4 read backwards, with a member that lacks the variable).

*Gap in the list, not in the calculus:* step 4 needs renaming, which is not among the six rules. Without it the claim fails in general: (x)A(x) ∨ (x)B(x) has no normal form in the one letter x (all 32 refuted, L74). He has the rule (p. 59) and uses it on p. 77.
Verdict: *complete once renaming is added*.

## The accounts in `lecture/` and `first/`

No calculation contradicts them. The reconstructions marked R in `first/unit.md`, sections 2 and 3, go through; its statements that 6 of the 24 orders are admissible and that renaming is missing from the list are confirmed, and the necessity of the order is now computed.
