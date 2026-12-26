# Proofs of pages 50-53

"Mine" marks steps that are not on the page.

## 1. The upper bound of a set of reals is the union (page 50)

**Definition** (r05-r14). Write (u,v)<(x,y) for uy<vx (L04, L05; < is expressible with +, L02). S(R) holds iff
1. (Ex)(Ey) R(x,y) (r08); 2. (Ex)(Ey) not R(x,y) (r10, prefix by ditto marks, L06);
3. R(x,y) and (u,v)<(x,y) give R(u,v) (r12, L07); 4. R(x,y) gives some (u,v) in R with (x,y)<(u,v) (r13, L08).
Cuts satisfy the four (L03). Equivalent relations have S together (r06, L10).

*Mine:* R depends on the fraction only (L09). Let R(x,y) and u/v=x/y. By 4 there is a greater pair in R; (u,v) is smaller than it; by 3 R(u,v).

**Theorem** (r17-r20). Let P be a predicate of relations, true of some R0 with S(R0), and let B with S(B) contain every R with P(R) & S(R). Then V(x,y): (ER)(P(R) & S(R) & R(x,y)) is the least upper bound.
- a. V is the union: r18-r19 say in words what r20 says in signs (L12).
- b. *Mine* (the page only asserts the theorem; L13): 1 from R0; 2 since V lies in B; 3 and 4: V(x,y) holds by some R, apply 3 or 4 of that R.
- c. Every such R lies in V; V lies in every bound C, since V(x,y) gives R(x,y) for some R, hence C(x,y) (L13).
- "& S(R)" is needed as soon as P holds of a relation that is no real (L14).

Verdict: *complete as read*, with b and c supplied and with the presupposition "non-empty and bounded", which page 50 does not repeat. Without it the union can violate 1 or 2.

## 2. V leaves the admitted relations (page 50 r22 - page 51 r04)

- a. The admitted relations bind number variables only; V binds R (L15, L17).
- b. For any class K of admitted relations V is formed by quantifying over K (L16).

Verdict: *gap at step b* if the claim is that V is not equivalent to any admitted relation. The form of V shows only that membership is not secured. It is secured when K is closed under the unions in question, for instance if K contains all relations. That V is in fact undefinable for some P is not shown on the page (L42). The assertion of r04, that the formalism is extended, is about form and stands.

## 3. The dilemma of reducibility (page 51)

Axiom (r07, r08; L18, L19); A must not contain the bound P (r09-r10, L20). Used for V it gives an admitted relation equivalent to V, which is the bound (*mine*, L21).
- a. First horn (r11-r12), only the word on countability is on the page. *Mine:* let D(n,x) enumerate the predicates formed from fixed basic relations. A(x): not D(x,x) agrees with no D(n,.), since at x=n one would have D(n,n) iff not D(n,n) (L22). If A is expressible, the axiom fails.
- b. Second horn (r13-r15): a range for which the axiom holds for all A is already full (L23 for finite domains).

Verdict: *gap at step a*: that D itself can be expressed is needed and not said. The page claims only that the axiom is not to be expected, which is weaker.

## 4. The insertions for ms 45 (page 51 r17-r21, page 52 r02-r07)

Induction formula: true on number segments, not a logical truth (L24). Equivalence of predicates = same extension (L26, L11). One-ness formula = exactly one thing (L27). Two-ness is left as an exercise. Verdict: *complete as read*.

## 5. The guiding idea (page 52 r16 - page 53 r04)

- a. If the things not in themselves form a set r and r is a thing, x=r gives a contradiction; if r is not among the things there is none (r16-r18, L28).
- b. Restriction 1: from a set a one gets only b = {x in a: x not in x}; then b is not in a (L29). It is the axiom of separation (L30).
- c. Restriction 2. *Mine:* suppose all sets could be united to s. By 1b each thing lies in some set (x in x, or x in x+(x)), so s contains everything, and separation from s gives the r of step a (L31).

Verdict: *complete as read* for what is refuted; "are enough" (r19) is not proved and cannot be here (L43).

## 6. The axiom system and the two descriptions (page 53)

The remark on Zermelo (r06): *complete with the change of L32*.
- Identity cannot be formed from El alone (r09-r10, L33); with the axiom of uniqueness it could be defined.
- eps_x P(x), eps_y R(x,y) name the thing that is determined (r10-r13, L34).
- Uniqueness (margin box, L41). Axioms 1a, 1b (L37), 2 with parameters (L38), 3 (L39), 4 (L40): true of the hereditarily finite sets, as far as tried.
- Null set (r21, r25 left): a exists by 1a; separate by a property nothing has; unique by uniqueness (L35). The existence step is *mine*.
- Set of all subsets of x (r22-r23, r25 right): the right side says "z is a subset of x"; existence by 4, one only by uniqueness (L36).

Verdict: *complete as read*.

## Against the lecture account

No calculation contradicts it. Its sentence that V does not belong to the relations formed "however the boundary is drawn" should be taken in the sense of 2b, not as undefinability for every class (L16).
