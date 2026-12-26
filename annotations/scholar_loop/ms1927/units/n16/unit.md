# Pages 82-85: formal number theory, the least-number function, and what induction can be replaced by

"Text" marks what the page says, "rec." what I supply. Rows as page.row.

## What the four pages do
They set up the formulas of number theory, admit recursion as a schema, define order by the difference δ, state the least-number principle, and draw two consequences. (i) On the numbers a choice function need not be postulated: the least number having A, made total by the value 0, is definable by a description and has all properties demanded of ε. (ii) The induction axiom, the induction schema, the least-number principle and a sharpened choice axiom are compared; the last two do the work of induction provided every a ≠ 0 has a predecessor.

## Definitions and axioms (text)
* 0; a' ≠ 0 (82.r05); δ(a') = a (82.r10), replacing the third axiom (injectivity); induction A0 & (a)(Aa → Aa') → Ab (82.r13).
* Variant with number predicate Z: Z0, Za → Za', Za → a' ≠ 0, Za → δ(a') = a, A0 & (a)(Aa → Aa') → (Zb → Ab), equality under Za & Zb (82.r16-r21).
* Recursion: y0 = 𝔞, y(n') = 𝔟(y(n), n); y(a,0) = 𝔞(a), y(a,n') = 𝔟(y(a,n), n, a) (82.r22-r25). With it δ0 = 0, δ(a') = a is an instance (83.r07-r09).
* δ(a,b) and a < b (83.r10); explicitly only on page 116: δ(a,0) = a, δ(a,b') = δδ(a,b), a < b for δ(b,a) ≠ 0.
* 𝔄a := Aa & (c)(c < a → ¬Ac) (83.r12, r14).
* 𝔎_A a := ((Eb)Ab → 𝔄a) & (¬(Eb)Ab → a = 0) (84.r09); κ_a Aa := ε_a 𝔎_A a (84.r11-r12).
* 𝔉b := (a)(Aa → Aa') → (A0 → Ab) (84.r24).

## Derivations

**D1. a' = b' → a = b** (claimed 82.r11; rec.)
1. a = b → (Aa → Ab), equality. 2. a' = b' → (δ(a') = δ(a') → δ(a') = δ(b')), substitution. 3. a' = b' → δ(a') = δ(b'), from 2 and δ(a') = δ(a'). 4. a' = b' → a = b by δ(a') = a, δ(b') = b.

**D2. The least number is unique and exists** (claimed 83.r14-r18; rec. from pages 97, 116)
1. a ≠ b → a < b ∨ b < a (83.r16). 2. 𝔄a, 𝔄b, a < b: then ¬Aa from 𝔄b, against Aa; likewise b < a; so 𝔄a & 𝔄b → a = b (83.r17). 3. By induction on b: (Ek)(Ak & k ≤ b) → (Ea)𝔄a; with k = b: Ab → (Ea)𝔄a (83.r14). 4. (Eb)Ab → (Ea)𝔄a (83.r18).

**D3. κ is a choice function** (84.r02-r20)
1. (Ea)((Eb)Ab → 𝔄a) (text r04), from D2.4 by moving the quantifier; classical.
2. (Ea)𝔎_A a (r06), by cases as the text says in r07: under (Eb)Ab a least a, under ¬(Eb)Ab the value 0.
3. 𝔎_A a & 𝔎_A b → a = b (rec.; stated on page 97): cases again, D2.2 or a = 0 = b.
4. Sol 𝔎_A (r10-r11) from 2, 3.
5. Rule 2)): ε_a 𝔎_A a may be formed, written κ_a Aa (r11-r12), and 𝔎_A(κ_a Aa) (r14).
6. (Eb)Ab → 𝔄κ_a Aa (r16); with Ab → (Eb)Ab and 𝔄c → Ac: Ab → Aκ_a Aa (r18), the logical choice axiom for κ.
7. Assume (a)(Aa ⇄ Ba). Then 𝔎_A c ⇄ 𝔎_B c (rec.; stated on page 97); from 𝔎_B(κ_a Ba) follows 𝔎_A(κ_a Ba) (r15); by 3 and 5 κ_a Aa = κ_a Ba (r17), the equality of choice.
8. So for the domain of numbers the axioms 3)) are dispensable (r19-r20).

Why the case "otherwise 0"? The struck passages 83.r20-r22, 84.r01-r03 show the first plan: Ab → Sol 𝔄 and at once ε_a 𝔄a. Rule 2)) needs Sol proved without hypothesis; for an empty A there is no least number and Sol 𝔄 fails. 𝔎_A is the repair. The struck marginal note on page 83 (instead of 𝔄 write 𝔎, instead of 𝔅 write 𝔄) belongs to the same revision. The motive is my inference, the strokes and the note are in the ink.

**D4. The schema 𝔄0, 𝔄a → 𝔄a' / 𝔄a gives the induction axiom** (84.r21-85.r03)
1. 𝔉0 = P → (A0 → A0) with P = (a)(Aa → Aa'): propositional calculus (85.r01). 2. P → (Ab → Ab') (r02-r03), an instance of (a)Ca → Cb. 3. Hence 𝔉b → 𝔉b' (r02): under P, A0 → Ab and Ab → Ab' give A0 → Ab'. 4. Schema: 𝔉b. 5. Joining the premises gives 82.r13 (rec.).

**D5. Induction from 1: 𝔎1, 𝔎a → 𝔎a' yield a ≠ 0 → 𝔎a** (85.r05-r11; 𝔎 arbitrary here)
1. 𝔄a := 𝔎(a'). 2. 𝔄0 is 𝔎1; 𝔄a → 𝔄a' is 𝔎a' → 𝔎a''. 3. Schema: 𝔎(a'). 4. a ≠ 0 → a = (δa)' by induction (r09; rec.: 0 ≠ 0 is refutable, and a' = (δ(a'))' by δ(a') = a). 5. a ≠ 0 → (𝔎(δa)' → 𝔎a) (r10); 6. 𝔎(δa)' → (a ≠ 0 → 𝔎a) (r11); 7. 3 with δa for a.

**D6. The least-number principle in place of induction** (85.r12-r15, claimed)
Induction proves the principle. Conversely, taking it as an axiom, one must add a ≠ 0 → a = (δa)' as an axiom. Rec.: if A0, (a)(Aa → Aa') and ¬Ab, take the least e with ¬Ae; e ≠ 0, so e = (δe)'; δe < e gives Aδe, hence Ae, contradiction. The addition is needed, since well-orders beyond the numbers satisfy the principle and not induction. (The properties of < used here, in particular δe < e, must be available without induction; the text does not discuss it.)

**D7. A weaker assumption** (85.r16-r22)
1. Contraposed induction: ¬Ab → ¬A0 ∨ (Ea)(Aa & ¬Aa') (r18); with ¬A for A: Ab → A0 ∨ (Ea)(¬Aa & Aa') (r19).
2. Given Ab → Aε_a Aa, ε_a Aa = b' → ¬Ab (r21) and a ≠ 0 → a = (δa)' (r22), r19 is provable. Rec.: let Ab, e = ε_a Aa; Ae. If e = 0: A0. If not, e = (δe)', so ¬A(δe) and A((δe)').
3. Exchanging A and ¬A once more gives induction (rec.).
The writer calls this a sharpening of the logical choice axiom (margin): the chosen thing has no predecessor with A; it need not be the least.

## Dependence and later use
From before: axioms 1)-4) (5-6), the least number as order axiom (8), quantifier rules (76-79), identity and rule 2)) (113, 80), axioms 3)) (81, 55), equality axiom (114). Later: consistency with δ, recursion, schema (87-90, 115), elimination of ε (93-96), a second presentation of D2 and D3 (97), D6/D7 with Ab → ε_a Aa ≤ b (98), elimination of the recursion schema (101-102) announced in 83.r06.

## Slips, doubts, open points
* No mathematical slip in the final text. 84.r24/85: 𝔎 is used in two senses (𝔎_A; arbitrary formula) without a word.
* The relation of the compound joint in 82.r03 and 82.r16 (individuum/individuen) does not affect the sense.
* 83.r06 and 85.r17: the demonstrative has no ending in the ink; the neuter is a decision of grammar.
* 85.r13 and 82.r08 have one and the same outline; whichever of früher/vorher is right must stand in both places. A certain example of vorher in this notebook would settle it.
* 83.r08: the word before "part" is a corrected sign; "as" is demanded by the verb.
* 85.r17: the verb looks very like the short word that ends the clause; no gallery example was available.
* 83.r01: 𝔨 against 𝔷; comparison with the notebook's consistency proof (pages 88-89), where both letters occur, would settle it.
