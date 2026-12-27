**Item.** For R093-R097: prove, refute, or say that there is nothing to prove.

**Outcome.** R094 and R096 are proved, with each derivation step made by a program's rules. R093, R095 and R097 are definitions, axioms and a stipulation. Nothing is refuted and no reading is at stake. I compared the photographs for p. 46 r14 and r21, p. 51 r21 (the induction insertion, present in unit n08's folder) and p. 52 r03 and r06 (first words of the formulas; all of r06 after the conjunction) with the text as read; what I saw agrees.

**R093, meaning of the signs (pp. 45-46): nothing to prove.** The signs are explained, not asserted. One side claim on p. 46 r16-r17, that a sign for "there is" is needed, can be proved in this sense: variables are free, or bound by (x) only in front of the whole formula. A quantifier-free formula true in a structure for all values stays true for all values in every part of it (the atoms keep their values there). (Ex)A(x) holds in {0,1} with A true of 1 only and fails in the part {0} (K11). So no such formula says it. This is a hand argument. If (x) may stand under negation, (Ex) is definable, so the claim needs that restriction.

**R094, transitivity (p. 46 r10, r14): proved.** The page gives the formula and no definition of < here. I take numbers from 1, a+1 = a', a+b' = (a+b)', and x<y as (Em)(y = x+m), as in the struck r22 of p. 47.
1. (a+b)+1 = (a+b)' = a+b' = a+(b+1).
2. If (a+b)+c = a+(b+c), then (a+b)+c' = ((a+b)+c)' = (a+(b+c))' = a+(b+c)' = a+(b+c').
3. By induction, associativity holds for all numbers (K08).
4. From y = x+m and z = y+n: z = (x+m)+n = x+(m+n), so x<z (K09).

The steps with (Em) are the definition and are not run by the program. The form with (x)(y)(z) (r14) says the same as the free-variable form (r10) by the meaning of free variables. The table's note "proved on page 7" I could not check: that page is not in my folder.

**R095, number axioms (p. 46 r21; insertion p. 51 r21): nothing to prove.** (x)(Ey)Seq(x,y), (Ex)(y)not-Seq(y,x) and induction are laid down as axioms.

On the note in the table: the first two alone have a model of two things (K13). Add the uniqueness of the successor and injectivity, (x)(y)(z)(Seq(x,z) & Seq(y,z) -> x=y). Then no finite model exists: an injective map of a finite set into itself is onto, so no element could be without predecessor. The general statement is this pigeonhole argument by hand; K12 runs all maps on 1-7 things. These added clauses are a reader's solution of the exercise, not the page's.

**R096, same extension, one-ness, two-ness (p. 52 r03-r07): proved.**
- Same extension: (x){(Px->Qx) & (Qx->Px)} <-> (x)(Px <-> Qx) (K01). That this means equal extensions is the definition of extension.
- One-ness: the page's (Ex)(P(x) & (y)(P(y) -> x=y)) implies existence with uniqueness, which implies (Ex)(y)(P(y) <-> y=x), which implies the page's formula (K02-K04).
- Two-ness (a reader's solution of the exercise): (Ex)(Ey)(not x=y & Px & Py & (z)(Pz -> x=z or y=z)) is equivalent to (Ex)(Ey)(not x=y & (z)(Pz <-> z=x or z=y)) (K05, K06).
- K07 confirms the meaning "exactly one" and "exactly two" on 1-6 things.

**R097, descriptions (p. 47 r13-r22, struck): nothing to prove.** It stipulates when the term may be used: when exactly one thing has A. The two conditions written are one-ness, treated under R096. The example eps_x Seq(y,x) = y+1 also needs uniqueness of the successor.

**Status.** R094 and R096 should read *stated, proof supplied by a reader*. I propose no change for R093, R095 and R097; the table's status words have none for a definition or axiom.

**Open.** Page 68, which R095 cites, is not in my folder. Nothing above depends on it.
