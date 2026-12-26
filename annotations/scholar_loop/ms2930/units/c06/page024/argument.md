# Page 24: the range of I, and why Peirce's formula is not in it

**S1 (r02–r04).** The range of formulas derivable from I is thus the smallest range closed under our rules which contains all genuine implication formulas. `holds`: by page 23 S7 the range contains them; by S6 the formulas I are among them, so every closed range containing them contains everything derivable from I.

**S2 (r05–r08, r11).** By adding II, III, IV no further formulas built with → alone become derivable beyond those from I. `gap`: asserted without proof here (the next page, 25, is held back). True. *Reconstruction:* let F be a formula in → alone, not derivable from I. Take as elements the sets s of →-formulas that contain all formulas derivable from I and are closed under the Schlußschema, ordered by inclusion. Give each variable p the set {s : p ∈ s}; interpret & and ∨ by intersection and union, X→Y by the set of all s such that every t ⊇ s in X lies in Y, and ∼ by the two implications. All formulas I–IV then receive the full set, and the rules preserve this. For → formulas G one shows: s lies in the value of G iff G ∈ s (for G→H, use t = closure of s∪{G} and the distribution formula from I). The smallest s omits F, so F has not the full value and is not derivable from I–IV.

**S3 (r11–r12).** But with V new ones are added. `holds`: by S4–S6.

**S4 (r13–r15).** With I–V all identical formulas expressible with *our* signs →, &, ∨, ∼, ¯ can be derived. `conflict` in the wording as transcribed ("aus der Zeichen"), solved by *unserer* (doubt r13.5). The claim is completeness; `holds` (I2, I3, I4, V1, V3 etc. give S III, and II–IV give the replacement of &, ∨, ∼); the text does not prove it here.

**S5 (r16–r18).** To these belongs ((A→B)→A)→A; it is not derivable from I. `holds`.

**S6 (r19–r22, r27).** Proof by a valuation with w, f, u; distinguished value w:

| → | w | u | f |
|---|---|---|---|
| **w** | w | u | f |
| **u** | w | w | f |
| **f** | w | w | w |

given by A→w=w, w→A=A, A→A=w, f→A=w, u→f=f. The five rules fix all nine entries without contradiction. The Schlußschema preserves w because w→A=A; substitution trivially. *Checked by me:* I1–I4 always get w. But ((u→f)→u)→u = (f→u)→u = w→u = u. `holds`.

**S7 (r23–r25).** Definition of & and ∨: A&A=A∨A=A; A&w=A∨f=A; A&f=f; A∨w=w. The tables are complete: they are minimum and maximum in the order f<u<w (commutativity understood). `holds`.

**S8 (r25–r26).** Definition of ∼ is only announced: `gap`. It is forced: with these tables IV has the value w only for A∼B = (A→B)&(B→A), i.e. w for equal values, f for f against w or u, u for u against w. *Checked.* Then all formulas derivable from I, II, III, IV get w. `holds`, checked for all twelve axioms.

**S9 (r28).** Likewise A∨(A→B) is not derivable from I–IV: u∨(u→f) = u∨f = u. `holds`.

*Remark (mine):* no negation can be added on this table so that V1, V2 and V3 all get w (all 27 tried); with w̄=ū=f, f̄=w only A̿→A fails. That is the point where V makes new implication formulas derivable.
