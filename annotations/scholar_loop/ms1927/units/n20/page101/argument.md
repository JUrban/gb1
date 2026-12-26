# Page 101 (his 107): second number class; the recursion schema becomes dispensable (first half)

S1 (r01) `holds`. With the notions of p. 106 the theory of well-ordering, and that of the numbers of the second number class, can be founded: the latter are represented by functions f(a,b) that well-order sets of numbers.

S2 (r02-r03) `holds`. An independent formalization of the numbers of the second class (primitive, not coded by functions) is also possible.

S3 (marginal box r04, r06, r07.1-7, r08; after correction) `holds`. Possibility of postulating a well-ordering *of the functions* axiomatically, relation "precedes". Then, as with the numbers, the axiom of equality of choice can be dispensed with, and the variables for function-functions are not needed either.
 Reason (reconstructed from p. 98): eps_f A f can be required to be the first f with A f; two equivalent predicates have the same first element, so equality of choice is provable. The object of the well-ordering and the last clause were missing in the reading. The end of the box is cut off by the photograph.

S4 (r05, r07) `holds`. New topic: dispensability of the recursion schema.

S5 (r07-r11) `holds`. Case function phi(a,b,u,v) with a=b -> phi=u and a!=b -> phi=v. Consistency proof easy: for numerals the value is decided by comparing a and b.

S6 (r12-r13) `holds`, as a goal. For given a, b (German): (Ef)(f(0)=a & (x)(f(x')=b(f(x),x))).

S7 (r14-r16) `holds`. Finite version. A(f,n) :<-> f(0)=a & (x)(x<n -> f(x')=b(f(x),x)); consider (Ef)A(f,n).

S8 (r17-r22) `holds`. Base. g0(x) := phi(x,0,a,0). Then g0(0)=a, and x<0 is never true, so A(g0,0); hence (Ef)A(f,0).

S9 (r23-r27) `holds`. Step function. g_{f,n}(x) := phi(x,n',b(f(n),n),f(x)). From the axioms for phi:
 x != n' -> g(x)=f(x);  g(0)=f(0) as 0 != n';  g(n')=b(f(n),n)=b(g(n),n), the last because n != n' gives g(n)=f(n).

Remark. "<" was introduced on p. 116 through delta(a,b), which was itself defined by recursion. If the schema is really to disappear, < or delta must be kept as primitive with its axioms (or defined with function quantifiers). The page does not say so.
