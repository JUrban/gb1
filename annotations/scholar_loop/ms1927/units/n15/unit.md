# Pages 78-81: laws of the quantifiers, "the thing which", and the axiom of choice

Steps marked [R] are my reconstruction; everything else is in the text. ¬ stands for the writer's bar.

## What is defined

* (Ea)𝔄a as a mere notation for ¬(a)¬𝔄a (79 r23-r24), offered as an alternative to the axioms for (Ea).
* β(𝔄) := ε_a((𝔄 → a = 0) & (¬𝔄 → a = 1)) (80 r28-r29).
* a ≠ b for ¬(a = b) (81 r07).
* ε_a Aa without the condition Sol, by two axioms (81 r15-r30).

## 1. Laws of the quantifiers (78, 79)

**Monotony.** From 𝔄a → 𝔅a:
1. (a)𝔄a → 𝔄b; 𝔄b → 𝔅b; (a)𝔄a → 𝔅b (end of page 77)
2. (a)𝔄a → (b)𝔅b, renamed (a)𝔄a → (a)𝔅a (78 r02-r03)
3. 𝔅b → (Ea)𝔅a; 𝔄b → (Ea)𝔅a; (Eb)𝔄b → (Ea)𝔅a, renamed (Ea)𝔄a → (Ea)𝔅a (78 r09-r12)

**Distribution.**
1. (a)(Aa & Ba) → (a)Aa and → (a)Ba, so → (a)Aa & (a)Ba (78 r02-r07)
2. Converse stated (78 r08). [R] (a)Aa & (a)Ba → Ab & Bb, then rule for (a).
3. (Ea)(Aa ∨ Ba) ⇄ (Ea)Aa ∨ (Ea)Ba (78 r13)

**A member without a.**
1. (a)(Aa & Bb) → (a)Aa, → Bb, so → ((a)Aa & Bb); converse stated (78 r14-r19)
2. The same for (Ea) and for ∨ (78 r20)
3. (a)(𝔄 → 𝔅a) ⇄ (𝔄 → (a)𝔅a) (78 r21-r22)
4. For the antecedent the page has (a)(𝔅a → 𝔄) ⇄ (Ea)(𝔅a → 𝔄) (78 r23). This is false from right to left. The law must be (a)(𝔅a → 𝔄) ⇄ ((Ea)𝔅a → 𝔄). 3 and 4 are set as an exercise.

   [R] Left to right: (a)(𝔅a → 𝔄) → (𝔅b → 𝔄); exchange premisses; rule for (Ea). Right to left: 𝔅b → (Ea)𝔅a, so ((Ea)𝔅a → 𝔄) → (𝔅b → 𝔄); rule for (a).

**Negation.**
1. ¬Ab → (Ea)¬Aa; contraposed ¬(Ea)¬Aa → ¬¬Ab → Ab; so ¬(Ea)¬Aa → (a)Aa (79 r01, r03)
2. Contraposed: ¬(a)Aa → (Ea)¬Aa (78 r24-r25)
3. (a)Aa → Ab gives ¬Ab → ¬(a)Aa, so (Ea)¬Aa → ¬(a)Aa (79 r06-r10)
4. (a)Aa ⇄ (a)¬¬Aa, (Ea)Aa ⇄ (Ea)¬¬Aa (79 r11-r12)
5. 1 with ¬A for A, and 4: ¬(Ea)Aa → (a)¬Aa (79 r13)

These are the transfinite equivalences that pages 63-65 refused to the finite standpoint; here they are formal theorems, resting on ¬¬A → A in 1.

**Two quantifiers.**
1. (b)A(a,b) → A(a,c); (a)(b)A(a,b) → (a)A(a,c) → (c)(a)A(a,c); rename c to b (79 r15-r18)
2. (Ea)(Eb)A(a,b) → (Eb)(Ea)A(a,b) (79 r20)
3. (a) and (Eb) do not commute (79 r21-r22). An example is announced but not written. [R] (a)(Eb) a = b against (Eb)(a) a = b.

**(Ea) from (a)** (79 r23-r24). [R] (a)¬𝔄a → ¬𝔄b gives 𝔄b → ¬(a)¬𝔄a. From 𝔅a → 𝔄: ¬𝔄 → ¬𝔅a, ¬𝔄 → (a)¬𝔅a, ¬(a)¬𝔅a → 𝔄.

## 2. "The thing which" (80)

Sol(A) is (Ea)Aa & (b)(c)(Ab & Ac → b = c), from lecture page 81 (page 113).

**Extensionality is provable**, formula (1): Sol(A) & (a)(Aa ⇄ Ba) → ε_a Aa = ε_a Ba (r04-r06).
1. (a)(Aa ⇄ Ba) & Sol(A) → Sol(B) (r02-r03, called easy)
2. B(ε_a Ba) by 1; B(ε_a Ba) → A(ε_a Ba) (r07)
3. A(ε_a Ba) & A(ε_a Aa) → ε_a Aa = ε_a Ba, by uniqueness (r08-r09)

**The truth-value function.** Let 𝔅a be (𝔄 → a = 0) & (¬𝔄 → a = 1).
1. 𝔄 → 𝔅0, so 𝔄 → (Ea)𝔅a (r15-r16)
2. ¬𝔄 → 𝔅1, so ¬𝔄 → (Ea)𝔅a (r16-r17)
3. 𝔄 ∨ ¬𝔄 → (Ea)𝔅a, so (Ea)𝔅a (r17)
4. 𝔄 → (𝔅b → b = 0), 𝔄 → (𝔅c → c = 0), so 𝔄 → (𝔅b & 𝔅c → b = c) (r19-r21)
5. the same under ¬𝔄, so (b)(c)(𝔅b & 𝔅c → b = c) (r22-r23)
6. Sol 𝔅; ε𝔅 may be formed; 𝔅(ε𝔅) (r23-r25)
7. 𝔄 → ε𝔅 = 0, ¬𝔄 → ε𝔅 = 1 (r26-r27)

[R] Excluded middle enters at 3 and in 5. 0 ≠ 1 is not needed for Sol 𝔅; it is needed if the value of β is to decide 𝔄. So formula predicates get characteristic functions as terms (81 r01-r06), which the unrestricted recursion and choice of the later pages build on.

## 3. Contradiction and 0 ≠ 0 (81 r09-r13)

1. From 𝔄 and ¬𝔄 every statement follows, so 0 ≠ 0.
2. From 0 ≠ 0 and 0 = 0 (a = a, 0 for a) every statement follows, so 𝔄 and ¬𝔄.
3. A contradiction occurs exactly if 0 ≠ 0 is provable.

This is used from page 87 on: consistency is proved by showing that no proof ends with 0 ≠ 0.

## 4. Choice (81 r15-r30)

1. The condition Sol is dropped. Uniqueness is no longer asked; A(ε_a Aa) is asked only if some thing has A.
2. Logical axiom of choice: (Ea)Aa → A ε_a Aa, or Ab → A ε_a Aa. [R] The second gives the first by the rule for (Ea); the first gives the second by Ab → (Ea)Aa.
3. Axiom of equality of choice: (a)(Aa ⇄ Ba) → ε_a Aa = ε_a Ba. It replaces the provable formula (1). [R] The proof of (1) needs uniqueness at step 3, which is now lost.

Page 55 has both axioms already in contentual form. Page 114 uses the first to define (a) and (Ea). Pages 84 and 97-98 show that in number theory a least-number epsilon satisfies both, so that there they need not be postulated.

## Relation to known texts (from memory)

Hilbert and Ackermann 1928 have the same axioms and rules for the quantifiers. The conditioned symbol is the later iota-rule of Hilbert and Bernays, here still written ε. The unconditioned one is Hilbert's ε; axiom 3 is known from Ackermann.

## Slips and corrections of the writer

* 78 r23: bracket one sign too late (above). The ink is clear, so the reading is kept.
* 78 r05: the bracket after a half cancelled.
* 81 r11: the infinitive is written with the ge-stroke of the participle.

## Corrections of the reading

* 78 r05.1: (a)(A(a) & Ba) → (a)Ba.
* 78 r22.9: the unread word marks r21-r23 as an exercise.
* 81 r15.5: the unread formula is Sol.
* 81 r04.6: a longer correlative instead of the article (about 2 to 1).

## Open

* 78 r24.1: bar over A or over Aa; no difference in meaning. A rule for typing the displaced bars would settle it.
* 81 r03.13: article or a fuller correlative; other examples of the fused sign would settle it.
* 80 r08.3: kept as zu; the number word would read more smoothly, but its long level stroke is missing.
