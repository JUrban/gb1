# Commentary, pages 38 to 41

Two pieces. (A) pp. 38-40, row 14: independent axiom systems for infinite systems of sentences in the sense of Hertz. (B) pp. 40, row 15 to 41: replacing the third axioms for & and v by rules. "Text" marks what the page says, "Rec." what is reconstructed here.

## A. Infinite systems of sentences

Presupposed from pp. 31-37: sentences K->b with a finite complex K; syllogism (cut); trivial sentences (b in K); the immediate inference (adding premises); a closed system; an axiom system is independent if none of its sentences follows from the others. A sentence that arises from another sentence of the system by adding a premise is called, in the transcription, "evident"; the ink of p. 38 supports "abundant" (already on record).

**Example 1** (38 r01-r07). a_0->a_k and a_{k+1}->a_k, k=1,2,3,...
1. Text (38 r06-r10): its closure is a_0->a_k, a_{k+n}->a_k, the trivial sentences, and what comes from these by adding premises. The transcription's "die aus" must be one word, "und".
2. Text (38 r11-r14): each a_0->a_k follows from a_0->a_{k+l} and a_{k+l}->a_k. Striking out all dependent sentences leaves a_{k+1}->a_k (index 1; the transcription has l).
3. Text (38 r15-r16): the rest is incomplete, a_0->a_1 is lost. Rec.: the set {0} respects the rest and violates a_0->a_1.
4. Text (38 r16-r22): with abundant sentences admitted, an independent system is a_0...a_{k-1}->a_k together with a_{k+1}->a_k (k>=1).
5. Rec., completeness: a_0->a_1; then by induction a_0->a_k by cutting a_0->a_1,...,a_0->a_{k-1} into the k-th axiom.

**Independence proof** (p. 39). Text: read a_k as "k belongs to the set a" and K->a_k as an implication about that set (r01-r04). For k=5 take the set {0,1,2,3,4} (r07-r08). The axioms for k=1,...,4 hold because their conclusion holds (r08-r10); those for k>=6 because 5 is a premise and does not belong to the set (r10-r11); a_{k+1}->a_k holds (r11-r12); a_0...a_4->a_5 does not (r12).
Rec.: used without mention is that syllogism and immediate inference preserve truth in a set. This is soundness for a semantics by subsets, i.e. Horn clauses and their models. The second family is not treated in the text: the set {k+1} violates a_{k+1}->a_k and satisfies all other axioms.

**Example 2, "von London"** (39 r13-r20). a_x for dyadic fractions x in [0,1], a_x->a_y for x<y. Text: here nothing remains after striking out. Rec.: the order is dense; every sentence is a chain of two others.
Text (40 r01-r08): an independent system. Rec. in general form: a_0->a_1, and for each dyadic interval with ends l<r and midpoint m the sentences a_l a_r->a_m, a_m->a_r. The text lists denominators 1, 2, 4, 8 and draws the arrows (r11). It gives no proof.
Rec., completeness: a_l->a_r passes from an interval to its halves. Rec., independence: the sets {0}; {m}; and {l} with all x>=r violate respectively a_0->a_1; a_m->a_r; a_l a_r->a_m, and satisfy all the other axioms.
Rec., why abundant sentences are needed: in neither example is there an independent system consisting of linear sentences a_x->a_y only (38 S5, 39 S10).

**The question** (40 r09-r14): whether an independent system can always be had in this way. The wording is uncertain. The ink seems to say "durch Verzicht auf die Abundanz"; the examples show that it is the demand of inabundance that is given up, so either the prefix was forgotten or the noun is misread. No answer is given. From memory: this is the question of Gentzen's first paper (Math. Ann. 107, 1932), which shows that not every infinite system has an independent axiom system, but that every countable linear one has. Both examples here are countable and linear, so they are instances of the positive half. The link to the lecture is my inference.

## B. Schemata for II 3) and III 3)

Schemata (40 r18-r20): 𝔄->𝔅, 𝔄->ℭ / 𝔄->𝔅&ℭ and 𝔅->𝔄, ℭ->𝔄 / 𝔅vℭ->𝔄.

**The disjunction schema suffices** (40 r21 to 41 r02). Text: it is enough to prove BvC->{(B->A)->((C->A)->A)}, and this succeeds with the schema and I. Rec.:
1. B->((B->A)->A), by exchange from the identity formula.
2. A->((C->A)->A), I 1).
3. B->((B->A)->((C->A)->A)), from 1, 2 by I 4).
4. C->((C->A)->A), as 1.
5. C->((B->A)->((C->A)->A)), from 4 by a new premise and exchange.
6. BvC->((B->A)->((C->A)->A)), schema applied to 3, 5.
7. III 3) by exchanging premises. The point: the side premises B->A, C->A can be put into 𝔄, which stands on the right.

**A stronger conjunction schema suffices** (41 r03-r08). Text: with a second premise 𝔄' in front one gets A->(B->A&B) from A->(B->A) and A->(B->B), and from it and I the formula II 3). Rec. of the last step: 41 S4.

**The simple conjunction schema does not suffice** (41 r09-r22). Text: with it neither (p&(qvr))->(p&q)v(p&r) nor (pvq)&(pvr)->pv(q&r) can be derived; proof by a valuation with w,f,a,b,c, w distinguished:
x->x = f->x = w; x->y = y otherwise; w&x = xvf = x&x = xvx = x; f&x = f; wvx = w; & and v commutative; x&y = f and xvy = w for different x,y among a,b,c.
Rec. (computed over all triples): the formulas I, II 1), II 2), III 1)-3) always have the value w; schlußschema and both simple schemata preserve w. For p,q,r = a,b,c the first distributive formula has the value f, the second a. II 3) has the value f for A,B,C = w,a,b. So the claim is proved, and I and III are not to blame: III 3) holds in the table. In modern terms the table is the non-distributive lattice M3 with an implication for which x->y is distinguished exactly when x<=y. It is no residuated implication: a->(b->a&b) fails. The simple schemata say only that & and v are meet and join; distributivity needs the side premise 𝔄'. The asymmetry between & and v comes from the implication, whose premises stand on the left; p. 42 says so ("in dieser Hinsicht keine Dualität").

**Remark** (41 r23-r24, 42 r01): the result stands if signs w, f are added with A->w, f->A, w->AvĀ, A&Ā->f; the negation is the cycle ā=b, b̄=c, c̄=a. Rec.: true. Contraposition fails in this table, which agrees with p. 42: with group V, II 3) becomes derivable.

## Dependences
Uses groups I-III of p. 22 and the notions of pp. 31-37. Used later: p. 42 drops the value c, which makes both distributive formulas valid while II 3) still fails (computed: correct). So adding distributivity does not give II 3).

## Slips of the writer
40 r25: one closing bracket too many. 40 r12-r13: perhaps "Abundanz" for "Inabundanz". 39 r11: verb without visible ending.

## Doubts that change the sense
38 r08 und; 38 r14 index 1; 39 r04 no arrow; 39 r09 the general formula for k=1,...,4 (the transcription makes the page contradict itself); 39 r01, r04, r11 "eine Menge", "zur Menge".

## Open
39 r08.7, one outline between "die ersten Axiome" and the formula: not "wahr"; "oder" is nearest. 40 r12-r13, the two nouns; labelled outlines of Verzicht, Zulassung, Inabundanz would settle it. "Von London": whose example it is, the page does not say.
