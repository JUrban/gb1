# R061: II, III and IV add no formula in → alone

**Item.** Page 24, r05–r08 and r11 (rows T): "Durch Hinzunahme der Formeln II, III, IV können keine weiteren, mit Hilfe der Implikation allein gebildete Formeln ableitbar werden als aus I". The proof is wanted in place of the samples (L35: up to 4 arrows).

**Statement.** Let F be built with → alone. If F is derivable from I–IV (page 22, r02–r12) by substitution and detachment, F is derivable from I. The axioms are taken with the two doubts already on record (r05.1, r12.1).

**Outcome.** True, and proved below. The proof is a translation of derivations: it turns a derivation of F from I–IV into a derivation of F from I. `checks/conserv.py` carries it out.

## Proof

Write X₁,…,Xₙ ⇒ Y for X₁→(X₂→…→(Xₙ→Y)). "Derivable" means from I.

**0. Tools.** I 1 is A→(B→A); (A→(B→C))→((A→B)→(A→C)) follows from I 2, I 3, I 4 (K01). So the deduction theorem holds: what detachment yields from premises X₁…Xₙ and derivable formulas gives a derivable X₁,…,Xₙ ⇒ Y. This is his theorem of page 23 with arbitrary premises.

**1. Preparation.** Given a derivation of F, carry the substitutions back to the axioms. What remains is instances of axioms and detachments. Let P be the finite set of variables occurring in it.

**2. Translation.** To each formula X with variables in P belongs a finite list T(X) of formulas in → alone, read as "all of these":

* T(p) = p for a variable p;
* T(X→Y): all T(X) ⇒ y, for y in T(Y);
* T(X&Y): T(X) followed by T(Y);
* T(X∼Y): T(X→Y) followed by T(Y→X);
* T(X∨Y): for every p in P the formula d_p = (T(X)⇒p) → ((T(Y)⇒p) → p).

By induction on X: if X is built with → alone, T(X) is X itself. Every member of every list has the form c₁,…,cₖ ⇒ p with p in P.

**3. Four lemmas** ("have X" = have all members of T(X), possibly from premises).

* (a) If having X gives Y, then we have X→Y: deduction theorem, for each member of T(Y).
* (b) From X→Y and X we get Y: detach the members of T(X) one after the other.
* (c) From X we get X∨Y: from the premises T(X)⇒p and T(Y)⇒p detachment gives p; now remove the two premises. Likewise from Y.
* (d) From X→Z, Y→Z and X∨Y we get Z. Let z = c₁,…,cₖ ⇒ p be a member of T(Z). Take c₁,…,cₖ as premises. From T(X)⇒z we get T(X)⇒p, from T(Y)⇒z we get T(Y)⇒p. Detach both from d_p: this gives p. Remove the premises: z.

**4. Axioms.** All members of T(axiom instance) are derivable. I 1–4: by (a), (b), with the premises used as the formula says (I 2: X once more; I 3: exchange; I 4: one after the other). II 1, II 2, IV 1, IV 2: T(X) and T(Y), or T(X→Y) and T(Y→X), are parts of the list. II 3, IV 3: put the two lists together. III 1, III 2: (c). III 3: (d).

**5. Detachment** is (b). So for every line X of the derivation all of T(X) is derivable from I; for the last line this is F. ∎

## What the program confirms

K01: the distribution formula in 13 lines; the checker, which knows only axioms, instances and detachment, refuses wrong derivations. K02: T leaves pure formulas unchanged (3238 cases). K03, K05: step 4 carried out for every axiom of I–IV with many compound parts (5110 and 80 formulas), each derivation checked. K06, K08: whole derivations with detours through &, ∨, ∼ turned into derivations from I of the same formula.

Resting on the argument alone: that steps 0–5 work for lists of every length and derivations of every length (plain inductions).

## Sharper than the page

Put f₀ for a new variable, add it to P, and let T(¬X) be the one formula T(X) ⇒ f₀. Then V 1 and V 2, in both forms (page 22, r13–r14), are also translated into formulas derivable from I. Proof, for arbitrary formulas X, Y in →, &, ∨, ∼, ¬ with variables in P; lemmas (a) and (b) of step 3 use only the clause of step 2 for →, so they hold for these formulas too:

* V 1, (X→Y)→(¬Y→¬X). Take as premises T(X→Y), then the one formula T(¬Y) = T(Y)⇒f₀, then T(X). From T(X→Y) and T(X) we get all of T(Y), by (b). Detach these from T(Y)⇒f₀: this gives f₀. Remove the premises T(X) (deduction theorem, step 0): this gives T(X)⇒f₀, which is T(¬X). Remove the other two by (a), twice.
* V 2, (X→¬X)→¬X. T(X→¬X) is the one formula T(X)⇒(T(X)⇒f₀). Take it and T(X) as premises. Detach the members of T(X), then the same members once more: f₀. Remove T(X): T(¬X). Remove the other premise by (a).
* V 2, second form, X→¬¬X. T(¬¬X) is the one formula (T(X)⇒f₀)→f₀. Take T(X) and T(X)⇒f₀ as premises. Detach the members of T(X): f₀. Remove T(X)⇒f₀: T(¬¬X). Remove T(X) by (a).

(K12 carries this out with 1 to 4 different variables as the members of T(X) and of T(Y); K04 and K07 with compound formulas and in whole derivations.)

Steps 1–5 for formulas with ¬. A derivation of F from I–IV, V 1, V 2 may also contain instances of I–IV with ¬ in them, so (c), (d) and steps 4 and 5 are needed for such formulas too. Let f₀ occur nowhere in the derivation, and let P be its variables together with f₀.

* Step 2: every member of every list still has the form c₁,…,cₖ ⇒ p with p in P. The induction has one new case, ¬X: the only member of T(¬X) is T(X) ⇒ f₀, and f₀ is in P.
* (c) uses only the clause of step 2 for ∨, whatever the lists T(X) and T(Y) are.
* (d) uses the clauses for → and ∨, and that a member z of T(Z) ends in some p in P, so that d_p is a member of T(X∨Y). This holds by the first point; for z ending in f₀ the member used is d_{f₀}.
* Step 4 for I–IV uses only (a)–(d) and the clauses for & and ∼, so all members of T(axiom instance) are derivable from I for instances with ¬ too. For V 1 and V 2 this was shown above.
* Step 5 is (b). So for every line X of the derivation all of T(X) is derivable from I. The last line F is built with → alone, and T(F) is F by step 2.

(K13: I–IV with parts containing ¬; without f₀ in P the translation of III 3 fails. K14: whole derivations.)

So **I–IV with V 1 and V 2 still give no new formula in → alone**; the new ones in r11–r12 need V 3. The translation of V 3, ((A→f₀)→f₀)→A, is refuted by the table of r20–r22 (K09); with V 3 Peirce's formula is derived (K10). This is mine, not on the page.

## Readings

The statement hangs on page 22 r12.1. As transcribed, (A→B)→((B→A)→(A∼**C**)), group IV with I yields A→C, a new formula, and R061 would be false (K11). The ink has B: an upright with two bows, like the B in the first bracket; C on this page is a looped letter. The doubt on record is confirmed. In r05 the fourth line also shows (B→C)→((A→B)→(A→C)), as assumed.

## Open

Only whether Bernays proved this himself: page 24 gives no proof, page 25 is held back.
