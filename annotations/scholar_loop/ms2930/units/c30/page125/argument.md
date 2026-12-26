# Page 125: argument

S1 (r03, r02). Heading: Begriff der "Kette": (on the paper r03 comes before r02). Dedekind's concept. Holds.

S2 (r04). "b gehoert zu der Kette von a inbezug auf A(x,y):". The last words are missing in the transcription. Status without them: gap (chain with respect to what?). Holds with the ink.

S3 (r05-r07). K_{x,y}(a,b;A(x,y)) ~ (X){X(a) & (u)(v)(X(u) & A(u,v) -> X(v)) -> X(b)}. b has every property that a has and that is inherited along A; b lies in the intersection of all sets containing a and closed under A. Status: holds. Bound variables fit: x, y are bound by the sign K.
Reconstruction, what follows at once: (i) K(a,a). (ii) K(a,b) & A(b,c) -> K(a,c). (iii) K is transitive: use (X) with X(z) := K(a,z). (iv) induction: to show F for the chain of a, prove F(a) and heredity. The number concept of p. 117 is the case Z(b) = K(0,b;Sq). The chain contains a itself, as in Dedekind's chain of an element.

S4 (r08-r09). "Hiermit Definition von hoechstens abzaehlbar fuer den Individuenbereich": (EY)(Ex)(Eind_{u,v} Y(u,v) & (y) K_{u,v}(x,y;Y(u,v))). There are a relation Y in which every thing has at most one successor, and a thing x, such that every thing belongs to the chain of x. Status: holds; "Hauptdefinition" would be a gap, for no side definition is given, while "hiermit" (with the chain just defined) is what the formula does.
Reconstruction. If the formula holds, let s0 = x and s(n+1) the Y-successor of s(n) as long as there is one. The set of these things contains x and is closed under Y, so it is everything: finite if the sequence stops or runs into a cycle, countably infinite otherwise. Conversely a domain numbered 1..n or 1,2,3,... without repetition satisfies it with Y the relation "next". Y need not be total; so finite domains are included ("hoechstens"). With "Umkeind", totality and "x has no predecessor" added one gets "countably infinite", p. 120.

S5 (r10). "Anzahlen als Eigenschaften von Praedikate": cardinal numbers are properties of predicates (Frege, Russell, Hilbert and Ackermann ch. IV). E.g. "one": (Ex)(y)(A(y) ~ y = x). A number is thus of the next higher type. Status: remark, holds.

S6 (r11). Underlined heading "... formeln", then "Entsprechende Verallgemeinerung". The first word is not certain (transcription: Urleitungsformeln with query). Status: gap. The subject is clear from S5 and S7: formulas with variables whose arguments are predicates.

S7 (r12, struck). "Noch hoehere Stufen": (X)(X(A) -> X(B)) with a German X as variable for properties of predicates: A and B have the same properties. "Einsetzung fuer" and half a sign, broken off. Status: holds as definition of the identity of two predicates, exact counterpart of (X)(X(a) -> X(b)).

S8 (r13-r15). M(A) -> M(B); A(a) -> B(a), not-A(a) -> not-B(a); (x)(A(x) ~ B(x)). Status: holds as a proof of: (German X)(X(A) -> X(B)) implies (x)(A(x) ~ B(x)). Reconstruction: drop the quantifier, M(A) -> M(B) for an arbitrary property M of predicates. Substitute for M(C): "C(a)". Then A(a) -> B(a). Substitute for M(C): "not C(a)". Then not-A(a) -> not-B(a), so B(a) -> A(a). Together A(a) ~ B(a), and (x)(A(x) ~ B(x)). The converse, from equal extension to M(A) -> M(B), is an axiom of extensionality and is not derivable from the rules; the text does not claim it. The sign struck out in r13 before M(B) is unread.

S9 (r16-r18). Further subjects by catchword: Dedekind cut (the sign S of p. 124, numbers as cuts), numbers of the second number class, well-ordering, axiomatics, isomorphism. Status: programme, no assertion. Reconstruction of two of them in his notation. Well-ordering: Ord Y & connexity & (U)[(Ex)U(x) -> (Ex)(U(x) & (y)(U(y) -> x = y v Y(x,y)))]. Isomorphism of two systems (A) and (B): (EY)[one-one correspondence Y & (x)(y)(u)(v)(Y(x,u) & Y(y,v) -> (A(x,y) ~ B(u,v)))].
