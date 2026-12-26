# Page 96 (manuscript p. 100): the same for ε_a 𝔄(a,u) with a parameter u

Now Sol_a 𝔄(a,u) is proved with free u; ε(u) := ε_a 𝔄(a,u). Several terms ε(u), ε(v), ε(u') may occur in one formula and each gets its own bound variable. Because of r00, r02 four things have to be done again: the axiom of equality, inference 2 (induction), inference 3 (all-sign), and substitution.

- S1 (r00). The case that 𝔄 contains no free variable is finished. holds
- S2 (r01–r02). With ε_a 𝔄(a,u) a closer consideration is needed for the axiom of equality, for the inferences 2 and 3, and for substitution. holds

**Axiom of equality**
- S3 (r03). The instance u=v → (Aε(u) → Aε(v)). holds
- S4 (r04). Its replacement, to be proved: (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & (u=v → (Aa→Ab))). holds as aim
- S5 (r05). 𝔄(b,v) & u=v → 𝔄(b,u) (equality axiom applied to 𝔄). holds
- S6 (r06, r07). 𝔄(a,u) & 𝔄(b,v) & u=v → 𝔄(a,u) & 𝔄(b,u); r06 stands above the struck end of r07. holds
- S7 (r09). 𝔄(a,u) & 𝔄(b,u) → a=b (uniqueness in Sol). holds
- S8 (r10). → (Aa→Ab). holds
- S9 (not in the text). Hence 𝔄(a,u) & 𝔄(b,v) → 𝔄(a,u) & 𝔄(b,v) & (u=v→(Aa→Ab)); with (Ea)𝔄(a,u) and (Eb)𝔄(b,v) from Sol follows S4. gap in the text, routine, my addition

**Substitution**
- S10 (r11–r13). If a term 𝔨 is put for u, 𝔅ε(u) becomes 𝔅ε(𝔨); the replacement (Ea)(𝔄(a,u) & 𝔅a) becomes (Ea)(𝔄(a,𝔨) & 𝔅a) by the same substitution. holds (German or Latin k is open)

**Inference 2**
- S11 (r14, r15). "To the case of the induction schema": step 𝔎(ε(u),u) → 𝔎(ε(u'),u'). holds; ε itself now changes with the induction variable
- S12 (r17). Replacement: (Ea)(Eb)(𝔄(a,u) & 𝔄(b,u') & (𝔎(a,u)→𝔎(b,u'))). holds. This must be the formula called (1)
- S13 (r18). From Sol: 𝔄(a,u) & A(a,u) → (𝔄(c,u) → A(c,u)). holds. This must be the formula called (2); the numbers are not written beside the formulas
- S14 (r19, framed). Wanted: 𝔄(a,u) & 𝔎(a,u) → (Eb)(𝔄(b,u') & 𝔎(b,u')). holds as aim
- S15 (r20). By (1): (Ea)[𝔄(a,u) & (Eb)(𝔄(b,u') & (𝔎(a,u)→𝔎(b,u')))]. holds: b is not in 𝔄(a,u)
- S16 (r22). By (2): 𝔄(c,u) → (Eb)(𝔄(b,u') & (𝔎(c,u)→𝔎(b,u'))). holds, with A(a,u) := the inner (Eb)-formula
- S17 (r23). → (Eb)(𝔎(c,u) → 𝔎(b,u') & 𝔄(b,u')). holds: from Q & (P→R) follows P → R & Q
- S18 (r24). 𝔄(c,u) & 𝔎(c,u) → (Eb)(𝔎(b,u') & 𝔄(b,u')), i.e. S14. holds
- S19 (not in the text). By the rule for (E): (Ea)(𝔄(a,u)&𝔎(a,u)) → (Eb)(𝔄(b,u')&𝔎(b,u')); with the start (Ea)(𝔄(a,0)&𝔎(a,0)) induction gives (Ea)(𝔄(a,u)&𝔎(a,u)). gap in the text, my addition

**Inference 3**
- S20 (r25). Rule for the all-sign: from 𝔅ε(u) → ℭ(ε(u),ε(v),v) to 𝔅ε(u) → (v)ℭ(ε(u),ε(v),v). holds
- S21 (r26, r28). We have to get from (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & (𝔅a→ℭ(a,b,v))) to (Ea)[𝔄(a,u) & (𝔅a→(v)(Eb)(𝔄(b,v) & ℭ(a,b,v)))]. holds as aim (bracket after (Eb) not written in the first formula)
- S22 (r27). From the first formula one gets (Ea){𝔄(a,u) & (𝔅a→(Eb)(𝔄(b,v) & ℭ(a,b,v)))}. holds with v as last letter; c, as read before, has no place here
- S23 (r29). (Ea)(𝔄(a,u) & Aa) → (𝔄(c,u) → 𝔄(c,u) & Ac). holds (Sol)
- S24 (reconstruction). So 𝔄(c,u) → (𝔅c→(Eb)(𝔄(b,v)&ℭ(c,b,v))); v is not in 𝔄(c,u), 𝔅c, so (v) can be put before (Eb).
- S25 (r29, end). Further (Ec)𝔄(c,u); with S24 the second formula of S21. holds
