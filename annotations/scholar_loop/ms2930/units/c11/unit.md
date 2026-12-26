# Commentary on pages 42, 43, 44 and 46

Three pieces: the end of the independence proof for II 3) (42), a supplement on Hertz's proof forms (43-44), and the beginning of the reading of the calculus as a logic of predicates (44-46). "Text" = he says it; "reconstruction" = mine. The tables, rules and moods were also checked by enumeration.

## A. Can the axiom for "and" be replaced by a rule? (pp. 40-42)

**Question (p. 40).** Replace II 3) (A->B)->((A->C)->(A->B&C)) and III 3) (B->A)->((C->A)->(BvC->A)) by the rules
R&: A->B, A->C / A->B&C and Rv: B->A, C->A / BvC->A. For "or" this succeeds (p. 40). For "and" it fails.

**Valuation (text, p. 41).** Values w, f, a, b, c; w designated. x->x = f->x = w, otherwise x->y = y. & and v are meet and join of the lattice with bottom f, top w and three incomparable elements a, b, c.
I, II 1), 2), III always have the value w; Schlußschema, R& and Rv preserve it (enumeration). So whatever is derivable from them has the value w.

**Theorem 1 (text, pp. 41-42).** II 3) is not derivable from I, II 1), 2), III with R& and Rv.
1. A=w, B=a, C=b in II 3): (w->a)->((w->b)->(w->a&b)) (p. 42 r12)
2. = a->(b->a&b), as w->x = x (r13)
3. = a->(b->f) = a->f = f (r14).

**Addition (text, p. 41 end, p. 42 r01).** This stays true if constants w, f and a negation are added with A->w, f->A, w->Av-A, A&-A->f ("as in Schröder"). Table: -w=f, -f=w, -a=b, -b=c, -c=a; xv-x = w and x&-x = f hold.

**Theorem 2 (text, r04-r09).** Not even the distributive laws help. Omit c. The four remaining values form a Boolean lattice, so both sides of a distributive law have equal values and the implications between them the value w; the computation 1-3 uses only w, f, a, b and still gives f.
With c the distributive laws fail (a against b, c), which gives the claim of p. 41 that they too are lost when II 3) is weakened to R&.

**Theorem 3 (text claims, r02; proof reconstructed).** With the negation axioms V, II 3) does become derivable. Let C := -(A->-B).
1. C->A, by contraposition from -A->(A->-B) and --A->A.
2. C->B, by contraposition from -B->(A->-B) and --B->B.
3. C->A&B, by R&.
4. A->(B->C), by contraposition from A->((A->-B)->-B) and B->--B.
5. A->(B->A&B), from 4, 3; then II 3) by I.

*Observation (mine, not in the text).* The axioms IV for ~ have the same effect: with C := (A ~ (A->B)) one gets C->A, C->B and A->(B->C) from IV and I. So Theorems 1 and 2 require that IV be absent, or be replaced by rules as well. The visible text does not say this.

**The contrast (text, r15-r19).** III 3) under the dual assignment A=f, B=a, C=b gives (a->f)->((b->f)->(avb->f)) = f->(f->(w->f)) = f->(f->f) = f->w = w. "So in this respect there is no duality."
Reason (reconstruction): in BvC->{...} the disjunction is the whole antecedent, so Rv applies; in A->(B->A&B) two antecedents would have to be carried through R&, which allows one. Page 41 names the rule with a second antecedent that does suffice.

**Lewis (text, r20-r24).** -p ordinary negation, ~p impossibility; strict implication ~(p & -q), material implication -(p & -q). The transcription prints ~(p & ~q); ink and sense both have -q. A sentence that this, too, misses the usual meaning of the hypothetical statement is struck out (r25).

## B. Aristotelian and Goclenian proofs in Hertz's calculus (pp. 43-44)

**Setting (pp. 31-37).** Sentences X->z, X a finite complex. Syllogism: X1->y1, ..., Xn->yn (minors), y1...yn U -> z (major) / X1...Xn U -> z.
**Definition (as used, p. 43).** Aristotelian: majors are axioms, minors trivial or derived. Goclenian: minors are axioms, only the major is derived.
**Reminder.** The Aristotelian proof of X->z was so arranged that every minor has the left side X.
**Theorem 4 (text).** In a Goclenian proof every major has the right element of the sentence proved. Proof: major and conclusion of a syllogism share the right element, and only majors are derived; go up the proof.
**Theorem 5 (text states it; reason reconstructed).** The Goclenian proof can be given the form: minors axioms, majors either trivial or already derived, if accessory elements are allowed. An initial major Y->z that is an axiom is replaced by the trivial z W -> z with Y->z as minor.

**Example (text).** Axioms: abc->u, cd->v, df->w, kuvw->r, gh->f, gi->k, guvr->s. To derive: abcdghi->s.
1. uvwrfks -> s, trivial; the left side is all right elements of the axioms together (p. 43 r20, r21)
2. with guvr->s: guvwrfk -> s (p. 44 r02-r05)
3. with kuvw->r: guvwfk -> s (r06-r08)
4. with abc->u, cd->v, df->w, gi->k: abcdfgi -> s (r09-r14)
5. with gh->f: abcdghi -> s (r15-r17).
All steps are correct. Reconstruction of why the method ends: eliminate an element only after every axiom that brings it in; possible here as the dependence s, r, {u, v, w, k}, f has no cycle. He does not state this condition. The struck-out first line of p. 44 is a start with r, the wrong order.
In modern terms: cut with atomic formulas; the Goclenian form is linear, input-style resolution backwards from the goal. (Comparison mine.)

## C. The calculus as a predicate calculus (pp. 44, 46)

**Reading (text, p. 44).** A, B are predicates of one unnamed subject; A->B: "from being A follows being B". Rules listed: A->B, B->C / A->C; A->B / -B->-A; A->B / A&C->B&C. All correct for inclusion of classes.
**Existence (text, p. 46).** +(A): "some things are A". +(A) is the negation of -A, +(-A) that of A. This presupposes that an expression standing alone is asserted of all things; p. 45, where this was presumably said, is not in my folder, but p. 47 uses AvM in the same way.
**Rule (text).** A->B, +(A) / +(B): all men are mortal, there are men / there are mortals. It is the only rule for + introduced here.
**Forms (text).** a: A->B; e: A->-B; i: +(A&B); o: +(A&-B).
**Moods and figures (text).** Nineteen names in four figures, four of them (darapti, felapton, bamalip, fesapo) repeated in brackets.
Reconstruction: these four infer a particular from two universal sentences and hold only for non-empty terms; of the 4*64 = 256 combinations (p. 47) exactly the other 15 are valid. This agrees with p. 47 (15 and 19) and p. 50, where he adds the step from A->B to +(A&B).
How it is used later: pp. 47-50 reduce the fifteen to two basic figures by contraposition, exchange and replacement by the negation. For example darii: from M->P by monotony S&M->S&P, with +(S&M) by the new rule +(S&P): exactly the third rule of p. 44 together with the rule of p. 46.
Page 51 names the defect of this calculus: the subject is not expressed.

## Sources
System I-V, valuations: Bernays's own work, as later in Hilbert and Bernays I. Section B: Hertz. Section C: near Hilbert and Ackermann 1928, ch. II, with a different sign for existence. Lewis: *Survey* 1918. (From general knowledge.)

## Slips of the writer
p. 42 r04 "genügen" for "genügt"; p. 46 r20 "feriso" for "ferison". No mathematical slip on these pages.

## Doubts about the transcription
p. 42: r06.2 zeigt (on record), r22.3 -q instead of ~q, r11 "A = w" and the ditto mark in r23 not transcribed. p. 43: r11 "entweder" missing, r02.6 eingerichtet and r20.7 "Axiome zusammen" (on record, supported by further cuttings), two points. p. 44: r29.9 folgt. p. 46: r02.3 opening quotation mark.

## Open
- The struck word p. 46 r15.
- "beachte" (p. 42 r15) rests on form and sense; no cutting of the word exists.
- "bejahend", "verneinend" (p. 46 r11): no cuttings, but position over a|e, i|o leaves little choice.
- Page 45 would settle the exact reading of a predicate standing alone.
- Whether he meant IV to be included in Theorem 1: nothing on pp. 40-42 as they stand decides it.
