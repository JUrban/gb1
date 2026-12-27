# Item 11 (unit n08, pages 50-53): R099, R101, R102, R103, R106, R107

**Item.** Prove, refute, or classify the six results.

**Outcome.** Partly. R099, R102, R107: nothing to prove. R101, R103: proved by hand, in the sense stated below. R106: not reached for the system with infinity; proved for the axioms on page 53. No reading is at stake. Checks K01-K16 test calculations and small cases; general steps rest on the arguments here.

**Setting.** Numbers are positive integers. "Admitted" relations are those written with Seq, =, and the recursive + and · (page 55), the logical signs and number quantifiers. They are countably many. (x,y) stands for x/y.

## R099 (050 r08-r13): a definition

S(R): some pair; not every pair; closed downwards; no greatest. Side lemma: the R with S are exactly the sets x/y<c, c>0. Let R(x,y) and u/v=x/y. There is a greater (x',y') in R; (u,v) is below it, so R(u,v) (K01, K02). Hence D = {x/y : R(x,y)} is a set of positive fractions, not empty, not all, closed downwards, without greatest member, and D = {q<c} with c = sup D. The converse is immediate (K03).

## R101 (050 r22 - 051 r04)

V(x,y): (ER)(P(R) & S(R) & R(x,y)).

1. **Form.** It binds a relation variable, which no admitted expression does, whatever the basic relations. The page gives this reason (051 r01-r04).
2. **Not for every P** (K04). If P holds of one admitted real R0 only, V is equivalent to R0.
3. **For some P, in every countable delimitation containing the rational cuts.** A cut x/y<p/q is x·q<y·p, admitted. For c>0 let P hold of the rational cuts below c. Then V is x/y<c (K05). There are uncountably many c and countably many expressions, so for some c (all but countably many) V is equivalent to no admitted relation.
4. **A written example.** Take A(x) from R103, t_n = sum over k<=n of 4^-k[A(k)], and let P(R) say: R is the cut of some t_n>0. Then V is the cut of c = sum of 4^-k[A(k)], and c>0 since A is true somewhere. A(k) holds iff V holds of t_(k-1)+4^-k/2 (K06: the tail is at most 4^-k/3). If V were admitted, this recursion would make A admitted, which R103 excludes.

So the statement is right about the defining expression, and about membership for suitable P. It is wrong if meant for every P (as S15 says).

## R102 (051 r05-r10): an axiom

(EP)(x)(A(x) <-> P(x)) and its two-place form. Nothing to prove.

## R103 (051 r11-r15)

**First horn: fixed basic relations (finitely many, arithmetical, as above).** The axiom is false.

- Code the admitted formulas so that parts have smaller codes. Let a(x) code the assignment giving x to every variable.
- Cl(R,e): for all d<=e coding formulas and all assignments s, R(d,s) holds iff the clause for the main sign of d says so (atoms by the basic relation; not, and, etc. by R at the parts; quantifiers by R at the part with changed assignments). This uses only number quantifiers and R (standard arithmetisation).
- (i) Some admitted R satisfies Cl(R,e): the finite disjunction over d<=e of (number = d and formula d holds of s).
- (ii) Every R with Cl(R,e) agrees with truth for d<=e, by induction on d (K07, small case).
- Put A(x): not (ER)(Cl(R,x) & R(x,a(x))). Only x is free; R ranges over admitted relations.
- Suppose P is admitted, with code e, and (x)(A(x) <-> P(x)). By (i), (ii), the (ER) at e says that P(e) is true. So A(e) <-> not P(e), against A(e) <-> P(e). (K08.)

The relation form fails too: an R equivalent to A(x) would give the admitted predicate R(x,x). So the enumeration can be expressed, which was open.

**Second horn: a demand on the basic relations.** The axiom says of itself that the extension of every such A already belongs to an admitted predicate; so what logic was to produce is presupposed. By the first horn no finite arithmetical base satisfies the demand. It does not force *all* relations: by Löwenheim-Skolem (cited, not proved here) a countable class closed under all these expressions exists. Finite domains force a full range (K09).

## R106 (052 r19 - 053 r04)

Code a finite set of codes a1,...,an by the number 2^a1+...+2^an; m in n iff bit m of n is 1. Each finite set of numbers has exactly one code. Hence uniqueness holds; 0 gives 1a; a+(x) is a+2^x; the part of a with any property, parameters included, is a code (2); the union (3) and the set of all subsets (4) are finite, so coded (K10-K14). Therefore uniqueness and 1a-4, which embody the two restrictions, have a model and yield no contradiction, granted arithmetic. In it Russell's part of a is not in a (K15).

**Not reached:** that the restrictions avoid the paradoxes once the axiom of infinity is added (page 54), as analysis requires. By Gödel's second theorem the system cannot prove its own consistency, if it is consistent.

## R107 (053 r05-r24): axioms

Nothing to prove. By the model above they hold together, in all finite sets.

## Table

R101: stated, tested only -> proved on the page with a repair ("does not belong" holds of the expression, or for suitable P). R103: stated, tested only -> stated, proof supplied by a reader. Others unchanged.
