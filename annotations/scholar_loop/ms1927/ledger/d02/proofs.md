# Proofs of pages 4-6

n' = the number following n; the first number is 1. Axioms (p. 5): 1) every n has exactly one follower; 2) exactly one number (1) follows none; 3) n != k gives n' != k'; 4) induction. T = said on the page, R = supplied by a reader.

## Page 4
No proof. Three counts (L01-L03) hold.

## A. The parts of the axioms (p. 5, r10-r24)
1. 1) and 2) each = existence and uniqueness (r23-r24; L06, L07). Holds.
2. 3) = "' is one-to-one" (r18; L08). Holds.
3. Induction for predicates = induction for sets (r19-r22; L09). Holds; in a finite domain this is trivial, the question which predicates are admitted stays outside.
4. With a basic function, uniqueness is self-evident (r10-r15; L10). Holds for the uniqueness in 1), not for that in 2).

Verdict: *complete as read*.

## B. Only 1 follows no number (p. 5, r25-r28)
Statement: if 1 follows no number and 4) holds, every other number follows some number.
1. T: provable with 4) (r28; L11, L37).
2. R: let P(x) be "x = 1 or x follows some n". P(1). If P(n), then P(n'), since n' follows n (L12). By 4) P(x) for all x.

Verdict: *gap at step 1* on the page (claim without proof); *complete* with step 2. Axioms 1) and 3) are not needed.

## C. Each axiom is needed (p. 6, r00-r11)
| without | structure | true | false | ledger |
|---|---|---|---|---|
| 1) | (R) a series that breaks off; or two followers for each number | 2),3),4) | 1) | L13 |
| 2) | 1'=1; cycle 1 2 (r00-r02) | 1),3),4) | 2) | L14, L15 |
| 3) | 1'=2'=2; 1 2 3 2 3 ... (r03-r04) | 1),2),4) | 3) | L16, L17 |
| 4) | integers with primes, and 1, 2, 3 ... (r05-r11) | 1),2),3) | 4) | L19, L20 |

"Only two numbers" (r03) is exact: one is not enough (L16). r07-r09: 3) gives the inverse of n' (L18), defined for followers only.
The first part in r11 has to be a copy of the integers (or something else without a first member): a second series 1', 2', 3' ... would give a second number that follows none (L19).

Verdict: *complete as read*; for 1) the page gives no example.

## D. Recursive definition (p. 6, r12-r20)
Statement: for each c and g there is exactly one f with f(1) = c, f(n') = g(n, f(n)). Example: a+1 = a', a+n' = (a+n)' (L23, L41, L42).
1. Fix a; a+1 is defined (r15-r16).
2. Let a+m be defined, k = m' (r17; L43, L44).
3. By 3) k determines m (r18; L25, L45). 3) is really used here.
4. So the clause gives a+k exactly the value (a+m)' (r18-r20; L26, L46-L49).
5. By 4) a+n is defined for all n (not written out; L24).

Verdict: *gap at two places*.
* **2) is not named.** From 3) and 4) alone (with ' a function) the general statement fails: in the cycle 1'=2, 2'=1 the recursion f(1)=1, f(n')=2 has no solution (L21 FAIL). It needs k != 1, that is 2) (L27). The ink of r12 names only induction and 3). As 1)-4) are in force together, this is an unnamed premise, not a false theorem (L22).
* **"Defined" is used as a predicate while the function is being built.** What is shown is that the values are determined. The lecture account says the same.

Completion (R), showing where each axiom enters. Let G be the common part of all sets of pairs that contain (1,c) and with (n,y) also (n', g(n,y)). Claim: for each n exactly one y with (n,y) in G.
* n = 1: (1,c) is in G. If (1,d) were in G with d != c, G without (1,d) would still be such a set, because 1 is no n' (**axiom 2**).
* n = m': let y be the only value for m. (m', g(m,y)) is in G. Any other (m',d) could be removed, because m' = n' only for n = m (**axiom 3**).
* **Axiom 4** gives the claim for all n. The f so obtained satisfies the clauses, and by 4) it is the only one.

The example a+b needs neither 2) nor 3) (L24). By induction on a: for a = 1 take f(n) = n'; from f for a, take f(n)' for a'. Uniqueness by induction on n. So the first reader's remark that 3) is dispensable for the sum is confirmed, and it extends to 2). His remark that step 4 needs k != 1 is right for recursion in general, not for the sum.

## E. The converse (p. 6, r20)
Statement: if every recursion defines exactly one function, 3) holds.
1. T: asserted (L28).
2. R: f(1) = 1, f(n') = n. If m' = k', then m = f(m') = f(k') = k.

Verdict: *gap on the page* (no proof); *complete* with step 2. The recursion used has a step that depends on n.

## F. Product and laws (p. 6, r21-r23)
1. a.1 = a, a.n' = a.n + a (r21; L29, L50, L51).
2. The laws by further inductions (r22-r23). The program found every base and step from the definitions in the order of page 7: a+(b+c)=(a+b)+c on c; 1+a=a+1 on a; a+b=b+a on a; a(b+c)=ab+ac on c; a(bc)=(ab)c on c; 1a=a1 on a; a'b=ab+b on b; ab=ba on a; then (b+c)a=ba+ca (L30-L32).
3. Only induction is needed, as r22 says (L33).

Verdict: *complete as read*, with the list of page 7.

## Against the lecture account
No contradiction. One addition: "from them come recursive definition" is right for all four axioms; the page itself names only two.
