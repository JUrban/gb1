# Page 42: II 3) cannot be replaced by a rule

Notation: value of a formula under the valuation of p. 41; "rule &" = from A->B and A->C infer A->B&C.

- **S1** (r01) *Definition, completing p. 41.* Negation for the five values: -w=f, -f=w, -a=b, -b=c, -c=a. It serves the remark at the foot of p. 41: independence persists if one adds A->w, f->A, w->Av-A, A&-A->f. Check: xv-x = w and x&-x = f for all five values, because -x differs from x and the join/meet of two different middle values is w/f. **holds**
- **S2** (r02, r03; one line: "Bei Hinzunahme der Formeln V wird aber II 3) ableitbar") *Claim, no proof in the text.* **holds**. Reconstruction, from I, II 1), II 2), rule & and V. Put C := -(A->-B).
  1. A->(-A->-B): from A->(B->A) and contraposition, chain; exchange: -A->(A->-B).
  2. Contraposition and --A->A: C->A.
  3. -B->(A->-B) is I 1); contraposition and --B->B: C->B.
  4. Rule & on 2, 3: C->A&B.
  5. A->((A->-B)->-B) (from I); contraposition of the inner formula and B->--B: A->(B->C).
  6. 5 and 4: A->(B->A&B). With I this gives II 3) (stated on p. 41).
  Consistency check: by enumeration no negation table on the five (or four) values makes V valid, as it must be. The table of S1 does not satisfy V.
- **S3** (r04, r05, r06, r08, r09) *Claim:* adding the distributive formulas does not suffice to derive II 3). It "shows itself" if the value c is dropped. **holds with "zeigt"**; **conflict** with the transcribed "scheitert" (r06.2): that word makes the sentence say the opposite of the calculation that follows.
  Why it works (reconstruction): on w, f, a, b the operations & and v are those of the four-element Boolean lattice, hence distributive; both sides of a distributive law have the same value and x->x = w. With c the laws fail: a&(bvc) = a&w = a, (a&b)v(a&c) = f, and a->f = f. I checked by enumeration that I, II 1), II 2), III 1)-3) always have the value w, that the Schlußschema and both rules of p. 40 preserve w, for five and for four values.
- **S4** (r10) II 3): (A->B)->((A->C)->(A->B&C)). Same as p. 22. **holds**
- **S5** (r11-r14) Put A=w, B=a, C=b: (w->a)->((w->b)->(w->a&b)) = a->(b->a&b) [since w->x = x] = a->(b->f) [a&b = f] = a->f [b->f = f] = f. So II 3) is not derivable from I, II 1), 2), III, the rules and the distributive laws. **holds**
- **S6** (r15-r18) Contrast: III 3), (B->A)->((C->A)->(BvC->A)), under the dual substitution A=f, B=a, C=b: (a->f)->((b->f)->(avb->f)) = f->(f->(w->f)) = f->(f->f) = f->w = w. **holds**. In fact III 3) has the value w for all arguments, as it must, being derivable from rule v (p. 40).
- **S7** (r19) "So in this respect there is no duality": & and v behave differently towards replacement of axiom by rule. **holds**. Reason (reconstruction): III 3) can be brought to the form BvC->{...} with the disjunction as sole antecedent, so the rule applies; in II 3) the premises A->B, A->C are themselves antecedents, and the rule has no place for them.
- **S8** (r20-r24) *Remark on Lewis.* Two negations: -p ordinary negation, ~p impossibility. strict implication: ~(p & -q); material implication: -(p & -q). **conflict** with the transcription of r22, ~(p & ~q): "it is impossible that p and q-is-impossible" is not Lewis's strict implication; the ink has -q.
- **S9** (r25) struck out: "but with this too we do not obtain the usual meaning of the hypothetical sentence".

**Limit of the result (my remark).** Group IV must be absent. With I, II 1), 2), rule & and IV one derives II 3): take C := (A ~ (A->B)); IV gives C->(A->(A->B)), hence C->(A->B), and C->((A->B)->A), hence C->A and C->B, so C->A&B; and A->(B->C) by IV 3). Accordingly the valuation has no value for a~b that satisfies IV (a,b different). The text does not mention IV here.
