# Proofs of pages 17 to 20, with their ledger lines

Notation: K = A → (B → A); 𝔄, 𝔅 any expressions; ℭ = C → (D → C). ⊢ means: derivable by substitution and detachment (the Schlußschema) alone.

## P1. Only identical formulas come from identical formulas (page 17, r01–r06)
*Statement on the page, no proof.* Reconstruction: if f is always true, so is every substitution instance; if f and f → g are always true, so is g, since true → false is false. Sample check: L01.
**Verdict:** correct; the page has only the statement. The question in r06 (which formulas suffice) is L02 and is taken up in P5.

## P2. The scheme that goes with Nicod's formula (page 17, r14–r16)
From A and A | (B | C) infer C.
1. A | (B | C) says A → (B & C) (r14; L03, L06). Two equal strokes, as transcribed, do not give this under any other grouping.
2. Hence with A one gets B & C, so C (r14–r15; L04).
3. A and B vanish in one step; C is the conclusion (r15–r16; L05).

**Verdict:** complete with the changes of L03 (long first stroke) and L05 (C belongs to the scheme).

## P3. Two formulas from 𝔉 and K (page 17 r17 – page 18 r18; the whole: L10)
𝔉 = [𝔄 → (𝔅 → 𝔘)] → 𝔘, the variable 𝔘 occurring neither in 𝔄 nor in 𝔅. **Claim: 𝔉, K ⊢ 𝔄 and 𝔉, K ⊢ 𝔅.**

| step | formula | from | rows | ledger |
|---|---|---|---|---|
| 1 | [𝔄 → (𝔅 → 𝔄)] → 𝔄 | 𝔉, 𝔘 := 𝔄 | 18 r03–r04 | L11 |
| 2 | 𝔄 → (𝔅 → 𝔄) | K | r05–r06 | L12, L20 |
| 3 | 𝔄 | 2, 1 | r07 | L13 |
| 4 | K → (C → K) | K, A := K, B := C | r10–r11 | L14 |
| 5 | C → K | K, 4 | r09, r12 | L15 |
| 6 | 𝔄 → (𝔅 → (𝔄 → 𝔅)) | 5, C and B := 𝔄, A := 𝔅 | r13–r15 | L16 |
| 7 | [𝔄 → (𝔅 → (𝔄 → 𝔅))] → (𝔄 → 𝔅) | 𝔉, 𝔘 := 𝔄 → 𝔅 | r16–r17 | L17 |
| 8 | 𝔄 → 𝔅 | 6, 7 | r18 | L18 |
| 9 | 𝔅 | 3, 8 | r18 | L19 |

**The condition on 𝔘 (L07, L08).** 𝔉 is equivalent to (𝔄 & 𝔅) ∨ 𝔘. If 𝔘 were only *not among* 𝔄, 𝔅, the theorem would be false: for 𝔄 = 𝔘 → p, 𝔅 = p → p the formula 𝔉 is identical, 𝔄 is not, so by P1 𝔄 cannot be derived. The remark must say that 𝔘 does not occur *in* them ("darin"), and that is the word in the ink. If it is kept, 𝔉 is identical exactly when 𝔄 and 𝔅 both are (L08; sampled in L09).
**Verdict:** complete with the changes of L07 and L17.

## P4. One formula 𝔊 that yields 𝔉 and K (page 19 r01 – page 20 r06; the whole: L43, with P3 in one chain: L21, L44)
C, D, 𝔘, 𝔙 do not occur in 𝔉; 𝔊 = {ℭ → (𝔉 → 𝔙)} → (𝔘 → 𝔙) (r05–r06; L25, L26). **Claim: 𝔊 ⊢ K and 𝔊 ⊢ 𝔉.**

| step | formula | from | rows | ledger |
|---|---|---|---|---|
| 1 | {(C → (𝔉 → C)) → (𝔉 → C)} → (𝔘 → C) | 𝔊, D := 𝔉, 𝔙 := C | 19 r08–r09 | L28, L29 |
| 2 | {(ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ)} → (𝔘 → ℭ) | 1, C := ℭ | r10–r11 | L30 |
| 3 | (ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ) | 𝔊, 𝔙 := ℭ, 𝔘 := 𝔉 | r12–r14 | L31, L33 |
| 4 | 𝔘 → ℭ | 3, 2 | r15 | L34 |
| 5 | ℭ | 4 with 𝔘 := 𝔊, and 𝔊 | r16–r17 | L35 |
| 6 | K | 5, C := A, D := B | r17 | L36 |
| 7 | 𝔘 → K | 4, same renaming | r18 | L37 |
| 8 | ℭ → (𝔉 → (𝔙 → 𝔉)) | 7, 𝔘 := ℭ, A := 𝔉, B := 𝔙 | r19 | L38 |
| 9 | {ℭ → (𝔉 → (𝔙 → 𝔉))} → (𝔘 → (𝔙 → 𝔉)) | 𝔊, 𝔙 := 𝔙 → 𝔉 | r20, 20 r00 | L39 |
| 10 | 𝔘 → (𝔙 → 𝔉) | 8, 9 | 20 r01 | L40 |
| 11 | ℭ → (ℭ → 𝔉) | 10, 𝔘 and 𝔙 := ℭ | r02–r03 | L41 |
| 12 | 𝔉 | 5 twice, 11 | r03–r04 | L42 |

In step 5 the page does not name the detachment with 𝔊.

**The condition on the variables (L22–L24).** The 𝔉 of page 17 contains a variable written 𝔘, the same letter as here. Taken as the same variable, not only does step 3 break: 𝔊 is equivalent to 𝔉 ∨ 𝔙 ∨ ¬𝔘, and with 𝔘 inside 𝔉 as on page 17 it is identical whatever 𝔄 and 𝔅 are, so it could not yield them. The two letters are two variables; r05 demands it. An edition should rename one. 𝔙 must likewise be absent from 𝔉 (L23). For C and D only the steps as written need it (L24).
**Verdict:** complete with the change of L31 (and L17 for the part from page 18), the 𝔘 of page 19 being a new variable.

**Finitely many formulas (page 20 r07).** Only announced. Iterate: 𝔊ₙ₊₁ is built from the pair 𝔊ₙ, 𝔄ₙ₊₁, with fresh variables at each stage; by P3 and P4 it gives back both. Carried out for five formulas: L45. *Gap in the text*, closed by this induction.

**One direction only (L61).** The page claims that 𝔊 *yields* the given formulas. The converse needs more than K: from K alone the 𝔉 and 𝔊 built with 𝔄 = 𝔅 = K are not derivable (three-valued table). The sentence in `lecture/lecture.md` that any finite system containing K can be replaced by one axiom is therefore too strong as an equivalence of systems. It is right for a system in which 𝔊 is derivable, in particular for every complete one.

## P5. Finitely many formulas suffice (page 20, r08–r18)
*On the page:* the claim and a list: use of ~ (r09, r10; L46, L47); laws for &, ∨ and negation, named only (r11, r12; L48); → by negation and ∨ (r13; L49); passage of ~ to negation, &, ∨, → (r14–r17; L52–L55); introduction of ~ (r18; L56); (A ∨ ¬A) ∨ B and A → (B → A & B) (r15, r16 right; L57, L58). All are identical. The struck-out pair in r13–r14 is a trial in the older style of replacement: L50, L51.

*Proof (reconstruction, programmed as `prove_any` in `checks/base.py`; L59).* Let T be identical.
1. T without ~. Replace → by r13 from the outside inwards, move negations inwards, distribute ∨ over &. Each step changes one part X into X′ with X ~ X′ an instance of a law; r14–r17 lift this to T_i ~ T_{i+1}. The end is a conjunction of disjunctions of letters and negated letters.
2. T being identical, each conjunct has a letter p and ¬p. With the commutative and associative laws it becomes (p ∨ ¬p) ∨ R, or p ∨ ¬p alone, which by idempotence is (p ∨ ¬p) ∨ (p ∨ ¬p). Both are instances of r15.2.
3. r16.2 joins the conjuncts; r10 leads back along the chain to T.
4. Where a law is used from right to left, r09, r10, r16.2 and r18 turn X ~ Y into Y ~ X.
5. T with ~. Treat every part X ~ Y as a letter. T then follows by truth tables from finitely many instances s₁, …, s_k of r09, r10, r18. So s₁ → (… → (s_k → T)) is identical without ~ and derivable by 1–4; substitute back and detach s₁, …, s_k.

Step 5 is simpler than the first reader's treatment: no law for ~ inside ~ is needed. In this procedure the two formulas for → in r17 are not used (L60).
**Verdict:** gap in the text: the laws are not listed and the argument is not written out. With the seven laws of L48 the list suffices, by the proof above; 116 identical formulas were derived by it with every step checked (L59). That Bernays meant this argument is an inference from the list.
