# Are the listed formulas of page 20 independent? (R047)

**Outcome.** The formulas written on the page are independent: none of the 13 follows from the other 12 by substitution and the Schlußschema. Once laws of calculation for &, ∨ and negation are added (r11–r12 only name them), this is lost: with the seven laws of the ledger reader (L48) only three of the 20 formulas are independent of the rest, two of them on the page.

The page does not claim independence. The question is the results reader's, so no fault on the paper follows, whatever the answer.

## What is to be decided

The list (page 20, r09–r18), with short names:

- r09 (A∼B)→(A→B); r10 (A∼B)→(B→A); r18 ((A→B)&(B→A))→(A∼B)
- r13 (A→B)∼(¬A∨B); r14 (A∼B)→(¬A∼¬B)
- r15, r16: (A∼B)→((A&C)∼(B&C)), (A∼B)→((C&A)∼(C&B)); r17 "likewise for ∨ and for →": four more
- r15.2 (A∨¬A)∨B; r16.2 A→(B→A&B)

The seven laws (not on the page): dn ¬¬A∼A; dm& and dm∨ (De Morgan); comm, assoc and idem for ∨; dist A∨(B&C) ∼ (A∨B)&(A∨C).

"X is independent" means: X is not derivable from the others by substitution and detachment.

## 1. The 13 formulas alone: all independent

For each formula there is a table in which detachment preserves the distinguished values, the other 12 always take a distinguished value, and this one does not (K02–K14; tables in `checks/models.json`).

| formula | values |
|---|---|
| r13, r18, r15.2, r16.2 | 2 |
| r14, r15, r16, r17 for ∨ (both) | 3 |
| r09, r10, r17 for → (both) | 4 |

Example, r16.2: ordinary truth tables, but A&B always false. Example, r15.2: ordinary tables for →, ∼, &, but ¬A has the value of A and A∨B that of A→B.

## 2. The list with the seven laws: three independent, 17 dependent

**Independent of the other 19:**

- **r13 and r18** (K15, K16). Four values 0, a, b, 1; only 1 is distinguished; &, ∨, ¬ are those of the four-element Boolean algebra.
  - For r18: A→B is ¬A∨B; A∼B is 1 if A = B, otherwise 0.
  - For r13: A→B is 1 if A = B, A = a or B = 1; b→0 = 1, b→a = b; otherwise 0. A∼B is 1 if A = B; a∼b = b∼a = b; otherwise 0.
  - In both, two expressions in &, ∨, ¬ with the same truth function have the same value, and X∼X is 1. So r13 and r18 stay independent **whatever laws for &, ∨, ¬**, written as equivalences, Bernays had in mind. (This one step is an argument; the tables are checked.)
- **dist** (K17), by a table of six values. This depends on the choice of laws: page 6 has both distributive laws, and with De Morgan and dn each gives the other.

**Dependent, each on the other 19.** Every derivation is replayed by a checker that admits only instances of the 19 and detachment (substitution into a theorem already derived is also used); K18–K38.

- *r09:* from A∼B, r17 gives (A→B)∼(B→B), r10 then (B→B)→(A→B). B→B is derived first, without r09. *r10* likewise, through (A→A)∼(B→A). The formulas themselves then follow by a →-tautology derived from the 19.
- *r14:* from A∼B, r17 and r13 give (¬A∨C)∼(¬B∨C). C = ¬A and C = ¬B, with idem and comm, give ¬A∼¬B.
- *r15, r16:* through A&C ∼ ¬(¬A∨¬C). *r17 for ∨:* each from the other by comm. *r17 for →:* from r13 and r17 for ∨.
- *r16.2* (29 steps): r15.2 and idem give P∨¬P with P = A&B; then comm, dm&, assoc give ¬A∨(¬B∨P); r13 gives A→(B→P).
- *r15.2, dn, idem, comm:* found by a search, replayed step by step.
- *dm&, dm∨:* each from the other with dn.
- *assoc:* four lemmas without assoc (A→A∨B; A&B→B; A→A&(B∨A) and its converse) give the rule "from X→Y infer Z∨X→Z∨Y", hence the chain inference, hence X→Z, Y→Z ⊢ X∨Y→Z, hence both directions.

The dependences remain if further laws are added.

## The ink

I compared the formulas with the photographs (overview; rows r16, r17). They stand as read; r17 has "∨" and "→" clearly. No reading is at stake.

## What this changes

- L60 said that this *procedure* does not use the two →-formulas of r17. Now: with the laws they are derivable; without the laws they are not.
- The status of R047 stays `stated, proof supplied by a reader`. Its note may add: "the 13 formulas of the page are independent of one another; with laws for &, ∨, ¬ added, r13 and r18 stay independent, the others (for the seven laws chosen) do not."

## What remains open

- Which laws Bernays meant in r11–r12. The dependences in part 2 presuppose at least these seven.
- "Dependent" is shown one formula at a time. Which formulas can be left out *together*, that is, a smallest independent part of the 20, is not determined; it must contain r13, r18 and dist.
