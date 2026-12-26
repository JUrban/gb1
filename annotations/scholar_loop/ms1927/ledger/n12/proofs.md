# The proofs of pages 066-069

Steps marked [mine] are not on the page. "L.." points to `ledger.tsv`.

## A. A prime above n (066 r14-r18)

**Statement.** For every n >= 1 there is a prime p > n. (r14-r15; L01, L07)

1. The statement is made good by a method that finds p from n. (r15-r16; L06 for the direction method => statement)
2. "There is a method" is again an incomplete communication; the method must be named. (r16-r17; not a calculation)
3. Method: p = the least divisor other than 1 of n!+1. (r17-r18; L02, L08; both restrictions are needed: L04, L05)
4. [mine] p exists: n!+1 >= 2 divides itself, and the search 2, 3, ..., n!+1 is bounded.
5. [mine; stated on page 059] p is prime: a divisor d other than 1 of p divides n!+1, so d >= p, so d = p. (L03)
6. [mine; page 059] p > n: each k with 2 <= k <= n divides n!, so n!+1 leaves the remainder 1. (L02)

Verdict: *complete as read*, with steps 5 and 6 taken from page 059.

## B. Finite and infinite sums (066 r23 - 067 r02)

**Statement.** That the laws of finite sums hold for infinite ones is not self-evident; it needs a proof.
Counterexamples [mine]: bracketing 1-1+1-... gives 0 or 1; the rearranged alternating harmonic series has half the sum. (L11)

Verdict: *complete as read* (a remark; the page gives no example).

## C. Reduction of judgements to existential ones (067 r13)

A report of Brentano's thesis. In modern form, without existential import: "all S are P" <=> not (Ex)(S(x) & not P(x)),
"no S is P" <=> not (Ex)(S(x) & P(x)). (L10: no countermodel up to 4; both follow from the duality of the quantifiers.)

Verdict: *holds*; the page proves nothing.

## D1. Direct exhibition (068 r07-r13)

**Statement.** The axioms of page 005 without 3) (a /= b => a' /= b') are satisfied by {1, 2} with 1' = 2, 2' = 2.

1. The axiom to be dropped is 3). (r08; L27)
2. The system: 1, 2; 2 follows on 1 and on 2. (r09-r11; L25, L28)
3. "Trivially" satisfied: axiom 1 (L20), axiom 2 (L21), axiom 4 (L22). With 1 first it is the only such table on two things (L24).
4. [mine] 3) fails: 1 /= 2, 1' = 2'. So 3) is independent of the others. (L23)
5. So there is a system of two things with a relation Seq = {(1,2), (2,2)} having the required properties. (r12-r13; L26)

Verdict: *complete as read* (a finite check, done in full).

## D2. Reduction (068 r14-r20)

**Statement.** If the axioms of the positive reals are consistent, so are the laws of the signed and of the complex numbers.

1. Signed reals as pairs of positive reals with sum, product, equality. (r14-r17; definitions page 019; L30, L31)
2. They satisfy the laws of the negative numbers. (r18-r19; L30, L32)
3. Complex numbers as pairs of signed reals satisfy theirs. (r18-r19; L33). The basis is the positive reals only through
   step 1: plain pairs of positive reals do not do, pairs of pairs do. (L34)
4. Hence the relative consistency. (r19-r20; L51, not checkable.) [mine] Each law for pairs is, by the definitions, a
   statement on positive reals that follows from their axioms; a contradiction for pairs would translate back.

Verdict: *complete as read* given page 019. The page names the definitions and does not write them. The inverse in step 2 was
computed on samples only; in general, for A > B, (1/(A-B) + 1, 1) is inverse to (A,B), and with exchanged components for A < B.

## D3. Geometry (068 r21-r22)

Points as pairs of numbers, lines as linear equations. (L35: incidence, parallels, Pasch, finite evidence only.)

Verdict: *gap*: the example is named, not carried out; congruence and continuity were not computed.

## E. Existence and consistency (069)

1. A system that satisfies the axioms shows them consistent. (r00-r01; L40)
2. The converse demand: consistency must be shown by a system. (r02-r08; L41 in the propositional case, L52 not checkable)
3. For number theory the system must be infinite. (r09-r11; L42 up to 6.) Proof [mine]: by 1) and 3) the successor is a
   one-one map of the domain into itself; by 2) it omits one thing; a finite domain has no such map (n things would have n
   different successors among n-1 things). Induction is not needed; without 3) it fails, see D1.
4. For analysis likewise. (L43 up to 3.) Proof [mine]: a < a+b, so there is no greatest thing; a finite order has one.
5. The finite standpoint does not admit such a system. (r11-r13; not a calculation)
6. The way out: the principle in 2 is transfinite. (r14-r15; L53.) Its step, named only on page 070, is from "not all" to
   "there is one not"; over a finite range it is harmless. (L44)
7. Seq is determined only as far as the axioms go. (r17-r19; L45: on two things, without 3), two relations satisfy them)

Verdict: 1, 3, 4, 7 *complete with the reconstructed steps*; 6 has a *gap on these pages*, filled on page 070.

## The lecture account

`lecture/lecture.md`, section 6, says nothing the calculation contradicts.
