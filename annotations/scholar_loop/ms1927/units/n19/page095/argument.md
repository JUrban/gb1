# Page 95 (manuscript p. 99): replacing the inferences, case "𝔄 has no free variable"

Standing situation (p. 97–98 of the manuscript): Sol 𝔄 is proved, ε stands for ε_a 𝔄a, the last ε introduced; 𝔄 has no free variable. Every proof formula 𝔅ε that contains ε is replaced by (Ea)(𝔄a & 𝔅a). From Sol 𝔄 the page before derived
(U) (Eb)(𝔄b & Ab) → (𝔄c → Ac), and hence (U') (Eb)(𝔄b & Ab) → (𝔄c & Bc → 𝔄c & Ac & Bc).

**Inference 1, modus ponens**
- S1 (r01). In (U') put A := 𝔖, B := 𝔖→𝔗; since (Ea)(𝔄a & 𝔖a) is at hand: 𝔄c & (𝔖c→𝔗c) → 𝔄c & 𝔖c & (𝔖c→𝔗c). holds
- S2 (r02). Hence → 𝔄c & 𝔗c (propositional). holds
- S3 (r03). Rule for (E): (Ec)(𝔄c & (𝔖c→𝔗c)) → (Ec)(𝔄c & 𝔗c). holds
- S4 (r04). With the second premiss (Ea)(𝔄a & (𝔖a→𝔗a)): "we arrive at (Ea)𝔗a". What S3 gives, and what the replacement scheme needs, is (Ea)(𝔄a & 𝔗a). The ink plainly has the short form. conflict → slip or abbreviation of the writer (the 𝔄-conjunct dropped); harmless, as the long form is one line above.
- S5 (r05). If ε occurs only in 𝔗: from 𝔖 and (Ea)(𝔄a & (𝔖→𝔗a)) the same result (again in the short form). holds
- S6 (r05–r06). If ε occurs only in 𝔖: from (Ea)(𝔄a & 𝔖a), (Ea)(𝔄a & (𝔖a→𝔗)) one gets 𝔗 itself. holds (S3 with 𝔗 constant)

**Inference 2, induction schema**
- S7 (r07–r09). Given 𝔎(ε,0) and 𝔎(ε,a)→𝔎(ε,a'). r08 was unread; it is the first premiss, 0 written over a blotted sign. holds
- S8 (r10, r11, r13). Replacements: (Ea)(𝔄a & 𝔎(a,0)); (Eb)(𝔄b & (𝔎(b,a)→𝔎(b,a'))), the same with c, where 𝔅c abbreviates 𝔎(c,a)→𝔎(c,a'). holds
- S9 (r14–r15). (U') with A := 𝔎(·,a), B := 𝔅: (Eb)(𝔄b & 𝔎(b,a)) → (𝔄c & 𝔅c → 𝔄c & 𝔎(c,a) & 𝔅c). holds (closing bracket not written in r14)
- S10 (r16). → (𝔄c & 𝔅c → 𝔄c & 𝔎(c,a')). holds
- S11 (r17). → ((Ec)(𝔄c & 𝔅c) → (Ec)(𝔄c & 𝔎(c,a'))). holds: c is not free in the outer premiss
- S12 (r18). With S8, renaming: (Eb)(𝔄b & 𝔎(b,a)) → (Eb)(𝔄b & 𝔎(b,a')). holds
- S13 (r19). Start S8, step S12: by the induction schema (Eb)(𝔄b & 𝔎(b,a)). holds. So one induction is replaced by another whose formula contains (E) in place of ε.

**Inference 3, rule for the all-sign**
- S14 (r20–r21). The rule 𝔅→ℭa / 𝔅→(a)ℭa, here with ε: 𝔅ε→ℭ(ε,a) / 𝔅ε→(a)ℭ(ε,a). holds
- S15 (r22). Replaced premiss (Eb)(𝔄b & (𝔅b→ℭ(b,a))). Side conditions: 𝔄 contains no free variables at all ("überhaupt", read now), 𝔅 does not contain a. holds: exactly what the generalisation in S17 needs
- S16 (r23). By (U): 𝔄c → (𝔅c→ℭ(c,a)). holds
- S17 (r24). → 𝔄c → (𝔅c→(a)ℭ(c,a)) (a free neither in 𝔄c nor in 𝔅c). holds
- S18 (r25). 𝔄c → (𝔄c & (𝔅c→(a)ℭ(c,a))). holds
- S19 (r23, r24, right side). "On the other hand (Ec)𝔄c" (from Sol 𝔄), therefore (Ec)(𝔄c & (𝔅c→(a)ℭ(c,a))), the replaced conclusion. holds ("andrerseits" read now)

No gap left on the page; the only oddity is the short form in S4/S5.
