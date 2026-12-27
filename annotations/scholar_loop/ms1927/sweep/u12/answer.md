# Item 12 (unit n09): R110, R112, R125

**Item.** Settle R110 (p. 54, r06-r08), R112 (p. 54, r11-r13) and R125 (p. 57, r19).

**Outcome.** R110 is an axiom; R112 and R125 are proved by hand. No reading is at stake. Knn: checks in checks/run_all.py.

## R110: axiom 5)

"There is a set which contains the null set and, with x, also x+(x)." The page calls it an axiom: nothing to prove.

Side remark: every such set is infinite, even without foundation. Put n0 = null set, n(k+1) = nk+(nk). By induction each nk is transitive and not a member of itself (if n(k+1) were in n(k+1), then nk would be in nk). So the nk are pairwise different (K01).

## R112: with choice every set can be well-ordered

Used: uniqueness, 1a, 1b, 2) separation, 3) union, 4) power set (p. 53) and 6) for disjoint **non-empty** sets (the repair of R113; as printed, 6) is false). Not 5).

**1. Choice function.** Let S be the set of non-empty subsets of m, and U the union of m and T(m). For x in b in S the pair (b,x) = {{b},{b,x}} is built by 1b and lies in T(T(U)). Separation gives the sets b* = {(b,x) : x in b} and the set of all b*. The b* are non-empty, and disjoint because a pair determines b. Axiom 6) gives a set of representatives R with exactly one element in each b*. So f(b) = the x with (b,x) in R is in b (K02).

**2. The chain (Zermelo 1908).** For a subset A of m let A' = A without f(A), and the null set's A' be itself. Call a set F of subsets of m *closed* if it contains m, contains A' with A, and contains the intersection of every non-empty part of F. T(m) is closed. Let K be the intersection of all closed F. K is closed (K07).

**3. K is totally ordered by inclusion.** Let G be the members of K comparable with every member of K. We show G closed, so G = K.
- m is in G.
- Let D be the intersection of members Ci of G, and A in K. If some Ci is within A, so is D; otherwise A is within every Ci, so within D.
- Let C be in G and not empty (else C' = C), and H = {A in K : A within C', or C within A}. H is closed:
  - m is in H.
  - Intersections: if one member is within C', so is the intersection; otherwise all contain C.
  - A within C': then A' is within C'.
  - A = C: then A' = C'.
  - C properly within A: A' is in K, hence comparable with C. If A' does not contain C, then A' is properly within C, properly within A. Then A minus A' would hold two different things (one of A minus C, one of C minus A'), but it is only {f(A)}. So C is within A'.

So H = K: every A in K is within C', or contains C and therefore C'. Hence C' is in G (K03, K04).

**4. The order.** For non-empty B within m let C(B) be the intersection of all members of K containing B, and e = f(C(B)). C(B) is in K. e is in B: otherwise B lies within C(B)', which is in K, so C(B) would lie within C(B)', which lacks e.

Let R(x) = C({x}); then f(R(x)) = x. Now R(e) is within C(B). If properly, then C(B) is not within R(e), so by step 3 (H for C = C(B)) R(e) would be within C(B)', which lacks e. So R(e) = C(B), which contains B (K05).

Define x <= y as: y is in R(x). These pairs form a set, by separation.
- Reflexive: clear.
- Transitive: y in R(x) gives R(y) within R(x).
- Antisymmetric: each in the other's R gives R(x) = R(y), so x = f(R(x)) = f(R(y)) = y.
- Every non-empty B has the first element e, since B lies within R(e). Applied to {x,y} this gives totality.

So m is well-ordered (K06). The programs test finite sets only; the general case rests on this argument.

## R125: the further laws do not come from the definitions alone

Claim: a+b = b+a, ab = ba, (a+b)c = ac+bc, as general laws, cannot be derived from the definitions of sum and product (r03-r10).

**Model.** Take all non-empty words in two signs x, y. Read 1 as x and "append 1" as appending x. a+b is a followed by b; a·b puts a for every sign of b. For all words:
- a+1 = a1 and a+(b1) = (a+b)1, since joining words is associative;
- a·1 = a and a·(b1) = a·b + a, since replacement goes sign by sign.

Successor is one-to-one and 1 is no successor. So the recursion form of the definitions holds; only induction fails (y is not reached from 1). The laws of r12, r15, r17 hold too, for the same two reasons (K08, K09).

**The three laws fail** (K10-K12):
- y+1 = yx, but 1+y = xy;
- 1·y = x, but y·1 = y;
- (x+y)·xx = xyxy, but x·xx + y·xx = xxyy.

Hence no derivation by substitution and equals from the definitions yields any of them, even with the three directly seen laws added. Something using how numerals are built is needed (pp. 58-59).

**Limit.** Each instance with given numerals is still settled by writing out both sides (K13). This is no fault of the page.

## Table

R112 and R125: "stated, proof supplied by a reader". R110 unchanged. Nothing remains open.
