# u05: proofs for R054, R057, R059

**Item.** Prove or refute three claims of pages 22, 25. All are proved; no reading is at stake.

## R054 (22 r00-r06): (all x. ~P(x)) | (ex x. P(x))

Proof in natural deduction (checked line by line, K01): take `ex x.P | ~ex x.P` (excluded middle). Case 1: or-introduction. Case 2: from P(a) get `ex x.P`, contradiction, so ~P(a); a is arbitrary, so `all x.~P`. K02 decides it too.

Excluded middle is assumed, not derived from less: the page ties the alternative to a definite totality. With a growing domain it can fail although P is decided (K03).

## R059 (25 r13-r15; definitions and axioms: pages 12-14, running text)

A pair (p,m) is the positive rational p/m. A normal set M is nonempty, not all, has no greatest element and is closed downward. So it is closed under equal pairs. M+N = {x+y}, MN = {xy} (x in M, y in N), **all pairs equal to these counted**. M<N iff M is a proper subset of N; (r) = {s<r}. Sign for sign the statement is false (K04; faults S06, S07).

- **Sum, product normal.** Nonempty. If u outside M and v outside N, then u+v, uv are outside. A larger x gives a larger x+y, xy. Downward: for w<x+y take s=wx/(x+y), t=wy/(x+y); for w<xy take s=w/y, t=y (K05, K06).
- **1) laws.** Associative and commutative because rationals are. M(N+P) lies in MN+MP trivially. Conversely x1y+x2z <= max(x1,x2)(y+z), and M(N+P) is closed downward (K07).
- **Order.** Downward closed sets are comparable by inclusion.
- **2) M+N differs from M.** w in M: take y in N below w; w=(w-y)+y. Take y in N; by Archimedes the sequence x0+ky (x0 in M) leaves M; its last member x in M has x+y outside M (K08).
- **3) M properly in N: M+X=N.** X = {z>0 : a+z in N for some a outside M}. X is normal: take b in N outside M and b'>b in N, then b'-b is in X; z is bounded by any bound of N; closure is clear; a larger member of N gives a larger z. M+X lies in N: x<a, so x+z<a+z. Conversely let w in N. If w is in M, take small d in X, d<w; w=(w-d)+d. If not, take w'>w in N, h=(w'-w)/2, x0 in M below w, x the last x0+kh in M, a=x+h, z=w-x>0. Then a+z=w+h<w', so z is in X, and w=x+z (K09). Not both directions, by 2).
- **4) unit E=(1).** xe<x for e<1; and w in M is x(w/x) with x>w in M.
- **5) inverse.** X = {z : zu<1 for some u outside M}, normal (bounded by 1/x0; a larger z exists below 1/u). MX lies in E since x<u. For w<1 take x0 in M, h<x0(1/w-1), x the last x0+kh in M, u=x+h, z=w/x. Then zu=w(1+h/x)<1 and xz=w (K10).
- **6)** Take an integer k above some u outside M. Then M lies properly in (k); apply 3).
- **7)** For a normal set S put M=S. (r) is properly in S iff r is in S (closure one way; the other way S has s>=r). So the pairs of S are exactly those with (m/n)<M (K11).

## R057 (25 r03-r05): consistency of geometry reduces to arithmetic

"Arithmetic" here is the theory of real numbers (needed for continuity). The page names no axiom list; I take Hilbert's *Grundlagen* and interpret it in R^3.

Points are triples; lines and planes are solution sets of linear equations; B between A, C means B=A+t(C-A), 0<t<1; segments are congruent if lengths agree; angles if cosines u.v of the unit direction vectors agree.

- **Incidence I1-8:** linear algebra. Two planes with common point P: if n1 x n2 is not 0, P+n1 x n2 is common too; else the planes coincide (K13).
- **Order II1-3:** properties of the parameter t. **Pasch:** in the plane ABC the line is f=0, f affine; f(A), f(B) have opposite signs, f(C) is not 0 and differs from exactly one (K16).
- **III1:** B'=A'+|AB|u. **III2:** equality. **III3:** lengths add (K15). **III4:** with u along the ray and n the unit normal to u in the plane toward the given side, the ray is cu+s n, s=sqrt(1-c^2)>0, and no other (K14). **III5:** law of cosines gives BC=B'C', then the cosine at B (K12).
- **IV:** in a plane, exactly one line through A has the direction of line a; any other direction solves a 2x2 system, so meets a.
- **V1:** Archimedes in R.
- **V2 (line completeness):** let a larger line system keep order, congruence, III1-3 and V1, with a new point P. By V1, P lies between old points; bisection gives nested old intervals of length n/2^k around P and a real limit T, T not P. So TP is shorter than every n/2^k. Then no number N of copies of TP exceeds the unit segment (choose Nn<2^k), contradicting V1.

So if analysis is consistent, so is the geometry. The charge of circularity is a remark about method, not a further theorem.

## Status

R054, R057, R059: **stated, proof supplied by a reader**. The programs check the R054 derivation and the geometric identities and sign cases; for R059 they only sample the witnesses (K05-K11). The general steps, V2 in particular, rest on these arguments. Pages 12-14: running text only, no photograph.
