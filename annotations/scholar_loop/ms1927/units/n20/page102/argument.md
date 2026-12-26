# Page 102 (his 108): the recursion schema becomes dispensable (second half)

Notation as on p. 101: A(f,n) is f(0)=a & (x)(x<n -> f(x')=b(f(x),x)); g is g_{f,n}. The page writes a for the bound x.

S1 (r01) `holds`. f(0)=a -> g(0)=a.
S2 (r03-r04) `holds`. x<n -> x'<n', hence x' != n' and x != n', hence g(x')=f(x') & g(x)=f(x).
S3 (r05) `holds`. x<n -> (f(x')=b(f(x),x) -> g(x')=b(g(x),x)).
S4 (r06) `holds`. (x<n -> f(x')=b(f(x),x)) -> (x<n -> g(x')=b(g(x),x)).
S5 (r07, r09) `holds`. The conclusion can be strengthened to x<n', since x<n' -> x<n v x=n and for x=n we have g(n')=b(g(n),n) (p. 101 S9).
S6 (r10-r11) `holds`. Put (x) before both sides; with S1: A(f,n) -> A(g_{f,n},n').

S7 (r12) `conflict`, kept as written. "(Ef)A(f,n) -> A(g_{f,n},n')": f is bound on the left and free on the right, so the rule for (Ef) does not apply. Correct order: A(f,n) -> A(g,n') -> (Ef)A(f,n'), and only then bind f on the left. All pieces for this stand on the page (r11, r15).

S8 (r14-r15) `holds`. A(g,n') -> (Ef)A(f,n') for a free function variable; put g_{f,n} for it.
S9 (r16) `holds` (from S6 and S8). (Ef)A(f,n) -> (Ef)A(f,n').
S10 (r16-r17) `holds`. With (Ef)A(f,0) induction gives (Ef)A(f,n), n free.

S11 (r18-r21) `conflict`, not caused by the reading. He puts a' for n; then the premise a<a' is always true and is dropped, giving (Ef){f(0)=a & (a)(f(a')=b(f(a),a))}. But a is the variable bound by (a) inside A(f,n): the substitution captures it. What S10 allows is only: for every m there is an f, *depending on m*, that satisfies the equations below m.
 Repair (reconstruction, not on the page), with the means already available:
 (i) uniqueness: A(f,n) & A(h,m) & x<=n & x<=m -> f(x)=h(x), by induction on x;
 (ii) f_n := eps_f A(f,n), so A(f_n,n) by S10 and the choice axiom;
 (iii) F(x) := f_x(x). Then F(0)=a and F(x') = f_{x'}(x') = b(f_{x'}(x),x) = b(f_x(x),x) = b(F(x),x).
 So the theorem is right.

S12 (r21-r22) `holds` (given S11). With B(f) for the matrix: (Ef)B(f), and by the choice axiom B(eps_f B f): the function defined by recursion is eps_f B f.
