# Three consistency claims (pages 14, 52, 116)

**Verdict: gap**, for the one claim that comes with an argument for consistency (page 116).

| claim | verdict |
|---|---|
| R040, page 14 | sound with a supplement: the proof that normal sets satisfy 1)–7); relative to the totality of these sets |
| R106, page 52 | stated without proof |
| R225, page 116 | gap, at the step of page 92 above the "obstacle"; what is proved is a relative consistency |

## 1. The claims

**Page 14, r27–r30.** 1)–7) can be cut loose from the definition of the reals and laid down as a system of their own; conversely the preceding pages reduce it to the axioms of magnitudes. The page has no word for consistency. Sense (a): the seven may be *posited* without the definition. Sense (b): they are thereby *consistent*. Only (a) is written; (b) follows if a system satisfying them counts as proof, as on page 68.

**Page 52, r19.** Two restrictions are enough to avoid the paradoxes. Weak sense: the known derivations are blocked. Strong sense: no contradiction arises at all. The page does not decide.

**Page 116, r02–r05.** Let T be number theory with quantifiers, induction and recursion. All ε can be removed from a proof, and this gives "at once" the consistency proof for the unrestricted ε, that is for T + {Ab → A ε_a Aa, equal choice for equal extent}.

## 2. The page's own arguments

*Page 14:* the reals were constructed as normal sets, these have the seven properties, and the real asked for in 7) is the normal set itself (r23).

*Page 52:* none; "one sees".

*Page 116:* (i) the procedure of pages 93–96 removes the ε introduced last, hence all; (ii) order is derived from δ(a,b) (r06–r27); (iii) page 97 builds from it κ, which has the properties of the choice function. Unsaid: κ replaces ε, and what is left when all ε are gone is consistent by pages 91–92.

## 3. The proofs

**R040.** Let equal pairs count as one, so that a normal set is a set M of positive fractions, not empty, not all, without greatest, closed downwards. M+N = {x+y}, M·N = {xy}.

- *Closed under sum and product:* z < x+y splits as zx/(x+y) + zy/(x+y); z < xy as (z/y)·y. The laws carry over from fractions; for M(N+P) ⊇ MN+MP take the greater of the two left factors.
- *Lemma:* for d > 0 there is x in M with x+d not in M; otherwise M contains x+kd for all k, hence every fraction. Likewise for q > 1 there is x in M with qx not in M.
- *2)* Lemma with d in N.
- *3)* If x is in M, not in N, all of N lies below x, so N ⊂ M: any two normal sets are comparable. If M ⊂ N, let X = {u−v > 0 : u in N, v not in M}. X is normal. M+X ⊆ N, since x < v. Let w be in N. If w is in M, take z in X, z < w; w = (w−z)+z. If not, take w' > w in N, d = w'−w, x as in the lemma, v = x+d: w = x+(w'−v).
- *4)* E = {x < 1}.
- *5)* X = {x : x < 1/y for some y not in M}. For e < e₁ < 1 choose x in M with y = x/e₁ not in M; then e/x < 1/y and e = x·(e/x).
- *6)* Some r is not in M; for a whole k > r, M ⊂ (k); use 3).
- *7)* (m/n) < M exactly if m/n is in M, so M is the set itself. ∎

This takes normal sets as things, the second postulate (page 27): a proof by exhibiting a system, not a finite one. The reduction to magnitudes is pages 9–13, with 6a) named besides 6**).

**R106, weak sense.** From s only {x in s : P(x)} is obtained. (Russell) r = {x in s : x not in x} is not in s; so no set contains all things. (Dedekind's totality) is thereby no set. (Page 39) If a set contained representatives of all numbers, their union V and its power set would exist by 3) and 4); the power set outnumbers V by Cantor, yet its number has a representative that is a subset of V. So there is no such set. The paradoxes become theorems of non-existence. Ordinals (page 40) I did not work out.

**R106, strong sense, as far as I get.**
- The restrictions as bare permissions, with uniqueness and 1a), hold where the null set is the only thing.
- All axioms except 5) hold for the numbers if "x in y" means "digit x of y in the scale of 2 is 1". Separation for a formula P: by induction on n there is a number whose digits are the i < n with digit i of a equal to 1 and P(i). So they are consistent *if T is*. (Ackermann 1937, from memory.)
- With 5) nothing is proved, and page 108 grants this: such a system is no easier to recognise than one for the numbers or the reals.

**R225, what is proved.** *If T is consistent, so is T with the unrestricted ε.* Take a proof of 0 ≠ 0 with ε. Going from inner to outer terms put κ_a Aa for ε_a Aa; parameters and variables bound outside are admitted by page 93. By page 97 the two axioms become provable, for every A, and Sol(K_A) is provable in T. Every κ is a *restricted* ε. Pages 93–96 remove these, the last introduced first: B(ε) becomes (Ea)(K_A a & Ba), and axioms, detachment, induction and the quantifier rule survive. The end formula has no ε and stays. So T proves 0 ≠ 0. ∎

**Where it stops.** The page needs "T is consistent". Page 92 replaces quantifiers by conjunctions over the terms of the *end piece* and goes on upwards as before. My example, without induction:

1. (x)(x=0) → a'=0 (axiom)
2. (x)(x=0) → (y)(y'=0) (rule; the obstacle)
3. (y)(y'=0) → 0'=0 (axiom, term 0)
4. 0=0 → (2 → (3 → 0=0)), hence 0=0.

The end piece has the single term 0; line 1 becomes 0=0 → 0'=0, which is false. A longer list helps here, not generally: with a'=a' → (Ey)(y=a') and the list 0…n, the case a = n is false.

The case without induction would not suffice anyway: κ rests on induction for a formula with quantifiers.

## 4. What is needed and not named

- Consistency of T. Neither in the lecture nor to be had by its finite means: with the general recursion schema, no proof that T can formalise is possible (Gödel 1931). Gentzen (1936) gives it by induction up to ε₀. For addition without multiplication, Presburger (1929) gives it finitely, and then the claim of page 116 holds with a finite proof. All from memory.
- Page 14: equal pairs counted as one.
- "For numbers only": page 84 says so expressly, page 116 does not repeat it.

## 5. Rounds between argument and ink

1. *Asked:* does page 116 r05 say "unrestricted"? *Ink:* the un- of "unendlich" before the body that page 52 has for "beschränkungen". Kept.
2. *Asked:* is only removal claimed? *Ink:* "Wf.-" inserted over "beweis" and joined to it. Kept.
3. *Asked:* does r03 name a saving condition? *Ink:* "nicht mehr benutz- darf", ending unwritten. No.
4. *Asked:* does page 52 say "enough"? *Ink:* the outline of genügt/genügen; the ending stays open.
5. *Asked:* does page 14 claim consistency or independence? *Ink:* "möglich!" and "selbstständiges", unlike "unabhängig". Neither.

The hole is the lecturer's: an error in the method of pages 91–92, which in 1927 he could not know to be beyond finite means. On page 52 it is an expectation.

## 6. Remaining open

The consistency of Zermelo's system with 5). For the table: R225 "fails as written" (as R237: the claim is true if the number series is granted, the proof is not valid); R040 "stated, proof supplied by a reader"; R106 "stated, tested only".

Pages 84, 91–97 and 108 I have only as text, without photographs. The checks cover instances only.
