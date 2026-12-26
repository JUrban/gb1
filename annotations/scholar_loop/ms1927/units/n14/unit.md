# Commentary on pages 74–77 (manuscript pages 74, 75, 77, 78)

"Text" marks what Bernays writes, "supplied" what I add.

## 1. Subject

The preceding section left two tasks: to formalise logical inference and to formalise the axioms of arithmetic. These pages carry out the first, up to the quantifiers. Manuscript pages 73 and 76 belong to the same argument but are filed as pages 111 and 112. Without them page 76 seems to begin in mid-air.

## 2. Elementary inference (074, 075)

**Parameters** (074 r01–r06, text). A law of the calculus of statements also holds for relations if their arguments are held fixed. Example: (R(a,b)→S(a,c)) & (S(a,c)→T(a,b,c)) → (R(a,b)→T(a,b,c)). This is the calculus with free variables.

**Reduction** (074 r07–r09, text). Two things are needed: all valid combinations of statements, and a method for turning an inference principle into an inference by detaching premisses. The second is settled on manuscript page 76: A&B&…&K→S is replaceable by A→(B→…→(K→S)…), and the schema S, S→T / T removes the premisses one by one.

**Definition of →** (074 r11–r17, text). A→B means Ā∨B, and is thereby defined even where usage gives it no sense.

**Values** (075 r02–r11, text). Statements have two values; the tables for &, ∨, negation, →, ⇄ are given in words.

**Decision** (075 r12–r14, text). A formula is universally valid if and only if every assignment gives "true"; this can be tried out.

**Normal forms** (075 r17–r25). Text: definition of replaceability; the three laws for negated &, ∨, →; idempotence; commutative, associative and both distributive laws; every combination has a conjunctive normal form, from which validity can be read directly; the disjunctive form decides satisfiability. Supplied:

1. Replace A⇄B by (A→B)&(B→A) and A→B by Ā∨B.
2. Move the bars inwards by the negation laws and cancel double bars.
3. Distribute ∨ over &.
4. The conjunction is valid if and only if each conjunct is; a disjunction of variables and barred variables is valid if and only if some variable occurs both ways, since otherwise one assignment makes every member false.

## 3. Formulas for & and ∨, and the exercises (076 r00–r11)

The previous page gives, for → alone:
(I) A→(B→A); (II) (A→(A→B))→(A→B); (III) (A→(B→C))→(B→(A→C)); (IV) (B→C)→((A→B)→(A→C)).
Of its negation formulas I use (V) A→(Ā→B) and (VI) (A→B)→((A→B̄)→Ā).
Page 76 adds the three formulas for & and the three for ∨ (r01.3, r02–r04, text).

**Ex falso** (r00.6–r01.2, text): from A and Ā every B follows, by (V).

**A→not-not-A** (r07.1; stated as an exercise, proof supplied):
1. A→(Ā→A), by (I).
2. (Ā→A)→((Ā→Ā)→not-not-A), by (VI) with Ā for A and A for B.
3. Ā→Ā, from (I) and (II): Ā→(Ā→Ā), then contraction.
4. (Ā→A)→not-not-A, from 2 and 3 with (III).
5. A→not-not-A, from 1 and 4 with (IV).
Normal form: Ā∨A.

**(A→B)→(B̄→Ā)** (r08.1; proof supplied):
1. (A→B)→((A→B̄)→Ā), by (VI).
2. B̄→(A→B̄), by (I).
3. ((A→B̄)→Ā)→(B̄→Ā), from 2 with (IV) and (III).
4. The claim, from 1 and 3 with (IV).
Normal form: (A∨B∨Ā)&(B̄∨B∨Ā).

**Replaceability** (r07.2–r09, text): 𝔄 and 𝔅 are replaceable by one another if and only if 𝔄→𝔅 and 𝔅→𝔄 are both logical formulas. Supplied: equal values make both implications always true; if both are always true, the values can never differ.

**From 𝔘→𝔙 and 𝔘→𝔚 to 𝔘→𝔙&𝔚** (r10–r11, text; proof supplied):
1. 𝔙→(𝔚→𝔙&𝔚), formula for &.
2. 𝔘→(𝔚→𝔙&𝔚), from 𝔘→𝔙 and 1.
3. 𝔚→(𝔘→𝔙&𝔚), by (III).
4. 𝔘→(𝔘→𝔙&𝔚), from 𝔘→𝔚 and 3.
5. 𝔘→𝔙&𝔚, by (II).

## 4. The quantifiers (076 r12 – 077 r04)

Three stages are announced (076 r16): 1)) all, there is; 2)) that which; 3)) choice. A preliminary stage is the substitution rule for free variables.

| | axiom | rule (a not free in 𝔄) |
|---|---|---|
| all | (a)Aa→Ab (076 r19) | 𝔄→𝔅(a) / 𝔄→(a)𝔅(a) (076 r23–r26) |
| there is | Ab→(Ea)Aa (076 r27) | 𝔅(a)→𝔄 / (Ea)𝔅(a)→𝔄 (076 r28, 077 r00–r04) |

The scope of an operator is named, and renaming of the variable is allowed within the scope of the operator belonging to it (076 r20–r22; my placing of the insertion r20).

**Uniqueness** (077 margin, text without proof). Supplied: let (a)' satisfy the same axiom and rule. From (a)Aa→Ab the rule for (a)' gives (a)Aa→(b)'Ab, and by renaming (a)Aa→(a)'Aa; the converse is symmetrical. The same works dually for (Ea).

## 5. Applications (077 r05–r25, text)

Further free variables may stand as parameters, and 𝔄, 𝔅 may contain operators.

**From 𝔄(a) to (a)𝔄a** (r08–r15): 𝔄(a); 𝔄a→(Ā∨A→𝔄(a)); hence Ā∨A→𝔄a; hence Ā∨A→(a)𝔄a; with Ā∨A, (a)𝔄a. The tautology supplies the antecedent that the rule needs. So the simple generalisation rule is derived, not assumed. The remark in r16, that any formula may be put for a statement variable, justifies the second line.

**Generalisation under two premisses** (r17–r20): 𝔅→(ℭ→𝔄(a)); 𝔅&ℭ→𝔄a; 𝔅&ℭ→(a)𝔄a; 𝔅→(ℭ→(a)𝔄a). The first and last passages use the interchange of A&B→S and A→(B→S) from manuscript page 76. The condition that a is not free in 𝔅 or ℭ is left unsaid.

**Distribution over →** (r21–r25): from 𝔄a→𝔅a, substitution gives 𝔄b→𝔅b; with (a)𝔄a→𝔄b this gives (a)𝔄a→𝔅b and so (a)𝔄a→(b)𝔅b. Renaming to (a)𝔄a→(a)𝔅a is at the top of the next page.

## 6. Connections

* Uses: the propositional formulas and the inference schema of manuscript page 76.
* Used later: the quantifier laws and their duals (manuscript 79–80); the description operator and the choice operator, stages 2)) and 3)) (81–84); the remark on manuscript 84 that with choice the quantifier axioms and rules become derivable; the consistency proof, where exactly the two rules with the variable condition are the obstacle to eliminating free variables (manuscript 95–96).
* Related texts: the material is that of Hilbert and Ackermann (1928) and later Hilbert and Bernays I. This is from memory. The lecture justifies the calculus of statements by truth values first and offers the axioms as an optional second way.

## 7. Slips and open places

* 074 r09.6: the sense requires "that is", the sign looks like "has". Another clear instance of this sign after "das" would settle it.
* 077 r14.1: "under", "before" or "over"; the proof is the same. A clear specimen of "davor" would settle it.
* 076 r07: a small sign after the first exercise formula, probably struck.
* 076 r00.1: plural ending not written; plural by sense.
* 076 r00–r01: heading and remark are two separate items.
* 075 r12–r13: "try out" occurs twice, as noun and as verb; the noun is superfluous, the ink has both.
* The variable condition in 077 r17–r20 is not stated.
