# Pages 7-10: commentary

The four pages finish the axiomatic theory of the positive integers (p. 7, 8) and begin that of magnitudes (p. 9, 10). "The text" marks what Bernays writes; everything under "reconstruction" is mine.

## A. Arithmetic from the successor axioms (p. 7)
Presupposed from p. 5-6: numbers begin with 1; axioms (i) unique successor, (ii) 1 is the only number that is no successor, (iii) successor injective, (iv) induction; a+1=a', a+n'=(a+n)'; a·1=a, a·n'=a·n+a.

The text (r01-r15): "=" only communicates that the same number is given on both sides. The laws, with induction variable:
1. a+(b+c)=(a+b)+c (c); 2. 1+a=a+1 (a); 3. a+b=b+a (a); 4. a(b+c)=ab+ac (c); 5. a(bc)=(ab)c (c); 6. 1·a=a·1 (a); 7. a'b=ab+b (b); 8. ab=ba (a); 9. directly: (b+c)a=ba+ca.

Reconstruction of the steps: 1 by the recursion equation. 2: 1+a'=(1+a)'=(a+1)'. 3: a'+b=a+(1+b)=a+(b+1)=(a+b)'=(b+a)'=b+a', by 1, 2. 4: a(b+c')=a(b+c)+a. 5: a(bc')=a(bc+b)=a(bc)+ab, by 4. 6: 1·a'=1·a+1. 7: a'b'=a'b+a'=ab+b+a+1=ab'+b', by 1, 3. 8: a'b=ab+b=ba+b=ba', by 7. 9 from 4 and 8. Order and variables given in the ink are exactly those with which this works.

Order (r11, r15-r30). a<b :<=> a+c=b for some c.
1. Transitive (r17, asserted): a+(c+d)=e.
2. Irreflexive (r18-r24, proved): 1+c=c+1=c' is not 1; from a'+c=a' follow c+a'=a', (c+a)'=a', c+a=a, a<a.
3. Every non-empty set of numbers has a least number (r25-r30): by induction on n, every set containing n has one. The text gives the statement to be proved by induction, not the induction. Reconstruction: 1 is least of all; if M contains n', take the least element k of M with n added; if k is in M done, otherwise k=n is outside M and n' is least in M.
4. Hence (r30) of two different numbers one is the smaller: apply 3 to {a,b}.

Divisibility (r32-r37): a|b :<=> a·c=b for some c; reflexive and transitive.

## B. Two remarks on < (p. 8)
**First** (r01-r12): axioms with < alone: 1) irreflexive; 2) transitive; 3) there is a number, and to each a greater one; 4) every non-empty set has a least number; 5) every non-empty bounded set has a greatest number.
The reading "groesste" in 5) replaces "letzte" (p. 8 r09.15); the sense is the same, the counterpart to "kleinste" is now visible.
Reconstruction: the axioms are categorical, their only model is the order type omega (4 gives comparability and well-ordering, 3 no last element, 5 no limit elements). The text does not say so.
The text says that 1), 2) hold for every ordered set, 3) for every infinite ordered set, 4) for every well-ordered set. The second statement is false as written (omega+1; the negative integers); the ink is clear. Slip, or loosely for "ordered sets without last element".

**Second** (r13-r24): starting from the successor axioms, < can be introduced
- by "implicit definition": a new basic relation with a<a never, a<a', transitivity. Reconstruction: this determines < uniquely, because a<a+c follows by induction, and any further pair would give a<a by comparability;
- by explicit definition with the help of recursion. A cancelled attempt: delta(1)=1, delta(a')=a; delta(a,1)=delta(a), delta(a,b')=delta(delta(a,b)). It yields a-b for a>b but stops at 1, so that it does not separate a=b+1 from a<=b. For this purpose (r23 "letzteren", my correction, not certain) it is better to begin with 0.

**Exercises** (r25-r28): the axioms with 0; the definitions of a+b, a·b, a<b with 0; the recursive function delta(a,b) with value 0 for a<=b and a-b otherwise. Solution of 3: delta(0)=0, delta(a')=a, delta(a,0)=a, delta(a,b')=delta(delta(a,b)); then a<b iff delta(b,a) is not 0. This is the truncated difference of recursive arithmetic (Skolem 1923; no source in the text).

## C. Magnitudes (p. 9)
Basic notion chosen: the operation alpha+beta (not < , and not the three-place relation alpha+beta=gamma).
Axioms: 1) closure; 2) associative, commutative; 3) alpha is not alpha+beta; 4) of two different magnitudes one is the other plus a magnitude; 5) every magnitude is a sum of two; 6) every cut is produced by a magnitude.
Definition: alpha>beta if alpha=beta+xi.
Derived in the text: 3) means irreflexivity; 1), 2) give transitivity; 4) gives comparability; 1) gives a greater, 5) a smaller magnitude. Reconstruction: the uniqueness in comparability also uses 3) with transitivity; 5) gives density, so the two cases of 6) exclude each other; both classes of a cut must be taken as non-empty, which the text does not say.
In the ink Latin a, b were replaced by Greek letters while writing, axiom 5 was cancelled and moved behind its motivation, and "1) und" was added to the premisses of transitivity.

## D. Dividing the cut axiom (p. 10)
1. The text: 6) excludes infinitely small magnitudes and guarantees that every numerically determinable ratio to a unit is realised. "After Hilbert" the two are stated separately, using the number concept only in its primitive, concrete sense.
2. 6a) Archimedes: a sum alpha+...+alpha with sufficiently many terms exceeds beta.
   6b) Completeness: no extension by ideal elements keeps 1)-6a).
   Reconstruction: 6 => 6a: if n·alpha<=beta for all n, the cut between {x < some n·alpha} and the rest has a least upper element s=alpha+t; t<n·alpha gives s<(n+1)·alpha, contradiction. 6a+6b => 6 by embedding in the positive reals. That 6a stands among the requirements in 6b is essential.
3. 6b is divided once more: 6*) every magnitude is a sum of any prescribed number of equal ones; the partner 6**) (cuts among the magnitudes commensurable with alpha) is on p. 12.
4. The part is unique (asserted; from monotony of +). Definitions: beta is the m-th part of alpha, written alpha/m; alpha is the m-fold of beta, written m·beta.

Used later: alpha/m and m·beta in the laws of p. 11; 6**) and normal sets on p. 12; the scheme of 1)-5) comes back for the positive reals on p. 13; the starred numbers are quoted on p. 12.

## Relation to known texts
6a/6b are Hilbert's two axioms of continuity from the Grundlagen der Geometrie, moved to magnitudes; Bernays departs by first showing them as two halves of Dedekind's axiom and then dividing completeness into two axioms inside the system. That matters because 6b speaks about extensions of the system, 6* and 6** only about its magnitudes (my remark). The axioms 1)-5) are of the kind of Hoelder's axioms for magnitude (not named in the text).

## Slips of the writer
- p. 8 r11: "3) gilt fuer jede unendliche geordnete Menge".
- p. 8 r17: "wenn a<b und b<c folgt a<c", mixed construction.
- p. 9 r21: "von zwei Groessen", different ones are meant; non-empty classes not mentioned in r25.

## Open
- p. 8 r01.13 "z.B." or "zu": the outline serves for both. A certain "z.B." of this notebook (p. 6) beside it would help.
- p. 8 r23.2 "letzteren" (62 %): a certain "letzter-" elsewhere in the notebook would settle it.
- p. 9 r02.10 "stetige": compare "stetig" in the later pages on finite analysis.
