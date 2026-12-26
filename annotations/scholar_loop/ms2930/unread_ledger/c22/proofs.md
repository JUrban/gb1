# The arguments of pages 89, 90, 92, 93

## Page 89: sets as the meaning of logical functions
Let φ, ψ be the sets of the things for which Φ, Ψ hold.
1. Negation is the complement (r00, L01); conjunction the intersection, disjunction the union (r02, L02).
2. (x)(Φ(x) → Ψ(x)) is true iff φ ⊆ ψ (r03–r04, L03; the formula was unread).
3. (x)(Φ(x) ~ Ψ(x)) is true iff φ = ψ (r05–r06, L04).
4. A function of two arguments is a set of pairs, for example < (r07–r10, L05); (x)(Ey)Φ(x,y) is true iff every
   thing is a first element of a pair (r11–r13, L06).
5. F valid ⇒ not-F not satisfiable; F satisfiable ⇒ not-F not valid (r18–r19, L07, L08).  Remark on decidability: L09.

Verdict: *complete with the change of L03*.  The remark at the right of r13 and the formula at the right of r04 have
no tokens and are not part of these steps.

## Page 90: from axioms to a single formula
1. Validity depends on the domain (r02–r03, L10).
2. Basic predicates of the example (r05, L11, was unread); equality axioms (r06–r10, L12–L16).
3. For axioms without free variables: A₁, …, A_k give S iff A₁ & … & A_k → S is derivable (r15–r18, L17); the proviso
   is needed (L18).
4. Replace the predicates by variables A, B, C, D: ask for validity of the implication (r19–r23, L19).
5. Completeness and the reach of the calculus are remarks (r25–r26, L20, L21).

Verdict: *complete with the change of L11*, for consequence in place of derivability.  Two observations, neither an
error of reading:
* r06–r10 have free variables; the proviso of r18 applies to them only after closing (done on p. 92 r17).
* once = is a mere variable D (r23), r06–r10 do not give its symmetry: on two things take A, B, C empty and
  D = {(0,0), (1,1), (0,1)} (last line of `checks/run_all.py`).  An axiom for exchange in = itself,
  x = y → (x = z → y = z), is not among the rows of this page.

## Page 92: the simplest case, and the two ways
1. Free variables may be bound by universal quantifiers (r01–r02, L22).
2. (x)(y)(z)A(x,y,z), A without quantifiers, is valid iff A(1,2,3) is a tautology (r03–r05, L23).  The page gives the
   criterion by the formula only; the example is on p. 93.
3. First way, by sets: empty, not empty, complement empty, complement not empty (r12–r13, L24).
4. Second way, by axioms: signs of the example (r16, L26, was unread); closed axioms; the implication (r17–r19, L25).
5. Dependence = validity (r20, L27); independence, and by the line below probably consistency, = satisfiability
   (r21, L28, L29; the unread sign is the brace).

Verdict: *complete with the changes of L26 and L29*.

## Page 93: examples
**A.** (x)(y)(A(x,y) & B(x) → A(x,y)) is valid.  Put 1, 2 for x, y (r04, L31); a tautology (r05, L32); hence with free
variables (r06, L33), hence the formula (r03, L30).  *Complete as read.*

**B.** (Ex)A(x) → (x)A(x) is not valid.  Equivalent to (x)¬A(x) ∨ (y)A(y) (r09, L35) and to (x)(y)(¬A(x) ∨ A(y))
(r10, L36); ¬A₁ ∨ A₂ is no tautology (r11, L37); Φ(1) true, Φ(2) false refutes it (r12, L38, L34).  *Complete as read.*

**C.** (Ex)(Ey)A(x,y) is valid iff A(1,1) is a tautology.  Necessary: functions with the same value for all arguments
(r14–r16, L39).  Sufficient: then (x)A(x,x), (Ex)A(x,x), (Ex)(Ey)A(x,y) are valid (r17–r18, L40, L41).
*Complete as read.*

**D.** Example: (Ex)(Ey)(¬A(x) ∨ A(y)) (r19, L42), equivalent to (Ex)¬A(x) ∨ (Ey)A(y) (r20, L43), to
¬(x)A(x) ∨ (Ex)A(x) (r21, L44) and to (x)A(x) → (Ex)A(x) (r23, L45).  *Complete as read.*
