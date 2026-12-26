# Proofs of pages 34-38, with the ledger lines behind each step

"No countermodel up to k" is evidence for a step, not its proof; the short proofs added here are marked [R] (not on the page).

## 1. Dedekind, theorem 1 (p. 34)
**Statement.** Let phi map S one-one onto a proper part of S. Then there is a in S such that K, the intersection of all
sets that contain a and are closed under phi, satisfies the axioms of p. 5 with 1 := a, n' := phi(n).
1. r01-r02: S is a chain; the chain of a exists. L01, L02. [R: an intersection of chains is a chain.]
2. r08-r09: there is a with a != phi(b) for every b in S. L04. (No finite S satisfies the hypothesis: L03.)
3. r10-r12: put 1 := a, n' := phi(n). Axiom 1: phi is one-valued and K closed (L02; not mentioned in the text).
4. r13: axiom 3 from phi one-one. L05.
5. r14: axiom 2 from a being no image. **Half**: that a follows on none, yes; that it is the only such thing, no (L06).
   [R] If c in K, c != a, were no image of a thing in K, then K without c would be a chain containing a, against the
   minimality of K. L39.
6. r14-r15: induction, since K lies in every chain that contains a. L07.

**Verdict: gap at step 5** (uniqueness in axiom 2), closed by L39 from the property he names in step 6. The gap disappears
if axiom 2 is taken in the variant he describes on p. 5, with 1 as a distinguished thing.

## 2. Dedekind, theorem 2 (pp. 34, 38)
**Statement.** The totality S of all objects of thought is infinite.
1. r19: phi(a) := the thought of the object a. L10. As the letters stand on the paper a names the thought (L09, fails): the
   inserted letter is in the wrong place.
2. r20: phi is one-one: asserted. L43, not checkable.
3. r20-r21: the values are thoughts, some object is no thought, so the image is a proper part. L08; premise L44.
4. p. 38 r02-r04: a, the thought of a, the thought of that ... are all different. L35 (from steps 2 and 3).

**Verdict: complete as a deduction from its informal premises** (L43, L44, and that S is a set, L42; p. 40 attacks the last).

## 3. Frege, number of a concept (p. 35, p. 36 r01-r02)
1. Equinumerosity is an equivalence relation: L12 (used by the definition by abstraction, not said).
2. The property "equinumerous with B" is common to exactly the concepts of that number: L13.
3. Defect: different B, G give equivalent predicates; and different concepts can have one extension: L14, L11.
4. Repair: the extension of "equinumerous with B" is the same object for all of them: L15.

**Verdict: complete as read.**

## 4. The finite numbers (p. 36 r06-r21)
1. 0-numbered: not Ex P(x). L16.  1-numbered: Ex (y)(P(y) <-> y = x). L17.
2. Next: Ex (Q(x) & (y)(P(y) <-> y != x & Q(y))). L18, L19. To be taken as "for suitable P, Q of these numbers" (r20-r21).
3. F(m,n), "n follows m". L21. One-valued and one-one: L22 (presupposed by "the next number", not said).
4. Not every number has thereby a next one. L20 (countermodels in finite domains).

**Verdict: complete as read.**

## 5. The series and finite number (p. 36 r22 - p. 37 r11)
Phi(m,n) :<-> (P)[P(m) & (a)(b)(P(a) & F(a,b) -> P(b)) -> P(n)].  L23; both wordings give one relation: L25.
n finite :<-> Phi(0,n).  L26.
**Verdict: complete with the change of L24** (the minus at p. 37 r02.2 has to go; L40).

## 6. Every finite number has a next one (p. 37 r12-r18)
**Statement.** If Phi(0,n) and a is the number of {m : Phi(m,n)}, then F(n,a). L27.
The page only says that it can be proved. A proof [R], after the first reader, each lemma tested:
1. F is one-valued and one-one; 0 follows none. L22, L21.
2. F(n,b) implies: Phi(m,b) iff Phi(m,n) or m = b. L28.
3. No finite n has p with F(p,n) and Phi(n,p). L29.
4. n = 0: only 0 itself has Phi(m,0); its number 1 follows 0. L36.
5. Let F(n,a) with a the number of N(n) = {m : Phi(m,n)}. Then N(a) is N(n) with a added (2), a is not in N(n) (3), so by the
   definition of F the number of N(a) follows a. Since F is one-valued, a is the only number after n: the property is
   handed on by F. By induction (7. below) it holds for all finite n.
Then: next number := extension of "equinumerous with Phi(m,n)" as predicate of m: L30; {0,...,n} has n+1 members: L31; so
each finite number has a next one: L32.
**Verdict: gap at the theorem itself** (stated without proof). The statement survives all tests; step 5 uses silently that
numbers are things that can fall under predicates (L32).

## 7. Induction (p. 37 r20-r21)
E(0) and (a)(b)(E(a) & F(a,b) -> E(b)) give E(n) for finite n: put P := E, m := 0 in Phi(0,n). L33.
**Verdict: complete as read.**

## 8. Comparison (p. 37 r23-r25)
{n : Phi(m,n)} is the chain of m, if F(a,b) means b = phi(a). L34. **Verdict: complete as read.**

## 9. The infinite in Frege, and the doubt (p. 38)
1. {0} has number 1, {0,1} number 2, ...: L36. The number of the finite numbers is no finite number: L38.
2. A number exceeding all numbers would exceed itself: L37. That the procedure leads to one is only a question here (L45), and
   the contradiction is announced for pp. 39-40 (L46).
**Verdict: step 1 complete as read; step 2 not a proof and not meant as one.**

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. It could add that the uniqueness half of axiom 2 is missing
in the proof of theorem 1.
