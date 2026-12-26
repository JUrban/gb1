# Pages 102–105: identity as a predicate, categorical systems, and a first-order set theory

In brackets the rows, page/row. **[R]** marks what I reconstruct; the rest is in the text.

## 1. Identity can be eliminated for satisfiability (102/r00–r13)

**Claim.** 𝔄(A,B,=) is satisfiable if and only if 𝔄(A,B,I) together with (1) (x)I(x,x), (2) (x)(y)(z)(I(x,y) & … ), (3) (x)(y)(A(x) & I(x,y) → A(y)), (4) (x)(y)(z)(B(x,y) & I(y,z) → B(x,z)), (5) (x)(y)(z)(B(x,z) & I(x,y) → B(y,z)) is satisfiable (r02–r07). In (2) he writes dots; 103/r12 suggests I(x,y) & I(x,z) → I(y,z) [R].

**Proof.**
1. (⇒) Take identity for I. (r02–r03; the reason is [R])
2. (⇐) Put a and b in one class if and only if I(a,b) is true (r08–r10).
3. [R] By (1), (2) I is symmetric and transitive, so the classes are well defined.
4. [R] By (3)–(5) A and B do not distinguish members of a class; carry them over to the classes.
5. [R] By induction on 𝔄 truth values are preserved, and I becomes identity of classes. ∎

The text gives step 2 and leaves 3–5 to the reader. The domain becomes the set of classes, so it may shrink: a formula which demands few individuals can be satisfied with I in a larger domain.

**The question (r11–r13).** Why not add just (x)I(x,x) & (x)(y)(P(x) & I(x,y) → P(y))? No answer is written. [R] For derivability this one formula with the free P is enough, since anything may be put for P. For satisfiability it is worthless, since P may be chosen as always true. (x)(y)(x=y) & (Ex)A(x) & (Ex)Ā(x) shows it: not satisfiable, but satisfiable after such a replacement. It would help to bind P by an all-sign; that is second order and comes on p. 116.

The same reduction stands in Gödel's paper on completeness (1930). I do not know of any connection.

## 2. Categorical systems and completeness (102/r14 – 103/r06)

Axioms are joined to one formula 𝔄; consistency means satisfiability (102/r15–r16).

**Definition** (102/r17–r21): 𝔄 is *categorical* if for every 𝔉 in the concepts of the theory, the primitive predicates being left variable, 𝔄 & 𝔉 or 𝔄 & 𝔉̄ is unsatisfiable. **Equivalent** (103/r02–r04): 𝔄 → 𝔉 or 𝔄 → 𝔉̄ is valid. The step is the duality of validity and satisfiability from p. 89. 𝔉 must have no free individual variables [R].

This is completeness with respect to consequence, not isomorphism of all models as the word usually means since Veblen. Every system categorical in the usual sense is so in this one, not conversely [R].

**Open question** (103/r05–r06): is every valid formula derivable in the predicate calculus? It is stated without an answer or a guess. Page 90 says the completeness of the rules has only been tried empirically.

## 3. Axioms for sets (103/r07 – 104/r12)

* Primitive: ε and =. Equality axioms (103/r10–r13) are (1)–(5) above for ε.
* Null set; M + (a); (a) (r14–r15). Power set, union (r16–r17), in words only.
* Separation: (Ex)(y)(y ε x ~ y ε a & A(y)) (r20). A is a formula variable, so this is a first-order schema in today's terms; hence the margin note "axioms of first order!" (104/r12).
* Extensionality is not on these pages. It is needed for "the" null set and "the" set (a), and comes on p. 108.

**Theorem (intersection).** (Ex)A(x) → (Ex)(y)[y ε x ~ (u)(A(u) → y ε u)] (103/r24).
1. Separation with (u)(A(u) → y ε u) for A(y): (Ex)(y)[y ε x ~ y ε a & (u)(A(u) → y ε u)] (104/r02–r05).
2. A(a) → [b ε a & (u)(A(u) → b ε u) ~ (u)(A(u) → b ε u)] (r06–r07): from A(a) and (u)(A(u) → b ε u) follows b ε a.
3. [R] From 1 and 2, A(a) → (Ex)(y)[y ε x ~ (u)(A(u) → y ε u)].
4. [R] The schema for the existential sign in the premise gives the theorem. ∎
The intersection of the elements of a non-empty set (103/r22) is the case A(u) := u ε a.

**Infinity.** "With all this one does not yet get beyond the finite" (104/r08); [R] the hereditarily finite sets are a model. The axiom (r10–r11) demands a set x that contains the null set and with every y also (y).

*Slip.* For "y is empty" he writes (z) not(y ε z), "y is in no set", which contradicts y ε x. It must be (z) not(z ε y). The ink is plain; pp. 108–109 are correct.

## 4. The numbers (104/r13 – 105/r05)

Let 𝔈(u) be: 0 ε u, and with y also (y) ε u ([R]; the letter 𝔈 is on the page, its formula is not). 𝔇 is the intersection of all sets with property 𝔈 (r14); it exists by the theorem of section 3 and the axiom of infinity [R]. Finite numbers are the elements of 𝔇 (r15), written ℨ(a); the successor of a is (a) (r16).

* (a) ≠ 0 and (a) = (b) → a = b (r17). [R] From a ε (a) and the equality axioms.
* **Induction** (r18–r20): A(0) & (x)(y)[A(x) & ℨ(x) & (z)(z ε y ~ z = x) → A(y)] → (ℨ(a) → A(a)).

**Proof of induction** (r21–r23, called heuristic):
1. Let M be the set of the elements of 𝔇 with the property A (text). It exists by separation [R].
2. M has the property 𝔈 (text, with the reading *besitzt*). [R] 0 ε M by A(0); if x ε M, then (x) ε 𝔇, and A((x)) by the hypothesis.
3. [R] 𝔇 is contained in every set with property 𝔈, so in M; hence ℨ(a) → A(a). ∎

The transcription has "Diese *ersetzt* die Eigenschaft 𝔈". Then step 2, the heart of the proof, would be missing, and 𝔈 would be a letter without a meaning. The outline begins with the open bow of *be-*, not with the small angle that *ersetzt* and *ersetzen* have in the six cuttings from other pages. And the same letter 𝔈 stands, unread so far, as an insertion in r14: "von dieser Eigenschaft 𝔈". Both together make it nearly certain.

First consequences (105/r01–r05): each number differs from its successor; each number has a predecessor. Both by induction [R]; the second is false for 0, and the page does not make the exception.

## 5. Pairs and functions (105/r06–r24)

Φ(a,b,c), "a and b in this order form the pair c", is a third primitive relation beside ε and =. On p. 103 (r19) he had begun with (x,(x,y)) as a definition of the ordered pair and struck it out; on p. 111 pairs are again eliminated by a definition.

* Existence and uniqueness of the pair (r09–r10).
* The pair determines its members (r12). *Slip*: the conclusion has b = c for b = e.
* The set of all pairs from a set a exists (r14), put into words in r15.
* b is a function defined in a set (r16–r21): there is x with (i) every y in b is a pair of elements of x; (ii) every u in x is first member of some y in b; (iii) elements of b with the same first member are equal. *Slip*: in (ii) the bracket after (Ev)(Ey) is missing. An equivalence sign in (i) was corrected to the arrow, rightly: with it b would be the set of all pairs.
* Functions of two variables: sets of pairs whose first member is a pair (r22–r24).

The definition makes x both domain and range of values, which is enough for functions on the numbers, used at once for recursion on pp. 106–107.

## 6. What comes from where

Used from before: validity and satisfiability (pp. 88–92), the rules of p. 63, identity (p. 101). Used later: sections 4 and 5 on pp. 106–107; the axioms are recast on pp. 108–112 with things, pairs and classes; infinity is stated again, correctly, on p. 109. The material is Zermelo's (sets, infinity, numbers) and Dedekind's (chain, induction). New against Zermelo is the strict first-order form and the pair as a primitive relation. These attributions are from general knowledge.

## 7. Open

1. The outline left of "des Durchschnitts" (103/r21), outside the row picture: *Existenz* is likely; a good picture of the left edge and one certain *Existenz* elsewhere would settle it.
2. "zu benutzen" (104/r04.4): the grammar needs it; no cutting of *benutzen* exists here, only of *Benutzung*.
3. The slanting stroke in the induction formula (104/r18): opening bracket or insertion mark. The mathematics is the same.
4. What was said in answer to the question of 102/r11–r13.
