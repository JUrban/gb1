# Page 055 r28–r32 with page 108 r00–r01: the note for S. 46

**The item.** The note says which relations R(x,y) are admitted for real numbers: those got from Seq and = by &, ∨, →, ¬, (x), (Ex), with arithmetical operations added which, like a+b and a·b, are defined by elementary recursion; in the recursion the defining expressions come by substitution from values of the preceding functions. No unit had computed anything on it.

**One note.** 55 r32 opens a round bracket before "wobei"; 108 r00 goes on with "jeweils", and a tall closing bracket stands after r01. So 108 r00–r01 is the end of this note (reader n21 was right, `notation.md` 5.2).

**What there is to show.** The note is a definition. What a calculation can decide is whether it does its work: (A) are the operations defined? (B) is the addition needed? (C) how far does it reach? Numbers begin with 1 (page 47). "Definable" means by a formula with quantifiers over numbers only; page 51 calls (ER) an extension.

## A. The recursions define their operations
f(a,1)=g(a), f(a,b')=h(a,b,f(a,b)) has exactly one solution: induction on b, since f(a,b) fixes f(a,b') (K01 for small cases). The sum has a+1=a', a+b'=(a+b)'; the product a·1=a, a·b'=a·b+a (K02).

Both sources of values are needed (K03). A term in the successor alone is x+c or a constant. Hence a+b' cannot be had without the function's own value a+b, nor a·b' without + as an *earlier* function. "Preceding functions" must therefore be taken together with the function's own preceding value. "In the recursion" allows this; the words do not say it separately.

## B. Without the added operations no real number is obtained
**Lemma.** Put 1 in front of each tuple. Call two tuples alike for T if corresponding differences are equal, or both exceed T in absolute value. Tuples alike for 2^q satisfy the same formulas in Seq and = with quantifier depth q.

*Proof.* Depth 0: threshold 1 fixes every x=y and Seq(x,y) (K04). Step: let a, b be alike for T, and let c be given.

- If |c−a_i| ≤ T/2 for some i, take d=b_i+(c−a_i). For any j: if |a_i−a_j| ≤ T, all differences agree; otherwise a_j is more than T/2 from c, and b_j from d. For j the base point this gives d ≥ 1.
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
The note holds as read; no reading is at stake. A, B, C2–C4 are proved above, their calculations checked. C1 for irrationals rests on the cited theorem. No line of the table is cited, so none changes; a new line would be `stated, proof supplied by a reader`.

**Remains.** In r28 the words before the verb, as printed on page 50 of `whole.md`, do not construe; the mathematics does not depend on them. `text.md` lacks these rows.
