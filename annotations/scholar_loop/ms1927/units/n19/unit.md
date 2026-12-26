# Unit: pages 95–98 (manuscript pp. 99, 100, 102, 103)

"Text" means that the page has it, "mine" that I supply it. Page 116 of the folder (ms p. 101) lies between pp. 96 and 97 and is used below.

## 1. What is defined
- The replacement 𝔅ε ⟼ (Ea)(𝔄a & 𝔅a) (from p. 94), extended on p. 96 to ε(u) = ε_a 𝔄(a,u): each different term ε(u), ε(v), ε(u') gets its own variable, e.g. (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & …).
- 𝔄a := Aa & (c)(c<a → Āc), "a is the least number with A" (p. 97 r04–r05).
- 𝔎_A a := ((Eb)Ab → 𝔄a) & (¬(Eb)Ab → a=0) and κ_a Aa := ε_a 𝔎_A a (p. 97 r10–r13).
- Axioms for the selection function on numbers (p. 98 r03–r05): (I) Ab → A(ε_a Aa); (II) Ab → ε_a Aa ≤ b; (III) ε_a Aa ≠ 0 → A(ε_a Aa).

## 2. What is claimed
- A. The last ε introduced on the ground of Sol 𝔄 can be removed from every proof of a formula without it (pp. 93–96, stated on ms p. 101).
- B. For the numbers a selection function with the properties 3)) is definable with the restricted ε, so that the axioms 3)) are not needed (p. 97).
- C. From (I)–(III): 1) extensionality of ε is provable; 2) with a≠0 → a=(δa)' the induction schema can be dispensed with (p. 98).

## 3. Proof of A

Tool, from Sol 𝔄 and equality (p. 94): (U) (Eb)(𝔄b & Ab) → (𝔄c → Ac); hence (U') (Eb)(𝔄b & Ab) → (𝔄c & Bc → 𝔄c & Ac & Bc).

### 3a. 𝔄 without free variables (p. 95)
Modus ponens
1. 𝔄c & (𝔖c→𝔗c) → 𝔄c & 𝔖c & (𝔖c→𝔗c) → 𝔄c & 𝔗c. (r01, r02; U', first premiss)
2. (Ec)(𝔄c & (𝔖c→𝔗c)) → (Ec)(𝔄c & 𝔗c). (r03)
3. So (Ea)(𝔄a & 𝔗a). The text writes only (Ea)𝔗a (r04, r05). For the induction over the proof the conjunct 𝔄a is needed; it is there in 2.
4. ε only in 𝔗: same result; ε only in 𝔖: 𝔗 itself. (r05, r06)

Induction schema 𝔎(ε,0), 𝔎(ε,a)→𝔎(ε,a')
5. (Ea)(𝔄a & 𝔎(a,0)); (Ec)(𝔄c & 𝔅c) with 𝔅c := 𝔎(c,a)→𝔎(c,a'). (r08–r13)
6. (Eb)(𝔄b & 𝔎(b,a)) → (𝔄c & 𝔅c → 𝔄c & 𝔎(c,a) & 𝔅c) → (𝔄c & 𝔅c → 𝔄c & 𝔎(c,a')). (r14–r16; U')
7. → ((Ec)(𝔄c & 𝔅c) → (Ec)(𝔄c & 𝔎(c,a'))). (r17)
8. (Eb)(𝔄b & 𝔎(b,a)) → (Eb)(𝔄b & 𝔎(b,a')); by the schema (Eb)(𝔄b & 𝔎(b,a)). (r18, r19)

All-sign, 𝔅ε→ℭ(ε,a) / 𝔅ε→(a)ℭ(ε,a)
9. (Eb)(𝔄b & (𝔅b→ℭ(b,a))); 𝔄 has no free variables at all, 𝔅 not the variable a. (r20–r22)
10. 𝔄c → (𝔅c→ℭ(c,a)); 𝔄c → (𝔅c→(a)ℭ(c,a)); 𝔄c → (𝔄c & (𝔅c→(a)ℭ(c,a))). (r23–r25; U, side condition)
11. On the other hand (Ec)𝔄c, so (Ec)(𝔄c & (𝔅c→(a)ℭ(c,a))). (r23–r25 right)

### 3b. 𝔄(a,u) with a parameter (p. 96)
Equality u=v → (Aε(u)→Aε(v))
12. 𝔄(b,v) & u=v → 𝔄(b,u); so 𝔄(a,u) & 𝔄(b,v) & u=v → 𝔄(a,u) & 𝔄(b,u) → a=b → (Aa→Ab). (r05–r10)
13. With (Ea)𝔄(a,u), (Eb)𝔄(b,v): (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & (u=v→(Aa→Ab))). (aim r04; the last step is mine)

Substitution of a term 𝔨 for u: replacing and substituting commute. (r11–r13)

Induction, step 𝔎(ε(u),u) → 𝔎(ε(u'),u')
14. (Ea)(Eb)(𝔄(a,u) & 𝔄(b,u') & (𝔎(a,u)→𝔎(b,u'))). (r15, r17; "(1)")
15. 𝔄(a,u) & A(a,u) → (𝔄(c,u)→A(c,u)). (r18; "(2)")
16. (Ea)[𝔄(a,u) & (Eb)(𝔄(b,u') & (𝔎(a,u)→𝔎(b,u')))]. (r20)
17. 𝔄(c,u) → (Eb)(𝔄(b,u') & (𝔎(c,u)→𝔎(b,u'))) → (Eb)(𝔎(c,u) → 𝔎(b,u') & 𝔄(b,u')). (r22, r23)
18. 𝔄(c,u) & 𝔎(c,u) → (Eb)(𝔎(b,u') & 𝔄(b,u')), the framed aim. (r24, r19)
19. (Ea) in front and the schema give (Ea)(𝔄(a,u) & 𝔎(a,u)). (mine; as on p. 95)

All-sign, from 𝔅ε(u)→ℭ(ε(u),ε(v),v) to 𝔅ε(u)→(v)ℭ(ε(u),ε(v),v)
20. (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & (𝔅a→ℭ(a,b,v))). (r25, r26)
21. (Ea){𝔄(a,u) & (𝔅a→(Eb)(𝔄(b,v) & ℭ(a,b,v)))}. (r27)
22. By r29, 𝔄(c,u) → (𝔅c→(Eb)(𝔄(b,v) & ℭ(c,b,v))); put (v) before (Eb); with (Ec)𝔄(c,u): (Ea)[𝔄(a,u) & (𝔅a→(v)(Eb)(𝔄(b,v) & ℭ(a,b,v)))]. (r26, r28, r29; the join is mine)

The point of 22: a in 21 might depend on v; by uniqueness (r29) it does not. This is where Sol, and not mere existence, is used, and why the method does not carry over to the selection symbol.

## 4. Proof of B (p. 97)
1. (Ek)(Ak & k≤b) → (Ea)𝔄a by induction on b (r01, r03; proof not in the text). b=0 trivial; for b' either some k≤b has A, or b' is the least.
2. Ab → (Ea)𝔄a; (Eb)Ab → (Ea)𝔄a; (Ea)((Eb)Ab→𝔄a). (r04, r06)
3. 𝔄a & 𝔄b → a=b. (r07; by a<b ∨ b<a ∨ a=b of ms p. 101)
4. (Ea)𝔎_A a and 𝔎_A a & 𝔎_A b → a=b, each by the cases (Eb)Ab, ¬(Eb)Ab. (r08–r12)
5. Sol 𝔎_A, κ_a Aa := ε_a 𝔎_A a, 𝔎_A(κ_a Aa). (r13, r14)
6. (Eb)Ab → 𝔄(κ_a Aa), hence Ab → A(κ_a Aa). (r15, r16)
7. (a)(Aa⇄Ba) → (𝔎_A c⇄𝔎_B c), so 𝔎_A(κ_a Ba), so κ_a Aa = κ_a Ba. (r17–r21)
8. κ has the properties of the selection function. (r22)

## 5. Proof of C (p. 98)
Extensionality, assuming (a)(Aa⇄Ba), with α := ε_a Aa, β := ε_a Ba:
1. Āα → Āb → B̄b → B̄β, and Āα → α=0, B̄β → β=0; so Āα → α=β. (r09–r13)
2. Āβ → B̄β → α=β; B̄α → α=β. (r14–r16, the case 1 again)
3. Aβ → α≤β, Bα → β≤α; so Aβ & Bα → α=β. (r15–r17)

Induction from A0, Aa→Aa', with η := ε_a Āa:
4. η=0 or η=(δη)'. (r21, r22; added axiom)
5. If η=0: Aη → Ab, and A0 → Aη; so Ab. (r23, r24)
6. a≠0 → δ(a,δa) = δ((δa)',δa) = δ(1,0) = 1 ≠ 0, i.e. not a≤δa. (r25–r27)
7. If η≠0: Āη by (III), Ā(δη) by the step, η≤δη by (II), against 6. So η=0. (r28–r30)

This is the argument by the least counterexample, with (II) and (III) in place of the least number principle.

## 6. Dependence and use
- Needed from before: Sol and the restricted ε (ms pp. 82, 97), the scheme and (U) (ms p. 98), order and δ (ms p. 101).
- Used later: p. 99 proves consistency of exactly the axioms (I)–(III) by putting 0 and then the least fitting numeral for ε; its remark on (a), (Ea) as abbreviations continues the numbering 1.), 2.) of p. 98.
- p. 98 generalises p. 97: κ satisfies (I)–(III) (mine; (II) from 𝔄κ, (III) from the default value 0).

## 7. Slips and weak points of the writer
- p. 95 r04, r05: (Ea)𝔗a for (Ea)(𝔄a & 𝔗a); shortened twice in the same way.
- Brackets missing: p. 95 r14, p. 96 r26, p. 97 r10.
- p. 98: item 6 of section 5 uses a rule for δ that was proved by induction on ms p. 101, so "dispensable" needs an additional remark that the page does not have.

## 8. What stays open
- p. 96 r27, first word (preposition or article) and last letter of the formula (v or c). The mathematics wants v; the letter is blotted.
- p. 96 r12, r13: German or Latin k. Without consequence.
- p. 98 r17: the word before "aufgabe". p. 98 r20 and p. 96 r01: endings not written.
- p. 96: the numbers (1), (2) are nowhere attached to formulas; r17 and r18 fit. The original sheet in better resolution would settle the blotted letters.
