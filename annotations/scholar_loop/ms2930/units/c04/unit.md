# Commentary on pages 13-16

References are page.row, e.g. 14.r05. [R] marks my reconstruction; everything else stands in the text. Bars are written ¬. All formulas were checked by truth tables.

## What happens here
1. Two ordinary mathematical proofs are reduced to the propositional formulas that carry them: contraposition (Euler's proof of the infinity of primes) and proof by cases (altitudes of a triangle) (13, 14.r01-r09).
2. Importation and exportation are introduced and used to bring both formulas into purely implicational dress (14.r10-r18).
3. An addition: the conjunctive normal form of a truth function by determination of coefficients (15.r01-r11).
4. The inference is carried out formally: identical formula, substitution, schema (15.r13-r18).
5. The programme of deriving all identical formulas from a few, and the systems of Frege, Łukasiewicz, Whitehead-Russell and Nicod, with one further single axiom (16).

## A. The two inferences (13.r02-14.r09)
**Example 1.** S: there are only finitely many primes. T: the sum of the reciprocals of the whole numbers converges. Given S -> T and ¬T; wanted ¬S (13.r08-r11). The transcription has "Rezidualen" three times; the ink has "Reziproken", and only this makes S -> T the true theorem of Euler. [R: with finitely many primes, the product of the 1/(1-1/p) is finite and equals Σ1/n.]

Verification of (A->B) & ¬B -> ¬A:
 A1. = (¬A v B) & ¬B -> ¬A  (13.r14; A->B is ¬A v B)
 A2. (¬A v B) & ¬B = (¬A & ¬B) v (B & ¬B)  [R]
 A3. B & ¬B is always false and falls out: ¬A & ¬B -> ¬A  (13.r15)
 A4. X & Y -> X is identically true  [R; p. 10]

**Example 2.** S1, S2, S3: the triangle is acute, obtuse, right-angled; T: its altitudes meet in one point. Figure (13.r21-r24): S1->T, S2->T, S3->T, S1vS2vS3 / T. The case premise in 13.r19 has all three cases on the leaf; the transcription has dropped "stumpfwinklig oder".

Verification of ((A->D) & (B->D) & (C->D) & (AvBvC)) -> D:
 B1. (¬A v D) & (¬B v D) & (¬C v D) & (AvBvC) -> D  (14.r04)
 B2. ((¬A & ¬B & ¬C) v D) & (AvBvC) -> D  (14.r05, distributive law)
 B3. (¬(AvBvC) & (AvBvC)) v (D & (AvBvC)) -> D  (14.r06-r07, De Morgan, distributive law)
 B4. D & (AvBvC) -> D  (14.r08, first member always false)
 B5. identically true  (14.r09)

## B. Importation and exportation (14.r10-r18)
Claim: A -> (B -> C) is the same truth function as A & B -> C (14.r11; this half of the row is missing in the transcription). Proof: both are ¬A v ¬B v C (14.r12). Import goes from the left formula to the right one, export back, as his arrows show.
Consequences: (A->B) -> (¬B->¬A) instead of (A->B) & ¬B -> ¬A; and (A->D)&(B->D)&(C->D) -> (AvBvC -> D) instead of the formula of example 2 (14.r13-r16). In both, the main arrow may be replaced by ~ (14.r17). [R: A->B and ¬B->¬A are both ¬A v B; the conjunction and AvBvC->D are both (¬A&¬B&¬C) v D.] That is the "other verification": after exportation the two sides coincide as truth functions [R].
The two principles are named contraposition and disjunctive inference (14.r18).

## C. Coefficients of the normal form (15.r01-r11)
Claim: every truth function φ of A, B, C is (α v A v B v C) & (β v A v ¬B v C) & ... & (ζ v ¬A v ¬B v ¬C), with α = φ(f,f,f), β = φ(f,w,f), ..., ζ = φ(w,w,w).
 C1. Fix values of A, B, C. Exactly one clause has all its three letters false, namely the one with X unbarred for X = f and barred for X = w. [R]
 C2. All other clauses are true, so the conjunction has the value of the coefficient of that one clause. [R] Putting in the values therefore forces α = φ(f,f,f) etc. (15.r04-r06), and with these coefficients both sides agree everywhere. [R]
 C3. Clauses with coefficient w are true and drop out, in the others f drops out: "in the conjunctive normal form only the members with the coefficient f remain" (15.r05-r07).
 C4. One variable at a time: φ(A,B,C) = (ψ1(B,C) v A) & (ψ2(B,C) v ¬A), ψ1 = φ(f,B,C), ψ2 = φ(w,B,C) (15.r08-r10). Repeating it for B and C gives the claim. [R]
 C5. "Correspondingly dual for the disjunctive normal form" (15.r11). [R: (φ(w,B,C) & A) v (φ(f,B,C) & ¬A); the members with coefficient w remain.]
This is Boole's development of a function, in the dual form. It gives directly what pp. 8-11 obtained by multiplying out, and existence and uniqueness of the ausgezeichnete normal form with it. [R]

## D. Formal inference and axiom systems (15.r13-16.r22)
**D1. Formal contraposition (15.r13-r18).** For this the rule (Hierzu Regel): start from an identical formula; substitution; schema.
 1. (A->B) -> (¬B->¬A)   identical formula
 2. (S->T) -> (¬T->¬S)   substitution in 1
 3. S->T   given;  4. ¬T->¬S   schema 3, 2
 5. ¬T   given;  6. ¬S   schema 5, 4
Exportation has prepared this: the schema detaches one premise at a time, so no rule for & is needed.

**The programme (16.r01-r04).** All identical formulas are to be derived from a few. The two catchwords after it are readable but their point is not explained (see Open).

**Frege 1879 (16.r05-r11).** F1 A->(B->A); F2 (A->(B->C))->((A->B)->(A->C)); F3 (A->(B->C))->(B->(A->C)); F4 (A->B)->(¬B->¬A); F5 A->¬¬A; F6 ¬¬A->A. Bernays notes: the third is dispensable (Entbehrlichkeit); the three last (letzten) are replaceable by N: (¬B->¬A)->(A->B); both to be shown later.

**D2. F3 from F1, F2** [R; he only states it]. First the chain rule: from X->Y and Y->Z get X->(Y->Z) by F1 and the schema, then (X->Y)->(X->Z) by F2, then X->Z.
Put H = A->(B->C), X = (A->B)->(A->C), Y = B->(A->B), Z = B->(A->C).
 1. H->X   F2
 2. X->(B->X)   F1
 3. H->(B->X)   chain rule 1, 2
 4. (B->X)->(Y->Z)   F2
 5. H->(Y->Z)   chain rule 3, 4
 6. (H->(Y->Z))->((H->Y)->(H->Z))   F2
 7. (H->Y)->(H->Z)   schema
 8. Y   F1
 9. Y->(H->Y)   F1
 10. H->Y   schema
 11. H->Z   schema 10, 7: this is F3.

**D3. F4, F5, F6 from F1, F2, N** [R here; the text follows the same way on p. 26]. Contraction (X->(X->Y))->(X->Y) follows from F2, X->X and F3.
 1. ¬B->(B->A)   from ¬B->(¬A->¬B) (F1) and N by the chain rule
 2. ¬¬A->(¬A->¬¬¬A)   substitution in 1
 3. (¬A->¬¬¬A)->(¬¬A->A)   N
 4. ¬¬A->(¬¬A->A), hence ¬¬A->A   chain rule, contraction: F6
 5. ¬¬¬A->¬A   substitution in 4;  (¬¬¬A->¬A)->(A->¬¬A)   N;  hence A->¬¬A: F5
 6. (A->B)->(¬¬A->¬¬B)   from 4 and 5 by the chain rule and its formulas
 7. (¬¬A->¬¬B)->(¬B->¬A)   N;  hence (A->B)->(¬B->¬A): F4.
The remaining system F1, F2, N is S III of p. 21.

**Łukasiewicz (16.r12-r14).** (A->B)->((B->C)->(A->C)); A->(¬A->B); (¬A->A)->A. Again as S II on p. 21. Formulas for & and v must be added (16.r15); this is done in groups II and III of p. 22.

**Whitehead-Russell (16.r18, r20, r21).** ¬(AvA)vA; ¬Av(BvA); ¬(AvB)v(BvA); ¬(¬AvB)v(¬(CvA)v(CvB)). In the arrow notation: tautology, addition, permutation, summation of Principia. The fifth, association, is left out; its derivability is Bernays's own result (published 1926), which he does not mention here.

**Nicod (16.r17).** (A|(B|C)) | {(D|(D|D)) | ((E|B) | ((A|E)|(A|E)))}. He marks the nesting by the length of the strokes. A|(B|C) says A -> B & C, as p. 17 explains together with the schema; D|(D|D) says D -> D.

**A single axiom in -> and ¬ (16.r19, r22).**
{(A->(B->A)) -> [((¬C->(Q->¬P)) -> {(C->(Q->R)) -> ((P->Q)->(P->R))}) -> T]} -> (U->T).
No author is named. In Polish notation it is CCCpCqpCCCNrCsNtCCrCsuCCtsCtuvCwv, the single axiom of 33 letters which Łukasiewicz and Tarski (1930) print as Łukasiewicz's. (Identification from memory; the letter count and the structure agree.) It packs F1 together with one compound formula 𝔉; pp. 17-20 give the general method: G = {(C->(D->C)) -> (𝔉->V)} -> (U->V) yields both F1 and 𝔉. The formula of p. 16 is exactly this G with its 𝔉. [R] So this column of p. 16, set off by a dividing line, belongs with pp. 17-20.

## Dependences
Used from before: p. 7 (elimination of ->, distributive laws), p. 8 (De Morgan), p. 10 (A & B -> A; contraposition), pp. 9-11 (ausgezeichnete normal form), pp. 11-12 (inference = identical formula). Used later: rules of 15.r13 on pp. 17, 23, 52 f.; F1, F2, N on pp. 21, 26 f.; import/export on pp. 27, 53, 65; disjunctive inference as schema on p. 40 and axiom III 3 on p. 22.

## Slips and loose places of the writer
No error in the mathematics of these pages. Loose: the last of eight coefficients is called ζ (15.r03, r06); the arrow is repeated at line breaks (16.r19, r22). Slips of the transcription, not his: two lost opening brackets (13.r14, 16.r13), the lost case (13.r19), and the words Rezidualen, die, Hilfsregel, Entsprechendes, Notwendigkeit, lauter.

## Open
* 16.r03-r04: the words are safe, the point of "Unübersichtlichkeit" and "negation only as contrary" is not. A student's notes of the lecture or a parallel course manuscript would settle it.
* 15.r13 "Ausführung": the f is not to be seen; a second instance of the word from another page would settle it.
* 16.r10 "letzten": no other instance of the word was in the gallery; a cutting would raise the certainty.
* Whether the listing of four Principia axioms was explained in the lecture by the dispensability of the fifth: not in the text.
