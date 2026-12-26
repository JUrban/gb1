# Commentary on pages 99-102 (Bernays's pages 104, 106-108)

Page 117 (his 105) belongs between pages 99 and 100. I write x for a bound variable where he reuses a; A(...) for his German A. "Reconstructed" marks what the page does not say.

## 1. Quantifiers from the choice function (p. 99 r01-r03)
With A eps_a(A a) <-> (Ea)A a and A eps_a(not-A a) <-> (a)A a the calculus of quantifiers, and that of descriptions, is contained in the calculus of the choice function. The derivation of axioms and rules is on p. 114.

## 2. Consistency with one epsilon (p. 99 r05-r22)
Assumption: a single eps_a A a occurs, for one formula A(a). Initial formulas that contain it, for terms t = a, b, ..., k:
 (1) A(t) -> A(eps); (2) eps != 0 -> A(eps); (3) A(t) -> eps <= t.
1. Remove free variables as before (r11).
2. Replace eps everywhere by 0 and reduce (r13). (2) and (3) are true. If every instance of (1) is true, the whole figure consists of true formulas (r13-r14).
3. Otherwise some instance of (1) is false: for a numeral z, A(z) is true and A(0) false (r15-r16).
4. Search 0, 1, ..., z for the first z0 with A(z0) true; z0 != 0 (r16-r18).
5. Replace eps by z0 and reduce again (r18). (1) and (2) are true, having the consequent A(z0) (r19).
6. (3): if t reduces to z1 with A(z1) true, z1 does not precede z0, so z1 is z0 followed by strokes, perhaps none, and delta(z0,z1)=0 (r19-r22).
Hence the end formula is true and cannot be 0 != 0.
Condition used silently: the truth value of A(z) does not change with the replacement. P. 117 states it (this epsilon does not occur in A) and names the difficulties with several, nested epsilons. The argument is finite: only numerals up to z are inspected.

## 3. Choice for functions; well-ordering (p. 100)
Definitions and axioms:
- A g -> A(eps_f A f); (g)(A g <-> B g) -> (a)((eps_f A f)(a) = (eps_f B f)(a)). The second is dispensable for numbers (p. 98).
- An ordering of a set of numbers: f(a,b) = 0 if a or b is not a member; for members f(a,a)=1, f(a,b)=2 if a precedes b, 3 if a follows b. A set: a function with values 0 and 1.
- h is a segment of f, A(h,f): h(a)=1 -> f(a,a)=1; h(a)=1 & f(a,b)=3 -> h(b)=1.
- f is a well-ordering: (h){A(h,f) & (Ea)(h(a)=0 & f(a,a)=1) -> (Ea)(b)(h(b)=0 & f(b,b)=1 <-> f(a,b)=1 v f(a,b)=2)}.
In words: on every proper segment follows a first element. The properness clause was forgotten at first and inserted; the struck rows show this. The laws of order for f are presupposed, not formalized. Reconstructed: the condition is equivalent to "every non-empty subset has a least element" (take as h the members before all elements of the subset).

## 4. Second number class (p. 101 r01-r08)
The numbers of the second class are represented by well-ordering functions of sets of numbers; a direct formalization is also possible. The marginal box, as now read: one can postulate axiomatically a well-ordering of the functions, with a relation "precedes"; then, as with the numbers, equality of choice need not be an axiom, and the variables for functions of functions are not needed either. The words "of the functions" and the whole last clause were missing in the reading. Reconstructed reason: let eps_f A f be the first f with A f and repeat the proof of p. 98.

## 5. The recursion schema is dispensable (p. 101 r05 - p. 102 r22)
Auxiliary function (r09-r11): a=b -> phi(a,b,u,v)=u; a!=b -> phi(a,b,u,v)=v; consistency "easy".
Goal (r12): for given a, b: (Ef)(f(0)=a & (x)(f(x')=b(f(x),x))).
Let A(f,n): f(0)=a & (x)(x<n -> f(x')=b(f(x),x)) (r14-r16).
1. g0(x)=phi(x,0,a,0); g0(0)=a; A(g0,0); (Ef)A(f,0). (p. 101 r17-r22)
2. g(x)=phi(x,n',b(f(n),n),f(x)). x!=n' -> g(x)=f(x); g(0)=f(0); g(n')=b(f(n),n)=b(g(n),n). (r23-r27)
3. f(0)=a -> g(0)=a. (p. 102 r01)
4. x<n -> x'<n' -> g(x')=f(x') & g(x)=f(x). (r03-r04)
5. x<n -> (f(x')=b(f(x),x) -> g(x')=b(g(x),x)). (r05)
6. (x<n -> f(x')=b(f(x),x)) -> (x<n' -> g(x')=b(g(x),x)), using x<n' -> x<n v x=n and line 2. (r06-r09)
7. A(f,n) -> A(g,n'). (r10-r11)
8. (Ef)A(f,n) -> (Ef)A(f,n'), from A(g,n') -> (Ef)A(f,n'). (r14-r16)
9. (Ef)A(f,n) by induction, n free. (r16-r17)
10. He substitutes a' for n, drops the premise a<a', and states the goal. (r18-r21)
11. With B(f) for the matrix of the goal, eps_f B f is the recursion function. (r21-r22)

### Two slips of the writer
- r12 of p. 102 has (Ef)A(f,n) -> A(g_{f,n},n'), with f bound on the left and free on the right. Harmless: r14-r16 contain the correct order.
- Line 10 does not follow. The a of a' is the variable bound by (a) in A(f,n); the substitution captures it. Line 9 gives for each n a function that may depend on n, not one function for all n. The ink is unambiguous (a' and a<a' are both clear, and the phrase is underlined).
Repair (reconstructed): two functions satisfying A for n and m agree up to the smaller of them (induction); put f_n = eps_f A(f,n) and F(x)=f_x(x); then F(0)=a and F(x')=f_{x'}(x')=b(f_{x'}(x),x)=b(F(x),x). The theorem stands.

### A dependence not mentioned
x<n is delta(n,x)!=0, and delta(a,b) was introduced by the recursion schema (p. 116). To eliminate the schema altogether, < or delta has to be primitive with its axioms, or defined with function quantifiers.

## 6. Connections
Used from earlier: pp. 82-83 (schema and the promise redeemed here), 86-91 (reduction), 98 and 116 (minimal choice, delta), 117 (function variables). The text breaks off after p. 102; nothing later in the folder uses it. Known sources (my recognition): section 2 is the Hilbert-Ackermann substitution method in its simplest case; section 5 is Dedekind's theorem on definition by induction, whose proof has the uniqueness step that is missing here.

## 7. Open
- p. 101 r06.1: "postulate" is probable, the stem before it is unexplained; the end of the row above is cut off.
- p. 101 r08, last line: read from its outlines; the final word is cut off after its first stroke, so its second half is a conjecture from p. 117.
- p. 99 r05.10: ending of the infinitive not written clearly.
A photograph including the right margin of p. 101 would settle the first two.
