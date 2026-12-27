# Three consistency claims (pages 14, 52, 116)

**Verdict: gap**, for the one claim that comes with an argument for consistency (page 116).

| claim | verdict |
|---|---|
| R040, page 14 | sound with a supplement: the proof that normal sets satisfy 1)–7); relative to the totality of these sets |
| R106, page 52 | stated without proof |
| R225, page 116 | gap, at the step of page 92 above the "obstacle"; what is proved is a relative consistency |

## 1. The claims

**Page 14, r27–r30.** 1)–7) can be cut loose from the definition of the reals and laid down as a system of their own; conversely the preceding pages reduce it to the axioms of magnitudes. The page has no word for consistency. Sense (a): the seven may be *posited* without the definition. Sense (b): they are thereby *consistent*. Only (a) is written; (b) follows if a system satisfying them counts as proof, as on page 68.

**Page 52, r19.** Two restrictions are enough to avoid the paradoxes. Weak sense: the known derivations are blocked. Strong sense: no contradiction arises at all. The page does not decide and gives no reason; I found none elsewhere in the notebook.

**Page 116, r02–r05.** Let T be number theory with quantifiers, induction and recursion. All ε can be removed from a proof, and this gives "at once" the consistency proof for the unrestricted ε, that is for T + {Ab→A ε_a Aa, equal choice for equal extent}.

## 2. The page's own arguments

*Page 14:* the reals were constructed as normal sets, these have the seven properties, and the real asked for in 7) is the normal set itself (r23).

*Page 52:* none; "one sees".

*Page 116:* (i) the procedure of pages 93–96 removes the ε introduced last, hence all; (ii) order is derived from δ(a,b) (r06–r27); (iii) page 97 builds from it κ, which has the properties of the choice function. Unsaid: κ replaces ε, and what is left when all ε are gone is consistent by pages 91–92.

## 3. The proofs

**R040.** Let equal pairs count as one, so that a normal set is a set M of positive fractions, not empty, not all, without greatest, closed downwards. M+N={x+y}, M·N={xy}.

- *Closed under sum and product:* z<x+y splits as zx/(x+y)+zy/(x+y); z<xy as (z/y)·y. The laws carry over from fractions; for M(N+P)⊇MN+MP take the greater of the two left factors.
- *Lemma:* for d>0 there is x in M with x+d not in M; otherwise M contains x+kd for all k, hence every fraction. Likewise for q>1 there is x in M with qx not in M.
- *2)* Lemma with d in N.
- *3)* If x is in M, not in N, all of N lies below x, so N⊂M: any two normal sets are comparable. If M⊂N, let X={u−v>0 : u in N, v not in M}. X is normal. M+X⊆N, since x<v. Let w be in N. If w is in M, take z in X, z<w; w=(w−z)+z. If not, take w'>w in N, d=w'−w, x as in the lemma, v=x+d: w=x+(w'−v).
- *4)* E={x<1}.
- *5)* X={x : x<1/y for some y not in M}. For e<e₁<1 choose x in M with y=x/e₁ not in M; then e/x<1/y and e=x·(e/x).
- *6)* Some r is not in M; for a whole k>r, M⊂(k); use 3).
- *7)* (m/n)<M exactly if m/n is in M, so M is the set itself. ∎

This takes normal sets as things, the second postulate (page 27): a proof by exhibiting a system, not a finite one. The reduction to magnitudes is pages 9–13, with 6a) named besides 6**).

**R106, weak sense.** From s only {x in s : P(x)} is obtained. (Russell) r = {x in s : x not in x} is not in s; so no set contains all things. (Dedekind's totality) is thereby no set. (Page 39) If a set contained representatives of all numbers, their union V and its power set would exist by 3) and 4); the power set outnumbers V by Cantor, yet its number has a representative that is a subset of V. So there is no such set.

(Ordinals) Page 40, r05–r07, names this paradox without definition or proof. I supply: α is an ordinal if (i) elements of its elements are its elements, (ii) any two elements are equal or one is in the other, (iii) every non-empty part b has an element m sharing no element with b.

- No x in α has x in x: (iii) for {x}. Hence no α in α.
- An element x of α is an ordinal: if z in y in x, then z is in α, and z=x or x in z gives a cycle, against (iii) for {x,y,z}.
- Two ordinals α, β are comparable: let d=α∩β. If d≠α, take m for α−d by (iii). Then m⊂d; an x of d not in m would have m in it, so m in β and in d. So m=d, and d is in α. Likewise for β. Not both, else d in d.
- If a set contained all ordinals, restriction 1) would give the set W of just these. W has (i), (ii), and (iii): for α in b take α if α∩b is empty, else m for α∩b. So W is an ordinal, W in W: contradiction.

So the four paradoxes of pages 39–41 become theorems of non-existence; nothing follows for unknown ones.

**R106, strong sense.**
- The restrictions as bare permissions, with uniqueness and 1a), hold where the null set is the only thing.
- All axioms except 5) hold for the numbers if "x in y" means "digit x of y in the scale of 2 is 1". Separation for a formula P: by induction on n there is a number whose digits are the i < n with digit i of a equal to 1 and P(i). So they are consistent *if T is*. (Ackermann 1937, from memory.)
- With 5) nothing is proved, and page 108 grants this: such a system is no easier to recognise than one for the numbers or the reals.

**R225, what is proved.** *If T is consistent, so is T with the unrestricted ε.* Take a proof of 0≠0 with ε. Going from inner to outer terms put κ_a Aa for ε_a Aa; parameters and variables bound outside are admitted by page 93. By page 97 the two axioms become provable, for every A, and Sol(K_A) is provable in T. Every κ is a *restricted* ε. These go, the last introduced first. Page 116 says only that they can go; the way is on pages 93–96. For κ(t) with parameters t, (Ea)(K(a,t)&Ba) must stand *inside* every quantifier binding a parameter (page 96, r25–r28). I put it at each atomic formula, innermost term first, which commutes with connectives and quantifiers. As K(a,t) has exactly one solution for all t, (Ea)(K(a,t)&B*a) is provably equivalent to the unfolded B(κ(t)), B* being B unfolded (induction on B). So quantifier axioms, equality and substitution become provable; detachment, induction and the quantifier rules keep their form. K contains only κ introduced earlier, so the process ends. Supplied condition: the recursion equations of T contain no ε. The end formula has no ε and stays. So T proves 0≠0. ∎

**Where it stops.** The page asserts consistency outright; proved is only the conditional. That T is consistent, pages 91–92 argue but do not prove. Page 92 replaces quantifiers by conjunctions over the terms of the *end piece* and goes on upwards as before. My example, without induction:

1. (x)(x=0)→a'=0 (axiom)
2. (x)(x=0)→(y)(y'=0) (rule; the obstacle)
3. (y)(y'=0)→0'=0 (axiom, term 0)
4. 0=0→(2→(3→0=0)), hence 0=0.

The end piece has the single term 0; line 1 becomes 0=0→0'=0, which is false. Expanded over its own term 0' instead, (x)(x=0) no longer agrees with line 4. A longer list helps here, not generally: with a'=a'→(Ey)(y=a') and the list 0…n, the case a=n is false.

T without induction would not suffice: κ needs it for a formula with quantifiers.

## 4. What is needed and not named

- Consistency of T. Neither in the lecture nor to be had by its finite means: with the general recursion schema, no proof that T can formalise is possible (Gödel 1931). Gentzen (1936) gives it by induction up to ε₀. For addition without multiplication, Presburger (1929) gives it finitely, and then the claim of page 116 holds with a finite proof. All from memory.
- "For numbers only": page 84 says so expressly, page 116 does not repeat it.

## 5. The ink (details in changes_v2.tsv)

Page 116: "unrestricted" (r05) and the inserted "Wf.-" (r04) stand. Rows r02–r03 name neither a saving condition nor the formula for removal; a struck beginning of r03, missing in the reading, I can read only in part. Page 52 r19: genügt or genügen, ending open.

The hole is the lecturer's: in 1927 he could not know it to be beyond finite means.

## 6. Remaining open

For the table: R225 "fails as written" (as R237: true if the number series is granted); R040 "stated, proof supplied by a reader"; R106 "stated, tested only".

Pages 39–41, 84, 91–99 and 108 I have only as text. The checks cover instances only.

Still unproved: the consistency of T by the lecture's means, hence the unconditional claim of page 116 (page 99 treats a single ε only); and the consistency of Zermelo's system with 5), the strong sense of page 52.
