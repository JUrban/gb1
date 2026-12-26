# Commentary on pages 50-53 (Bernays' pages 46-49)

"Text" marks what the page says; "mine" marks reconstruction.

## 1. What the pages do

They close the first part of the course's search for a foundation of analysis. Pages 50-51 test whether logic, applied to number theory as a given basis, yields the theory of the reals: it does not, because the least upper bound leaves the class of admitted relations, and Russell's axiom of reducibility repairs this only by assuming what was to be obtained. Pages 52-53 draw the positive consequence: use the logical formalism and set-theoretic ideas to state one axiom system for integers, reals and set theory, Zermelo's.

## 2. Reals as relations (page 50)

Basis: individuals are the positive integers; admitted relations are those obtained from Seq and = by &, v, ->, negation, (x), (Ex), with + and . (defined by elementary recursion) added (p. 55 r28-r32, note to this page). Recursion itself does not fit the formalism directly; that is set aside (r00-r03).

Definition (r05-r14). R(x,y) is a real number, S(R), iff
- D1 (Ex)(Ey) R(x,y)  (r08)
- D2 (Ex)(Ey) not-R(x,y)  (r10; prefix written as ditto marks)
- D3 (x)(y)(u)(v)((u.y < v.x) & R(x,y) -> R(u,v))  (r12)
- D4 (x)(y){R(x,y) -> (Eu)(Ev)(R(u,v) & (xv < yu))}  (r13)

These are the four properties of the "Normalmenge" of p. 12: with (x,y) read as x/y, R is a proper, non-empty initial segment of the positive fractions without a last element. Equivalent relations give the same real (r06).

A set of reals is a predicate P(R) (r15). Mine: to be a set of reals, P must not distinguish equivalent relations; the text only notes "equivalent relations!".

Upper bound (r17-r21):

    V(x,y) :  (ER)( P(R) & S(R) & R(x,y) )

Derivation that V is the upper bound (mine; the idea is on p. 18, "process of union"). Assume some R0 with P(R0), S(R0), and a bound B with S(B) such that every R with P(R) & S(R) is included in B.
1. V satisfies D1, since R0 does (D1 for R0).
2. V satisfies D2: a pair outside B is outside every such R (D2 for B).
3. V satisfies D3: if V(x,y) by R and u.y < v.x, then R(u,v) by D3, hence V(u,v).
4. V satisfies D4: if V(x,y) by R, take the larger pair in R by D4.
5. Every such R is included in V, and V is included in every bound C: V(x,y) gives R(x,y) for some R, hence C(x,y).
So V is the least upper bound.

The difficulty (r22-r23, p. 51 r01-r04, text). V does not belong **at all** to the relations we had formed, and this does not depend on how the boundary was drawn: V contains (ER), where R ranges over the admitted relations themselves. Mine: for any admitted class K, V is defined by quantifying over K, so membership of V in K is not secured; adding all such V's gives a wider class for which the question comes back. This is the circle described on pp. 27-28 for laws of dual fractions.

## 3. Reducibility (page 51)

    (EP)(x)(A(x) <-> P(x)),     (ER)(x,y)(A(x,y) <-> R(x,y))

A may be any expression, possibly of higher character, with only x (resp. x, y) free (r07-r10). With A := V an admitted relation equivalent to V exists, and by equivalence it is the wanted real (mine).

Bernays' criticism is a dilemma (r11-r15):
- Either the basic relations are definite. Then "it is not at all **to be expected** that it is right. (Countability.)" Mine: only countably many P arise from given relations by the finite means of logic, while the A's can speak about their totality; a diagonal predicate over an enumeration of the P's is equivalent to none of them. The text has only the key word.
- Or the axiom is a demand on the system of basic relations. Then the infinite manifold that logic was to supply has been put into the basic relations beforehand.

The two words of judgement "mathematically very ..." are followed by one word I could not read (r11.6).

## 4. From logic to axioms (page 52)

For the reals, too, the logical standpoint gives nothing (r08). What remains is a gain from formalisation and set theory: one axiom system instead of two (r09-r14). The "two postulates" (r12-r13) are, by pp. 21-27, the closed totality of the numbers and the totality of the subsets of the number series; in the new system they correspond to the axiom of infinity (p. 54) and axiom 4 (my identification).

Guiding idea (r16-p. 53 r04): if every set is a thing, not every collection may be a set. Two restrictions suffice: (1) the things under a predicate may be collected only if all already lie in some set; (2) sets may be united only if they are elements of a set.

## 5. The axiom system (page 53)

One sort of things, all called sets; one basic relation El(x,y). Bracketed notes: mention Finsler; Zermelo originally also admitted things that are not sets. Properties are what the logical signs give from El (and =). In the form of today:

- Uniqueness: (z)(El(z,a) <-> El(z,b)) -> a = b  (margin box)
- 1a: there is a thing  (r13)
- 1b: if not El(x,a), there is a+(x) with El(z,a+(x)) <-> El(z,a) v z = x  (r14-r16)
- 2: if (x)(P(x) -> El(x,a)), there is b with El(x,b) <-> P(x); parameters in P allowed  (r17-r20)
- 3: union of a set of sets  (r22)
- 4: set of all subsets  (r24)
- 5 (infinity) begun and struck here; 5 and 6 (choice) are on p. 54.

Descriptions (r10-r13): if a property or a relation determines a thing uniquely, it may be named: eps_x P(x), eps_y R(x,y), read **"dasjenige, welches"**, the thing which. Examples in the box marked h:
- null set: eps_x((y) not-El(y,x)). Exists: take a thing a (1a), and separate by a property that nothing has (2); unique by uniqueness.
- set of all subsets of x: eps_y(z){El(z,y) <-> (u)(El(u,z) -> El(u,x))}. Exists by 4; unique likewise.

Used later: p. 54 derives the null set and (a), then all finite sets, from 1) and 2). Mine: from the null set by repeated use of 1b, a+(b)+...; note that 1b needs x not in a. p. 55 turns the same sign eps into the choice function for predicates, P(y) -> P(eps_x P(x)), which contains the description as the special case of exactly one thing with P. That p. 53 introduces eps with the words "the thing which" makes this passage from description to choice visible.

## 6. Relation to published work (from memory, not from the folder)

The system is Zermelo's of 1908, with these departures: "definite property" is replaced by "formed from El by the logical signs", as in Skolem 1922; Zermelo's axiom of elementary sets (null set, {a}, {a,b}) is replaced by 1a and adjunction 1b; there are only sets; no replacement axiom is mentioned. The criticism of reducibility agrees in substance with Hilbert's and Bernays' statements of the 1920s: it is a demand on the basic domain, not a logical principle.

## 7. Order of the page

The reading order given for page 53 runs the right-hand box backwards. On the paper it is: r20.1 (example), r21 (null set), r22.1-2 with r23 (the set of all subsets of x), r25 (the two formulas, left for the first, right for the second). The h in the box and the h after r13.2 show that it belongs directly after "dasjenige, welches". The left box is r12.13-14, r14.1-4, r15.1-4 (axiom of uniqueness). On page 50, h under "S. 51" marks the place of the note on p. 55. The line from page 108 shown under page 50 has nothing to do with this argument.

## 8. Slips and open places

- p. 53 r06.11: "things that are not things" if read as "dinge"; the ink lies between "dinge" and "mengen", the sense decides for "mengen". A clear second specimen of a hastily written "mengen" would settle it.
- p. 50 r14.11: name of the relation between two predicates; ends in -keit. Another occurrence of the word would settle it.
- p. 51 r11.6: the reproach to the axiom of reducibility. Same.
- p. 51 r14.3: small sign after "wird"; no effect on the sense.
- p. 53 r02.5: second name for the union; the sense is clear.
- p. 52 S6 is an assertion that the restrictions suffice; that this is a matter of experience and that consistency is unproved is the subject of the next section of the lecture.
