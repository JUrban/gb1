# Does the removal of free variables (page 88 r03-r08) hold for proofs with quantifier axioms?

**Outcome.** Yes. It holds with quantifier axioms and with eps axioms, down from the end formula to the lowest uses of the quantifier rules (and of induction), just where page 91 stops. Two additions are needed that no page states: the replacements must be read up to the letters of bound variables, and what is put in must be "special" (closed), not only numerals.

## Statement

Axioms: any formulas, among them (a)Aa -> Ab, Ab -> (Ea)Aa and the eps axioms of pages 98-99. Steps: repetition, substitution, renaming of bound variables (page 76), detachment; *obstacles*: A -> Ba / A -> (a)Ba and Ba -> A / (Ea)Ba -> A (a not free in A; page 91 r15-r17), and K0, Ka -> Ka' / Kt. The proof is a tree. The *end piece* is what one reaches from the end formula without crossing an obstacle.

**Theorem.** Let s replace every individual variable by a closed term and every formula variable by a formula without free variables (besides its argument places). Then the end piece can be changed so that
1. its end formula E becomes Es; E itself if E has no free variables;
2. all its formulas are free of free variables;
3. only detachments remain, and every top formula is an axiom with one closed substitution, or the conclusion of an obstacle;
4. quantifier axioms take the form (a)Ka -> Kb, Kb -> (Ea)Ka with K and b closed (page 91 r22-r24);
5. each obstacle remains a use of its rule; in its premise only its own variable a is free.

## Proof (by hand)

Formulas differing only in bound letters count as the same: a bound variable is a pointer to its quantifier or eps. Substitution is then always possible.

**Lemma.** (Hr)t = H(rt), where rt puts r(v)t for v, and t(v) where r does nothing.
*First, for holes:* phi[c:=u]t = (phi t)[c:=ut], by induction on phi. The only case that is not immediate is phi = A(w), with t(A) = chi[d]: the left side is chi[d:=(w[c:=u])t] = chi[d:=(wt)[c:=ut]] by hypothesis, and this is (chi[d:=wt])[c:=ut], because c is not in chi. A quantifier or eps is passed over unchanged, because no inserted piece contains a pointer to it except through its arguments.
*Then induction on H.* Variable: definition. H = B(w), r(B) = phi: (Hr)t = (phi[c:=wr])t = (phi t)[c:=(wr)t] = (phi t)[c:=w(rt)] = H(rt). Connectives, quantifiers, eps: part by part.

**Theorem**, by induction on the tree, for all closed s at once.
* *Axiom F:* take Fs.
* *Repetition, renaming:* the upper formula is the same; use s above.
* *Substitution r from F to Fr* (page 88 r04): above, use rs. It is closed since s is, and F(rs) = (Fr)s.
* *Detachment* (r05-r08): (S->T)s = Ss->Ts. Use the same s in both premises. This contains r08: a variable of S that is not in T also has its value in s.
* *Quantifier rule:* stop. (A->(a)Ba)s = As->(a)(Bs*)a, where s* is s with a left alone. The premise under s* is As->(Bs*)a. Since s is closed, a is not free in As; the rule applies. The dual rule is the same.
* *Induction:* K0 is treated further with s; for Ka->Ka' stop, as before; t becomes a closed term.

Point 4: put Aa := K, b := closed term into the axiom. For page 91's next step: with numerals z for a the theorem applies again to the proof above the obstacle, with end formula As->(Bs*)z. End of proof.

The proof never looks at the shape of the axioms.

## What the larger system changes

* **Bound letters.** Taken letter by letter, "the same replacements" (r06-r08) can fail. From (a)(Fa->Fa) one gets Fb->Fb, and then puts (Ea)(a=.) for F. The same replacement in the premise (a)(Fa->Fa) catches a. Remedy: rename (page 76 allows it), for example lettering each bound variable by the depth of quantifiers in its scope. The page 91 expansion is not affected.
* **Obstacles are necessary.** A numeral put for a in A->Ba destroys the rule (countermodels, K08).
* **Closed values are necessary.** An open formula carried above a rule can break the condition on a (K09). So the variables must go first.
* **Page 88 r08.** Numerals alone leave formula variables. The change already proposed there ("spezielle ersetzung") is what the proof needs. The ink agrees (strokes in `changes.tsv`).
* **Page 99** (seen only as text in `whole.md`). If the quantifiers are written with eps (page 114), there are no quantifier rules, and the theorem covers the whole tree, provided induction is not used as a rule. But one eps with a free parameter can become several (K12). "Only one eps" must be counted after the removal.

## Program

`checks/run_all.py`, 12 checks: the lemma letter by letter on a finite grid (K01) and nameless on samples (K02); the whole procedure on 2400 random proofs, carried through all obstacles to the axioms with two numerals each (K04, K05). These are samples; the theorem rests on the proof above.

## Open

The gap of pages 91-92 (terms arising above an obstacle, n18 L11) is not touched: its example passes this step without trouble (K10). No result line R is cited in the item, so none changes; n18 L49 and the open remark in X48 are settled.
