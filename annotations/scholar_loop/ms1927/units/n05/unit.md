# Pages 34-38: Dedekind's and Frege's derivations of the number series, and the first doubt

## What the pages are
Paragraph 2 of the lecture asks whether the axiomatic assumption of an infinite system can be replaced. After the
intuitive attempt (numerals) comes the logical one. P. 33 defines *infinite* and *chain*. Pages 34-38 report
Dedekind's proof that there is a number series (34), Frege's definition of number (35-36) and of the finite numbers
(36-37), compare the two (37-38) and open the criticism (38), which pp. 39-42 carry out with Cantor's theorem and
Russell's paradox. In what follows [T] means the text says it, [R] that I reconstruct.

## Definitions
D1 [p. 33] S is infinite: some one-one map of S has a proper part of S as image. A chain for phi: closed under phi.
D2 [T, 34 r01-r02] Chain of a: K(a) = intersection of all chains that contain a.
D3 [T, 35 r10-r13] B and G are equinumerous: the sets they define can be mapped one-one on each other.
D4 [T, 35 r16 - 36 r02] Number of B: first the property, then the extension of "equinumerous with B".
D5 [T, 36 r10-r12] P is 0-numbered: P applies to nothing.
D6 [T, 36 r13-r14] P is 1-numbered: (Ex)(y)(P(y) <-> y = x).
D7 [T, 36 r15-r21] F(m,n), n follows m: m, n are the numbers of predicates P, Q with
   (Ex)(Q(x) & (y)(P(y) <-> y /= x & Q(y))).
D8 [T, 36 r22 - 37 r08] Phi(m,n): (P)( P(m) & (a)(b)(P(a) & F(a,b) -> P(b)) -> P(n) ).
D9 [T, 37 r10-r11] n is a finite number: Phi(0,n).

## Derivation 1 (Dedekind, theorem 1): an infinite system contains a number series. Page 34
1. S is itself a chain, so K(a) is defined; an intersection of chains is a chain. [T r01; second half R]
2. Let phi map S one-one onto a proper part; choose a in S outside phi(S). [T r08-r09]
3. Put K = K(a), 1 := a, n' := phi(n). [T r10-r12]
4. Each n in K has exactly one successor in K: phi is one-valued, K a chain. [R]
5. m' = n' implies m = n: phi is one-one. [T r13, axiom 3]
6. 1 is no successor. [T r14, axiom 2]. It is the only element of K that is none: K minus such an element c /= a
   would still be a chain containing a, against the minimality of K. [R]
7. If M, a part of K, contains 1 and with n also n', then M is a chain containing a, hence K is contained in M: induction.
   [T r14-r15 names the reason, minimality of K; the step is R]
So everything depends on the existence of one infinite system. [T r16]

## Derivation 2 (Dedekind, theorem 2): there is an infinite system. Pages 34 and 38
1. Let S be the totality of all objects of thought. [T 34 r17-r18]
2. phi(a) := the thought of a; phi maps S into S and is one-one (asserted). [T r19-r20]
3. The values are thoughts; some objects of thought are no thoughts; so phi(S) is a proper part of S. [T r20-r21]
4. Hence S is infinite by D1. [R, immediate]
P. 38 r02-r04 spells out the chain of such an a: a, thought of a, thought of that thought, ...
Weak point, named only later (p. 40): that all objects of thought form a definite set.

## Derivation 3 (Frege): every finite number has a successor. Page 37
Text [r12-r18]: if Phi(0,n), and a is the number of the concept "Phi(m,n)" (as predicate of m), then F(n,a). Hence n+1 can
be defined as that number; {0,...,n} is an (n+1)-numbered set. **The proof is not given**, only "it can be proved".
Reconstruction [R], by induction in the form of derivation 4. Write N(n) for the class {m : Phi(m,n)}.
1. Phi is reflexive and transitive and contains F (from D8).
2. If F(n,n+), then Phi(m,n+) iff Phi(m,n) or m = n+. For this one needs that F is one-one (from D7: remove one thing
   from equinumerous concepts and what is left is equinumerous).
3. No finite n satisfies F(p,n) & Phi(n,p) for any p: 0 follows nothing (by D5, D7), and the property is handed on by F.
4. n = 0: N(0) = {0}, its number follows 0 by D7 with the empty predicate as P.
5. Step: let a be the number of N(n), F(n,a). By 2, N(a) = N(n) with a added, and a is not in N(n) by 3. By D7, with
   Q = N(a), P = N(n), x = a: the number of N(a) follows the number of N(n), i.e. follows a. So a has the property.
This uses that numbers are things, so that number predicates have numbers in turn; p. 38 r05 stresses it ("diese ist ein
ding") and p. 38 r07-r08 turns it into irony.

## Derivation 4: induction. Page 37 r20-r21
If E(0) and always E(n) & F(n,n+) -> E(n+), then for each finite n, i.e. Phi(0,n), D8 with P := E, m := 0 gives E(n).
Hence the remark that this is almost a tautology. [T for the remark, R for the instance]

## Comparison and criticism. Pages 37 r23 - 38
- Common starting point: the one-one map, in Dedekind for "infinite", in Frege for "equinumerous". [T]
- Phi(m,n) corresponds to the chain of m: {n : Phi(m,n)} is the intersection of all classes containing m and closed
  under F. [T for the claim; D2 and D8 agree word for word once "predicate" is read as "class"]
- Doubt [T 38 r15-r19]: the procedure gives n+1 from the numbers up to n and the number "infinite" from the concept of
  finite number; applied to the general concept of number it should give a number greater than all numbers. This is
  only a question here; p. 39 replaces counting by the power set to make it exact.
- The cancelled rows 38 r09-r11 contain the comprehension principle that both theories use tacitly. He moved it to p. 41.

## Sources
Dedekind 1888: nos. 44, 64, 66, 72; Frege 1884: sections 46, 62-84 (numbers from memory). Departures: theorem 72 comes
before 66; Dedekind's "own ego" is not named; Frege's "concept" becomes "Praedikat"; the first definition of number by a
property, then by its extension, is presented as a repair of non-uniqueness, not as an answer to the Caesar question; the
definition of 0 through "not identical with itself" is replaced by "applies to no thing" (a cancelled version had the
empty set).

## Slips of the writer
- 34 r19: the inserted variable a stands after "gedanken"; the sense wants it after "gegenstand".
- 36 r15: the definiendum has no quotation marks ("die anzahl von Q ist ... soll besagen").

## Changes that matter for the argument
- 37 r20 "derjenigen" for "durch": induction rests on two definitions, that of Phi and that of finite number.
- 37 r23 "liefert": the one-one map gives the starting point.
- 37 r07 "diese selbe beziehung": the two wordings of Phi are one relation, not a new one.
- 38 r08 "hervorgezaubert" for "erzeugt": the sentence is ironic and prepares the doubt.
- 35 r11 the box is a memo, "Cantor erwaehnen!"; the running sentence is simply "die durch sie definierten mengen".

## Open, and what would settle it
- 37 r07.2 selbe / solche (about 3 to 1): another occurrence of "diese selbe" in this notebook.
- 36 r21.8 "eben" and 34 r16.16 "verlangten": no comparison form in the gallery.
- 35 r07: a short thick stroke after "ferner", taken as a cancelled beginning.
- 34 r19.11: position of a; a clean copy or a parallel lecture would show the intended place.
No token was left formally `open`; these are kept or changed with lower certainty.
