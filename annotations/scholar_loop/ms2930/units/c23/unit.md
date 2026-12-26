# Commentary on pages 94 to 97

F, G stand for his Gothic A, B; A, B for his roman formula variables; ¬ for his bar. Page and row are given as 95 r12. "R" marks my reconstruction; all else is in the text.

## What the pages do

They contain four results on the decision problem of the first-order calculus without identity.
1. A prenex formula with prefix all-exists and n all-signs is valid iff it is identical in a domain of n things, and then it is derivable (94).
2. Skolem's theorem: every formula is deduktionsgleich with one of prefix exists-all (95, 96).
3. Dual: every formula is satisfiable iff a certain formula of prefix all-exists is (96, 97). This is the starting point for Löwenheim's theorem (98).
4. The one-place calculus is decidable, by decomposition and result 1 (97).

Definitions are not given here. "Überführbar" (71), "deduktionsgleich" (72), k-place identical (82, 83), "allgemeingültig" and "erfüllbar" (89) are used.

## 1. Prefix all-exists (page 94)

Claim, shown for (x)(y)(Eu)(Ev)(Ew)F(x,y,u,v,w), F without quantifiers: valid iff two-place identical.

Necessary.
1. If a formula is identical in a domain of more than k things, it is so for k things (94 r06-r08). R: map each surplus thing to k and pull the given functions back; truth values of all formulas are preserved.
2. He alludes to the same idea in 94 r03-r05: instead of a two-element domain one can take functions "whose values do not change when the things … are put for one another". Three signs are unread there. R: functions that do not distinguish the things other than one.
3. For satisfiability the implication runs from smaller to larger domains (94 r09).

Sufficient.
4. Two-place identical implies that the disjunction of the eight F(1,2,i,j,l) is an identical formula (r10-r12, all eight written out).
5. R: put a for 1 and b for 2; it remains identical, hence derivable.
6. F(a,b,a,b,a) -> (Eu)(Ev)(Ew)F(a,b,u,v,w), and seven more like it (r13, r14).
7. Schema of disjunction and inference: (Eu)(Ev)(Ew)F(a,b,u,v,w) (r14, r15).
8. Bind a and b (r16). Hence the condition is necessary and sufficient (r17, r18).

The proof gives derivability, not only validity. For this class it settles the completeness question that p. 90 leaves open and p. 103 asks again.

Example (r19-r24): (x)(y)A(x,y) -> (x)A(x,x) becomes (z)(Ex)(Ey)(¬A(x,y) v A(z,z)); one all-sign; ¬A(1,1) v A(1,1) is identical; so the formula is valid.

## 2. Skolem's theorem (pages 95, 96)

Lemma. If A does not occur in F, then (x)(F(x) -> A(x)) -> (x)A(x) is deduktionsgleich with (x)F(x) (95 r06-r10).
1. (x)(F(x) -> A(x)) -> ((x)F(x) -> (x)A(x)) is derivable (r12-r14; formula of 78).
2. Exchange antecedents; from (x)F(x) the formula of the lemma follows (r14, r15).
3. Conversely substitute F(c) for A(c) in the formula of the lemma (r15-r18).
4. The antecedent is then (x)(F(x) -> F(x)), derivable; (x)F(x) follows (r18).

The proviso stands in the right half of 95 r06, which the transcription leaves out: "A(c) kommt nicht in F vor! dann ist". It is indispensable. R: with F = ¬A the formula of the lemma is provable, but (x)¬A(x) is not.

General case (95 r19-r25): (Ex)(u)(v)F(x,u,v) is deduktionsgleich with
(x)(u)(v)(F(x,u,v) -> A(x,u,v)) -> (Ex)(u)(v)A(x,u,v), A with its three arguments not in F. Same proof.

Moving one block (96 r01-r10), with F(x,u,v) = (Ey)(Ez)(w)G(x,u,v,y,z,w):
5. (Ex)(u)(v)(Ey)(Ez)(w)G is deduktionsgleich with (x)(u)(v)((Ey)(Ez)(w)G -> A(x,u,v)) -> (Ex)(u)(v)A(x,u,v) (r03-r06).
6. This is überführbar in (Ex)(Eu)(Ev)(Ey)(Ez)(w)(G & ¬A(x,u,v)) v (Ex)(u1)(v1)A(x,u1,v1) (r08, r09).
7. And in (Ex)(Eu)(Ev)(Ey)(Ez)(w)(u1)(v1)((G & ¬A(x,u,v)) v A(x,u1,v1)) (r10). R: the two (Ex) are united by the rule of 74; the rest is prenexing.

Second example (r12-r17): (Ex)(Ey)(u)(v)(Ez)(w)G; the new variable is four-place, A(x,y,u,v). He corrected a three-place version.

8. Repeat (r18, r20). R: each step removes one block of all-signs standing before an existence sign and adds all-signs only at the end. So the process ends in prefix exists-all.

## 3. The dual form (96 r21, 97 r01-r04)

R: H is satisfiable iff ¬H is not valid; replace ¬H by its Skolem form N; validity is kept, since derivation keeps it; ¬N is of prefix all-exists. The text only states the result and refers to p. 98 for Löwenheim's theorem.

## 4. The one-place calculus (97 r05-r21)

1. Start with the innermost quantifiers; conjunctive normal form behind (x), disjunctive behind (Ex) (r05-r07).
2. Distribute and pull out what lacks the variable (r08, r09), until only (x)(A(x) v ¬B(x) v …) and (Ex)(¬A(x) & …) remain (r10, r11). The formulas for barbara and darii are of this kind (r12, r13).
3. Conjunctive normal form of the whole; each member must be valid (r14-r16).
4. Each member can be written (x)(y)…(u)(Ev)F(x,y,…,u,v) (r17-r20). R: one existence sign is enough, since (Ex) distributes over v.
5. Result 1 decides it: the problem is settled (r21).

Not said on the page: that only one-place formula variables occur. Without this, step 2 fails, since an inner part may contain an outer variable. Page 100 names the restriction and quotes the result together with derivability.

## Dependence

Earlier: rules of 63-67; distribution and negation of quantifiers 72-76; 78; finite domains 82-84; 92, 93. Later: 98 (example darii; dual form for Löwenheim), 100 (derivability in the one-place case), 101 (reduction to the one-place case), 115 ("our earlier lemma"), 118 (deduktionsgleich replaced by a second-order equivalence).

## Source

From general knowledge, not checked against the books: result 1 is the class of Bernays and Schönfinkel (1928). Skolem's theorem is of 1920; the purely syntactic version with a new formula variable is near Hilbert and Ackermann (1928), and it reappears in Hilbert and Bernays I. The one-place case goes back to Löwenheim and Behmann. What stands out here is that both reductions are carried out inside the calculus (deduktionsgleich, überführbar) and not by choice functions.

## Slips of the writer

94 r11, r12: two commas missing. 96 r17: bracket before A instead of behind it. 97 r17: "Disjunktionsglied" where members of the conjunctive form are meant.

## Doubts about the transcription

95 r05 plural "auf die vorne stehenden Seinszeichen"; 95 r06 right half missing; 96 r18 "hinter die"; 96 r21 "auf die Erfüllbarkeit"; 97 r08, r09 "überführbar"; 97 r21 "erledigt" for "gelöst" (same sense).

## Open

* 94 r04, signs between "Dinge" and "füreinander": other places with the large a-like sign or with außer would settle it.
* 95 r03, first struck word.
* 97 r11, first word (Erledigtes, or Erledigung des): a second occurrence is needed.
