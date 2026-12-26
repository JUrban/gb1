# Pages 119-122: what the second stage can express

## Place
Pages 114-118 introduce bound formula variables. These pages show what is gained: metatheoretical statements (deduction-equality, validity, satisfiability) become formulas, and so do cardinality properties of the domain. Status marks: [text] stated by him, [rec] my reconstruction.

## 1. Deduction-equality as provable equivalence (p. 119)
**1.1** (X)X ~ (X)(Y)(X & Y) [claim p. 118 r. 18-19].
1. (X)X → A; substitution: (X)X → A & B; bind: (X)X → (X)(Y)(X & Y) [text, left column r03, r05, r06].
2. (X)(Y)(X & Y) → A & B; A & B → A; so (X)(Y)(X & Y) → A; bind: → (X)X [text, r07-r10].

**1.2** A(a) and (x)A(x): both become (X)(x)X(x); trivial [text, r01-r04].

**1.3** (X)(x)X(x) ~ (X)(Ex)X(x), i.e. (x)A(x) and (Ex)A(x) are deduction-equal [text, r05-r07].
1. (X)(Ex)X(x) → (Ex)A(x) [r10]
2. substitute A(c) & ¬A(c): (X)(Ex)X(x) → (Ex)(A(x) & ¬A(x)) [r11]
3. (x)(¬A(x) v A(x)) v (X)(x)X(x), from a provable first disjunct [r13]
4. (Ex)(A(x) & ¬A(x)) → (X)(x)X(x) [r14, from 3]
5. (X)(Ex)X(x) → (X)(x)X(x) by chain inference [r15]
6. converse from (x)A(x) → (Ex)A(x) [rec]

The transcription has v instead of & in 2 and 4. The ink has & both times. With v, line 4 would have a provable antecedent and yield (X)(x)X(x), a contradiction.

**1.4** ¬(X)(Y)𝔄 ~ (EX)(EY)¬𝔄 and ¬(EX)(EY)𝔄 ~ (X)(Y)¬𝔄 for every 𝔄 with only A, B as formula variables and no free individual variables [text, r16-r20]: the relation between satisfiability and validity of p. 89, now provable; but, he adds, only case by case with a sign 𝔄, not as one general formula [r21-r22, in the reading "allerdings nicht als allgemeine Formel, sondern mit 𝔄, also von Fall zu Fall"].

## 2. Two questions (p. 120)
**2.1** The decision problem generalises to formulas with mixed second-stage prefixes, e.g. (X)(EY)(x)((¬X(x) v ¬Y(x)) & (X(x) v Y(x))), provable with Y := ¬X.
**2.2** Completeness restated: is a first-stage formula (with free formula variables) that is provable in the second stage already provable in the first? A question. Gödel's theorem answers it positively, since second-stage provability implies validity [my remark]. The bracketed "[keine]" of the transcription is a cancelled word.

## 3. Infinity (p. 120, 121)
- **D1**: (EY)[(x)¬Y(x,x) & (x)(y)(z)(Y(x,y) & Y(y,z) → Y(x,z)) & (x)(Ey)Y(x,y)].
- **D2** (Dedekind, one-to-one mapping onto a proper part): (EY){(Ex)(y)¬Y(y,x) & (x)(y)(u)(v)[Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y)] & (x)(Ey)Y(x,y)}.

In D2 the middle clause is one-to-one-ness without identity; p. 124 says so and repeats the formula. The transcription puts the transitivity clause of D1 there; then two things with Y(1,2), Y(2,2) would satisfy the "infinity". That the ink's weaker clause still excludes finite domains [rec]: x ≈ y :⇔ x and y have the same predecessors. By the clause the predecessors of one thing are all equivalent; so the classes of things that have predecessors are mapped onto all classes; one class (of the things without predecessors) is left out on one side: impossible for a finite number of classes.

"Question of the equivalence of the definitions" (121 r02) is only posed. D2 ⇒ D1: order the chain of a thing without predecessor by "<" and put everything else before it [rec; cf. the footnote p. 124]. D1 ⇒ D2 needs dependent choice, which he does not mention here. A cancelled formula (121 r05-r06), every irreflexive relation is contained in a transitive irreflexive one, looks like an attempt at a lemma; it is false for a two-cycle.

## 4. Function and sum (p. 121)
𝔉(Y): (x)(Ey)Y(x,y) & (x)(y)(z)(Y(x,y) & Y(x,z) → y = z). Existence of the sum:
(x)(EY)[𝔉(Y) & (z)(Y(0,z) → z = x) & (y)(z)(u)(v)(Y(y,u) & Y(z,v) & Sq(y,z) → Sq(u,v))].
Stated without proof. [rec] Induction on x: identity for 0; from Y to Y'(y,u) := (Ev)(Y(y,v) & Sq(v,u)). This is the way of introducing addition that avoids a recursion theorem (Landau's *Grundlagen*, announced on p. 107, does it so); compare p. 106-107, where the sum is got from a general recursion in set theory.

## 5. Countability and finiteness (pp. 120-122)
- **C1** (120 r16-r17, corrected 121 r20-r22): (EY){Umk. eind.(Y) & (x)(Ey)Y(x,y) & (Ex){(y)¬Y(y,x) & (Z)[Z(x) & (u)(v)(Z(u) & Y(u,v) → Z(v)) → (w)Z(w)]}}: Peano structure, countably infinite. On p. 120 the (Ex) does not reach the induction; on p. 121 it does. His first wording on p. 121 made Y a mapping *onto* the domain, against "x has no predecessor"; he cancelled it.
- Cancelled definition of finiteness (121 r17-r19): valid in every domain (put Y := X), so useless.
- **C2** (122 r02-r06): there is a linear order in which every cut is a jump. [rec] Such orders are the finite ones, ω, ω*, ω* + ω. So C2 = at most countable; with (x)(Ey)Y(x,y) countably infinite; with a last and a first element finite [text, r07-r10, without proof].
- Cancelled variant (122 r11-r15): a permutation with a single orbit; also "at most countable" [rec].

## Used later
Trans, Eind, Umkeind with bound subscripts, p. 123; Ord and cut 𝔖(B,C;A), p. 124; D1, D2 again, p. 124; chain and at most countable, p. 125.

## Slips of the writer
122 r06: the bracket of (EY)[ is not closed. 121 r21/r22: & at the end of one row and the beginning of the next. 120 r16: scope of (Ex).

## Confidence and open places
All formulas in use are read with certainty of 90 and more, except brackets at the right edge of p. 121. Proposed doubts change the sense at 119 r11, r14, r21-22; 120 r02, r03, r05, r14, r18. Open: the shorthand word of the false start 119 r12; the first three outlines of the cancelled line 121 r03; the cancelled word 119 r17; whether a formula for the equivalence of two sets (120 r18, ending in a colon) was ever written: none follows on p. 121. A better photograph of the right margin of p. 121 would settle the brackets.
