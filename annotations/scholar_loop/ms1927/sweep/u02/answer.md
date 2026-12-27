# R017 (unit d03, page 8, rows r11-r12)

**Item.** Show that axioms 1) and 2) hold in every ordered set and axiom 4) in every well-ordered set.

## Statement

For a set M with a relation <:

* 1) no a has a<a;
* 2) a<b and b<c give a<c;
* 4) every non-empty set S of elements of M has a first element.

"Non-empty" is the page's own condition (r09-r10, "beidemal"). Page 8 does not define "ordered set" or "well-ordered set" (rows of page 8 read). The definitions used here are the usual ones and are supplied by me. The ink of r11-r12 shows the numbers 1), 2), then 3), then 4), as read; no reading is at stake.

## Proof

**1) and 2).** An ordered set is a set with a transitive relation < under which two different elements are comparable, and which never has a<a. Then 1) and 2) are clauses of the definition. Other usual forms give the same:

* *asymmetry* instead of irreflexivity (a<b excludes b<a): a<a would exclude a<a, so there is no a<a; 2) is assumed (K01);
* *exactly one of* a<b, a=b, b<a: since a=a holds, a<a does not (K02); 2) is assumed;
* *reflexive total order* ≤ (reflexive, antisymmetric, transitive, total), with a<b meaning a≤b and a≠b: 1) holds because a≠a is false. For 2), a<b and b<c give a≤c by transitivity of ≤. If a=c, then a≤b and b≤a, so a=b by antisymmetry, against a<b. So a≠c (K03). Antisymmetry is needed (K04).

**4).** A well-ordered set is an ordered set in which every non-empty subset has a first element. So 4) is the defining clause. "First" may be said as "no x in S is below m" or as "m is below every other x in S"; in an ordered set the two agree (K05). The empty set has no first element, so the condition "non-empty" cannot be dropped (K06).

Hence the three claims hold as the page states them. Nothing has to be repaired.

## What rests on what

K01-K04 run every relation on 1, 2 and 3 elements. That this decides the general case is my argument: premises and conclusion are universal statements in at most three letters, so a countermodel of any size, cut down to the elements that violate the conclusion, is a countermodel with at most three elements. K05 is the same for two letters; it speaks of one pair (m, x), and both wordings are "for all x in S" of that pair, so it covers every S. The step for 4) is the definition itself and has nothing to compute.

## Outcome

`proved by hand`. R017 can change from *stated, tested only* to **stated, proof supplied by a reader**. The earlier tests (d03:L43, L46) covered only small finite orders. Nothing remains open in R017. The neighbouring claim about axiom 3) is R016 and is not part of this item.
