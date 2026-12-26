The page finishes a derivation about the betweenness relation Zw and passes to formula variables with arguments.
Zw(x,y,z): a three-place relation of points; from r01/r02 a formula of the kind
a =/= b & ... & Zw(b,a,d) -> Zw(b,a,c) v Zw(c,a,d) (if a lies on the line between b and d, then c lies so that a
separates b from c or c from d).
r03: one member of the disjunction is brought negated into the premise (propositional calculus):
a =/= b & ... & Zw(b,a,d) & not-Zw(b,a,c) -> Zw(c,a,d). The bar has to stand over Zw(b,a,c), the arguments must be
those of r02, and the conclusion must be the remaining member Zw(c,a,d).
r04: Zw(a,b,c) & Zw(b,a,d) -> Zw(c,a,d), since Zw(a,b,c) excludes Zw(b,a,c) and gives a =/= b.
Then: to express the logical laws too one needs formula variables with arguments, A, A(b), ...; the equality axioms
become a = a and a = b -> (A(a) -> A(b)); substitutions for A(r): r = c, Zw(r,c,d), Zw(c,r,d) give the special
equality axioms r17, r19, r21.
