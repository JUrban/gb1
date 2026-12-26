# Pages 123-125: what can be expressed with bound formula variables

These are the last pages of the manuscript as given. Bernays goes through the notions that second-order formulas define: relations of individuals, properties of predicates, order, cut, infinity, chain, countability, and at the end the third level. The text consists of definitions and catchwords. Hardly any proof is written out; where I give one it is marked R (reconstruction). "p. 123 r10" means row 10 of page 123.

## 1. Definitions

1. Identity: (X)(X(a) -> X(b)) (p. 123 r05), shown on p. 116 to be equivalent to a = b.
2. First-order relations between predicates (r09-r11): inclusion (x)(A(x) -> B(x)); converse (x)(y)(A(x,y) ~ B(y,x)); (x)(y)(B(x,y) ~ A(x)). In the second and third the transcription has other arguments than the ink.
3. An axiom system of the first level is a relation between its variable predicates (r12-r13), cf. p. 90.
4. Trans_{x,y}, Eind_{x,y} (named, not written out; R from pp. 120-121), and
   Umkeind A(x,y) ~ Eind A(x,y) & Eind A(y,x) (r16),
   Eind A(x,y) & (x)(Ey)A(x,y) ~ F_{(x,y)} A(x,y), "A is a function" (r17-r18).
5. Ord A = (x) not-A(x,x) & Trans A (p. 124 r01): strict partial order.
6. Cut (p. 124 r02-r08): S(B,C;A) ~ Ord A & connexity & (Ex)B(x) & (Ex)C(x) & (x)(B(x) ~ not-C(x)) & (x)(y)(B(x) & C(y) -> A(x,y)) & (x)(y)(C(x) & A(x,y) -> C(y)).
7. Infinity I (r10): (EY)[Ord Y & (x)(Ey)Y(x,y)].
8. Infinity II (r12-r13): (EY)(Umkeind Y & (x)(Ey)Y(x,y) & (Ey)(x) not-Y(x,y)).
9. Infinity II, weakened and free of identity (r14-r17): in 8 replace Umkeind Y by
   W: (x)(y)(u)(v)(Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)).
10. Chain (p. 125 r02-r07): K_{x,y}(a,b;A(x,y)) ~ (X){X(a) & (u)(v)(X(u) & A(u,v) -> X(v)) -> X(b)}.
11. At most countable (r08-r09): (EY)(Ex)(Eind_{u,v} Y(u,v) & (y)K_{u,v}(x,y;Y(u,v))).
12. Identity of predicates, third level (r12, struck): (X)(X(A) -> X(B)) with X for properties of predicates.

## 2. Claims and proofs

### A. The demand Umkeind can be weakened so that identity is not needed (p. 124 r14-r17: claimed, not proved)

A1. Umkeind implies W. Y(x,u) & Y(y,u) gives x = y; replace x by y in Y(v,x). (R)
A2. W is properly weaker: Y joining (n,i) with all (n+1,j), i, j = 0,1. (R)
A3. 9 is still a definition of infinity. (R)
  1. Let P(x) be the set of all v with Y(v,x). By W, used in both directions, Y(x,u) & Y(y,u) implies P(x) = P(y).
  2. Call x and y equivalent if P(x) = P(y).
  3. If P(u) is not empty its members are equivalent by 1; let g(class of u) be their class. It depends only on P(u).
  4. g is defined on all classes except one, the class of the things without predecessor. That class exists by the last clause.
  5. Every x has a successor u by the second clause, so its class is g(class of u): g is onto.
  6. A finite set less one member cannot be mapped onto the whole set. So there are infinitely many classes, and infinitely many things.
  7. Conversely 8 implies 9 by A1.
I also ran through all relations on 1 to 4 things: none satisfies 7, 8 or 9.
Note: identity could always be replaced by definition 1. The point of the weakening is that the matrix, below (EY), becomes a pure first-order formula in Y without "=".

### B. From infinity II to infinity I (footnote, p. 124 r18-r23)

The text says: this passage is the introduction of "<" in Dedekind's theory of numbers. R:
  1. Let f be the mapping given by Y, e no value of f, N the chain of e.
  2. For x, y in N: x < y if y is in the chain of f(x).
  3. Transitive, since y in chain(f x) implies chain(f y) is part of chain(f x).
  4. Irreflexive by induction on N. For e: all members of chain(f e) are values. Step: chain(f f x) = f[chain(f x)]; if f(x) belongs to it, then x belongs to chain(f x) since f is one-one.
  5. No last element in N: x < f(x).
  6. Things outside N are put below all things of N. Then the whole domain is ordered as 7 requires. The text does not mention this step.
The converse passage, from I to II, needs a choice of successors (dependent choice); Bernays speaks only of the direction from II to I.

### C. The last member of the cut is superfluous (R; not remarked in the text)

If C(x), A(x,y) and not C(y), then B(y), so A(y,x), so A(x,x), against Ord. Connexity is not implied by the other members and is needed.

### D. "At most countable" (R)

If 11 holds, the things x, x', x'', ... got by the one-valued Y form a set that contains x and is closed under Y, so they are all things. Conversely number the things and let Y be "next". As Y need not be total, finite domains satisfy 11. The domain is taken non-empty.

### E. Predicates with the same properties have the same extension (p. 125 r13-r15: the formulas are written, the connecting words are R)

  1. (X)(X(A) -> X(B)), third level.
  2. M(A) -> M(B), for any property M of predicates.
  3. M(C) := C(a) gives A(a) -> B(a); M(C) := not-C(a) gives not-A(a) -> not-B(a).
  4. So A(a) ~ B(a) and (x)(A(x) ~ B(x)).
The converse is extensionality and would be a new axiom.

## 3. Connections

From earlier pages: identity (116), number concept by induction (117; it is the chain of 0), formulas for infinity and countability (120), F(Y) (121), order, cut and continuity (122). Page 124 improves page 120: there the "one-one mapping" was announced, but the formula had transitivity in place of Umkeind. Nothing follows after p. 125 in this manuscript; r16-r18 are a list of further subjects (Dedekind cut, second number class, well-ordering, axiomatics, isomorphism).

Sources (from memory): Dedekind 1888 for chain, mapping onto a proper part and "<"; Hilbert and Ackermann 1928, ch. IV, for the extended calculus, numbers as properties of predicates and set-theoretic applications; Frege and Russell behind it. I know no earlier place for the weakened condition W.

## 4. Slips and corrections by the writer

* p. 124 r01: Ord ends with a lone "&"; connexity was moved into the cut. Ord therefore means partial order, although the word Ordnung is used.
* p. 124 r05: A written over another letter, probably Y from p. 122.
* p. 124 r16: Umkeind without its index; p. 124 r01: "=" where he elsewhere writes "~" for a definition.
* p. 125 r09: variables x, y changed to u, v, since x and y are bound outside.
* p. 125 r12: the row on higher levels is crossed out, and the cross runs into r13 and r14; r15 is not touched. Whether r13-r14 were meant to fall as well cannot be told.

## 5. Readings

Doubts about the transcription: p. 123 r10 B(y,x); r11 B(x,y) ~ A(x); r18 the sign F as an abbreviation with lowered variables; p. 124 r14 "abgeschwaecht" for "abgesprochen"; p. 125 r08 "Hiermit Definition" for "Hauptdefinition". Missing in it: "Umkeind Y(x,y)" (p. 124 r16) and "inbezug auf A(x,y):" (p. 125 r04). In the machine rows: "bestimmen", "fuer die", "nur" (p. 124), "noch hoehere Stufen ... Einsetzung fuer" (p. 125 r12).

## 6. Open

* p. 123 r06: what "=." means.
* p. 125 r11: the underlined first word, "...formeln". A second instance of the outline, or a list of his words in -haltung and -leitung, would settle it.
* p. 124 r21: the angular sign before the struck word. p. 125 r12: the half sign after "fuer" (perhaps a German X broken off).
