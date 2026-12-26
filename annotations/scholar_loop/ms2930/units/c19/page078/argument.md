# Page 78: important formulas, continued

**S1** (r02). Claim: (x)(y)A(x,y) → (x)A(x,x). *holds.*
**S2** (r03). (x)(y)A(x,y) → A(a,b). *holds*: (x)(y)A(x,y) → (y)A(a,y), (y)A(a,y) → A(a,b), chain (p. 62).
**S3** (r04). (x)(y)A(x,y) → A(a,a), by substitution of a for b. *holds.*
**S4** (r05). Hence → (x)A(x,x), scheme for (x); a stands in both argument places and nowhere else. *holds*, S1 proved.

**S5** (r06-r07). Claims: (x)(A(x) → B(x)) → ((x)A(x) → (x)B(x)) and, written under the arrow, (x)(A(x) → B(x)) → ((Ex)A(x) → (Ex)B(x)). *holds.*
**S6** (r08). (x)(A(x) → B(x)) → (A(a) → B(a)): starting formula with A(r) → B(r) put for A(r). *holds.*
**S7** (r09, struck). A(a) → (x)A(x… : a false start, broken off; not derivable (p. 71).
**S8** (r10). A(a) → ((x)(A(x) → B(x)) → B(a)): S6 with antecedents exchanged. *holds.*
**S9** (r11). (x)A(x) → A(a). *holds.*
**S10** (r12 line, r13). (x)A(x) → ((x)(A(x) → B(x)) → B(a)): chain inference from S9 and S8. *holds.*
**S11** (r14). (x)A(x) → ((x)(A(x) → B(x)) → (x)B(x)): scheme for (x) behind two antecedents, neither containing a. *holds*; p. 67 says that several antecedents may stand (by importation and exportation).
**S12** (r15). Exchange of the antecedents gives r06. *holds.*
**S13** (r15 after the dash). "Correspondingly for the existential sign." *holds.* R: from S8 with B(a) → (Ex)B(x): A(a) → ((x)(A(x) → B(x)) → (Ex)B(x)); a now only in A(a); scheme for (Ex): (Ex)A(x) → ((x)(A(x) → B(x)) → (Ex)B(x)); exchange gives r07. Here one starts from S8 and does not need S9.

**S14** (r16-r18). Formulas for the figures of inference: (x)(A(x) → B(x)) & (x)(B(x) → C(x)) → (x)(A(x) → C(x)) (barbara). *holds.* No proof on the page. R: S6 twice, chain inside: premises → (A(a) → C(a)); scheme for (x). The inference itself is on p. 61.
**S15** (r19-r20). (x)(A(x) → B(x)) & (Ex)(A(x) & C(x)) → (Ex)(B(x) & C(x)) (darii type: disamis/datisi order). *holds.* R: from S6, (x)(A → B) → (A(a) & C(a) → B(a) & C(a)); with B(a) & C(a) → (Ex)(B(x) & C(x)) and exchange: A(a) & C(a) → ((x)(A → B) → (Ex)(B & C)); scheme for (Ex), exchange, importation.

**S16** (r21). (x)(A(x) → B) ~ ((Ex)A(x) → B). *holds.*
**S17** (r22). (Ex)(A(x) → B) ~ ((x)A(x) → B). *holds* (non-empty domain).
**S18** (r23-r24, arrow from both formulas). "Comparison, both times, by setting up the normal form on both sides of the equivalence." *holds.* R: r21: left (x)(¬A(x) ∨ B); right ¬(Ex)A(x) ∨ B, (x)¬A(x) ∨ B, (x)(¬A(x) ∨ B). r22: left (Ex)(¬A(x) ∨ B); right ¬(x)A(x) ∨ B, (Ex)¬A(x) ∨ B, (Ex)(¬A(x) ∨ B). The two sides give literally the same formula; transformability is transitive (p. 71). The signs change because the quantifier stands in the antecedent, so under a negation.
With the old reading "beides" the sentence had no construction (*conflict*, removed by "beidemal").
