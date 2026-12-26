# Page 055 r28–r32 with page 108 r00–r01: the note for S. 46

**The item.** The note says which relations R(x,y) are admitted for real numbers: those got from Seq and = by &, ∨, →, ¬, (x), (Ex), with arithmetical operations added which, like a+b and a·b, are defined by elementary recursion; in the recursion the defining expressions come by substitution from values of the preceding functions. No unit had computed anything on it.

**One note.** 55 r32 opens a round bracket before "wobei"; 108 r00 goes on with "jeweils", and a tall closing bracket stands after r01. So 108 r00–r01 is the end of this note (reader n21 was right, `notation.md` 5.2).

**What there is to show.** The note is a definition. What a calculation can decide is whether it does its work: (A) are the operations defined? (B) is the addition needed? (C) how far does it reach? Numbers begin with 1 (page 47). "Definable" means by a formula with quantifiers over numbers only; page 51 calls (ER) an extension.

## A. The recursions define their operations
f(a,1)=g(a), f(a,b')=h(a,b,f(a,b)) has exactly one solution (K01 for small cases). This rests on the four axioms of page 5: 1) every number has exactly one successor; 2) 1 is no successor; 3) different numbers have different successors; 4) induction. Keep a fixed.

- *At most one.* Two solutions agree at 1, and if they agree at b they agree at b'. By 4) they agree everywhere.
- *At least one.* Let F be the least set of pairs which contains (1,g(a)) and with (b,w) always (b',h(a,b,w)): the common part of all such sets. Claim: for every b there is exactly one w with (b,w) in F.
  - b=1: (1,g(a)) is in F. If (1,z) with z≠g(a) were in F too, it could be taken out: by 2) no pair of F requires it. F would not be least.
  - From b to b': let w be the only partner of b. Then (b',h(a,b,w)) is in F. Suppose (b',z) with z≠h(a,b,w) were in F too. Only two things could require it in F: that it is the starting pair (1,g(a)), or that it comes from a pair (c,u) of F. The first is excluded, since by 2) b' is not 1. The second would need c'=b' and z=h(a,c,u); by 3) c=b, hence u=w, as w is the only partner of b, and z=h(a,b,w), which is excluded. So (b',z) could be taken out, and F would not be least (K16).
  - By 4) the claim holds for every b. Let f(a,b) be this w; by the construction of F both equations hold.

Without 2) or 3) the existence can fail (K12). The sum has a+1=a', a+b'=(a+b)'; the product a·1=a, a·b'=a·b+a (K02).

Both sources of values are needed: a function's own preceding value, and values of earlier functions.

*The own value, for the sum.* The note supplies at the start only Seq and =, so the first functions are the successor and what is written with the variables and 1. Consider chains of definitions from there, by substitution and by recursions f(a,1)=g(a), f(a,b')=h(a,b) *without* the own value f(a,b); there may be several parameters a, or none. Call a function tame if there is a number C such that each of its values differs by at most C from one of its arguments or from 1.

- The variables, 1 and the successor are tame.
- Substitution: if F is tame with C and the functions put into it with D_1, D_2, …, the result is tame with C + the greatest D_i.
- Recursion without own value: if g is tame with C and h with D, then f(a,1) is within C of a or 1, and f(a,b')=h(a,b) within D of a, b or 1, hence within D+1 of a, b' or 1.

So every function of such a chain is tame (K13). But a+b is not: for a=b=C+2 the value 2C+4 differs from a and b by C+2 and from 1 by 2C+3. Hence no chain of definitions gives a+b unless some recursion in it uses its own value. That need not be the recursion of a+b itself: with P(a,1)=a'', P(a,b')=P(a,b)' one has a+1=a', a+b'=P(a,b), but there P uses its own value (K14).

*An earlier function, for the product.* A term formed by the successor alone from a, b, the own value a·b and 1 is x+c or c, where x is one of a, b, a·b and c is constant. But a·b' = a·b+a is no such term: none of a·b+a, (a·b+a)−a = a·b, (a·b+a)−b, (a·b+a)−a·b = a is constant (K03, K15). Hence the recursion of the product needs an earlier function besides the successor. The sum is one that serves, and the page's order has it; it is not the only one: with the P above and V(1)=1, V(b')=b one has P(a·b,a)=(a·b+a)', so a·b'=V(P(a·b,a)) (K15).

"Preceding functions" must therefore be taken together with the function's own preceding value: the note names a+b among the operations so defined, and by the paragraph on the sum no chain gives it if own values are never used. "In the recursion" allows this; the words do not say it separately.

## B. Without the added operations no real number is obtained
**Lemma.** Put 1 in front of each tuple. Call two tuples alike for T if corresponding differences are equal, or both exceed T in absolute value. Tuples alike for 2^q satisfy the same formulas in Seq and = with quantifier depth q.

*Proof.* Depth 0: threshold 1 fixes every x=y and Seq(x,y) (K04). Step: let a, b be alike for T, and let c be given.

- If |c−a_i| ≤ T/2 for some i, take d=b_i+(c−a_i). For any j: if |a_i−a_j| ≤ T, all differences agree; otherwise a_j is more than T/2 from c, and b_j from d. That d is a number, d ≥ 1, is seen from the 1 in front of both tuples: a_i−1 and b_i−1 are equal or both exceed T in absolute value. If they are equal, then a_i=b_i and d=c ≥ 1. If both exceed T in absolute value, then b_i > T+1, because b_i, being a number (page 47), is not below 1; and since |d−b_i| = |c−a_i| ≤ T/2, d ≥ b_i−T/2 > 1+T/2 (K17).
- Otherwise take d = greatest b + T.

The tuples with c and d added are alike for T/2 (K04, also run exhaustively or on samples of each class in small ranges). Induction on q. ∎

**Consequence 1.** <, + and · are not definable from Seq and = (K05). With K=10·2^q, the pairs (K,2K) and (2K,K) are alike; so are (K,2K,3K) and (K,2K,4K), and likewise (K,2K,2K²) and (K,2K,2K²+K).

**Consequence 2.** No relation definable from Seq and = satisfies S(R) as page 50 gives it. *Proof.* Let r be the upper bound of the x/y with R(x,y). It is positive, as R is not empty. It is finite: some R(x,y) fails, and the third condition then excludes every greater ratio. By the third and fourth conditions R(x,y) holds exactly when x/y<r. Below and above r there are pairs with x, y, |x−y| all large; they are alike, yet R holds of one and not of the other (K06). ∎

So the addition is not a convenience: without it the theory of page 50 has no real number at all. Its own condition S(R) also needs · and <.

## C. How far it reaches
1. **With + alone: exactly the positive rationals.** p/q is given by q·x<p·y, written as repeated addition, with a<b as (Ec)(a+c=b). The pair (x+p, y+q) shows there is no greatest ratio (K07). An irrational r is not obtained: by Presburger's elimination of quantifiers (*cited, not proved here*) the relation is made of linear conditions and congruences; on multiples of the moduli, far out, these are constant in a cone about the ray of slope r, but R is not (K08 illustrates).
2. **With ·: irrationals too.** x·x<2·y·y satisfies S(R); (3x+4y, 2x+3y) has a greater ratio and keeps x²−2y² (K07).
3. **Further elementary recursions add no relation.** For numbers c_1…c_n let v be a multiple of n! not below any c_i. The moduli 1+i·v are coprime in pairs: a common prime would divide (i−j)v, hence v, hence 1. So some u leaves the remainder c_i for each (K09). "Remainder of u by 1+i·v is c" is a formula in + and ·. Then f(a,b)=c says: there are u, v whose first remainder is g(a), whose remainder at i' is h(a,i, that at i) for i<b, and whose b-th is c. By induction on the construction every such function is expressible (K10). This is Gödel's device of 1931, not available to the page.
4. Given ·, even + is definable from Seq: (ac)'(bc)'=(cc(ab)')' exactly when a+b=c; both sides expand to that (K11).

## Outcome
The note holds as read; no reading is at stake. Proved above, their calculations checked, are: A (the unique solution from axioms 1)–4) of page 5; the need of an own value from the tame functions; the need of an earlier function from the terms x+c), B, C2–C4 and the rational half of C1. C1 for irrationals rests on the cited theorem. No line of the table is cited, so none changes; a new line would be `stated, proof supplied by a reader`.

**Remains.** In r28 the words before the verb, as printed on page 50 of `whole.md`, do not construe; the mathematics does not depend on them. Of the rows of the note, `units/n09/page055/text.md` has none (r28–r32 are absent), and `units/n21/page108/text.md` has r01, but under r00 only the page number (K18).
